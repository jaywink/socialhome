# -*- coding: utf-8 -*-
"""
Local settings for development environments
"""
import os
import sys

from .common import *  # noqa

# DEBUG
# ------------------------------------------------------------------------------
DEBUG = env.bool("DJANGO_DEBUG", default=True)
FEDERATE = env.bool("SOCIALHOME_FEDERATE", False)
if env.bool("CI", default=False):
    # Required by django_coverage_plugin
    TEMPLATES[0]["OPTIONS"]["debug"] = True
else:
    TEMPLATES[0]["OPTIONS"]["debug"] = DEBUG

# SECRET CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#secret-key
# Note: This key only used for development and testing.
SECRET_KEY = env("DJANGO_SECRET_KEY", default="((5)iob@s%#(3=@le*xd^hu^)4_btrz7zpq-e1=@wruddsl9+h")

# Mail settings
# ------------------------------------------------------------------------------
EMAIL_HOST = "localhost"
EMAIL_PORT = 1025
EMAIL_BACKEND = env("DJANGO_EMAIL_BACKEND",
                    default="django.core.mail.backends.console.EmailBackend")

# CACHING
# ------------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": ""
    }
}

# CORS headers
# ------------------------------------------------------------------------------
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
]
CORS_ALLOW_PRIVATE_NETWORK = True

CSRF_TRUSTED_ORIGINS = [
    "http://localhost",
]

# STATICFILES
# ------------------------------------------------------------------------------
# Disable Django development runserver statics so we use servestatic
# for Django admin statics similarly to production.
INSTALLED_APPS = ("servestatic.runserver_nostatic",) + INSTALLED_APPS

# django-debug-toolbar
# ------------------------------------------------------------------------------
if env.bool("DJANGO_DEBUG_TOOLBAR", default=True):
    DEBUG_TOOLBAR_ENABLED = True
    MIDDLEWARE += ("debug_toolbar.middleware.DebugToolbarMiddleware",)
    INSTALLED_APPS += ("debug_toolbar", "debug_toolbar_user_panel")

    INTERNAL_IPS = ("127.0.0.1", "10.0.2.2", "192.168.2.84")

    DEBUG_TOOLBAR_CONFIG = {
        "SHOW_TEMPLATE_CONTEXT": True,
    }
    DEBUG_TOOLBAR_PANELS = [
        "debug_toolbar_user_panel.panels.UserPanel",
        "debug_toolbar.panels.versions.VersionsPanel",
        "debug_toolbar.panels.timer.TimerPanel",
        "debug_toolbar.panels.settings.SettingsPanel",
        "debug_toolbar.panels.headers.HeadersPanel",
        "debug_toolbar.panels.request.RequestPanel",
        "debug_toolbar.panels.sql.SQLPanel",
        "debug_toolbar.panels.staticfiles.StaticFilesPanel",
        "debug_toolbar.panels.templates.TemplatesPanel",
        "debug_toolbar.panels.cache.CachePanel",
        "debug_toolbar.panels.signals.SignalsPanel",
        "debug_toolbar.panels.redirects.RedirectsPanel",
    ]

# TESTING
# ------------------------------------------------------------------------------
TEST_RUNNER = "django.test.runner.DiscoverRunner"

# SOCIALHOME
# ------------------------------------------------------------------------------
SOCIALHOME_HTTPS = env.bool("SOCIALHOME_HTTPS", False)

# HAYSTACK
# --------
# Use a separate index if testing
if testing:
    if not os.path.isdir("/tmp/socialhome-haystack-test-index"):
        os.mkdir("/tmp/socialhome-haystack-test-index")
    HAYSTACK_CONNECTIONS = {
        "default": {
            "ENGINE": "xapian_backend.XapianEngine",
            "PATH": "/tmp/socialhome-haystack-test-index",
        },
    }

# Extra tools for development
MIDDLEWARE += ("querycount.middleware.QueryCountMiddleware",)

# Tests
if testing:
    # Disable generating RSA keys automatically, otherwise tests become slow
    SOCIALHOME_GENERATE_USER_RSA_KEYS_ON_SAVE = False

    # Possibly wont conflict with anything..
    REDIS_DB = 15

    PASSWORD_HASHERS = [
        'django.contrib.auth.hashers.MD5PasswordHasher',
    ]

    DRAMATIQ_BROKER = {
        "BROKER": "dramatiq.brokers.stub.StubBroker",
        "OPTIONS": {},
        "MIDDLEWARE": [
            "socialhome.tasks.middleware.QueueOnceMiddleware",
            "dramatiq.middleware.AgeLimit",
            "dramatiq.middleware.AsyncIO",
            "dramatiq.middleware.TimeLimit",
            "dramatiq.middleware.Callbacks",
            "dramatiq.middleware.Retries",
            "django_dramatiq.middleware.DbConnectionsMiddleware",
            "django_dramatiq.middleware.AdminMiddleware",
        ],
    }

# Logging
LOGGING['loggers']['socialhome']['handlers'].append('console')

# So a dev instance can work behind a proxy
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
