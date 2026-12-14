from pathlib import Path
from dotenv import load_dotenv
from waitress import serve
import os
root = Path(__file__).resolve().parent
load_dotenv(root / '.env')
if not os.getenv('SECRET_KEY'):
    raise SystemExit('Run setup.py first.')
from app import app
print('SpendLens: http://127.0.0.1:8000 (Ctrl+C to stop)', flush=True)
serve(app, host='127.0.0.1', port=8000, channel_timeout=240)
