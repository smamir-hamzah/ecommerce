import os
ENVIROMENT = os.getenv('ENVIRONMENT', 'local')

if ENVIROMENT == 'production':
    from .production import *
else:
    from .local import *

    