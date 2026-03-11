import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_health.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth.models import User
from UrbanPulse.views import smart_doctor_chat

factory = RequestFactory()
request = factory.post(
    '/UrbanPulse/api/smart-doctor-chat/', 
    json.dumps({'message': 'I have a headache'}), 
    content_type='application/json'
)
# Mock an authenticated user
u = User.objects.first()
if not u:
    u = User(username='test', first_name='Test')
request.user = u

try:
    response = smart_doctor_chat(request)
    print('RESPONSE STATUS:', response.status_code)
    print('RESPONSE CONTENT:', response.content.decode('utf-8'))
except Exception as e:
    import traceback
    traceback.print_exc()
