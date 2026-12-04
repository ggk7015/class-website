import os
import sys

# PythonAnywhere paths
path = '/home/ggk7015/class-website/backend'
if path not in sys.path:
    sys.path.insert(0, path)

# Virtual environment site-packages
venv_path = '/home/ggk7015/class-website/backend/venv/lib/python3.10/site-packages'
if venv_path not in sys.path:
    sys.path.insert(0, venv_path)

# Django settings module for production
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()