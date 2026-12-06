import hmac

from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from notifications.services import process_batch


def health(request):
    return JsonResponse({"status": "ok"})


def ready(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "not_ready"}, status=503)
    return JsonResponse({"status": "ready"})


@csrf_exempt
@require_POST
def process_email_outbox(request):
    """Private endpoint called by the Cloudflare scheduled Worker."""

    configured = settings.INTERNAL_WORKER_TOKEN
    supplied = request.headers.get("X-Worker-Token", "")
    if not configured or not hmac.compare_digest(supplied, configured):
        return JsonResponse({"detail": "Not found"}, status=404)
    limit = min(max(int(request.GET.get("limit", "25")), 1), 100)
    return JsonResponse(process_batch(limit=limit))
