import os
import django
import random
from datetime import timedelta
from django.utils import timezone

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_health.settings')
django.setup()

from UrbanPulse.models import UserProfile, HealthMetric, RiskAssessment, CityLocation
from UrbanPulse.utils import estimate_health_risks
from django.contrib.auth.models import User

def add_demo_data():
    # 1. Get or create a User and UserProfile
    # Assuming there's already an active user from previous steps. If not, create 'testuser'
    username = 'testuser'
    user, created = User.objects.get_or_create(username=username, defaults={'email': 'test@example.com'})
    if created:
        user.set_password('password123')
        user.save()
        print(f"Created new user: {username}")
    else:
        print(f"Using existing user: {username}")
        
    profile, p_created = UserProfile.objects.get_or_create(user=user, defaults={'age': 35})
    if p_created:
        print("Created UserProfile")

    # Clear old demo data for this user to avoid duplicates
    HealthMetric.objects.filter(user_profile=profile).delete()
    RiskAssessment.objects.filter(user_profile=profile).delete()

    print("Generating 14 days of demo data...")

    now = timezone.now()
    # Let's mock a fixed environment for calculation consistency
    mock_aqi = 65 
    mock_temp = 25

    metrics_to_create = []
    risks_to_create = []

    # Generate data for the past 14 days
    for i in range(14, -1, -1):
        # Base date
        date = now - timedelta(days=i)
        
        # Fluctuate the vitals slightly
        hr = random.randint(68, 85)
        spo2 = random.randint(95, 100)
        steps = random.randint(3000, 12000)
        sleep = round(random.uniform(5.5, 9.0), 1)

        # 1. Create a HealthMetric object without saving to DB yet to keep object instances in a list
        # BUT RiskAssessment needs the FK object to have an ID.
        metric = HealthMetric.objects.create(
            user_profile=profile,
            heart_rate=hr,
            spo2=spo2,
            steps=steps,
            sleep_hours=sleep,
        )
        # Override the auto_now_add timestamp
        metric.timestamp = date
        metric.save()

        # 2. Calculate dynamic AI health risks based on this metric
        # We'll use the age from profile, falling back to 35
        age = profile.age if profile.age else 35
        calculated_risks = estimate_health_risks(aqi=mock_aqi, temp=mock_temp, sleep=sleep, age=age)

        # 3. Create a corresponding RiskAssessment
        risk = RiskAssessment.objects.create(
            user_profile=profile,
            respiratory_risk=calculated_risks['respiratory'],
            cardiovascular_risk=calculated_risks['cardiovascular'],
            hypertension_risk=calculated_risks['hypertension'],
            alzheimers_risk=calculated_risks['alzheimers'],
            based_on_metric=metric
        )
        risk.timestamp = date
        risk.save()

    print(f"Successfully added 15 HealthMetrics and 15 RiskAssessments for {username}!")

if __name__ == '__main__':
    add_demo_data()
