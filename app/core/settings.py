import os
from pathlib import Path
from datetime import timedelta

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-dummy-key-change-me')

DEBUG = os.environ.get('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = ['*']


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party
    'rest_framework',
    'corsheaders',

    
    # Local apps
    'core',
    'authentication',
    'organization',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases

# We are using MongoDB using PyMongo directly, but we might want to keep the dummy SQLite for Django Auth/Admin 
# OR we can disable it securely. The requirements said "Master Database stores...". 
# Usually, when using Mongo + Django, we either use djongo (not recommended often) or just PyMongo.
# The user specified PyMongo. So standard Django ORM components (Auth, Sessions) might fail if they expect SQL.
# HOWEVER, the requirements say "Core Objective: Master Database stores global metadata".
# And "Authentication provided by JWT".
# We probably don't need Django's built-in User model in its traditional SQL sense if we are rolling custom Auth with Mongo.
# But DRF SimpleJWT usually expects a User model.
# Hmmmm.
# User Logic: "Create an admin user linked to the organization" -> Stored in "admins" collection.
# So we are NOT using `django.contrib.auth.models.User`.
# We need to configure DRF to use our custom authentication or just write views that issue tokens manually if using PyMongo directly.
# BUT `djangorestframework-simplejwt` is specified. SimpleJWT works with Django User models.
# If we have to use PyMongo, we might need to implement a dummy authentication backend or handle JWT generation manually (creating the token payload ourselves).
# "JWT required for... (SimpleJWT or custom JWT)".
# Given the strict "PyMongo" requirement and "Master Database" in Mongo, I will likely implement a CUSTOM JWT authentication class for DRF that reads from Mongo, 
# rather than trying to force SimpleJWT to work with a non-ORM model efficiently (though Custom Token claims is possible).
# Actually, the easiest path for "Production ready" with "PyMongo" and "JWT" where we control the user storage is often Custom JWT middleware/authentication class.
# Let's assume Custom JWT for maximum flexibility with PyMongo, OR we can manually generate tokens using `rest_framework_simplejwt.tokens.RefreshToken` if we want to use the library's token generation but validate repeatedly against Mongo.
# Let's keep DATABASES strictly dummy or empty to avoid errors unless we need SQLite for something trivial (which we shouldn't).

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR.parent / 'db.sqlite3',
    }
}
# Leaving SQLite for now to suppress Django startup warnings, but won't use it for business logic.


# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# REST Framework Config
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'authentication.jwt.JWTAuthentication', 
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    )
}

# CORS Configuration
CORS_ALLOW_ALL_ORIGINS = True  # For development; restrict in production
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# Mongo Configuration
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://db:27017/master_db')

