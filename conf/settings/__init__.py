import os
from dotenv import load_dotenv

load_dotenv()

ENVIRONMENT = os.getenv('ENVIRONMENT') or (
    'production' if os.getenv('RENDER_EXTERNAL_HOSTNAME') else 'local'
)

if ENVIRONMENT == 'production':
    from .production import *
else:
    from .local import *

print(f"Loaded settings for {ENVIRONMENT} environment.")
    