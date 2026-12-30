import os
from dotenv import load_dotenv

load_dotenv()

ENVIRONMENT = os.getenv('ENVIRONMENT', 'local')

if ENVIRONMENT == 'production':
    from .production import *
else:
    from .local import *

print(f"Loaded settings for {ENVIRONMENT} environment.")
    