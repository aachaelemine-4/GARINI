from django.conf import settings
from django.urls import include, path

urlpatterns = [path("", include("learning.urls"))]
if settings.GOOGLE_ENABLED:
    urlpatterns.append(path("accounts/", include("allauth.urls")))
