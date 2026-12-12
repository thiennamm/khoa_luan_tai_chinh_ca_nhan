"""Explicit Vercel entrypoint; never import local settings or migrate on import."""
import os
from .configuration_errors import configuration_error

if os.environ.get('VERCEL') != '1' or os.environ.get('DJANGO_SETTINGS_MODULE') != 'config.vercel':
    raise configuration_error('VERCEL_CONTEXT_INVALID', 'VERCEL', 'DJANGO_SETTINGS_MODULE')

for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(name, '1')

from django.core.wsgi import get_wsgi_application
from scripts.maintenance_gate import wrap_application

_django = wrap_application(get_wsgi_application())


def application(environ, start_response):
    # This entrypoint is only deployed behind Vercel's HTTPS edge. Do not trust
    # client-supplied forwarding headers or change the local/Render entrypoints.
    environ['wsgi.url_scheme'] = 'https'
    return _django(environ, start_response)

