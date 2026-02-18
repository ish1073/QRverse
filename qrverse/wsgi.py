"""
WSGI config for QRVerse project.
Exposes the WSGI callable as a module-level variable named 'application'.
For deployment on AWS/Azure/GCP.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'qrverse.settings')

application = get_wsgi_application()
