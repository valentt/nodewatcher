# -*- coding: utf-8 -*-
# pylint: skip-file
#
# Development Django settings for nodewatcher project.

import os

# Monkey-patch ForeignKey and OneToOneField to have a default on_delete for migrations
# This is needed because old migrations were written for Django 1.x
# where on_delete was optional
from django.db.models import ForeignKey, OneToOneField, CASCADE

_original_fk_init = ForeignKey.__init__

def _patched_fk_init(self, to, on_delete=None, **kwargs):
    if on_delete is None:
        on_delete = CASCADE
    _original_fk_init(self, to, on_delete=on_delete, **kwargs)

ForeignKey.__init__ = _patched_fk_init

_original_o2o_init = OneToOneField.__init__

def _patched_o2o_init(self, to, on_delete=None, **kwargs):
    if on_delete is None:
        on_delete = CASCADE
    _original_o2o_init(self, to, on_delete=on_delete, **kwargs)

OneToOneField.__init__ = _patched_o2o_init

settings_dir = os.path.abspath(os.path.dirname(__file__))

# Dummy function, so that "makemessages" can find strings which should be translated.
_ = lambda s: s

# SECURITY: Load DEBUG from environment variable, default to False in production
DEBUG = os.environ.get('DJANGO_DEBUG', 'False').lower() in ('true', '1', 'yes')
URL_RESOLVERS_DEBUG = True # Active only when DEBUG is True.

# Default primary key field type for models that don't specify one
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# A tuple that lists people who get code error notifications. When
# DEBUG=False and a view raises an exception, Django will e-mail these
# people with the full exception information. Each member of the tuple
# should be a tuple of (Full name, e-mail address).
ADMINS = ()

MANAGERS = ADMINS

# Specify the version of PostGIS installed in the nodewatcher database; this is
# required to avoid Django from raising errors about an invalid version
POSTGIS_VERSION = (2, 1)

DATABASES = {
    'default': {
        # Follow https://docs.djangoproject.com/en/dev/ref/contrib/gis/install/ to install GeoDjango.
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': 'nodewatcher', # Use: createdb nodewatcher
        'USER': os.environ.get('DB_1_ENV_PGSQL_ROLE_1_USERNAME', 'nodewatcher'), # Set to empty string to connect as current user.
        'PASSWORD': os.environ.get('DB_1_ENV_PGSQL_ROLE_1_PASSWORD', 'nodewatcher'),
        'HOST': os.environ.get('DB_1_PORT_5432_TCP_ADDR', 'db'), # Set to empty string for socket.
        'PORT': os.environ.get('DB_1_PORT_5432_TCP_PORT', '5432'), # Set to empty string for default.
    },
}

# Local time zone for this installation. Choices can be found here:
# http://en.wikipedia.org/wiki/List_of_tz_zones_by_name
# although not all choices may be available on all operating systems.
# On Unix systems, a value of None will cause Django to use the same
# timezone as the operating system.
# If running in a Windows environment this must be set to the same as your
# system time zone.
TIME_ZONE = 'Europe/Ljubljana'

# If you set this to False, Django will not use timezone-aware datetimes.
USE_TZ = True

# Language code for this installation. All choices can be found here:
# http://www.i18nguy.com/unicode/language-identifiers.html
LANGUAGE_CODE = 'en'

LANGUAGES = (  # English only for now (Valent 02.12.2026); add languages when translations exist
    ('en', _('English')),
)

LOCALE_PATHS = (
    os.path.abspath(os.path.join(settings_dir, 'locale')),
)

URL_VALIDATOR_USER_AGENT = 'nodewatcher'

# Date input formats below take as first argument day and then month in x/y/z format.
DATE_INPUT_FORMATS = (
    '%Y-%m-%d', '%d/%m/%Y', '%d/%m/%y', '%b %d %Y',
    '%b %d, %Y', '%d %b %Y', '%d %b, %Y', '%B %d %Y',
    '%B %d, %Y', '%d %B %Y', '%d %B, %Y',
)

# All those formats are only defaults and are localized for users.
DATE_FORMAT = 'd/M/Y'
TIME_FORMAT = 'H:i'
DATETIME_FORMAT = 'd/M/Y, H:i:s'
YEAR_MONTH_FORMAT = 'F Y'
MONTH_DAY_FORMAT = 'j F'
SHORT_DATE_FORMAT = 'd/m/y'
SHORT_DATETIME_FORMAT = 'd/m/y H:i'
FIRST_DAY_OF_WEEK = 1
DECIMAL_SEPARATOR = '.'
THOUSAND_SEPARATOR = ','
NUMBER_GROUPING = 0

# We override defaults.
FORMAT_MODULE_PATH = 'nodewatcher.formats'

SITE_ID = 1

# If you set this to False, Django will make some optimizations so as not
# to load the internationalization machinery.
USE_I18N = True

# If you set this to False, Django will not format dates, numbers and
# calendars according to the current locale
USE_L10N = True

# Absolute filesystem path to the directory that will hold user-uploaded files.
# Example: "/home/media/media.lawrence.com/media/"
MEDIA_ROOT = os.path.abspath(os.path.join(settings_dir, '..', 'media'))

# URL that handles the media served from MEDIA_ROOT. Make sure to use a
# trailing slash.
# Examples: "http://media.lawrence.com/media/", "http://example.com/media/"
MEDIA_URL = '/media/'

# Absolute path to the directory static files should be collected to.
# Don't put anything in this directory yourself; store your static files
# in apps' "static/" subdirectories and in STATICFILES_DIRS.
# Example: "/home/media/media.lawrence.com/static/"
STATIC_ROOT = os.path.abspath(os.path.join(settings_dir, '..', 'static'))

# URL prefix for static files.
# Example: "http://media.lawrence.com/static/"
STATIC_URL = '/static/'

# SCSS libraries to include in SCSSStaticFilesStorage.
SCSS_PATHS = [
    os.path.abspath(os.path.join(settings_dir, 'core', 'frontend', 'static')),
]

# Additional locations of static files
STATICFILES_DIRS = (
    # Put strings here, like "/home/html/static" or "C:/www/django/static".
    # Always use forward slashes, even on Windows.
    # Don't forget to use absolute paths, not relative paths.
)

# List of finder classes that know how to find static files in
# various locations.
STATICFILES_FINDERS = (
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
    #'django.contrib.staticfiles.finders.DefaultStorageFinder',
)

STATICFILES_STORAGE = 'nodewatcher.core.frontend.staticfiles.storage.FilesProcessorStorage'

GEOIP_PATH = os.path.abspath(os.path.join(settings_dir, '..', 'libs', 'geoip'))
DEFAULT_COUNTRY = 'SI'

# Make this unique, and don't share it with anybody.
# SECURITY: Load SECRET_KEY from environment variable in production
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '1p)^zvjul0^c)v5*l!8^48g=ili!cn54^l)wl1avvu-x$==k7p')
if not os.environ.get('DJANGO_SECRET_KEY') and not DEBUG:
    raise ValueError("DJANGO_SECRET_KEY environment variable must be set in production")

# E-mail (account activation, password reset). Default prints mails to the web log (console);
# set DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend and EMAIL_* for real delivery.
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'localhost')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '25'))
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')  # tajna samo iz okoline
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'False').lower() in ('true', '1', 'yes')
EMAIL_USE_SSL = os.environ.get('EMAIL_USE_SSL', 'False').lower() in ('true', '1', 'yes')
EMAIL_SUBJECT_PREFIX = '[nodewatcher] '
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'webmaster@example.net')
SERVER_EMAIL = DEFAULT_FROM_EMAIL

EMAIL_BACKEND = os.environ.get('DJANGO_EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.contrib.auth.context_processors.auth',
                'django.template.context_processors.debug',
                'django.template.context_processors.i18n',
                'django.template.context_processors.media',
                'django.template.context_processors.static',
                'django.template.context_processors.request',
                'django.contrib.messages.context_processors.messages',
                'sekizai.context_processors.sekizai',
                'nodewatcher.core.frontend.context_processors.global_vars',
            ],
            'builtins': [
                'missing.templatetags.context_tags',
            ],
        }
    },
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'nodewatcher.core.frontend.middleware.ClientNodeMiddleware',
]

# TODO: We should not use this everywhere, only on specific views.
ATOMIC_REQUESTS = True

ROOT_URLCONF = 'nodewatcher.urls'

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'

# See handler403 in urls.py as well.
CSRF_FAILURE_VIEW = 'missing.views.forbidden_view'

LOGIN_REDIRECT_URL = '/'
LOGIN_URL = '/account/login/'
LOGOUT_URL = '/account/logout/'


def user_url(user):
    from django import urls as urlresolvers
    return urlresolvers.reverse('AccountsComponent:user_page', kwargs={'username': user.username})

ABSOLUTE_URL_OVERRIDES = {
    'auth.user': user_url,
}

ACCOUNT_ACTIVATION_DAYS = 7
REGISTRATION_OPEN = True

# django-guardian anonymous user.
ANONYMOUS_USER_ID = -1

AUTHENTICATION_BACKENDS = (
    'nodewatcher.extra.accounts.auth.ModelBackend',
    'guardian.backends.ObjectPermissionBackend',
)

# Django 4.0+ has built-in SafeExceptionReporterFilter
# DEFAULT_EXCEPTION_REPORTER_FILTER = 'missing.debug.SafeExceptionReporterFilter'

TEST_RUNNER = 'nodewatcher.test_runner.FilteredTestSuiteRunner'
TEST_RUNNER_FILTER = (
    'nodewatcher.',
    'missing.',
    'django_datastream.',
)

# Common frontend apps should be loaded first.
COMMON_FRONTEND_APPS = [
    # Common frontend libraries before nodewatcher.core.frontend.
    # Uses "prepend_data" to assure libraries are loaded first.
    'nodewatcher.extra.jquery',
    'nodewatcher.extra.normalize',
]

# Core apps should be listed second, followed by modules.
CORE_APPS = [
    'nodewatcher.core',
    'nodewatcher.core.allocation',
    'nodewatcher.core.allocation.ip',
    'nodewatcher.core.api',
    'nodewatcher.core.events',
    'nodewatcher.core.frontend',
    'nodewatcher.core.generator.cgm',
    'nodewatcher.core.generator',
    'nodewatcher.core.monitor',
    'nodewatcher.core.registry',
]

# External dependency apps should be listed last.
DEPENDENCY_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.sites',
    'django.contrib.messages',
    'django.contrib.sitemaps',
    'django.contrib.admin',
    'django.contrib.gis',

    # We override staticfiles runserver with default Django runserver in
    # nodewatcher.core.frontend, which is loaded before for this to work.
    'django.contrib.staticfiles',

    'polymorphic',
    'tastypie',
    'django_datastream',
    'guardian',
    'sekizai', # In fact overridden by "nodewatcher.core.frontend" sekizai_tags which adds "prepend_data" and "prependtoblock"
    'missing',
    'timezone_field',
    'leaflet',
    'django_countries',
    'django_registration',
    'rest_framework',
    'rest_framework_gis',
    'django_filters',
    'corsheaders',
]

# Compose installed applications into a default configuration.
INSTALLED_APPS = []
INSTALLED_APPS += COMMON_FRONTEND_APPS
INSTALLED_APPS += ['nodewatcher.modules.frontend.skyline']
INSTALLED_APPS += CORE_APPS
INSTALLED_APPS += [
    # Modules.
    'nodewatcher.modules.platforms.openwrt',
    'nodewatcher.modules.platforms.lede',
    'nodewatcher.modules.devices',
    #'nodewatcher.modules.analysis.rogue_nodes',
    #'nodewatcher.modules.analysis.channel_allocation',
    'nodewatcher.modules.administration.types',
    'nodewatcher.modules.administration.projects',
    'nodewatcher.modules.administration.location',
    'nodewatcher.modules.administration.description',
    'nodewatcher.modules.administration.roles',
    'nodewatcher.modules.administration.status',
    'nodewatcher.modules.equipment.antennas',
    'nodewatcher.modules.identity.base',
    'nodewatcher.modules.identity.public_key',
    'nodewatcher.modules.identity.hmac',
    'nodewatcher.modules.qos.base',
    'nodewatcher.modules.monitor.sources.http',
    'nodewatcher.modules.monitor.datastream',
    'nodewatcher.modules.monitor.http.resources',
    'nodewatcher.modules.monitor.http.interfaces',
    'nodewatcher.modules.monitor.http.clients',
    'nodewatcher.modules.monitor.http.survey',
    'nodewatcher.modules.monitor.topology',
    'nodewatcher.modules.monitor.unknown_nodes',
    'nodewatcher.modules.monitor.validation.reboot',
    'nodewatcher.modules.monitor.validation.version',
    'nodewatcher.modules.monitor.validation.interfaces',
    'nodewatcher.modules.services.dns',
    'nodewatcher.modules.services.dhcp',
    'nodewatcher.modules.services.nodeupgrade',
    'nodewatcher.modules.services.watchdog',
    'nodewatcher.modules.routing.olsr',
    'nodewatcher.modules.routing.babel',
    'nodewatcher.modules.authentication.public_key',
    'nodewatcher.modules.vpn.tunneldigger',
    'nodewatcher.modules.events.sinks.db_sink',
    'nodewatcher.modules.events.sinks.telegram_sink',
    'nodewatcher.modules.frontend.api',
    'nodewatcher.modules.frontend.display',
    'nodewatcher.modules.frontend.editor',
    'nodewatcher.modules.frontend.landing',
    'nodewatcher.modules.frontend.list',
    'nodewatcher.modules.frontend.mynodes',
    'nodewatcher.modules.frontend.setup',
    'nodewatcher.modules.frontend.statistics',
    'nodewatcher.modules.frontend.topology',
    'nodewatcher.modules.frontend.generator',
    'nodewatcher.modules.frontend.map',
    'nodewatcher.modules.frontend.ipwizard',
    'nodewatcher.modules.administration.banner',
    'nodewatcher.modules.sensors.generic',
    'nodewatcher.modules.sensors.hardware',
    'nodewatcher.modules.sensors.wireless',
    'nodewatcher.modules.defaults.network_profile',

    # OAuth2 authentication.
    'nodewatcher.modules.authentication.oauth.apps.OAuthAuthenticationConfig',
    'nodewatcher.modules.authentication.oauth.apps.OAuth2ProviderConfig',

    # Defaults for wlan slovenia network.
    'nodewatcher.extra.wlansi',

    # IRNAS extra modules.
    'nodewatcher.extra.irnas.koruza',
    'nodewatcher.extra.irnas.koruzav2',
    'nodewatcher.extra.irnas.sfp',

    # Importers for external data.
    'nodewatcher.modules.importer.nw2',

    # Accounts support.
    'nodewatcher.extra.accounts',
]
INSTALLED_APPS += DEPENDENCY_APPS

# A sample logging configuration. The only tangible logging
# performed by this configuration is to send an email to
# the site admins on every HTTP 500 error when DEBUG=False.
# See http://docs.djangoproject.com/en/dev/topics/logging for
# more details on how to customize your logging configuration.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '%(levelname)s %(asctime)s %(module)s %(process)d %(thread)d %(message)s',
        },
        'simple': {
            'format': '[%(levelname)s/%(name)s] %(message)s',
        },
    },
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'mail_admins': {
            'level': 'ERROR',
            'filters': ['require_debug_false'],
            'class': 'django.utils.log.AdminEmailHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'mail_admins'],
            'level': 'INFO',
        },
        'py.warnings': {
            'handlers': ['console'],
        },
        # TODO: "monitor" or "nodewatcher.core.monitor"?
        'monitor': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'scss': {
            'handlers': ['console'],
            'level': 'DEBUG',
        }
    }
}

BROKER_URL = 'redis://%(host)s:%(port)s/0' % {
    'host': os.environ.get('REDIS_1_PORT_6379_TCP_ADDR', 'redis'),
    'port': os.environ.get('REDIS_1_PORT_6379_TCP_PORT', '6379'),
}
CELERY_RESULT_BACKEND = BROKER_URL

CELERY_ENABLE_UTC = USE_TZ
CELERY_TIMEZONE = TIME_ZONE
CELERY_EAGER_PROPAGATES_EXCEPTIONS = True
CELERYD_PREFETCH_MULTIPLIER = 15
CELERYD_MAX_TASKS_PER_CHILD = 100
CELERY_IGNORE_RESULT = True
CELERY_DEFAULT_QUEUE = 'default'
CELERYBEAT_SCHEDULE = {}

CELERY_QUEUES = {
    'default': {
        'exchange': 'default',
        'binding_key': 'default',
    },
    'generator': {
        'exchange': 'generator',
        'binding_key': 'generator',
    },
    'monitor': {
        'exchange': 'monitor',
        'binding_key': 'monitor',
    },
}

CELERY_ROUTES = {
    # Generator.
    'nodewatcher.core.generator.cgm.tasks.background_build': {
        'queue': 'generator',
    },
    # Monitoring.
    'nodewatcher.core.monitor.tasks.run_pipeline': {
        'queue': 'monitor',
    },
}

# Monitoring runs and processors configuration; this defines the order in which monitoring processors
# will be called. Multiple consecutive node processors will be automatically grouped and
# executed in parallel for all nodes that have been chosen so far by network processors. Only
# processors that are specified here will be called.
#
# Multiple runs are executed in parallel, each with its own worker pool and on a preconfigured interval.

TELEMETRY_PROCESSOR_PIPELINE = (
    # Validators should start here in order to obtain previous state.
    'nodewatcher.modules.monitor.validation.reboot.processors.RebootValidator',
    'nodewatcher.modules.monitor.validation.version.processors.VersionValidator',
    'nodewatcher.modules.monitor.validation.interfaces.processors.InterfaceValidator',
    # Telemetry processors should be below this point.
    'nodewatcher.modules.monitor.sources.http.processors.HTTPTelemetry',
    'nodewatcher.modules.monitor.http.general.processors.GeneralInfo',
    'nodewatcher.core.monitor.processors.GeneralInfo',
    'nodewatcher.modules.monitor.http.resources.processors.SystemStatus',
    'nodewatcher.modules.monitor.http.interfaces.processors.DatastreamInterfaces',
    'nodewatcher.modules.monitor.http.clients.processors.ClientInfo',
    'nodewatcher.modules.monitor.http.survey.processors.SurveyInfo',
    'nodewatcher.modules.routing.olsr.processors.NodeTopology',
    'nodewatcher.modules.routing.babel.processors.BabelTopology',
    'nodewatcher.modules.sensors.generic.processors.GenericSensors',
    # Hardware sensors
    'nodewatcher.modules.sensors.hardware.processors.CpuTemperature',
    'nodewatcher.modules.sensors.hardware.processors.FlashHealth',
    'nodewatcher.modules.sensors.hardware.processors.MemoryDetailed',
    'nodewatcher.modules.sensors.hardware.processors.Power',
    # Wireless sensors
    'nodewatcher.modules.sensors.wireless.processors.WifiAirtime',
    'nodewatcher.modules.sensors.wireless.processors.MeshQuality',
    'nodewatcher.modules.sensors.wireless.processors.ChannelSurvey',
    'nodewatcher.extra.irnas.koruzav2.processors.Koruza',
    'nodewatcher.extra.irnas.sfp.processors.SFP',
    'nodewatcher.modules.vpn.tunneldigger.processors.DatastreamTunneldigger',
    'nodewatcher.modules.administration.status.processors.NodeStatus',
    'nodewatcher.modules.monitor.datastream.processors.NodeDatastream',
)

MONITOR_RUNS = {
    'latency': {
        'workers': 10,
        'interval': 600,
        'processors': (
            'nodewatcher.modules.routing.olsr.processors.GlobalTopology',
            'nodewatcher.modules.routing.babel.processors.IncludeRoutableNodes',
            'nodewatcher.modules.monitor.measurements.rtt.processors.RttMeasurement',
            'nodewatcher.modules.monitor.datastream.processors.TrackRegistryModels',
            'nodewatcher.modules.monitor.measurements.rtt.processors.StoreNode',
            'nodewatcher.modules.administration.status.processors.NodeStatus',
            'nodewatcher.modules.monitor.datastream.processors.NodeDatastream',
        ),
    },

    'telemetry': {
        'workers': 15,
        'interval': 300,
        'max_tasks_per_child': 50,
        'processors': (
            'nodewatcher.core.monitor.processors.GetAllNodes',
            'nodewatcher.modules.routing.olsr.processors.GlobalTopology',
            'nodewatcher.modules.routing.babel.processors.IncludeRoutableNodes',
            'nodewatcher.modules.monitor.datastream.processors.TrackRegistryModels',
            'nodewatcher.modules.routing.olsr.processors.NodeTopology',
            TELEMETRY_PROCESSOR_PIPELINE,
            'nodewatcher.modules.monitor.datastream.processors.MaintenanceBackprocess',
            'nodewatcher.modules.administration.status.processors.PushNodeStatus',
        ),
    },

    'telemetry-push': {
        # This run does not define any scheduling or worker information, so it will only be
        # executed on demand.
        'processors': (
            'nodewatcher.modules.monitor.unknown_nodes.processors.DiscoverUnknownNodes',
            'nodewatcher.modules.monitor.sources.http.processors.HTTPGetPushedNode',
            'nodewatcher.modules.identity.base.processors.VerifyNodeIdentity',
            'nodewatcher.modules.monitor.datastream.processors.TrackRegistryModels',
            TELEMETRY_PROCESSOR_PIPELINE,
        ),
    },

    'datastream': {
        'workers': 2,
        'interval': 700,
        'max_tasks_per_child': 1,
        'processors': (
            'nodewatcher.modules.monitor.datastream.processors.MaintenanceDownsample',
        ),
    },

    'topology': {
        'workers': 5,
        'interval': 60,
        'processors': (
            'nodewatcher.modules.routing.olsr.processors.GlobalTopology',
            'nodewatcher.modules.routing.olsr.processors.NodeTopology',
            'nodewatcher.modules.monitor.topology.processors.Topology',
            'nodewatcher.modules.monitor.datastream.processors.NetworkDatastream',
        ),
    },
}

# Identifier of the run that should be used to handle HTTP pushes.
MONITOR_HTTP_PUSH_RUN = 'telemetry-push'
# Base host that should be used for HTTP push. Must be reachable from nodes.
MONITOR_HTTP_PUSH_HOST = '127.0.0.1'
# Timeout when establishing a connection during HTTP polling.
MONITOR_HTTP_POLL_CONNECT_TIMEOUT = 2
# Timeout when reading data over an established connection during HTTP polling.
MONITOR_HTTP_POLL_READ_TIMEOUT = 15

# Backend for the monitoring data archive.
DATASTREAM_BACKEND = 'datastream.backends.influxdb.Backend'
# Each backend can have backend-specific settings that can be specified here.
DATASTREAM_BACKEND_SETTINGS = {
    'connection_influxdb': {
        'host': os.environ.get('INFLUXDB_1_PORT_8086_TCP_ADDR', 'influxdb'),
        'port': int(os.environ.get('INFLUXDB_1_PORT_8086_TCP_PORT', '8086')),
        'database': 'nodewatcher'
    },
    'connection_metadata': {
        'host': DATABASES['default']['HOST'],
        'port': DATABASES['default']['PORT'],
        'database': DATABASES['default']['NAME'],
        'user': DATABASES['default']['USER'],
        'password': DATABASES['default']['PASSWORD'],
    },
}

OLSRD_MONITOR_HOST = '127.0.0.1'
OLSRD_MONITOR_PORT = 2006

# UUID of the node that is performing measurements (usually the node where the nodewatcher
# monitor is running on).
MEASUREMENT_SOURCE_NODE = ''

# Storage for generated firmware images.
GENERATOR_STORAGE = 'django.core.files.storage.FileSystemStorage'

# Disable South migrations during unit tests as they will fail
SOUTH_TESTS_MIGRATE = False

# In general, use https when constructing full URLs to nodewatcher?
# Django's is_secure is used in the code as well. See SECURE_PROXY_SSL_HEADER configuration option.
USE_HTTPS = False

# Server's public key. This is used for certificate pinning when provisioning nodes. If this is not
# set, nodes may be configured to access the server via insecure HTTP instead.
HTTPS_PUBLIC_KEY = None

# Nodeupgrade server location. Note that all this information (including the private key)
# can be made public and does not need to be protected as it is only used to download
# files via SCP.
NODEUPGRADE_SERVER = ''
NODEUPGRADE_PORT = 28932
NODEUPGRADE_USER = 'fileserver'
# Private key must be in Dropbear-compatible format and base64 encoded.
NODEUPGRADE_PRIVATE_KEY = ''
# Server public key must be in SSH-compatible format.
NODEUPGRADE_SERVER_PUBLIC_KEY = ''

LEAFLET_CONFIG = {
    'TILES': [
        # OpenStreetMap.
        (
            _('OSM'),
            '//{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
            '© <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        ),
    ],
    'DEFAULT_CENTER': (46.05, 14.507),
    'DEFAULT_ZOOM': 8,
    'MIN_ZOOM': 3,
    'MAX_ZOOM': 18,
    'RESET_VIEW': False,
}

NETWORK = {
    'NAME': 'Otvorena mreža',
    'HOME': 'https://otvorenamreza.eu/',
    'CONTACT': 'open@example.net',
    'CONTACT_PAGE': 'http://example.net/contact',
    'DESCRIPTION': 'open wireless network in your neighborhood',
    'FAVICON_FILE': None,
    'LOGO_FILE': None,
}

FRONTEND_MAIN_COMPONENT = 'LandingComponent'

MENUS = {
    'main_menu': [
        {
            'name': 'Node List',
            'weight': 10,
            'visible': True,
        },
        {
            'name': 'Network Statistics',
            'weight': 20,
            'visible': True,
        },
        {
            'name': 'Events',
            'weight': 30,
            'visible': True,
        },
        {
            'name': 'Network Topology',
            'weight': 40,
            'visible': True,
        },
        {
            'name': 'Map',
            'weight': 50,
            'visible': True,
        },
        {
            'name': 'API',
            'weight': 60,
            'visible': True,
        },
    ],
    #'accounts_menu': [
    #    ...
    #],
}

PARTIALS = {
    #'node_snippet_partial': [
    #    {
    #        'name': ...,
    #        'weight': ...,
    #        'visible': True,
    #    }
    #],
    #'node_display_partial': [
    #    ...
    #],
}

# Configure which registry items should be displayed in the editor when the simple mode
# is enabled. Items should be specified for each registration point.
REGISTRY_SIMPLE_MODE = {
    'node.config': {
        'default': True,
        'items': [
            'core.general',
            'core.location',
            'core.description',
            'core.authentication',
        ],
    },
}

# REST framework.
REST_FRAMEWORK = {
    'PAGE_SIZE': 50,
    'DEFAULT_PAGINATION_CLASS': 'nodewatcher.core.api.pagination.LimitOffsetPagination',
    'DEFAULT_RENDERER_CLASSES': (
        #'rest_framework.renderers.JSONRenderer',
        'nodewatcher.core.api.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ),
    'DEFAULT_PARSER_CLASSES': (
        #'rest_framework.parsers.JSONParser',
        'nodewatcher.core.api.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser'
    ),
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.SessionAuthentication',
    )
}

# SECURITY: In production, set CORS_ALLOWED_ORIGINS to specific domains
CORS_ALLOW_ALL_ORIGINS = os.environ.get('CORS_ALLOW_ALL_ORIGINS', 'True' if DEBUG else 'False').lower() in ('true', '1', 'yes')
CORS_ALLOWED_ORIGINS = [o.strip() for o in os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',') if o.strip()]
# Currently only v3 API needs this. Tastypie API provides headers by itself.
CORS_URLS_REGEX = r'^/api/v3/'
# API is read-only for now.
CORS_ALLOW_METHODS = (
    'GET',
    'HEAD',
    'OPTIONS',
)

# Allowed hosts (required for production use, when DEBUG is false). Set it
# to the (virtual HTTP) hostname under which you have nodewatcher installation.
# SECURITY: Load ALLOWED_HOSTS from environment variable in production
ALLOWED_HOSTS = [h.strip() for h in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if h.strip()]
if not ALLOWED_HOSTS and not DEBUG:
    raise ValueError("DJANGO_ALLOWED_HOSTS environment variable must be set in production")

# ============================================================================
# SECURITY SETTINGS
# ============================================================================

# Session security settings
SESSION_COOKIE_SECURE = not DEBUG  # HTTPS only in production
SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access
SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
SESSION_COOKIE_AGE = 86400  # 24 hours

# CSRF settings
CSRF_COOKIE_SECURE = not DEBUG  # HTTPS only in production
# CSRF_COOKIE_HTTPONLY must be False so JavaScript can read the token for AJAX requests
# The application uses $.cookie('csrftoken') to include the token in AJAX calls
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = 'Lax'  # CSRF protection

# Reverse proxy (Caddy, nginx) terminating HTTPS. Independent of DEBUG, so a demo
# running with DEBUG=true behind an HTTPS proxy still passes Django's CSRF Origin check.
# DJANGO_CSRF_TRUSTED_ORIGINS: comma-separated, with scheme, e.g. 'https://nodes.example.org'.
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]
# DJANGO_SECURE_PROXY_SSL_HEADER: trust X-Forwarded-Proto from the proxy (default on in production).
# Enable only when the app is reachable exclusively through a proxy that sets this header.
if os.environ.get('DJANGO_SECURE_PROXY_SSL_HEADER', 'False' if DEBUG else 'True').lower() in ('true', '1', 'yes'):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Security headers (when not in DEBUG mode)
if not DEBUG:
    # HTTPS settings
    SECURE_SSL_REDIRECT = os.environ.get('SECURE_SSL_REDIRECT', 'True').lower() in ('true', '1', 'yes')

    # HSTS (HTTP Strict Transport Security)
    SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '31536000'))  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    # Content security
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True  # Legacy, but still useful for older browsers
    X_FRAME_OPTIONS = 'DENY'

# Password validation (Django 4.0+)
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 10,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Rate limiting settings (for use with django-ratelimit or similar)
RATELIMIT_ENABLE = not DEBUG
RATELIMIT_USE_CACHE = 'default'

# Push endpoint rate limiting settings
PUSH_RATE_LIMIT_REQUESTS = 60  # Maximum requests per window
PUSH_RATE_LIMIT_WINDOW = 60  # Window size in seconds

# Trusted proxy IPs - only trust X-Forwarded-For from these addresses
# Set via environment variable as comma-separated list, e.g., '10.0.0.1,10.0.0.2'
TRUSTED_PROXY_IPS = [ip.strip() for ip in os.environ.get('TRUSTED_PROXY_IPS', '').split(',') if ip.strip()]

# Cache configuration for rate limiting
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://%(host)s:%(port)s/1' % {
            'host': os.environ.get('REDIS_1_PORT_6379_TCP_ADDR', 'redis'),
            'port': os.environ.get('REDIS_1_PORT_6379_TCP_PORT', '6379'),
        },
    }
}

# =============================================================================
# TELEGRAM NOTIFICATIONS
# =============================================================================
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')  # tajna samo iz okoline
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '')
