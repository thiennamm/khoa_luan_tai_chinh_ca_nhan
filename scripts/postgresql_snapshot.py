"""Private PostgreSQL backup and localhost QA restore; never takes a URL in argv.

Default is a read-only dry run. Restore is limited to an empty qa_* database on
127.0.0.1, with explicit identity checks and a single pg_restore transaction.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import getpass
import hashlib
import hmac
import ipaddress
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

ROOT = Path(__file__).resolve().parents[1]


def connection_parameters(url, expected_host, expected_database, *, restore=False, root_cert=None):
    values = conninfo_to_dict(url)
    if (values.get('host') != expected_host or values.get('dbname') != expected_database
            or not values.get('user') or not values.get('password')
            or any(c in url for c in '\r\n')):
        raise ValueError('TARGET_MISMATCH')
    local = expected_host == '127.0.0.1'
    if restore and (not local or not expected_database.startswith('qa_')):
        raise ValueError('RESTORE_QA_LOCAL_ONLY')
    if '-pooler.' in expected_host:
        raise ValueError('DIRECT_CONNECTION_REQUIRED')
    # Ignore connection/service/options overrides from the URL.
    result = {k: values[k] for k in ('host', 'dbname', 'user', 'password')}
    result['port'] = int(values.get('port', 5432))
    result.update(connect_timeout=10, sslmode='disable' if local else 'verify-full')
    if not local:
        if root_cert is not None and not Path(root_cert).is_file():
            raise ValueError('ROOT_CERT_NOT_FOUND')
        result['sslrootcert'] = str(Path(root_cert).resolve()) if root_cert else 'system'
    return result


def private_directory(path):
    path = Path(path).resolve()
    if path.is_relative_to(ROOT) or path.exists():
        raise ValueError('OUTPUT_MUST_BE_NEW_AND_OUTSIDE_REPOSITORY')
    path.mkdir(parents=True, mode=0o700)
    if os.name == 'nt':
        owner = os.environ['USERDOMAIN'] + '\\' + os.environ['USERNAME']
        subprocess.run(['icacls', str(path), '/inheritance:r', '/grant:r',
                        owner + ':(OI)(CI)F', 'SYSTEM:(OI)(CI)F'],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    return path


def fingerprint(connection, key):
    # timestamptz represents an instant; normalize its textual representation
    # across cloud UTC and Windows QA timezone defaults before hashing rows.
    connection.execute("SET LOCAL TIME ZONE 'UTC'")
    tables = connection.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename").fetchall()
    result = {}
    for (table,) in tables:
        digests = []
        with connection.cursor() as cursor:
            cursor.execute(sql.SQL('SELECT * FROM {}').format(sql.Identifier('public', table)))
            for row in cursor:
                payload = json.dumps(row, sort_keys=True, ensure_ascii=False, default=str,
                                     separators=(',', ':')).encode('utf-8')
                digests.append(hmac.new(key, payload, hashlib.sha256).hexdigest())
        result[table] = {'rows': len(digests), 'digest': hashlib.sha256(''.join(sorted(digests)).encode()).hexdigest()}
    return result


def verify_identity(connection, parameters, major):
    row = connection.execute("SELECT current_database(),current_setting('server_version_num')::int,inet_server_port(),inet_server_addr()::text").fetchone()
    if row[0] != parameters['dbname'] or row[1] // 10000 != major or row[2] != parameters['port']:
        raise ValueError('SERVER_IDENTITY_MISMATCH')
    if parameters['host'] == '127.0.0.1' and str(ipaddress.ip_interface(row[3]).ip) != '127.0.0.1':
        raise ValueError('SERVER_NOT_LOOPBACK')


@contextmanager
def pg_environment(parameters, directory):
    def escape(value):
        return str(value).replace('\\', '\\\\').replace(':', '\\:')
    handle, name = tempfile.mkstemp(prefix='pgpass-', dir=directory)
    try:
        os.chmod(name, 0o600)
        with os.fdopen(handle, 'w', encoding='utf-8') as file:
            file.write(':'.join(escape(parameters[k]) for k in ('host','port','dbname','user','password')) + '\n')
        env = {k: v for k, v in os.environ.items() if not k.startswith('PG') and k != 'DATABASE_URL'}
        env.update(PGPASSFILE=name, PGSSLMODE=parameters['sslmode'], PGCONNECT_TIMEOUT='10')
        if 'sslrootcert' in parameters:
            env['PGSSLROOTCERT'] = parameters['sslrootcert']
        yield env
    finally:
        Path(name).unlink(missing_ok=True)


def pg_run(binary, arguments, env):
    result = subprocess.run([str(binary), *arguments], env=env, capture_output=True,
                            timeout=600, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    if result.returncode:
        raise RuntimeError('POSTGRESQL_TOOL_FAILED')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['dry-run','backup','restore-qa'], default='dry-run')
    parser.add_argument('--expected-host', required=True)
    parser.add_argument('--expected-database', required=True)
    parser.add_argument('--server-major', type=int, default=18)
    parser.add_argument('--pg-bin', required=True, type=Path)
    parser.add_argument('--output-directory', required=True, type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--ssl-root-cert', type=Path, help='Trusted CA bundle when the OS OpenSSL root store is unavailable.')
    args = parser.parse_args()
    parameters = connection_parameters(getpass.getpass('Database URL (hidden): '),
        args.expected_host, args.expected_database, restore=args.mode=='restore-qa', root_cert=args.ssl_root_cert)
    directory = private_directory(args.output_directory)
    extension = '.exe' if os.name == 'nt' else ''
    dump = args.pg_bin / ('pg_dump' + extension)
    restore = args.pg_bin / ('pg_restore' + extension)
    pgargs = ['--host', parameters['host'], '--port', str(parameters['port']),
              '--username', parameters['user'], '--dbname', parameters['dbname'], '--no-password']
    with psycopg.connect(**parameters) as connection, pg_environment(parameters, directory) as env:
        connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
        verify_identity(connection, parameters, args.server_major)
        if args.mode == 'restore-qa':
            # Refuse even a migrated or partially restored target. Never --clean.
            if connection.execute("SELECT 1 FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') LIMIT 1").fetchone():
                raise ValueError('RESTORE_TARGET_NOT_EMPTY')
            if args.manifest is None:
                raise ValueError('BACKUP_MANIFEST_REQUIRED')
            manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
            archive = args.manifest.parent / 'database.dump'
            if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest['sha256']:
                raise ValueError('ARCHIVE_HASH_MISMATCH')
            pg_run(restore, ['--list', str(archive)], env)
            pg_run(restore, [*pgargs, '--single-transaction','--exit-on-error',
                             '--no-owner','--no-privileges',str(archive)], env)
            connection.commit()
            connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            actual = fingerprint(connection, bytes.fromhex(manifest['fingerprint_key']))
            if actual != manifest['tables']:
                raise ValueError('RESTORE_RECONCILIATION_MISMATCH')
            result = {'status':'RESTORE_QA_MATCHED','tables':len(actual)}
        else:
            key = secrets.token_bytes(32)
            tables = fingerprint(connection, key)
            result = {'status':'DRY_RUN_READ_ONLY','tables':len(tables)}
            if args.mode == 'backup':
                snapshot = connection.execute('SELECT pg_export_snapshot()').fetchone()[0]
                partial = directory / 'database.partial'
                pg_run(dump, [*pgargs,'--format=custom','--no-owner','--no-privileges',
                              '--snapshot',snapshot,'--file',str(partial)], env)
                pg_run(restore, ['--list',str(partial)], env)
                archive = directory/'database.dump'
                partial.rename(archive)
                result = {'status':'BACKUP_ARCHIVE_VERIFIED','sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
                          'bytes':archive.stat().st_size,'fingerprint_key':key.hex(),'tables':tables,
                          'created_utc':datetime.now(timezone.utc).isoformat()}
        (directory/'manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(result['status'])
    print('Private manifest:', directory/'manifest.json')
    # Archive readability alone is not proof of a successful restore.


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        # Do not expose libpq errors, URLs, rows, SQL or original exception text.
        codes = {'TARGET_MISMATCH','RESTORE_QA_LOCAL_ONLY','DIRECT_CONNECTION_REQUIRED',
                 'OUTPUT_MUST_BE_NEW_AND_OUTSIDE_REPOSITORY','POSTGRESQL_TOOL_FAILED',
                 'SERVER_IDENTITY_MISMATCH','SERVER_NOT_LOOPBACK','RESTORE_TARGET_NOT_EMPTY',
                 'BACKUP_MANIFEST_REQUIRED','ARCHIVE_HASH_MISMATCH','RESTORE_RECONCILIATION_MISMATCH','ROOT_CERT_NOT_FOUND'}
        code = str(error) if isinstance(error, (ValueError, RuntimeError)) and str(error) in codes else type(error).__name__
        print('NOT VERIFIED:', code, '(details suppressed; no automatic retry)')
        raise SystemExit(1) from None
