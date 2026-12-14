"""Interactive native configuration; never requires Docker."""
import argparse, getpass, secrets, shutil, subprocess
from pathlib import Path
from dotenv import dotenv_values, set_key
import requests

ROOT = Path(__file__).resolve().parent
ENV = ROOT / '.env'

def configure():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reconfigure', action='store_true')
    args = parser.parse_args()
    old = dotenv_values(ENV) if ENV.exists() else {}
    if old and not args.reconfigure:
        print('Existing settings preserved. Use setup.py --reconfigure to change them.')
        return
    provider = input('AI provider [nvidia/ollama/demo] (demo): ').strip().lower() or 'demo'
    if provider not in ('nvidia', 'ollama', 'demo'):
        raise SystemExit('Invalid provider.')
    key, model, url = '', '', 'http://127.0.0.1:11434'
    if provider == 'nvidia':
        key = getpass.getpass('NVIDIA API key (hidden): ').strip()
        if not key: raise SystemExit('API key required.')
        default = 'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning'
        model = input(f'Vision model [{default}]: ').strip() or default
        try:
            r = requests.get('https://integrate.api.nvidia.com/v1/models', headers={'Authorization': 'Bearer '+key}, timeout=15)
            r.raise_for_status()
            print('Model listing reachable; image inference still needs a test receipt.')
        except requests.RequestException:
            print('Could not validate API access. Check the key and network before scanning.')
    elif provider == 'ollama':
        url = input(f'Ollama server [{url}]: ').strip() or url
        model = input('Vision model [qwen2.5vl:7b]: ').strip() or 'qwen2.5vl:7b'
        try:
            r = requests.get(url.rstrip('/')+'/api/tags', timeout=5); r.raise_for_status()
            names = [m['name'] for m in r.json().get('models', [])]
            if model not in names and input('Download model on this server? [y/N]: ').lower() == 'y':
                if url.rstrip('/') == 'http://127.0.0.1:11434' and shutil.which('ollama'):
                    subprocess.run(['ollama','pull',model],check=True)
                else:
                    print('Run ollama pull '+model+' on the configured server.')
        except requests.RequestException:
            print('Ollama unavailable. Install from https://ollama.com/download and start it, then pull '+model+'.')
    database = old.get('DATABASE_URL') or 'sqlite:///spendlens.sqlite3'
    if not old or input('Change database connection? [y/N]: ').lower() == 'y':
        database = input('Database URL [SQLite default; Enter to keep]: ').strip() or database
    values = dict(SECRET_KEY=old.get('SECRET_KEY') or secrets.token_hex(32), DATABASE_URL=database, AI_PROVIDER=provider, AI_MODEL=model, NVIDIA_API_KEY=key, OLLAMA_URL=url, DB_PASSWORD=old.get('DB_PASSWORD') or secrets.token_hex(24))
    ENV.touch(mode=0o600, exist_ok=True)
    for k,v in values.items(): set_key(str(ENV),k,v)
    print('Configuration saved. Keep .env private.')

if __name__ == '__main__': configure()
