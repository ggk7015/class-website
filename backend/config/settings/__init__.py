from .base import *

DEBUG = True
CORS_ALLOW_ALL_ORIGINS = True

TEMPLATES[0]['DIRS'] = [BASE_DIR / 'templates']
