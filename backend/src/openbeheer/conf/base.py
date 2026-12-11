import os
from pathlib import Path
from typing import Literal

# Django-hijack (and Django-hijack-admin)
from django.urls import reverse_lazy

import sentry_sdk
import structlog
from log_outgoing_requests.structlog import ExtractRequestAndResponseDetails
from maykin_common.branding import ProductDefinition
from maykin_common.config import DocumentationParams, config
from maykin_common.logging.config import (
    logging_apps,
    logging_middleware,
    structlog_configure_defaults,
)
from maykin_common.logging.processors import (
    add_open_telemetry_spans,
    drop_user_agent_in_dev,
)

from .utils import get_sentry_integrations

# Build paths inside the project, so further paths can be defined relative to
# the code root.

DJANGO_PROJECT_DIR = Path(__file__).resolve().parent.parent

BASE_DIR = DJANGO_PROJECT_DIR.parent.parent

#
# Core Django settings
#
# SITE_ID = config("SITE_ID", default=1)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config("SECRET_KEY")

# NEVER run with DEBUG=True in production-like environments
DEBUG = config("DEBUG", default=False)

# = domains we're running on
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="", split=True)
USE_X_FORWARDED_HOST = config("USE_X_FORWARDED_HOST", default=False)

IS_HTTPS = config("IS_HTTPS", default=not DEBUG)

# Internationalization
# https://docs.djangoproject.com/en/2.0/topics/i18n/

LANGUAGE_CODE = "nl-nl"

TIME_ZONE = "Europe/Amsterdam"  # note: this *may* affect the output of DRF datetimes

USE_I18N = True

USE_L10N = True

USE_TZ = True

USE_THOUSAND_SEPARATOR = True

#
# DATABASE and CACHING setup
#
DATABASES = {
    "default": {
        "ENGINE": config("DB_ENGINE", default="django.db.backends.postgresql"),
        "NAME": config("DB_NAME", default="openbeheer"),
        "USER": config("DB_USER", default="openbeheer"),
        "PASSWORD": config("DB_PASSWORD", default="openbeheer"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432", cast=lambda s: int(s) if s else ""),
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": f"redis://{config('CACHE_DEFAULT', default='localhost:6379/0')}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
        },
    },
    "axes": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": f"redis://{config('CACHE_AXES', default='localhost:6379/0')}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
        },
    },
}

#
# APPLICATIONS enabled for this project
#

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.contenttypes",
    # NOTE: If enabled, at least one Site object is required and
    # uncomment SITE_ID above.
    # 'django.contrib.sites',
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Two-factor authentication in the Django admin, enforced.
    "django_otp",
    "django_otp.plugins.otp_static",
    "django_otp.plugins.otp_totp",
    "two_factor",
    "two_factor.plugins.webauthn",  # USB key/token support
    "maykin_2fa",
    # Optional applications.
    "ordered_model",
    "django_admin_index",
    "django.contrib.admin",
    # OIDC applications.
    "django_jsonform",
    "solo",
    "mozilla_django_oidc",
    "mozilla_django_oidc_db",
    # 'django.contrib.admindocs',
    # 'django.contrib.humanize',
    # 'django.contrib.sitemaps',
    # External applications.
    "axes",
    "hijack",
    "hijack.contrib.admin",
    "rest_framework",
    "drf_spectacular",
    "zgw_consumers",
    "simple_certmanager",
    "maykin_common",
    *logging_apps,
    "django_setup_configuration",
    "privates",
    "log_outgoing_requests",
    # Project applications.
    "openbeheer.accounts",
    "openbeheer.utils",
    "openbeheer.api",
    "openbeheer.config",
    "openbeheer.health_checks",
    "openbeheer.zgw.catalogi",
    "openbeheer.zgw.services",
    "openbeheer.producten.config",
]

_log_requests_via_middleware = config(
    "LOG_REQUESTS",
    default=True,
    documentation=DocumentationParams(
        help_text=(
            "Enable structured request logging via django-structlog middleware. "
            "Logs method, path, status code, and duration for every request."
        ),
        group="Logging",
    ),
)
_structlog_middleware = logging_middleware if _log_requests_via_middleware else []

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # 'django.middleware.locale.LocaleMiddleware',
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    *_structlog_middleware,
    "maykin_2fa.middleware.OTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "hijack.middleware.HijackUserMiddleware",
    # should be last according to docs
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "openbeheer.urls"

# List of callables that know how to import templates from various sources.
TEMPLATE_LOADERS = (
    "django.template.loaders.filesystem.Loader",
    "django.template.loaders.app_directories.Loader",
)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [DJANGO_PROJECT_DIR / "templates"],
        "APP_DIRS": False,  # conflicts with explicity specifying the loaders
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "maykin_common.context_processors.settings",
            ],
            "loaders": TEMPLATE_LOADERS,
        },
    },
]

WSGI_APPLICATION = "openbeheer.wsgi.application"

# Translations
LOCALE_PATHS = (DJANGO_PROJECT_DIR / "conf" / "locale",)

#
# SERVING of static and media files
#

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "static"

# Additional locations of static files
STATICFILES_DIRS = [DJANGO_PROJECT_DIR / "static"]

# List of finder classes that know how to find static files in
# various locations.
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

MEDIA_ROOT = BASE_DIR / "media"

MEDIA_URL = "/media/"

FILE_UPLOAD_PERMISSIONS = 0o644

#
# Sending EMAIL
#
EMAIL_HOST = config("EMAIL_HOST", default="localhost")
EMAIL_PORT = config(
    "EMAIL_PORT", default=25
)  # disabled on Google Cloud, use 487 instead
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=False)
EMAIL_TIMEOUT = 10

DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="openbeheer@example.com")

#
# LOGGING
#
LOG_STDOUT = config("LOG_STDOUT", default=False)
LOG_OUTGOING_REQUESTS = config("LOG_OUTGOING_REQUESTS", default=False)
LOG_FORMAT_CONSOLE: Literal["json", "plain_console"] = config(
    "LOG_FORMAT_CONSOLE", default="json"
)
LOGGING_DIR = BASE_DIR / "log"
LOG_LEVEL = config("LOG_LEVEL", default="INFO")

_default_handler = "json_file" if not LOG_STDOUT else "console"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": structlog.stdlib.ProcessorFormatter,
            "processor": structlog.processors.JSONRenderer(),
            # structlog - foreign_pre_chain handles logs coming from stdlib logging module,
            # while the `structlog.configure` call handles everything coming from structlog.
            # They are mutually exclusive.
            "foreign_pre_chain": [
                structlog.contextvars.merge_contextvars,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.ExtraAdder(),
                ExtractRequestAndResponseDetails(expand_headers=False),
                drop_user_agent_in_dev,
                add_open_telemetry_spans,
                structlog.stdlib.PositionalArgumentsFormatter(),
            ],
        },
        "plain_console": {
            "()": structlog.stdlib.ProcessorFormatter,
            "processor": structlog.dev.ConsoleRenderer(),
            "foreign_pre_chain": [
                structlog.contextvars.merge_contextvars,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                ExtractRequestAndResponseDetails(expand_headers=True),
                drop_user_agent_in_dev,
                add_open_telemetry_spans,
                structlog.stdlib.PositionalArgumentsFormatter(),
            ],
        },
    },
    "filters": {
        "require_debug_false": {"()": "django.utils.log.RequireDebugFalse"},
    },
    "handlers": {
        "null": {
            "level": "DEBUG",
            "class": "logging.NullHandler",
        },
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": LOG_FORMAT_CONSOLE,
        },
        "json_file": {
            "level": "DEBUG",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": LOGGING_DIR / "application.jsonl",
            "formatter": "json",
            "maxBytes": 1024 * 1024 * 10,  # 10 MB
            "backupCount": 10,
        },
        "save_outgoing_requests": {
            "level": "DEBUG",
            "()": "log_outgoing_requests.handlers.outgoing_requests_handler_factory",
            "buffer_size": 3,  # batch size of log records to write in one go
            "flush_interval": 15.0,  # in seconds
        },
    },
    "loggers": {
        "openbeheer": {
            "handlers": [_default_handler],
            "level": LOG_LEVEL,
            "propagate": True,
        },
        "django.request": {
            "handlers": [_default_handler],
            "level": "ERROR",
            "propagate": True,
        },
        # suppress django.server request logs because those are already emitted by
        # django-structlog middleware
        "django.server": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
        "django.template": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": True,
        },
        "log_outgoing_requests": {
            "handlers": (
                ["console", "save_outgoing_requests"] if LOG_OUTGOING_REQUESTS else []
            ),
            "level": "DEBUG",
            "propagate": False,
        },
        "django_structlog": {
            "handlers": [_default_handler],
            "level": "INFO",
            "propagate": False,
        },
    },
}

structlog_configure_defaults()

#
# AUTH settings - user accounts, passwords, backends...
#
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Allow logging in with both username+password and email+password
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesBackend",
    "mozilla_django_oidc_db.backends.OIDCAuthenticationBackend",
    "openbeheer.accounts.backends.UserModelEmailBackend",
    "django.contrib.auth.backends.ModelBackend",
]

# The age of session cookies, in seconds.
SESSION_COOKIE_AGE = config("SESSION_COOKIE_AGE", default=60 * 60 * 24 * 7 * 2)

# Whether to expire the session when the user closes their browser.
SESSION_EXPIRE_AT_BROWSER_CLOSE = config(
    "SESSION_EXPIRE_AT_BROWSER_CLOSE", default=False
)

SESSION_COOKIE_NAME = "openbeheer_sessionid"
SESSION_ENGINE = "django.contrib.sessions.backends.cache"

#
# Django OIDC
#
OIDC_AUTHENTICATE_CLASS = "mozilla_django_oidc_db.views.OIDCAuthenticationRequestView"
OIDC_CALLBACK_CLASS = "mozilla_django_oidc_db.views.OIDCCallbackView"
OIDC_REDIRECT_ALLOWED_HOSTS = config(
    "OIDC_REDIRECT_ALLOWED_HOSTS", default="", split=True
)

LOGIN_URL = reverse_lazy("admin:login")
LOGIN_REDIRECT_URL = reverse_lazy("admin:index")
LOGOUT_REDIRECT_URL = reverse_lazy("admin:index")

#
# SECURITY settings
#
SESSION_COOKIE_SECURE = IS_HTTPS
SESSION_COOKIE_HTTPONLY = True

CSRF_COOKIE_SECURE = IS_HTTPS
CSRF_FAILURE_VIEW = "openbeheer.accounts.views.csrf_failure"

X_FRAME_OPTIONS = "DENY"

#
# FIXTURES
#

FIXTURE_DIRS = (DJANGO_PROJECT_DIR / "fixtures",)

#
# Custom settings
#
PROJECT_NAME = "openbeheer"
ENVIRONMENT = config("ENVIRONMENT", default="")

# Displaying environment information
ENVIRONMENT_LABEL = config("ENVIRONMENT_LABEL", default=ENVIRONMENT)
ENVIRONMENT_BACKGROUND_COLOR = config("ENVIRONMENT_BACKGROUND_COLOR", default="orange")
ENVIRONMENT_FOREGROUND_COLOR = config("ENVIRONMENT_FOREGROUND_COLOR", default="black")
SHOW_ENVIRONMENT = config("SHOW_ENVIRONMENT", default=True)

# This setting is used by the csrf_failure view (accounts app).
# You can specify any path that should match the request.path
# Note: the LOGIN_URL Django setting is not used because you could have
# multiple login urls defined.
LOGIN_URLS = [reverse_lazy("admin:login")]

if "GIT_SHA" in os.environ:
    GIT_SHA = config("GIT_SHA", default="")
# in docker (build) context, there is no .git directory
elif (BASE_DIR / ".git").exists():
    try:
        import git
    except ImportError:
        GIT_SHA = None
    else:
        repo = git.Repo(search_parent_directories=True)
        try:
            GIT_SHA = repo.head.object.hexsha
        except (
            ValueError
        ):  # on startproject initial runs before any git commits have been made
            GIT_SHA = repo.active_branch.name
else:
    GIT_SHA = None

RELEASE = config("RELEASE", default=GIT_SHA)

# Default (connection timeout, read timeout) for the requests library (in seconds)
REQUESTS_DEFAULT_TIMEOUT = (10, 30)

#
# App specific settings
#

ZGW_REQUIRED_SERVICE_TYPES = ["ztc", "orc"]
HEALTH_CHECKS = [
    "openbeheer.health_checks.checks.ServiceHealthCheck",
    "openbeheer.health_checks.checks.CatalogueHealthCheck",
    "openbeheer.config.health_checks.APIConfigHealthCheck",
]


#
# MAYKIN-COMMON branding
#
MKN_BRANDING_PRODUCT_DEFINITION = ProductDefinition(
    name="Open Beheer",
    hyperlink="https://github.com/maykinmedia/open-beheer",
    logo_path="ico/open-beheer-icon.svg",
)
custom_product_name: str = config(
    "CUSTOM_PRODUCT_NAME",
    default="",
    documentation=DocumentationParams(
        help_text=(
            "Specify the custom product name when redistributing the application, e.g. "
            "as part of your own software suite."
        ),
        group="Branding",
    ),
)
MKN_BRANDING_DERIVED_PRODUCT_DEFINITION = (
    ProductDefinition(
        name=custom_product_name,
        hyperlink=config(
            "CUSTOM_PRODUCT_URL",
            default="",
            documentation=DocumentationParams(
                help_text=(
                    "Optional link for the custom product when redistributing the "
                    "application. If provided, the product name will be clickable."
                ),
                group="Branding",
            ),
        ),
        logo_path=config(
            "CUSTOM_PRODUCT_LOGO_PATH",
            default="",
            documentation=DocumentationParams(group="Branding"),
        ),
        logo_url=config(
            "CUSTOM_PRODUCT_LOGO_URL",
            default="",
            documentation=DocumentationParams(
                help_text=(
                    "Optional link for the custom product logo when redistributing the "
                    "application. When using externally hosted assets, note that you may "
                    "need to tweak the Content-Security-Policy settings."
                ),
                group="Branding",
            ),
        ),
    )
    if custom_product_name
    else None
)

##############################
#                            #
# 3RD PARTY LIBRARY SETTINGS #
#                            #
##############################

#
# Django-Admin-Index
#
ADMIN_INDEX_SHOW_REMAINING_APPS = False
ADMIN_INDEX_AUTO_CREATE_APP_GROUP = False
ADMIN_INDEX_SHOW_REMAINING_APPS_TO_SUPERUSERS = True
ADMIN_INDEX_DISPLAY_DROP_DOWN_MENU_CONDITION_FUNCTION = (
    "maykin_common.django_two_factor_auth.should_display_dropdown_menu"
)

#
# DJANGO-AXES
#
AXES_CACHE = "axes"  # refers to CACHES setting
# The number of login attempts allowed before a record is created for the
# failed logins. Default: 3
AXES_FAILURE_LIMIT = 10
# If set, defines a period of inactivity after which old failed login attempts
# will be forgotten. Can be set to a python timedelta object or an integer. If
# an integer, will be interpreted as a number of hours. Default: None
AXES_COOLOFF_TIME = 1
# If set, specifies a template to render when a user is locked out. Template
# receives cooloff_time and failure_limit as context variables. Default: None
AXES_LOCKOUT_TEMPLATE = "account_blocked.html"
AXES_LOCKOUT_PARAMETERS = [["ip_address", "user_agent", "username"]]
# By default, Axes obfuscates values for formfields named "password", but the admin
# interface login formfield name is "auth-password", so we obfuscate that as well
AXES_SENSITIVE_PARAMETERS = ["password", "auth-password"]  # nosec

# The default meta precedence order
IPWARE_META_PRECEDENCE_ORDER = (
    "HTTP_X_FORWARDED_FOR",
    "X_FORWARDED_FOR",  # <client>, <proxy1>, <proxy2>
    "HTTP_CLIENT_IP",
    "HTTP_X_REAL_IP",
    "HTTP_X_FORWARDED",
    "HTTP_X_CLUSTER_CLIENT_IP",
    "HTTP_FORWARDED_FOR",
    "HTTP_FORWARDED",
    "HTTP_VIA",
    "REMOTE_ADDR",
)

#
# MAYKIN-2FA
#
# It uses django-two-factor-auth under the hood so you can configure
# those settings too.
#
# we run the admin site monkeypatch instead.
TWO_FACTOR_PATCH_ADMIN = False
# Relying Party name for WebAuthn (hardware tokens)
TWO_FACTOR_WEBAUTHN_RP_NAME = "openbeheer"
# use platform for fingerprint readers etc., or remove the setting to allow any.
# cross-platform would limit the options to devices like phones/yubikeys
TWO_FACTOR_WEBAUTHN_AUTHENTICATOR_ATTACHMENT = "cross-platform"
# add entries from AUTHENTICATION_BACKENDS that already enforce their own two-factor
# auth, avoiding having some set up MFA again in the project.
MAYKIN_2FA_ALLOW_MFA_BYPASS_BACKENDS = [
    "mozilla_django_oidc_db.backends.OIDCAuthenticationBackend",
]

#
# DJANGO-HIJACK
#
HIJACK_PERMISSION_CHECK = "maykin_2fa.hijack.superusers_only_and_is_verified"
HIJACK_INSERT_BEFORE = (
    '<div class="content">'  # note that this only applies to the admin
)

#
# SENTRY - error monitoring
#
SENTRY_DSN = config("SENTRY_DSN", default=None)

if SENTRY_DSN:
    SENTRY_CONFIG = {
        "dsn": SENTRY_DSN,
        "release": RELEASE,
        "environment": ENVIRONMENT,
    }

    sentry_sdk.init(
        **SENTRY_CONFIG, integrations=get_sentry_integrations(), send_default_pii=True
    )

# Elastic APM
ELASTIC_APM_SERVER_URL = os.getenv("ELASTIC_APM_SERVER_URL", None)
ELASTIC_APM = {
    "SERVICE_NAME": f"openbeheer {ENVIRONMENT}",
    "SECRET_TOKEN": config("ELASTIC_APM_SECRET_TOKEN", default="default"),
    "SERVER_URL": ELASTIC_APM_SERVER_URL,
}
if not ELASTIC_APM_SERVER_URL:
    ELASTIC_APM["ENABLED"] = False
    ELASTIC_APM["SERVER_URL"] = "http://localhost:8200"

# Subpath (optional)
# This environment variable can be configured during deployment.
SUBPATH = config("SUBPATH", default=None)
if SUBPATH:
    SUBPATH = f"/{SUBPATH.strip('/')}"

#
# DJANGO REST FRAMEWORK
#
ENABLE_THROTTLING = config("ENABLE_THROTTLING", default=True)

throttle_rate_anon = (
    config("THROTTLE_RATE_ANON", default="2500/hour") if ENABLE_THROTTLING else None
)
throttle_rate_user = (
    config("THROTTLE_RATE_USER", default="15000/hour") if ENABLE_THROTTLING else None
)

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "EXCEPTION_HANDLER": "openbeheer.api.exception_handler.unauthorised_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        # used by regular throttle classes
        "anon": throttle_rate_anon,
        "user": throttle_rate_user,
    },
    "DEFAULT_RENDERER_CLASSES": [
        "djangorestframework_camel_case.render.CamelCaseJSONRenderer",
        "djangorestframework_camel_case.render.CamelCaseBrowsableAPIRenderer",
    ],
    "DEFAULT_PARSER_CLASSES": [
        "djangorestframework_camel_case.parser.CamelCaseJSONParser",
        "djangorestframework_camel_case.parser.CamelCaseFormParser",
        "djangorestframework_camel_case.parser.CamelCaseMultiPartParser",
    ],
    "JSON_UNDERSCOREIZE": {
        "ignore_fields": [],
        "ignore_keys": ["_expand"],
    },
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

#
# SPECTACULAR - OpenAPI schema generation
#
_DESCRIPTION = "Open Beheer"

API_VERSION = "0.9.1"

SPECTACULAR_SETTINGS = {
    "OAS_VERSION": "3.1.1",
    "SCHEMA_PATH_PREFIX": "/api/v2",
    "TITLE": "Open Beheer API",
    "DESCRIPTION": _DESCRIPTION,
    "VERSION": API_VERSION,
    "POSTPROCESSING_HOOKS": [
        "openbeheer.api.drf_spectacular.schema.camelize_serializer_fields",
        "openbeheer.api.drf_spectacular.schema.post_process_hook",
    ],
    # workaround: https://github.com/tfranzel/drf-spectacular/issues/1543
    "REDOC_DIST": "https://cdn.jsdelivr.net/npm/redoc@2.5.4",
}

#
# Django Setup Configuration
#
SETUP_CONFIGURATION_STEPS = [
    "zgw_consumers.contrib.setup_configuration.steps.ServiceConfigurationStep",
    "openbeheer.config.setup_configuration.steps.APIConfigConfigurationStep",
    "mozilla_django_oidc_db.setup_configuration.steps.AdminOIDCConfigurationStep",
]

#
# Django privates
#
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "privates": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {
            "location": os.path.join(BASE_DIR, "private_media"),
            "base_url": "/private-media/",
        },
    },
}
SENDFILE_ROOT = STORAGES["privates"]["OPTIONS"]["location"]
SENDFILE_URL = STORAGES["privates"]["OPTIONS"]["base_url"]

#
# DJANGO-STRUCTLOG
#
DJANGO_STRUCTLOG_IP_LOGGING_ENABLED = False

#
# Django-log-outgoing-requests
#
LOG_OUTGOING_REQUESTS_DB_SAVE = config("LOG_OUTGOING_REQUESTS_DB_SAVE", default=False)
LOG_OUTGOING_REQUESTS_DB_SAVE_BODY = config(
    "LOG_OUTGOING_REQUESTS_DB_SAVE_BODY", default=False
)
LOG_OUTGOING_REQUESTS_EMIT_BODY = config(
    "LOG_OUTGOING_REQUESTS_EMIT_BODY", default=False
)
LOG_OUTGOING_REQUESTS_MAX_CONTENT_LENGTH = 524_288  # 0.5MB
LOG_OUTGOING_REQUESTS_MAX_AGE = config("LOG_OUTGOING_REQUESTS_MAX_AGE", default=7)
LOG_OUTGOING_REQUESTS_RESET_DB_SAVE_AFTER = None  # because celery is not configured
LOG_OUTGOING_REQUESTS_HANDLER_USE_QUEUE = True
LOG_OUTGOING_REQUESTS_HANDLER_ON_ERROR = sentry_sdk.capture_exception

# TODO: This ought to be configurable per ZTC Service... But not in a way that
# hits the db for every deserialise of each object.
# For the time being the front-end hard codes to the first Service anyway.
# So this is fine.
OPEN_ZAAK_ADMIN_BASE_URL = config("OPEN_ZAAK_ADMIN_BASE_URL", default="")

# Pagination
PAGE_SIZE = config("PAGE_SIZE", default=10)
