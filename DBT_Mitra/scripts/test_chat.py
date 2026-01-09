import os
import sys
import django
import json
from pathlib import Path

# Ensure correct settings and import path
# Add project root to sys.path so `DBT_Mitra` package is importable
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DBT_Mitra.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()

# Create or get a test user
username = 'test_user_for_chat'
user, created = User.objects.get_or_create(username=username)
if created:
    user.set_unusable_password()
    user.save()

client = Client()
# Force login bypasses password
client.force_login(user)

url = '/api/chat/'
settings.ALLOWED_HOSTS = ['testserver', '127.0.0.1', 'localhost']
payload = {'message': 'What is DBT?', 'search_query': 'What is DBT?'}
response = client.post(url, data=json.dumps(payload), content_type='application/json')

print('STATUS:', response.status_code)
try:
    print('RESPONSE JSON:', json.dumps(response.json(), indent=2))
except Exception:
    text = response.content.decode('utf-8', errors='ignore')
    # Try to extract Django technical 500 exception details
    import re
    m = re.search(r'<h2[^>]*>Exception Type</h2>.*?<pre[^>]*>(.*?)</pre>', text, re.S)
    if m:
        exc_type = m.group(1).strip()
        print('EXCEPTION TYPE:', exc_type)
    m2 = re.search(r'<h2[^>]*>Exception Value</h2>.*?<pre[^>]*>(.*?)</pre>', text, re.S)
    if m2:
        exc_val = m2.group(1).strip()
        print('EXCEPTION VALUE:', exc_val)
    else:
        # fallback: print a short slice of the HTML
        print('RESPONSE TEXT SNIPPET:', text[:2000])
