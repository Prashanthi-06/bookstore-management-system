
"""
Django settings for the Bookstore Management System project.

Task ID: PY-EC-003 | Data Alcott Systems - Virtual Python Full Stack Internship
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


# -------------------------------------------------------------------------
# Lightweight .env loader
# -------------------------------------------------------------------------
_env_path = BASE_DIR / '.env'

if _env_path.exists():
    for _line in _env_path.read_text().splitlines():
        _line = _line.strip()

        if not _line or _line.startswith('#') or '=' not in _line:
            continue

        _key, _value = _line.split('=', 1)

        os.environ.setdefault(
            _key.strip(),
            _value.strip()
        )


# -------------------------------------------------------------------------
# Security
# -------------------------------------------------------------------------
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-CHANGE-ME-before-deploying-to-production'
)

DEBUG = os.environ.get(
    'DJANGO_DEBUG',
    'True'
) == 'True'

ALLOWED_HOSTS = os.environ.get(
    'DJANGO_ALLOWED_HOSTS',
    '127.0.0.1,localhost'
).split(',')


# -------------------------------------------------------------------------
# Application definition
# -------------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    # Local apps
    'books.apps.BooksConfig',
    'accounts.apps.AccountsConfig',
]


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'bookstore.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'books.context_processors.cart_context',
            ],
        },
    },
]


WSGI_APPLICATION = 'bookstore.wsgi.application'


# -------------------------------------------------------------------------
# Database
# -------------------------------------------------------------------------
# SQLite fallback can be enabled with:
# DJANGO_USE_SQLITE=True
#
# Otherwise MySQL is used.

if os.environ.get('DJANGO_USE_SQLITE', 'False') == 'True':

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

else:

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',

            # MySQL database
            'NAME': os.environ.get(
                'DB_NAME',
                'bookstore_db'
            ),

            # MySQL username
            'USER': os.environ.get(
                'DB_USER',
                'bookstore_user'
            ),

            # MySQL password
            'PASSWORD': os.environ.get(
                'DB_PASSWORD',
                'Bookstore@123'
            ),

            # MySQL server
            'HOST': os.environ.get(
                'DB_HOST',
                'localhost'
            ),

            # MySQL port
            'PORT': os.environ.get(
                'DB_PORT',
                '3306'
            ),

            'OPTIONS': {
                'charset': 'utf8mb4',
            },
        }
    }


# -------------------------------------------------------------------------
# Password validation
# -------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME':
        'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.MinimumLengthValidator'
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.CommonPasswordValidator'
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.NumericPasswordValidator'
    },
]


# -------------------------------------------------------------------------
# Internationalization
# -------------------------------------------------------------------------
LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


# -------------------------------------------------------------------------
# Static & Media files
# -------------------------------------------------------------------------
STATIC_URL = 'static/'

STATICFILES_DIRS = [
    BASE_DIR / 'books' / 'static'
]

STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# -------------------------------------------------------------------------
# Authentication redirects
# -------------------------------------------------------------------------
LOGIN_URL = 'login'

LOGIN_REDIRECT_URL = 'home'

LOGOUT_REDIRECT_URL = 'home'


# -------------------------------------------------------------------------
# Email
# -------------------------------------------------------------------------
# Emails will be displayed in the terminal during local development.

EMAIL_BACKEND = (
    'django.core.mail.backends.console.EmailBackend'
)


# -------------------------------------------------------------------------
# Messages framework
# -------------------------------------------------------------------------
from django.contrib.messages import constants as messages_constants

MESSAGE_TAGS = {
    messages_constants.DEBUG: 'secondary',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'danger',
}
