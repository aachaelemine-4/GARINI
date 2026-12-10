from django.conf import settings

def google(request):
    return {"google_enabled": settings.GOOGLE_ENABLED}
