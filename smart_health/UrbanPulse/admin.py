from django.contrib import admin
from .models import CityLocation, UserProfile, HealthMetric, RiskAssessment

@admin.register(CityLocation)
class CityLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'current_aqi', 'temperature', 'last_updated')
    search_fields = ('name',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'primary_location')
    search_fields = ('user__username',)

@admin.register(HealthMetric)
class HealthMetricAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'heart_rate', 'spo2', 'steps', 'timestamp')
    list_filter = ('timestamp',)

@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'respiratory_risk', 'cardiovascular_risk', 'timestamp')
    list_filter = ('timestamp',)
