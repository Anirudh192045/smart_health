import os # type: ignore
import json # type: ignore
import random # type: ignore
import requests # type: ignore
from django.http import JsonResponse # type: ignore
from django.utils import timezone # type: ignore
from datetime import datetime, timedelta
from django.views.decorators.csrf import csrf_exempt # type: ignore
import os
import json
import random
from django.conf import settings # type: ignore

from django.shortcuts import render, redirect # type: ignore
from django.contrib.auth import authenticate, login, logout # type: ignore
from django.contrib.auth.models import User # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore
from django.contrib import messages # type: ignore

from .models import UserProfile, CityLocation, HealthMetric, RiskAssessment # type: ignore
from .utils import fetch_live_environment_data, get_ip_geolocation, estimate_health_risks, check_aqi_with_gemini, get_aqi_category # type: ignore

@login_required(login_url='/UrbanPulse/login/')
def dashboard(request):
    # Initialize global variables explicitly to prevent UnboundLocalError during exceptions
    aqi = 50
    temp = 25.0
    humid = 50.0
    city = getattr(request, 'GET', {}).get('city', 'Unknown Location')
    user_name = request.user.first_name or request.user.username if request.user.is_authenticated else 'User'
    
    # Try to fetch actual data for the first user, otherwise use fallback data
    try:
        # -----------------------------------------------------------------
        # GLOBAL DASHBOARD LOGIC (UNAUTHENTICATED & AUTHENTICATED)
        # -----------------------------------------------------------------
        # Check for live coordinates passed via AJAX/URL dropdown
        lat = request.GET.get('lat')
        lng = request.GET.get('lng')
        city = getattr(request, 'GET', {}).get('city', None)
        
        if lat and lng:
            try:
                lat = float(lat)
                lng = float(lng)
            except ValueError:
                lat, lng = None, None

        # Fallback to API Geolocation if browser/URL didn't provide coords
        if not lat or not lng:
            ip_loc = get_ip_geolocation()
            if ip_loc and ip_loc['lat'] and ip_loc['lng']:
                lat = ip_loc['lat']
                lng = ip_loc['lng']
                city = f"{ip_loc['city']} (Detected Location)"
            else:
                lat = 40.7128 # Absolute worst case fallback
                lng = -74.0060
                city = "New York (Fallback)"

        # Fetch Real API Data Unconditionally (Google Maps AQI / Open-Meteo Fallback)
        env_data = fetch_live_environment_data(lat, lng)
        
        aqi = env_data['aqi']
        temp = env_data['temperature']
        humid = env_data['humidity']
        india_aqi = env_data.get('india_aqi')
        aqi_source = env_data.get('aqi_source')
        aqi_index = env_data.get('aqi_index')

        # -----------------------------------------------------------------
        # AUTHENTICATED USER LOGIC
        # -----------------------------------------------------------------
        user_profile = getattr(request.user, 'userprofile', None)
        user_name = request.user.first_name or request.user.username if request.user.is_authenticated else 'User'

        if user_profile:
            # Fetch metrics or mock them

            # Fetch metrics or mock them
            latest_metric = user_profile.metrics.first()
            if latest_metric:
                heart_rate = latest_metric.heart_rate
                spo2 = latest_metric.spo2
                steps = latest_metric.steps
                sleep = latest_metric.sleep_hours
                systolic_bp = latest_metric.systolic_bp
                diastolic_bp = latest_metric.diastolic_bp
                temperature_celsius = latest_metric.temperature_celsius
                has_vitals = True
                
                # Calculate dynamic AI forecast
                calculated_risks = estimate_health_risks(
                    aqi=aqi, temp=temp, sleep=sleep, age=user_profile.age,
                    systolic_bp=systolic_bp, diastolic_bp=diastolic_bp, body_temp=temperature_celsius
                )

                # Fetch risk or calculate it
                latest_risk = user_profile.risk_assessments.first()
                if latest_risk:
                    risk_heart = latest_risk.cardiovascular_risk
                    risk_respiratory = latest_risk.respiratory_risk
                    risk_hypertension = latest_risk.hypertension_risk
                    risk_alzheimers = latest_risk.alzheimers_risk
                    risk_immunity = calculated_risks['immunity'] 
                    risk_sleep_apnea = calculated_risks['sleep_apnea']
                else:
                    risk_heart = calculated_risks['cardiovascular']
                    risk_respiratory = calculated_risks['respiratory']
                    risk_hypertension = calculated_risks['hypertension']
                    risk_alzheimers = calculated_risks['alzheimers']
                    risk_immunity = calculated_risks['immunity']
                    risk_sleep_apnea = calculated_risks['sleep_apnea']
            else:
                import random
                age = user_profile.age if user_profile.age else 30
                base_hr = 72
                base_spo2 = 98
                base_sys = 120
                base_dia = 80
                base_temp = 36.5
                
                # Age factors
                if age > 50:
                    base_hr += random.randint(5, 12)
                    base_sys += random.randint(10, 25)
                    base_dia += random.randint(5, 10)
                    base_spo2 -= random.randint(1, 3)
                elif age < 25:
                    base_hr += random.randint(-5, 5)

                # Environment factors
                if aqi > 100:
                    base_spo2 -= random.randint(1, 2)
                    base_hr += random.randint(3, 8)
                
                if temp > 30:
                    base_temp += random.uniform(0.2, 0.6)
                    base_hr += random.randint(2, 6)
                elif temp < 10:
                    base_sys += random.randint(2, 6)

                heart_rate = int(base_hr)
                spo2 = int(max(90, min(100, base_spo2)))
                steps = random.randint(4000, 8000)
                sleep = float(f'{random.uniform(6.5, 8.5):.1f}')
                systolic_bp = int(base_sys)
                diastolic_bp = int(base_dia)
                temperature_celsius = float(f'{base_temp:.1f}')

                has_vitals = False
                risk_heart = risk_respiratory = risk_hypertension = risk_alzheimers = risk_immunity = risk_sleep_apnea = ""

        else:
             raise Exception("No profile")

    except Exception as e:
        # Fallback if anything fails (User has no profile, models fail, etc)
        # We explicitly preserve the `aqi`, `temp`, and `humid` variables we fetched above!
        print(f"Dashboard User Profile Error/Warning: {e}")
        heart_rate = spo2 = steps = sleep = systolic_bp = diastolic_bp = temperature_celsius = ""
        has_vitals = False
        risk_heart = risk_respiratory = risk_hypertension = risk_alzheimers = risk_immunity = risk_sleep_apnea = ""

    context = {
        'user_name': user_name,
        'city': city,
        'aqi': aqi,
        'india_aqi': india_aqi,
        'aqi_source': aqi_source,
        'aqi_index': aqi_index,
        'aqi_category': get_aqi_category(int(aqi)).get('category', 'Unknown'),
        'aqi_description': get_aqi_category(int(aqi)).get('description', ''),
        'aqi_recommendation': get_aqi_category(int(aqi)).get('recommendation', ''),
        'aqi_color': get_aqi_category(int(aqi)).get('color', '#10b981'),
        'temperature': temp,
        'humidity': humid,
        'heart_rate': heart_rate,
        'spo2': spo2,
        'steps': steps,
        'sleep_hours': sleep,
        'systolic_bp': systolic_bp,
        'diastolic_bp': diastolic_bp,
        'temperature_celsius': temperature_celsius,
        'has_vitals': has_vitals,
        'risk_heart': risk_heart,
        'risk_respiratory': risk_respiratory,
        'risk_hypertension': risk_hypertension,
        'risk_alzheimers': risk_alzheimers,
        'risk_immunity': risk_immunity,
        'risk_sleep_apnea': risk_sleep_apnea,
    }
    return render(request, 'UrbanPulse/dashboard.html', context)

def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            user = User.objects.get(email=email)
            auth_user = authenticate(request, username=user.username, password=password)
            if auth_user is not None:
                login(request, auth_user)
                return redirect('UrbanPulse:dashboard')
            else:
                messages.error(request, "Invalid credentials.")
        except User.DoesNotExist:
            messages.error(request, "Invalid credentials.")
            
    return render(request, 'UrbanPulse/login.html')

@login_required(login_url='/UrbanPulse/login/')
def log_vitals(request):
    if request.method == 'POST':
        try:
            # Parse form data
            heart_rate = int(request.POST.get('heart_rate', 72))
            spo2 = int(request.POST.get('spo2', 98))
            steps = int(request.POST.get('steps', 5000))
            sleep_hours = float(request.POST.get('sleep_hours', 7.0))
            systolic_bp = int(request.POST.get('systolic_bp', 120))
            diastolic_bp = int(request.POST.get('diastolic_bp', 80))
            temperature_celsius = float(request.POST.get('temperature_celsius', 36.5))
            
            user_profile = request.user.userprofile
            
            # Save new health metric
            metric = HealthMetric.objects.create(
                user_profile=user_profile,
                heart_rate=heart_rate,
                spo2=spo2,
                steps=steps,
                sleep_hours=sleep_hours,
                systolic_bp=systolic_bp,
                diastolic_bp=diastolic_bp,
                temperature_celsius=temperature_celsius
            )
            
            # Recalculate AI Risk using current environmental fallback
            risks = estimate_health_risks(
                aqi=50, temp=25, sleep=sleep_hours, age=user_profile.age,
                systolic_bp=systolic_bp, diastolic_bp=diastolic_bp, body_temp=temperature_celsius
            )
            
            RiskAssessment.objects.create(
                user_profile=user_profile,
                respiratory_risk=risks['respiratory'],
                cardiovascular_risk=risks['cardiovascular'],
                hypertension_risk=risks['hypertension'],
                alzheimers_risk=risks['alzheimers'],
                based_on_metric=metric
            )
            
            messages.success(request, "Vitals logged successfully! AI Risk Forecast updated.")
        except Exception as e:
            messages.error(request, f"Error logging vitals: {str(e)}")
            
    return redirect('UrbanPulse:dashboard')

@login_required(login_url='/UrbanPulse/login/')
def generate_mock_vitals(request):
    """Returns a JSON payload of randomized but realistic health vitals for the dashboard Auto-Fill feature."""
    return JsonResponse({
        'heart_rate': random.randint(60, 95),
        'spo2': random.randint(95, 100),
        'steps': random.randint(3000, 12000),
        'sleep_hours': float(f'{random.uniform(5.5, 9.0):.1f}'),
        'systolic_bp': random.randint(110, 145),
        'diastolic_bp': random.randint(70, 95),
        'temperature_celsius': float(f'{random.uniform(36.1, 37.9):.1f}')
    })

@login_required(login_url='/UrbanPulse/login/')
def city_heatmap(request):
    user_name = request.user.first_name or request.user.username
    
    # Check for live coordinates passed via AJAX/URL
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    city = request.GET.get('city')
    
    if lat and lng:
        try:
            lat = float(lat)
            lng = float(lng)
            if not city:
                try:
                    resp = requests.get(f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lng}&format=json", headers={'User-Agent': 'UrbanPulseApp/1.0'})
                    if resp.status_code == 200:
                        data = resp.json()
                        address = data.get('address', {})
                        city_name = address.get('city') or address.get('town') or address.get('county') or address.get('state_district') or "Unknown Location"
                        state = address.get('state', '')
                        if state and state != city_name:
                            city = f"{city_name}, {state}"
                        else:
                            city = city_name
                    else:
                        city = "Live Location Detected"
                except Exception as e:
                    print(f"Geocoding Error: {e}")
                    city = "Live Location Detected"
        except ValueError:
            lat, lng = None, None

    # Fallback to API Geolocation if browser didn't provide coords
    if not lat or not lng:
        ip_loc = get_ip_geolocation()
        if ip_loc and ip_loc['lat'] and ip_loc['lng']:
            lat = ip_loc['lat']
            lng = ip_loc['lng']
            city = f"{ip_loc['city']} (Detected Location)"
        else:
            lat = 40.7128 # Absolute worst case fallback
            lng = -74.0060
            city = "New York (Fallback)"

    # Fetch Real API Data
    env_data = fetch_live_environment_data(lat, lng, city_name=city)
    
    context = {
        'user_name': user_name,
        'city': city,
        'aqi': env_data['aqi'],
        'temperature': env_data['temperature'],
        'humidity': env_data['humidity'],
        'lat': lat,
        'lng': lng
    }
    
    return render(request, 'UrbanPulse/city_heatmap.html', context)

@login_required(login_url='/UrbanPulse/login/')
def health_data(request):
    user_name = request.user.first_name or request.user.username
    
    # Try getting coordinates from GET
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    city = "Location Pending"
    
    if lat and lng:
        try:
            lat = float(lat)
            lng = float(lng)
            try:
                # Fast reverse geocoding via OpenStreetMap API
                resp = requests.get(
                    f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lng}&format=json",
                    headers={'User-Agent': 'UrbanPulseApp/1.0'},
                    timeout=5
                )
                if resp.status_code == 200:
                    data = resp.json()
                    address = data.get('address', {})
                    city_name = address.get('city') or address.get('town') or address.get('county') or address.get('state_district') or "Unknown Location"
                    state = address.get('state', '')
                    if state and state != city_name:
                        city = f"{city_name}, {state}"
                    else:
                        city = city_name
                else:
                    city = "Live Location Detected"
            except Exception as e:
                print(f"Geocoding Error on Health Data page: {e}")
                city = "Live Location Detected"
        except ValueError:
            pass

    return render(request, 'UrbanPulse/health_data.html', {
        'user_name': user_name,
        'city': city
    })

@login_required(login_url='/UrbanPulse/login/')
def smart_doctor(request):
    user_name = request.user.first_name or request.user.username
    
    # Try getting coordinates from GET
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    city = "Location Pending"
    
    if lat and lng:
        try:
            lat = float(lat)
            lng = float(lng)
            try:
                # Fast reverse geocoding via OpenStreetMap API
                resp = requests.get(
                    f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lng}&format=json",
                    headers={'User-Agent': 'UrbanPulseApp/1.0'},
                    timeout=5
                )
                if resp.status_code == 200:
                    data = resp.json()
                    address = data.get('address', {})
                    city_name = address.get('city') or address.get('town') or address.get('county') or address.get('state_district') or "Unknown Location"
                    state = address.get('state', '')
                    if state and state != city_name:
                        city = f"{city_name}, {state}"
                    else:
                        city = city_name
                else:
                    city = "Live Location Detected"
            except Exception as e:
                print(f"Geocoding Error on Smart Doctor page: {e}")
                city = "Live Location Detected"
        except ValueError:
            pass
            
    return render(request, 'UrbanPulse/smart_doctor.html', {
        'user_name': user_name,
        'city': city
    })

@csrf_exempt
@login_required(login_url='/UrbanPulse/login/')
def smart_doctor_chat(request):
    """API Endpoint to handle chat messages for the Smart Doctor feature using Gemini AI"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_msg = data.get('message', '').strip()
            
            if not user_msg:
                return JsonResponse({"error": "Message cannot be empty"}, status=400)
                
            user_profile = getattr(request.user, 'userprofile', None)
            user_name = request.user.first_name or request.user.username or "there"
            
            # Build Context String from recent vitals
            context_str = f"You are UrbanPulse Smart Doctor, an empathetic and highly knowledgeable AI medical assistant speaking to a patient named {user_name}. "
            context_str += "You give practical, medically-sound advice based on the symptoms provided, but always remind them you are an AI and they should see a real doctor for severe issues. Keep responses concise and formatted cleanly with bullet points if helpful. "
            
            if user_profile and user_profile.risk_assessments.exists():
                latest_risk = user_profile.risk_assessments.first()
                context_str += f"Current patient context: Age: {user_profile.age}, Respiratory Risk: {latest_risk.respiratory_risk}%, Cardiovascular Risk: {latest_risk.cardiovascular_risk}%. "
            
            # Combine Context and User Prompt
            full_prompt = f"{context_str}\n\nPatient says: '{user_msg}'\n\nProvide your response:"
            
            # Generate Response using Gemini
            try:
                import markdown # type: ignore
                import google.generativeai as genai # type: ignore
                
                # Configure API key
                api_key = os.environ.get("GEMINI_API_KEY", getattr(settings, "GEMINI_API_KEY", "AIzaSyBXiCo59ljvwCVaMnf3RLBbaYVFjSePkJU"))
                genai.configure(api_key=api_key)
                
                model = genai.GenerativeModel('gemini-2.5-flash')
                
                # Need to handle missing API keys gracefully for now
                if not api_key:
                     # Fallback if no key is configured
                     reply_html = "<p><strong>System Note:</strong> Gemini API Key not found. Please set `GEMINI_API_KEY` in your environment variables to enable the AI.</p>"
                else:
                     response = model.generate_content(full_prompt)
                     # Convert Gemini's Markdown output to safe HTML
                     reply_html = markdown.markdown(response.text)
                     
            except ImportError:
                 reply_html = "<p><strong>System Note:</strong> The AI packages were not installed. Please allow the terminal to run `pip install google-generativeai markdown` to chat with the real Gemini AI model!</p>"
            except Exception as e:
                 import traceback
                 print(f"Gemini API Error: {e}")
                 traceback.print_exc()
                 reply_html = f"<p><strong>Developer Debug Error:</strong> {str(e)}</p>"

            return JsonResponse({
                "reply": reply_html,
                "status": "success"
            })
            
        except Exception as e:
            print(f"Chat Error: {e}")
            return JsonResponse({"error": str(e)}, status=500)
            
    return JsonResponse({"error": "Only POST allowed"}, status=405)

@login_required(login_url='/UrbanPulse/login/')
@login_required(login_url='/UrbanPulse/login/')
def get_health_history(request):
    """API endpoint bridging frontend to historical health data over X days"""
    days_str = request.GET.get('days', '7')
    try:
        days = int(days_str)
    except ValueError:
        days = 7
        
            
    labels: list[str] = []
    hr_data: list[int | float] = []
    sleep_data: list[int | float] = []
    table_data: list[dict[str, str]] = []
    
    now = timezone.now()
    start_date = now - timedelta(days=int(days)-1)
    
    # Query actual user data
    user_profile = getattr(request.user, 'userprofile', None)
    metrics_query = []
    if user_profile:
        # Get all metrics in date range ordered specifically
        metrics_query = HealthMetric.objects.filter(
            user_profile=user_profile,
            timestamp__gte=start_date.replace(hour=0, minute=0, second=0)
        ).order_by('timestamp')
        
    # Group by naive date string to find daily averages/latest
    daily_metrics = {}
    for m in metrics_query:
        d_str = m.timestamp.strftime('%Y-%m-%d')
        if d_str not in daily_metrics:
            daily_metrics[d_str] = []
        daily_metrics[d_str].append(m)

    # Defaults in case no data exists at all
    last_known_hr = 72
    last_known_sleep = 7.0
    last_known_spo2 = 98
    last_known_steps = 5000

    # Generate forwards from start_date to today
    for i in range(int(days) - 1, -1, -1):
        target_date = now - timedelta(days=i)
        d_str = target_date.strftime('%Y-%m-%d')
        
        # Format labels appropriately for chart size
        if days <= 7:
            labels.append(target_date.strftime('%a')) # Mon, Tue
        elif days <= 30:
            labels.append(target_date.strftime('%b %d')) # Mar 05
        else:
            if i % 30 == 0:  
                labels.append(target_date.strftime('%b %Y'))
            else:
                labels.append("")
        
        # Calculate daily aggregate or carry forward last known
        mets = daily_metrics.get(d_str, [])
        if mets:
            avg_hr = int(sum(m.heart_rate for m in mets) / len(mets))
            avg_sleep = float(round(sum(m.sleep_hours for m in mets) / len(mets), 1))
            avg_spo2 = int(sum(m.spo2 for m in mets) / len(mets))
            avg_steps = int(sum(m.steps for m in mets) / len(mets))
            
            hr_data.append(avg_hr)
            sleep_data.append(avg_sleep)
            
            # Update last known values for forward-filling empty days later
            last_known_hr = avg_hr
            last_known_sleep = avg_sleep
            last_known_spo2 = avg_spo2
            last_known_steps = avg_steps
            
        else:
            # If no actual log for this day, carry forward the last known valid ones so the chart doesn't break
            hr_data.append(last_known_hr)
            sleep_data.append(last_known_sleep)
            
            avg_hr = last_known_hr
            avg_spo2 = last_known_spo2
            avg_steps = last_known_steps
            avg_sleep = last_known_sleep

        # Add to table only for the most recent 15 days so table doesn't get huge
        if i < 15:
            display_date = "Today" if i == 0 else "Yesterday" if i == 1 else target_date.strftime('%b %d, %Y')
            
            # Use prepend (insert at 0) so the table shows the newest at the top
            item: dict[str, str] = {
                'date': display_date,
                'heart_rate': f"{avg_hr} bpm",
                'spo2': f"{avg_spo2}%",
                'steps': f"{avg_steps:,}",
                'sleep': f"{avg_sleep} hrs"
            }
            table_data.insert(0, item)
    
    return JsonResponse({
        'labels': labels,
        'hr_data': hr_data,
        'sleep_data': sleep_data,
        'table_data': table_data
    })

@login_required(login_url='/UrbanPulse/login/')
def user_settings(request):
    user_name = request.user.first_name or request.user.username
    # Mock settings data
    settings_data = {
        'notifications': True,
        'email_alerts': False,
        'data_sharing': True,
        'theme': 'dark'
    }
    return render(request, 'UrbanPulse/user_settings.html', {'user_name': user_name, 'settings': settings_data})

@csrf_exempt
@login_required(login_url='/UrbanPulse/login/')
def get_aqi_by_city(request):
    """
    API Endpoint to fetch AQI information for a specific city using Gemini AI.
    
    Parameters:
        city (GET/POST): City name to check AQI for
        
    Returns:
        JSON with AQI data, health impacts, and recommendations
    """
    try:
        city = request.GET.get('city') or (json.loads(request.body).get('city') if request.method == 'POST' else None)
        
        if not city:
            return JsonResponse({'error': 'City name required'}, status=400)
        
        # Fetch AQI data from Gemini
        aqi_data = check_aqi_with_gemini(city)
        
        if 'error' in aqi_data:
            return JsonResponse(aqi_data, status=400)
        
        return JsonResponse(aqi_data, status=200)
        
    except Exception as e:
        return JsonResponse({'error': f'Error fetching AQI data: {str(e)}'}, status=500)

@csrf_exempt
@login_required(login_url='/UrbanPulse/login/')
def get_aqi_info(request):
    """
    API Endpoint to get AQI category information and health recommendations.
    
    Parameters:
        aqi_value (GET/POST): Numeric AQI value (0-500)
        
    Returns:
        JSON with AQI category, health description, color code, and recommendations
    """
    try:
        aqi_value = request.GET.get('aqi_value') or (json.loads(request.body).get('aqi_value') if request.method == 'POST' else None)
        
        if aqi_value is None:
            return JsonResponse({'error': 'AQI value required'}, status=400)
        
        try:
            aqi_value = int(aqi_value)
        except ValueError:
            return JsonResponse({'error': 'AQI value must be numeric'}, status=400)
        
        # Get category information
        category_info = get_aqi_category(aqi_value)
        
        return JsonResponse({
            'aqi_value': aqi_value,
            **category_info
        }, status=200)
        
    except Exception as e:
        return JsonResponse({'error': f'Error processing AQI data: {str(e)}'}, status=500)



def user_register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        phone = request.POST.get('phone')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
        else:
            # Create the Django User (using email as username for simplicity)
            user = User.objects.create_user(username=email, email=email, password=password)
            user.first_name = name
            user.save()
            
            # Create the connected UserProfile with extra fields
            UserProfile.objects.create(
                user=user, 
                age=age,
                gender=gender,
                phone_number=phone
            )
            messages.success(request, "Registration successful. Please login.")
            return redirect('UrbanPulse:login')

    return render(request, 'UrbanPulse/register.html')

def user_logout(request):
    logout(request)
    return redirect('UrbanPulse:login')
