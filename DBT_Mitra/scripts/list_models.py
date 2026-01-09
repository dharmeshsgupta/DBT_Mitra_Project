import os, sys
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DBT_Mitra.settings')
import django
django.setup()
from django.conf import settings
import google.generativeai as genai

if not settings.GEMINI_API_KEY:
    print('No GEMINI_API_KEY in settings')
    sys.exit(1)

genai.configure(api_key=settings.GEMINI_API_KEY)
try:
    models = genai.list_models()
    print('Available models (first 50):')
    for i, m in enumerate(models):
        if i >= 50:
            break
        # m may be a dict-like object
        try:
            name = m.get('name') if hasattr(m, 'get') else m['name']
        except Exception:
            name = str(m)
        print(name)
except Exception as e:
    print('Error listing models:', e)
    import traceback
    traceback.print_exc()
