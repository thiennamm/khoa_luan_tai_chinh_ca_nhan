"""Never cache Django account/financial responses in a shared CDN."""
from django.utils.cache import patch_cache_control


class PrivateResponseMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        patch_cache_control(response, private=True, no_store=True, no_cache=True, max_age=0)
        response['Vercel-CDN-Cache-Control'] = 'no-store'
        return response

