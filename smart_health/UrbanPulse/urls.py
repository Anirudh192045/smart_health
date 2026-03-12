from django.urls import path
from . import views

app_name = 'UrbanPulse'

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('city-heatmap/', views.city_heatmap, name='city_heatmap'),
    path('health-data/', views.health_data, name='health_data'),
    path('smart-doctor/', views.smart_doctor, name='smart_doctor'),
    path('settings/', views.user_settings, name='user_settings'),
    path('log-vitals/', views.log_vitals, name='log_vitals'),
    path('api/generate-mock-vitals/', views.generate_mock_vitals, name='generate_mock_vitals'),
    path('api/health-history/', views.get_health_history, name='get_health_history'),
    path('api/smart-doctor-chat/', views.smart_doctor_chat, name='smart_doctor_chat'),
    path('api/get-aqi-by-city/', views.get_aqi_by_city, name='get_aqi_by_city'),
    path('api/get-aqi-info/', views.get_aqi_info, name='get_aqi_info'),
]
