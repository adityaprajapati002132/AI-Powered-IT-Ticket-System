"""Local development and hosted Render configuration."""
from pathlib import Path
from datetime import timedelta
import os, secrets

BASE_DIR = Path(__file__).resolve().parent.parent
HOSTED = os.getenv("APP_HOSTED") == "1" or os.getenv("RENDER") == "true"
DEBUG = False
if HOSTED:
    SECRET_KEY = os.environ["SECRET_KEY"]
    hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME", "").strip()
    ALLOWED_HOSTS = [hostname] if hostname else []
    CSRF_TRUSTED_ORIGINS = ["https://" + hostname] if hostname else []
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    SECURE_HSTS_SECONDS = 86400
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_REFERRER_POLICY = "same-origin"
    WHITENOISE_ROOT = BASE_DIR / "frontend" / "dist"
    WHITENOISE_INDEX_FILE = True
else:
    keyfile = BASE_DIR / ".local-secret"
    if not keyfile.exists():
        keyfile.write_text(secrets.token_hex(48))
    SECRET_KEY = os.getenv("SECRET_KEY") or keyfile.read_text().strip()
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.admin",
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "desk",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
if HOSTED:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
TEMPLATES = [
    dict(
        BACKEND="django.template.backends.django.DjangoTemplates",
        APP_DIRS=True,
        OPTIONS={
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    )
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "desk.sqlite3",
        "OPTIONS": {"timeout": 15, "transaction_mode": "IMMEDIATE"},
    }
}
if HOSTED:
    import dj_database_url
    from django.core.exceptions import ImproperlyConfigured
    url = os.environ["DATABASE_URL"].strip()
    if not url.startswith(("postgres://", "postgresql://")):
        raise ImproperlyConfigured("Paste the PostgreSQL connection URL without shell syntax.")
    db = dj_database_url.parse(url, conn_max_age=60, conn_health_checks=True)
    options = db.setdefault("OPTIONS", {})
    if options.get("sslmode") not in ("verify-full", "verify-ca", "require"):
        options["sslmode"] = "require"
    options["connect_timeout"] = 15
    db["DISABLE_SERVER_SIDE_CURSORS"] = True
    DATABASES = {"default": db}
elif os.getenv("MYSQL_DATABASE"):
    import pymysql

    pymysql.install_as_MySQLdb()
    DATABASES["default"] = dict(
        ENGINE="django.db.backends.mysql",
        NAME=os.environ["MYSQL_DATABASE"],
        USER=os.environ["MYSQL_USER"],
        PASSWORD=os.environ["MYSQL_PASSWORD"],
        HOST=os.getenv("MYSQL_HOST", "127.0.0.1"),
        PORT=os.getenv("MYSQL_PORT", "3306"),
        OPTIONS={"charset": "utf8mb4"},
    )
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication"
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "60/min", "user": "240/min"},
}
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=20),
    "REFRESH_TOKEN_LIFETIME": timedelta(hours=8),
    "CHECK_REVOKE_TOKEN": True,
}
