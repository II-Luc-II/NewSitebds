from pathlib import Path
import os
import environ
from celery.schedules import crontab

env = environ.Env(
    DEBUG=(bool, False)
)

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
environ.Env.read_env(os.path.join(BASE_DIR, '.env'))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = env('SECRET_KEY')
# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env('DEBUG', cast=bool)

ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')
# ALLOWED_HOSTS = ['site.bds38.com', 'www.site.bds38.com']


LOGIN_URL = 'account_login'
LOGIN_REDIRECT_URL = '/'  # Redirection après connexion
LOGOUT_REDIRECT_URL = '/'  # Redirection après déconnexion

SITE_ID = 1

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    "django.contrib.sites",
    'django_user_agents',
    'widget_tweaks',

    # Allauth
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',

    # Livereload
    'livereload',

    # Anymail
    "anymail",

    # Chekditor
    'django_ckeditor_5',

    # Crispy
    'crispy_forms',
    'crispy_bootstrap5',

    'site_bds',
    'yourproject',
    'site_stats',
    'site_gadgetes',
    'django.contrib.sitemaps',
    'captcha',
    "customer",
    "newsletter",
    "flechettes",

]

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    "allauth.account.middleware.AccountMiddleware",
    'livereload.middleware.LiveReloadScript',
]

ROOT_URLCONF = 'BDS_Site.urls'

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
                'site_bds.context_processors.unread_bds',
                'site_bds.context_processors.unread_pop_over',
            ],
        },
    },
]

WSGI_APPLICATION = 'BDS_Site.wsgi.application'

# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DB_NAME'),
        'USER': env('DB_USER'),
        'PASSWORD': env('DB_PASSWORD'),
        'HOST': env('DB_HOST'),
        'PORT': env('DB_PORT')
    }
}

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
# https://docs.djangoproject.com/en/5.0/topics/i18n/

LANGUAGE_CODE = 'fr-FR'

TIME_ZONE = 'Europe/Paris'

USE_I18N = True

USE_TZ = True

CELERY_TIMEZONE = "Europe/Paris"
CELERY_ENABLE_UTC = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.0/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
CKEDITOR_BASEPATH = "/static/ckeditor/ckeditor/"

STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_FILE_PATH = BASE_DIR / 'emails'
ANYMAIL = {
    "BREVO_API_KEY": env("ENV_BREVO_API_KEY"),
    "FROM_EMAIL": env("ENV_BREVO_FROM_EMAIL"),
}

DEFAULT_FROM_EMAIL = 'BDS <contact@bds38.com>'

CAPTCHA_NOISE_FUNCTIONS = ('captcha.helpers.noise_arcs', 'captcha.helpers.noise_dots')  # Ajout de bruit
CAPTCHA_FONT_SIZE = 32

EMAIL_BACKEND = "anymail.backends.brevo.EmailBackend"

CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"
customColorPalette = [
    {
        'color': 'hsl(4, 90%, 58%)',
        'label': 'Red'
    },
    {
        'color': 'hsl(340, 82%, 52%)',
        'label': 'Pink'
    },
    {
        'color': 'hsl(291, 64%, 42%)',
        'label': 'Purple'
    },
    {
        'color': 'hsl(262, 52%, 47%)',
        'label': 'Deep Purple'
    },
    {
        'color': 'hsl(231, 48%, 48%)',
        'label': 'Indigo'
    },
    {
        'color': 'hsl(207, 90%, 54%)',
        'label': 'Blue'
    },
    {
        'color': 'rgba(33, 150, 243, 0.5)',  # Exemple de couleur bleue avec 50% de transparence
        'label': 'Transparent (100% transparent)'
    },
]

CKEDITOR_5_CONFIGS = {
    'default': {
        'language': 'fr',
        'toolbar': [
            'heading', '|',
            'outdent', 'indent', '|',
            'bold', 'italic', 'link', 'underline', 'strikethrough',
            'code', 'subscript', 'superscript', 'highlight', '|',
            'codeBlock', 'sourceEditing', '|',
            'bulletedList', 'numberedList', 'todoList', '|',
            'blockQuote', '|',
            'fontSize', 'fontFamily', 'fontColor', 'fontBackgroundColor',
            'mediaEmbed', 'removeFormat', 'insertTable'
        ],
        'removePlugins': [
            'Image',
            'ImageToolbar',
            'ImageCaption',
            'ImageStyle',
            'ImageUpload',
            'ImageInsert',
            'EasyImage',
            'CKBox',
            'CKFinder',
        ],
        'contentsCss': '/static/assets/css/custom-ckeditor.css',
    },

    'extends': {
        'blockToolbar': [
            'paragraph', 'heading1', 'heading2', 'heading3',
            '|',
            'bulletedList', 'numberedList',
            '|',
            'blockQuote',
        ],
        'toolbar': [
            'heading', '|',
            'outdent', 'indent', '|',
            'bold', 'italic', 'link', 'underline', 'strikethrough',
            'code', 'subscript', 'superscript', 'highlight', '|',
            'codeBlock', 'sourceEditing', '|',
            'bulletedList', 'numberedList', 'todoList', '|',
            'blockQuote', '|',
            'fontSize', 'fontFamily', 'fontColor', 'fontBackgroundColor',
            'mediaEmbed', 'removeFormat', 'insertTable'
        ],
        'table': {
            'contentToolbar': [
                'tableColumn', 'tableRow', 'mergeTableCells',
                'tableProperties', 'tableCellProperties'
            ],
            'tableProperties': {
                'borderColors': customColorPalette,
                'backgroundColors': customColorPalette
            },
            'tableCellProperties': {
                'borderColors': customColorPalette,
                'backgroundColors': customColorPalette
            }
        },
        'heading': {
            'options': [
                {'model': 'paragraph', 'title': 'Paragraphe', 'class': 'ck-heading_paragraph'},
                {'model': 'heading1', 'view': 'h1', 'title': 'Titre 1', 'class': 'ck-heading_heading1'},
                {'model': 'heading2', 'view': 'h2', 'title': 'Titre 2', 'class': 'ck-heading_heading2'},
                {'model': 'heading3', 'view': 'h3', 'title': 'Titre 3', 'class': 'ck-heading_heading3'}
            ]
        }
        ,
        'removePlugins': [
            'Image',
            'ImageToolbar',
            'ImageCaption',
            'ImageStyle',
            'ImageUpload',
            'ImageInsert',
            'EasyImage',
            'CKBox',
            'CKFinder',
        ],
    },

    'list': {
        'properties': {
            'styles': True,
            'startIndex': True,
            'reversed': True,
        }
    }
}
CKEDITOR_5_CONFIGS['contact'] = {
    **CKEDITOR_5_CONFIGS['default'],
    'toolbar': ['bold', 'italic', '|', 'bulletedList', 'numberedList', '|', 'undo', 'redo'],
    'placeholder': 'Décrivez votre besoin en quelques phrases…',
}


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        '__main__': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # Auth classique Django
    'allauth.account.auth_backends.AuthenticationBackend',  # Auth allauth
]

# ============================================================
# DJANGO ALLAUTH
# ============================================================


# Connexion uniquement avec l'adresse e-mail
ACCOUNT_LOGIN_METHODS = {"email"}

# L'adresse e-mail est obligatoire
ACCOUNT_EMAIL_SUBJECT_PREFIX = "[BDS] "
ACCOUNT_EMAIL_REQUIRED = True

# Pas de nom d'utilisateur demandé
ACCOUNT_USERNAME_REQUIRED = False

# Vérification obligatoire de l'adresse e-mail
ACCOUNT_EMAIL_VERIFICATION = "mandatory"

# Confirmation par lien
ACCOUNT_EMAIL_CONFIRMATION_HMAC = True
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = False
ACCOUNT_CONFIRM_EMAIL_ON_GET = True

ACCOUNT_SIGNUP_FIELDS = [
    "email*",
    "password1*",
    "password2*",
]

# Configuration de celery
CELERY_BROKER_URL = 'redis://127.0.0.1:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_BACKEND = 'redis://127.0.0.1:6379/0'

CELERY_BEAT_SCHEDULE = {
    "cleanup-unconfirmed-allauth-accounts-every-midnight": {
        "task": "site_bds.tasks.cleanup_unconfirmed_allauth_accounts",
        "schedule": crontab(hour=0, minute=0),
    },
}

# Exemple de format dans .env : BDS_PRICES={"site-vitrine":"… € HT"}
BDS_PRICES = env.json('BDS_PRICES', default={})
