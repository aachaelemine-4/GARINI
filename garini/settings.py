from pathlib import Path
import os
import secrets
import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
PRODUCTION = bool(os.getenv("RENDER") or os.getenv("DATABASE_URL"))
DEBUG = not PRODUCTION
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"] if PRODUCTION else secrets.token_urlsafe(48)
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
ALLOWED_HOSTS.extend(filter(None, os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",")))
CSRF_TRUSTED_ORIGINS = ["https://" + h for h in ALLOWED_HOSTS if h.endswith(".onrender.com")]
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
                  "django.contrib.messages", "django.contrib.staticfiles", "learning"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware",
              "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware",
              "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware",
              "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF = "garini.urls"
WSGI_APPLICATION = "garini.wsgi.application"
AUTH_USER_MODEL = "learning.User"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"],
              "APP_DIRS": True, "OPTIONS": {"context_processors": [
                  "django.template.context_processors.request","django.contrib.auth.context_processors.auth",
                  "django.contrib.messages.context_processors.messages", "garini.context.google"]}}]
if PRODUCTION:
    DATABASES = {"default": dj_database_url.parse(os.environ["DATABASE_URL"], ssl_require=True, conn_max_age=60)}
else:
    DATABASES = {"default": {"ENGINE":"django.db.backends.sqlite3", "NAME":BASE_DIR / "db.sqlite3"}}
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation." + n} for n in
    ("UserAttributeSimilarityValidator", "MinimumLengthValidator", "CommonPasswordValidator", "NumericPasswordValidator")]
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Nouakchott"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_ROOT = BASE_DIR / "private-media"
STORAGES = {
    "default": {"BACKEND": "garini.storage.PrivateStorage" if PRODUCTION else "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND":"whitenoise.storage.CompressedStaticFilesStorage"}
}
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if PRODUCTION else None
SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = PRODUCTION
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
GOOGLE_ENABLED = bool(os.getenv("GOOGLE_CLIENT_ID") and os.getenv("GOOGLE_CLIENT_SECRET"))
if GOOGLE_ENABLED:
    INSTALLED_APPS += ["allauth","allauth.account","allauth.socialaccount","allauth.socialaccount.providers.google"]
    MIDDLEWARE += ["allauth.account.middleware.AccountMiddleware"]
    SOCIALACCOUNT_PROVIDERS = {"google":{"APP":{"client_id":os.environ["GOOGLE_CLIENT_ID"],
                                               "secret":os.environ["GOOGLE_CLIENT_SECRET"],"key":""}}}
    SOCIALACCOUNT_ONLY = True
    SOCIALACCOUNT_LOGIN_ON_GET = False
    LOGIN_REDIRECT_URL = "/"
LOGIN_URL = "parent_login"
LOGIN_REDIRECT_URL = "/espace/"
