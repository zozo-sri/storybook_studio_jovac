"""Enter a provider key locally. Nothing is sent to the browser."""
from getpass import getpass
from pathlib import Path
from dotenv import set_key

def main():
    path = Path(__file__).resolve().parent / '.env'
    key = getpass('Paste your Groq (gsk_...) or OpenAI (sk-...) key, hidden; Enter to cancel: ').strip()
    if not key:
        print('No changes made.'); return
    if any(c.isspace() for c in key) or not key.startswith(('gsk_','sk-')):
        print('Unrecognized API key format. No changes made.'); return
    provider='groq' if key.startswith('gsk_') else 'openai'
    path.touch(exist_ok=True)
    set_key(str(path), 'GROQ_API_KEY' if provider=='groq' else 'OPENAI_API_KEY',key)
    set_key(str(path), 'AI_PROVIDER',provider)
    try: path.chmod(0o600)
    except OSError: pass
    print(f'{provider.upper()} key saved. Open the website and click Test AI API. Never share .env.')

if __name__=='__main__': main()
