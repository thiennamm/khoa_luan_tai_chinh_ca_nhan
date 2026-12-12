import os
from pathlib import Path
import tempfile
from unittest.mock import patch
from django.test import SimpleTestCase
from scripts.postgresql_snapshot import connection_parameters, pg_environment, private_directory


class PostgreSQLSnapshotSafetyTests(SimpleTestCase):
    def test_restore_refuses_non_loopback_or_non_qa_database(self):
        for host, db in [('database.neon.tech','qa_db'),('127.0.0.1','production')]:
            with self.assertRaises(ValueError):
                connection_parameters(f'postgresql://qa:placeholder@{host}/{db}',host,db,restore=True)

    def test_expected_identity_and_direct_connection_required(self):
        url = 'postgresql://qa:placeholder@host.neon.tech/qa_db'
        for host, db in [('other.neon.tech','qa_db'),('host.neon.tech','other')]:
            with self.assertRaises(ValueError):
                connection_parameters(url,host,db)
        with self.assertRaises(ValueError):
            connection_parameters('postgresql://qa:placeholder@host-pooler.neon.tech/db',
                                  'host-pooler.neon.tech','db')

    def test_cloud_enforces_tls_and_ignores_url_connection_overrides(self):
        values = connection_parameters('postgresql://qa:placeholder@host.neon.tech/db?sslmode=disable&options=bad',
                                       'host.neon.tech','db')
        self.assertEqual(values['sslmode'],'verify-full')
        self.assertEqual(values['sslrootcert'],'system')
        self.assertNotIn('options', values)

    def test_passfile_removed_even_when_tool_fails_and_connection_env_not_inherited(self):
        parameters = connection_parameters('postgresql://qa:placeholder@127.0.0.1:55432/qa_db',
                                           '127.0.0.1','qa_db',restore=True)
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'PGPASSWORD':'must-not-inherit','DATABASE_URL':'must-not-inherit'}):
            with self.assertRaises(RuntimeError):
                with pg_environment(parameters,temp) as env:
                    path = Path(env['PGPASSFILE'])
                    self.assertTrue(path.exists())
                    self.assertNotIn('PGPASSWORD',env)
                    self.assertNotIn('DATABASE_URL',env)
                    raise RuntimeError('simulated tool error')
            self.assertFalse(path.exists())

    def test_output_refuses_repository_or_existing_directory(self):
        from scripts.postgresql_snapshot import ROOT
        with self.assertRaises(ValueError):
            private_directory(ROOT/'new-private-backup')
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                private_directory(temp)

    def test_explicit_ca_bundle_still_requires_hostname_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'trusted-ca.pem'
            with self.assertRaises(ValueError):
                connection_parameters('postgresql://qa:placeholder@host.neon.tech/db',
                    'host.neon.tech','db',root_cert=path)
            path.write_text('test-only CA file; no connection is made')
            values=connection_parameters('postgresql://qa:placeholder@host.neon.tech/db',
                    'host.neon.tech','db',root_cert=path)
            self.assertEqual(values['sslmode'],'verify-full')
            self.assertEqual(values['sslrootcert'],str(path.resolve()))
