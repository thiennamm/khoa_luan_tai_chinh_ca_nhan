"""Native Django build hook. No database connections, migrations or runtime downloads."""
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import download_inference_bundle as bundle
from config.configuration_errors import configuration_error


def main():
    with bundle.diagnostic_stage('django_config'):
        if os.environ.get('VERCEL') != '1' or os.environ.get('DJANGO_SETTINGS_MODULE') != 'config.vercel':
            raise configuration_error('VERCEL_CONTEXT_INVALID', 'VERCEL', 'DJANGO_SETTINGS_MODULE')
        from django.conf import settings
        from config.production_shared import required
        output = Path(settings.INFERENCE_ROOT)
    with bundle.diagnostic_stage('artifact_config'):
        tag = required('DJANGO_MODEL_RELEASE_TAG')
        checksum = required('DJANGO_MODEL_BUNDLE_SHA256')
        token = os.environ.get('GITHUB_ARTIFACT_TOKEN', '')
        if not bundle.re.fullmatch(r'[0-9a-f]{64}', checksum):
            raise bundle.BundleError('ARCHIVE_HASH_CONFIG')
    # Fail closed on stale output; use a clean build, never silently reuse a model.
    with bundle.diagnostic_stage('build_storage'):
        if output.exists():
            raise bundle.BundleError('BUNDLE_EXISTS')
        output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='inference-', dir=output.parent) as temp:
        with bundle.diagnostic_stage('release_lookup'):
            asset = bundle.resolve_asset_id(tag, token, allow_anonymous=True)
        with bundle.diagnostic_stage('asset_download'):
            archive = Path(temp) / 'bundle.zip'
            bundle.download_asset(asset, token, archive, allow_anonymous=True)
        bundle.install_archive(archive, checksum, output)
    import django
    django.setup()
    from django.core.management import call_command
    call_command('check_inference_models')
    call_command('check', deploy=True)
    print('Vercel build: verified EN/VI bundle; no database migration executed.')
    # Native Django integration runs collectstatic after this hook.


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(bundle.failure_message(error), file=sys.stderr)
        raise SystemExit(1) from None
