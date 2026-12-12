from decimal import Decimal

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import forecast_demo
from .forecast_config import METHOD_LABELS
from .forecast_math import ForecastFailure


@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def demo(request):
    source = forecast_demo.scenario()
    error = None
    session_cache = getattr(settings, 'FORECAST_DEMO_SESSION_CACHE', False)
    if request.method == 'POST':
        try:
            calculated = forecast_demo.run_demo(source)
        except ForecastFailure as exc:
            error = str(exc)
            if session_cache and 'forecast_demo_result' in request.session:
                del request.session['forecast_demo_result']
                # SessionMiddleware deliberately does not save a 503 response.
                # Invalidate only the previous synthetic result, even on failure.
                request.session.save()
        else:
            if session_cache:
                # DB-backed session JSON: synthetic result only, no personal data.
                request.session['forecast_demo_result'] = {
                    'fingerprint': source['fingerprint'],
                    'result': {**calculated, 'estimate': str(calculated['estimate'])},
                }
            return redirect('finance:forecast_demo')
    if session_cache:
        cached = request.session.get('forecast_demo_result')
        result = (dict(cached['result']) if not error and isinstance(cached, dict)
                  and cached.get('fingerprint') == source['fingerprint'] else None)
        if result:
            result['estimate'] = Decimal(result['estimate'])
    else:
        result = None if error else forecast_demo.cached_result(source)
    comparisons = [dict(label=METHOD_LABELS[row['method']], mae=Decimal(row['mae']),
                        raw_mae=row['mae'], selected=row['method'] == result['method'])
                   for row in result['candidates']] if result else []
    return render(request, 'finance/forecast_demo.html', {
        'source': source, 'result': result, 'error': error,
        'method_label': METHOD_LABELS[result['method']] if result else None,
        'selected_is_ml': bool(result and result['method'].startswith('ridge_')),
        'comparisons': comparisons, 'chart': forecast_demo.chart(source, result),
        'session_cache': session_cache,
    }, status=503 if error else 200)
