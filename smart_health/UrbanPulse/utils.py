import requests

def fetch_live_environment_data(lat, lng):
    """
    Fetches real-time weather and AQI from the free Open-Meteo API.
    Returns a dictionary with 'temperature', 'humidity', and 'aqi'.
    If the request fails, returns fallback mock data.
    """
    
    # Default fallback data
    fallback_data = {
        'temperature': 28.0,
        'humidity': 50.0,
        'aqi': 45
    }

    try:
        # Open-Meteo Weather API (Temperature, Humidity)
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=temperature_2m,relative_humidity_2m"
        weather_resp = requests.get(weather_url, timeout=5)
        
        # Open-Meteo Air Quality API (US AQI approximation via PM10/PM2.5/US AQI scale)
        # We request the US AQI index directly.
        aqi_url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lng}&current=us_aqi"
        aqi_resp = requests.get(aqi_url, timeout=5)

        if weather_resp.status_code == 200 and aqi_resp.status_code == 200:
            weather_data = weather_resp.json()
            aqi_data = aqi_resp.json()
            
            # Extract live values
            temp = weather_data.get('current', {}).get('temperature_2m', fallback_data['temperature'])
            humid = weather_data.get('current', {}).get('relative_humidity_2m', fallback_data['humidity'])
            
            # The Open-Meteo AQI API returns `us_aqi` correctly if available
            aqi = aqi_data.get('current', {}).get('us_aqi', fallback_data['aqi'])
            
            return {
                'temperature': round(temp, 1),
                'humidity': round(humid, 1),
                'aqi': int(aqi)
            }
            
    except Exception as e:
        print(f"Error fetching Open-Meteo data: {e}")
        
    return fallback_data

def get_ip_geolocation():
    """
    Uses a free IP geolocation API to estimate the user's coordinates 
    if the browser Geolocation API fails or is denied.
    """
    try:
        resp = requests.get('http://ip-api.com/json/', timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            return {
                'lat': data.get('lat'),
                'lng': data.get('lon'),
                'city': data.get('city')
            }
    except Exception as e:
        print(f"IP Geolocation Error: {e}")
    return None

def estimate_health_risks(aqi, temp, sleep, age=35, systolic_bp=120, diastolic_bp=80, body_temp=36.5):
    """
    Simulates an AI health risk forecast based on real environmental factors and basic vitals.
    Returns a dictionary of risk percentages (0-100) for the radar chart.
    """
    # Base risks based on average age 35
    risks = {
        'respiratory': 10 + (age * 0.2), # Baselines
        'cardiovascular': 15 + (age * 0.3),
        'hypertension': 10 + (age * 0.25),
        'alzheimers': max(1, age * 0.1),
        'immunity': 20,
        'sleep_apnea': 15
    }

    # Blood pressure adjustments
    if systolic_bp > 130 or diastolic_bp > 85:
        risks['hypertension'] += max(0, (systolic_bp - 130) * 0.8) + max(0, (diastolic_bp - 85) * 1.2)
        risks['cardiovascular'] += max(0, (systolic_bp - 130) * 0.4) + max(0, (diastolic_bp - 85) * 0.6)
    
    # Body temperature adjustments
    if body_temp > 37.8:
        risks['immunity'] += (body_temp - 37.8) * 15 # Fever implies infection risk or compromised immunity
        risks['cardiovascular'] += (body_temp - 37.8) * 5

    # Severe AQI drastically increases respiratory and cardiovascular risk
    if aqi > 50:
        risks['respiratory'] += (aqi - 50) * 0.4
    if aqi > 100:
        risks['cardiovascular'] += (aqi - 100) * 0.2
        risks['immunity'] += (aqi - 100) * 0.15

    # Temperature extremes
    if temp > 35 or temp < 5:
        risks['cardiovascular'] += 15
        risks['hypertension'] += 10
    
    # Poor sleep impacts immunity and sleep apnea risk
    if sleep < 6.0:
        risks['immunity'] += (6.0 - sleep) * 10
        risks['sleep_apnea'] += (6.0 - sleep) * 8
        risks['hypertension'] += (6.0 - sleep) * 5

    # Cap all risks at 95% to avoid charting errors, and minimum 5%
    for key in risks:
        risks[key] = min(95.0, max(5.0, risks[key]))
        risks[key] = round(risks[key], 1)

    return risks
