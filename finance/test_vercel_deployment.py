"""Offline production guards; no external database or real credentials."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
from unittest.mock import MagicMock, patch

from django.http import HttpResponse
from django.test import SimpleTestCase, RequestFactory
from config.vercel_middleware import PrivateResponseMiddleware
from scripts import download_inference_bundle as bundle

ROOT = Path(__file__).resolve().parents[1]


class VercelConfigurationTests(SimpleTestCase):
    def setUp(self):
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(('DJANGO_', 'DATABASE_URL', 'RENDER', 'VERCEL'))}
        self.env.update(VERCEL='1', DJANGO_SETTINGS_MODULE='config.vercel',
            DJANGO_SECRET_KEY='test-only-' + 'aB4!zK7?' * 8,
            DJANGO_ALLOWED_HOSTS='qa.vercel.app',
            DJANGO_CSRF_TRUSTED_ORIGINS='https://qa.vercel.app',
            DATABASE_URL='postgresql://qa:private-test-value@localhost:1/qa')

    def run_code(self, code):
        return subprocess.run([sys.executable, '-X', 'utf8', '-c', code], cwd=ROOT,
                              env=self.env, capture_output=True, text=True, encoding='utf-8')

    def test_import_has_no_database_or_local_secret_side_effect_and_keeps_security(self):
        result = self.run_code('''from unittest.mock import patch
with patch('psycopg.connect', side_effect=AssertionError('must not connect')):
 import config.vercel as s
 assert not s.DEBUG and s.TIME_ZONE == 'Asia/Ho_Chi_Minh'
 assert 'config.local' not in __import__('sys').modules
 db = s.DATABASES['default']
 assert db['ENGINE'] == 'django.db.backends.postgresql'
 assert db['CONN_MAX_AGE'] == 0 and db['CONN_HEALTH_CHECKS']
 assert db['DISABLE_SERVER_SIDE_CURSORS']
 assert db['OPTIONS']['sslmode'] == 'verify-full'
 assert db['OPTIONS']['sslrootcert'] == __import__('certifi').where()
 assert __import__('pathlib').Path(db['OPTIONS']['sslrootcert']).is_file()
 assert db['OPTIONS']['prepare_threshold'] is None
 assert s.SESSION_COOKIE_SECURE and s.CSRF_COOKIE_SECURE
 assert s.SECURE_SSL_REDIRECT and s.SECURE_PROXY_SSL_HEADER is None
 assert not s.USE_X_FORWARDED_HOST
 assert not s.INFERENCE_ROOT.is_relative_to(s.STATIC_ROOT)
 assert s.SESSION_ENGINE == 'django.contrib.sessions.backends.db'
 assert s.WSGI_APPLICATION == 'config.vercel_wsgi.application'
 assert __import__('pathlib').Path(s.FILE_UPLOAD_TEMP_DIR).is_dir()
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_settings_fail_safely_without_echoing_credentials(self):
        for name in ('DJANGO_SECRET_KEY', 'DJANGO_ALLOWED_HOSTS',
                     'DJANGO_CSRF_TRUSTED_ORIGINS', 'DATABASE_URL'):
            with self.subTest(name=name):
                original = self.env.pop(name)
                result = self.run_code('import config.vercel')
                self.env[name] = original
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr)
                self.assertNotIn('private-test-value', result.stderr)
                self.assertNotIn(self.env['DJANGO_SECRET_KEY'], result.stderr)

    def test_database_rejects_sqlite_malformed_or_incomplete_urls(self):
        for url in ('sqlite:///db.sqlite3', 'https://user:private-test-value@example.com/db',
                    'postgresql://user@host/db', 'postgresql://user:private-test-value@[broken/db',
                    'postgresql://user:private-test-value@host:bad/db'):
            with self.subTest(url=url):
                self.env['DATABASE_URL'] = url
                result = self.run_code('import config.vercel')
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('DATABASE_URL', result.stderr)
                self.assertNotIn('private-test-value', result.stderr)

    def test_platform_guard_prevents_local_fallback_in_settings_wsgi_and_build(self):
        self.env.pop('VERCEL')
        for code in ('import config.vercel', 'import config.vercel_wsgi',
                     'from scripts.build_vercel import main;main()'):
            result = self.run_code(code)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('VERCEL_CONTEXT_INVALID', result.stderr)

    def test_exact_hosts_and_platform_preview_origin_no_wildcards(self):
        self.env['VERCEL_URL'] = 'so-thu-chi-build123-team.vercel.app'
        result = self.run_code("import config.vercel as s;assert s.ALLOWED_HOSTS==['qa.vercel.app','so-thu-chi-build123-team.vercel.app'];assert 'https://so-thu-chi-build123-team.vercel.app' in s.CSRF_TRUSTED_ORIGINS")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name, value in [('VERCEL_URL','https://evil.example'),('DJANGO_ALLOWED_HOSTS','*'),
                            ('DJANGO_CSRF_TRUSTED_ORIGINS','https://elsewhere.example')]:
            with patch.dict(self.env, {name:value}):
                self.assertNotEqual(self.run_code('import config.vercel').returncode, 0)

    def test_dynamic_response_is_private_and_not_cdn_cached(self):
        response = PrivateResponseMiddleware(lambda request: HttpResponse('private'))(RequestFactory().get('/'))
        self.assertIn('private', response['Cache-Control'])
        self.assertIn('no-store', response['Cache-Control'])
        self.assertEqual(response['Vercel-CDN-Cache-Control'], 'no-store')

    def test_native_collectstatic_wrapper_is_allowed_only_for_collectstatic(self):
        self.env['DJANGO_SETTINGS_MODULE'] = '_vercel_collectstatic_settings'
        result = self.run_code("import sys;sys.argv=['manage.py','collectstatic'];import config.vercel as s;assert not s.DEBUG")
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ('check', 'migrate', 'runserver'):
            result = self.run_code(f"import sys;sys.argv=['manage.py','{command}'];import config.vercel")
            self.assertNotEqual(result.returncode, 0)

    def test_wsgi_still_rejects_native_collectstatic_settings(self):
        self.env['DJANGO_SETTINGS_MODULE'] = '_vercel_collectstatic_settings'
        result = self.run_code("import sys;sys.argv=['manage.py','collectstatic'];import config.vercel_wsgi")
        self.assertNotEqual(result.returncode, 0)

    def test_manifest_pins_match_artifact_requirements_and_native_entrypoint(self):
        config = tomllib.loads((ROOT/'pyproject.toml').read_text())
        original = [line.strip() for line in (ROOT/'requirements.txt').read_text().splitlines()
                    if line.strip() and not line.startswith('#')]
        self.assertTrue(set(original).issubset(config['project']['dependencies']))
        self.assertEqual(config['tool']['vercel']['entrypoint'], 'config.vercel_wsgi:application')


class PublicInferenceDownloadTests(SimpleTestCase):
    def test_public_release_lookup_sends_no_authorization_and_still_selects_exact_asset(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.code = 200
        response.read.return_value = json.dumps({'draft':False,'assets':[
            {'id':123,'name':bundle.ASSET_NAME,'state':'uploaded','size':100}]}).encode()
        opener = MagicMock()
        opener.open.return_value = response
        self.assertEqual(bundle.resolve_asset_id('inference-vi-en-v1','',opener,allow_anonymous=True),'123')
        request = opener.open.call_args.args[0]
        self.assertFalse(request.has_header('Authorization'))
        with self.assertRaises(bundle.BundleError):
            bundle.resolve_asset_id('inference-vi-en-v1','',opener)

    def test_public_asset_download_writes_exact_bytes_without_authorization(self):
        response = MagicMock()
        response.code = 200
        response.read.side_effect = [b'archive', b'']
        opener = MagicMock()
        opener.open.return_value = response
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'bundle.zip'
            bundle.download_asset('123','',path,opener,allow_anonymous=True)
            self.assertEqual(path.read_bytes(),b'archive')
        self.assertFalse(opener.open.call_args.args[0].has_header('Authorization'))

    def test_public_asset_rejects_untrusted_redirects_and_malformed_token(self):
        response = MagicMock(code=302, headers={'Location':'https://evil.example/model.zip'})
        opener = MagicMock()
        opener.open.return_value = response
        with self.assertRaises(bundle.BundleError):
            bundle.download_asset('123','',Path('unused.zip'),opener,allow_anonymous=True)
        with self.assertRaises(bundle.BundleError):
            bundle.resolve_asset_id('tag','secret\nheader',opener,allow_anonymous=True)
