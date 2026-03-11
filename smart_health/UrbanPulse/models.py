from django.db import models
from django.contrib.auth.models import User

class CityLocation(models.Model):
    """Stores data about different city zones and their current environment"""
    name = models.CharField(max_length=100)
    current_aqi = models.IntegerField(help_text="Air Quality Index")
    temperature = models.FloatField(help_text="Temperature in Celsius")
    humidity = models.FloatField(help_text="Humidity percentage")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (AQI: {self.current_aqi})"


class UserProfile(models.Model):
    """Extends the default User model with health-specific profile data"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Extended Profile Fields
    age = models.IntegerField(null=True, blank=True)
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer Not to Say')
    )
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    
    weight_kg = models.FloatField(null=True, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    pre_existing_conditions = models.TextField(blank=True, help_text="e.g., Asthma, Hypertension")
    primary_location = models.ForeignKey(CityLocation, on_delete=models.SET_NULL, null=True, blank=True, related_name='residents')

    def __str__(self):
        return f"{self.user.username}"


class HealthMetric(models.Model):
    """Simulates daily/hourly readings from a wearable device"""
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='metrics')
    timestamp = models.DateTimeField(auto_now_add=True)
    heart_rate = models.IntegerField(help_text="Beats per minute")
    spo2 = models.IntegerField(help_text="Blood oxygen percentage")
    steps = models.IntegerField(default=0)
    sleep_hours = models.FloatField(default=0.0)
    systolic_bp = models.IntegerField(default=120, help_text="Systolic blood pressure (mmHg)")
    diastolic_bp = models.IntegerField(default=80, help_text="Diastolic blood pressure (mmHg)")
    temperature_celsius = models.FloatField(default=36.5, help_text="Body temperature in Celsius")

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user_profile.user.username} Metrics at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class RiskAssessment(models.Model):
    """Stores the AI calculated risk scores for a user at a given time"""
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='risk_assessments')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Risk Scores (0-100%)
    respiratory_risk = models.FloatField()
    cardiovascular_risk = models.FloatField()
    hypertension_risk = models.FloatField()
    alzheimers_risk = models.FloatField()
    
    # Which health metric and environment triggered this
    based_on_metric = models.ForeignKey(HealthMetric, on_delete=models.SET_NULL, null=True)
    based_on_environment = models.ForeignKey(CityLocation, on_delete=models.SET_NULL, null=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Risk Assessment for {self.user_profile.user.username}"
