"""Vercel native Django: PostgreSQL only; no local files or startup migration."""
import dj_database_url
import certifi
import tempfile
import sys
from .production_shared import *

_settings_module = os.environ.get('DJANGO_SETTINGS_MODULE')
# Native Django generates this module to direct collected files to its CDN.
# Permit only its collectstatic command; WSGI and other commands stay explicit.
_native_collectstatic = (_settings_module == '_vercel_collectstatic_settings'
                        and len(sys.argv) > 1 and sys.argv[1] == 'collectstatic')
if os.environ.get('VERCEL') != '1' or (_settings_module != 'config.vercel' and not _native_collectstatic):
    raise configuration_error('VERCEL_CONTEXT_INVALID', 'VERCEL', 'DJANGO_SETTINGS_MODULE')
del _settings_module, _native_collectstatic

database_url = required('DATABASE_URL')
try:
    parsed = urlsplit(database_url)
    if (parsed.scheme not in ('postgres', 'postgresql') or not parsed.hostname
            or not parsed.username or not parsed.password or not parsed.path.strip('/')
            or parsed.fragment or parsed.port == 0):
        raise ValueError
    database = dj_database_url.parse(database_url, conn_max_age=0, conn_health_checks=True)
    if database['ENGINE'] != 'django.db.backends.postgresql':
        raise ValueError
except Exception:
    raise configuration_error('DATABASE_URL_INVALID', 'DATABASE_URL') from None
database['DISABLE_SERVER_SIDE_CURSORS'] = True
database['OPTIONS'] = {**database.get('OPTIONS', {}), 'connect_timeout': 10,
                       'sslmode': 'verify-full', 'sslrootcert': certifi.where(),
                       'prepare_threshold': None}
DATABASES = {'default': database}
del database_url, database, parsed

# Exact platform-provided deployment hosts, never wildcard or request headers.
for name in ('VERCEL_URL', 'VERCEL_BRANCH_URL'):
    host = os.environ.get(name, '')
    if host:
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*\.vercel\.app', host):
            raise configuration_error('HOSTS_INVALID', 'DJANGO_ALLOWED_HOSTS')
        if host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)
        origin = 'https://' + host
        if origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(origin)

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / '.vercel-static'
INFERENCE_ROOT = BASE_DIR / '.vercel-private/inference'
STORAGES = {'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'}}
CLASSIFICATION_MODEL_PATH = INFERENCE_ROOT / 'en/model.joblib'
CLASSIFICATION_METADATA_PATH = INFERENCE_ROOT / 'en/metadata.json'
VI_CLASSIFICATION_MODEL_PATH = INFERENCE_ROOT / 'vi/model.joblib'
VI_CLASSIFICATION_METADATA_PATH = INFERENCE_ROOT / 'vi/metadata.json'
VI_CLASSIFICATION_ARTIFACT_MANIFEST_PATH = INFERENCE_ROOT / 'vi/artifact-manifest.json'
WSGI_APPLICATION = 'config.vercel_wsgi.application'
MIDDLEWARE = MIDDLEWARE.copy()
MIDDLEWARE.insert(1, 'config.vercel_middleware.PrivateResponseMiddleware')
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
FORECAST_DEMO_SESSION_CACHE = True
# /tmp on Vercel Linux; OS temporary directory for offline Windows checks.
FILE_UPLOAD_TEMP_DIR = tempfile.gettempdir()
