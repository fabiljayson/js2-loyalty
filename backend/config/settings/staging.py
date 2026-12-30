from .production import *

SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=False)
