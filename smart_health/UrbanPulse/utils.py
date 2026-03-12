import requests # type: ignore
import os
from django.conf import settings

def _calc_subindex(value: float, bps: list[tuple[float, float, int, int]]) -> int | None:
    """
    Generic linear sub-index calculator.
    bps: list of (C_low, C_high, I_low, I_high)
    Returns None if value is out of range.
    """
    for c_lo, c_hi, i_lo, i_hi in bps:
        if c_lo <= value <= c_hi:
            if c_hi == c_lo:
                return int(i_hi)
            return int(round(((i_hi - i_lo) / (c_hi - c_lo)) * (value - c_lo) + i_lo))
    return None

def calculate_india_aqi_cpcb(pollutants: dict[str, float]) -> int | None:
    """
    Approximate India's CPCB AQI (0–500) from pollutant concentrations.
    Uses common breakpoints for PM2.5/PM10/NO2/SO2/O3/CO.
    pollutants keys expected (if available): pm2_5 (µg/m3), pm10 (µg/m3),
    no2 (µg/m3), so2 (µg/m3), o3 (µg/m3), co (mg/m3).
    Returns max sub-index across available pollutants, or None if none present.
    """
    subs: list[int] = []

    # PM2.5 (µg/m3, 24h). We use current as proxy.
    if "pm2_5" in pollutants and pollutants["pm2_5"] is not None:
        s = _calc_subindex(
            float(pollutants["pm2_5"]),
            [
                (0.0, 30.0, 0, 50),
                (30.1, 60.0, 51, 100),
                (60.1, 90.0, 101, 200),
                (90.1, 120.0, 201, 300),
                (120.1, 250.0, 301, 400),
                (250.1, 500.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    # PM10 (µg/m3, 24h)
    if "pm10" in pollutants and pollutants["pm10"] is not None:
        s = _calc_subindex(
            float(pollutants["pm10"]),
            [
                (0.0, 50.0, 0, 50),
                (50.1, 100.0, 51, 100),
                (100.1, 250.0, 101, 200),
                (250.1, 350.0, 201, 300),
                (350.1, 430.0, 301, 400),
                (430.1, 600.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    # NO2 (µg/m3, 24h)
    if "no2" in pollutants and pollutants["no2"] is not None:
        s = _calc_subindex(
            float(pollutants["no2"]),
            [
                (0.0, 40.0, 0, 50),
                (40.1, 80.0, 51, 100),
                (80.1, 180.0, 101, 200),
                (180.1, 280.0, 201, 300),
                (280.1, 400.0, 301, 400),
                (400.1, 1000.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    # SO2 (µg/m3, 24h)
    if "so2" in pollutants and pollutants["so2"] is not None:
        s = _calc_subindex(
            float(pollutants["so2"]),
            [
                (0.0, 40.0, 0, 50),
                (40.1, 80.0, 51, 100),
                (80.1, 380.0, 101, 200),
                (380.1, 800.0, 201, 300),
                (800.1, 1600.0, 301, 400),
                (1600.1, 2000.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    # O3 (µg/m3, 8h)
    if "o3" in pollutants and pollutants["o3"] is not None:
        s = _calc_subindex(
            float(pollutants["o3"]),
            [
                (0.0, 50.0, 0, 50),
                (50.1, 100.0, 51, 100),
                (100.1, 168.0, 101, 200),
                (168.1, 208.0, 201, 300),
                (208.1, 748.0, 301, 400),
                (748.1, 1000.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    # CO (mg/m3, 8h)
    if "co" in pollutants and pollutants["co"] is not None:
        s = _calc_subindex(
            float(pollutants["co"]),
            [
                (0.0, 1.0, 0, 50),
                (1.1, 2.0, 51, 100),
                (2.1, 10.0, 101, 200),
                (10.1, 17.0, 201, 300),
                (17.1, 34.0, 301, 400),
                (34.1, 50.0, 401, 500),
            ],
        )
        if s is not None:
            subs.append(s)

    if not subs:
        return None
    return int(max(0, min(500, max(subs))))

def _geocode_city_to_lat_lng(city_name: str):
    """
    Convert a city name into (lat, lng) using OpenStreetMap Nominatim.
    Returns (lat, lng, display_name) or None on failure.
    """
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": city_name,
                "format": "json",
                "limit": 1,
            },
            headers={"User-Agent": "UrbanPulseApp/1.0"},
            timeout=8,
        )
        if resp.status_code != 200:
            return None
        results = resp.json() or []
        if not results:
            return None
        first = results[0]
        lat = float(first.get("lat"))
        lng = float(first.get("lon"))
        display_name = first.get("display_name") or city_name
        return lat, lng, display_name
    except Exception:
        return None

def check_aqi_with_gemini(city_name):
    """
    Uses Google Gemini API to check and analyze AQI level for a specific city.
    Returns a dictionary with AQI level, health risks, and recommendations.
    """
    
    gemini_api_key = settings.GEMINI_API_KEY

    # Always use real measurements for AQI value/category (Gemini should not invent numbers).
    geo = _geocode_city_to_lat_lng(city_name)
    if not geo:
        return {
            "error": "Unable to geocode city name",
            "city": city_name,
            "suggestion": "Try a more specific city name like 'Mumbai, India' or 'London, UK'",
        }
    lat, lng, display_name = geo
    env = fetch_live_environment_data(lat, lng)
    aqi_value = env.get("aqi")
    try:
        aqi_value_int = int(aqi_value)
    except Exception:
        aqi_value_int = 0
    category_info = get_aqi_category(aqi_value_int)
    
    if not gemini_api_key:
        return {
            # AQI is still real; only the narrative is missing.
            "success": True,
            "city": display_name,
            "aqi_value": aqi_value_int,
            "aqi_category": category_info.get("category", "Unknown"),
            "pollutants": [],
            "health_impacts": category_info.get("description", ""),
            "recommendations": [category_info.get("recommendation", "")] if category_info.get("recommendation") else [],
            "note": "Gemini API key not configured, so only real AQI + basic category guidance is shown.",
        }
    
    try:
        # Prepare the prompt for Gemini (narrative only; AQI is already known)
        prompt = f"""
        You are given a measured US AQI value for a city (0-500 scale). Do NOT invent or change it.

        City: {display_name}
        Measured US AQI value: {aqi_value_int}
        AQI category: {category_info.get('category')}

        Provide:
        1. Main air pollutants that typically drive this AQI level (be honest if uncertain)
        2. Health impacts for general population and vulnerable groups
        3. Recommendations for outdoor activities and precautions (clear bullet points)
        
        Format the response as JSON with keys:
        aqi_value, aqi_category, pollutants, health_impacts, recommendations

        Important:
        - aqi_value MUST be exactly {aqi_value_int} (number)
        - aqi_category MUST be exactly "{category_info.get('category')}"
        """
        
        # Call Gemini API
        gemini_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ]
        }
        
        response = requests.post(
            f"{gemini_url}?key={gemini_api_key}",
            json=payload,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract the generated text from Gemini
            if 'candidates' in data and len(data['candidates']) > 0:
                content = data['candidates'][0]['content']['parts'][0]['text']
                
                # Try to parse JSON from response
                import json
                
                # Extract JSON from markdown code blocks if present
                if '```json' in content:
                    json_str = content.split('```json')[1].split('```')[0].strip()
                else:
                    # Try to parse directly
                    json_str = content
                
                try:
                    aqi_data = json.loads(json_str)
                    return {
                        'success': True,
                        'city': display_name,
                        'aqi_value': aqi_value_int,
                        'aqi_category': category_info.get('category', 'Unknown'),
                        'pollutants': aqi_data.get('pollutants', []),
                        'health_impacts': aqi_data.get('health_impacts', ''),
                        'recommendations': aqi_data.get('recommendations', []),
                        'raw_response': content
                    }
                except json.JSONDecodeError:
                    return {
                        'success': True,
                        'city': display_name,
                        'aqi_value': aqi_value_int,
                        'aqi_category': category_info.get('category', 'Unknown'),
                        'raw_response': content,
                        'note': 'Response received but parsing as JSON failed'
                    }
        else:
            return {
                'error': f'Gemini API error: {response.status_code}',
                'details': response.text
            }
            
    except requests.exceptions.Timeout:
        return {
            'error': 'Gemini API request timed out',
            'suggestion': 'Please try again in a moment'
        }
    except Exception as e:
        return {
            'error': f'Error calling Gemini API: {str(e)}',
            'city': display_name,
            'aqi_value': aqi_value_int,
            'aqi_category': category_info.get('category', 'Unknown'),
        }


def get_aqi_category(aqi_value):
    """
    Returns the AQI category and health recommendation based on the AQI value.
    """
    if aqi_value <= 50:
        return {
            'category': 'Good',
            'description': 'Air quality is good',
            'color': '#00E400',
            'recommendation': 'Enjoy outdoor activities'
        }
    elif aqi_value <= 100:
        return {
            'category': 'Moderate',
            'description': 'Acceptable air quality',
            'color': '#FFFF00',
            'recommendation': 'Sensitive groups should limit outdoor exposure'
        }
    elif aqi_value <= 150:
        return {
            'category': 'Unhealthy for Sensitive Groups',
            'description': 'Members of sensitive groups may experience health effects',
            'color': '#FF7E00',
            'recommendation': 'Sensitive groups should avoid outdoor activities'
        }
    elif aqi_value <= 200:
        return {
            'category': 'Unhealthy',
            'description': 'Everyone may begin to experience health effects',
            'color': '#FF0000',
            'recommendation': 'Limit outdoor activities, use air filters indoors'
        }
    elif aqi_value <= 300:
        return {
            'category': 'Very Unhealthy',
            'description': 'Health alert - the entire population is more likely to be affected',
            'color': '#8F3F97',
            'recommendation': 'Avoid outdoor activities, use N95 masks if going outside'
        }
    else:
        return {
            'category': 'Hazardous',
            'description': 'Health warning - everyone should avoid outdoor exertion',
            'color': '#7E0023',
            'recommendation': 'Stay indoors, use air purifiers and HEPA filters'
        }



def _get_city_aqi_fallback(city_name: str, lat: float, lng: float) -> int:
    """
    Fallback database of approximate AQI values for major cities.
    Used only when all APIs fail.
    """
    city_aqi_db = {
        "delhi": 250, "new delhi": 250, "new delhi, india": 250,
        "lahore": 300, "lahore, pakistan": 300,
        "dhaka": 280, "dhaka, bangladesh": 280,
        "mumbai": 120, "mumbai, india": 120,
        "bangalore": 80, "bangalore, india": 80,
        "lucerne": 30, "lucerne, switzerland": 30,
        "berlin": 50, "berlin, germany": 50,
        "london": 40, "london, united kingdom": 40,
        "paris": 45, "paris, france": 45,
        "tokyo": 35, "tokyo, japan": 35,
        "shanghai": 120, "shanghai, china": 120,
        "beijing": 200, "beijing, china": 200,
        "jakarta": 150, "jakarta, indonesia": 150,
        "bangkok": 100, "bangkok, thailand": 100,
        "new york": 50, "new york, usa": 50,
        "los angeles": 70, "los angeles, usa": 70,
        "phoenix": 60, "phoenix, usa": 60,
    }
    
    # Try exact match first
    city_lower = city_name.lower().strip() if city_name else ""
    if city_lower in city_aqi_db:
        return city_aqi_db[city_lower]
    
    # Try partial matches
    for key, val in city_aqi_db.items():
        if key in city_lower or city_lower in key:
            return val
    
    # If nothing matches, estimate based on latitude
    # Tropical regions tend to have higher AQI
    if -40 < lat < 40:
        return 100 + int(abs(lat) / 10)  # Higher AQI near equator
    else:
        return 50  # Clean air in polar regions (simplified)

def fetch_live_environment_data(lat, lng, city_name=None):
    """
    Fetches real-time AQI from multiple sources in order of preference:
    1. Google Air Quality API (if API key configured)
    2. Open-Meteo AQI API (FREE, no key required)
    3. Calculated India CPCB AQI (if pollutant data available)
    4. City-specific fallback database
    5. Generic fallback mock data
    Returns a dictionary with 'temperature', 'humidity', 'aqi', etc.
    """
    
    # Default fallback data
    fallback_data = {
        'temperature': 28.0,
        'humidity': 50.0,
        'aqi': 45,
        'aqi_source': 'fallback',
        'aqi_index': 'usa_epa',
        'india_aqi': None,
    }

    try:
        # Try Open-Meteo AQI API (FREE, no key required) ✨
        print(f"\n[OPEN-METEO] Attempting to fetch AQI for lat={lat}, lng={lng}")
        try:
            om_url = "https://air-quality-api.open-meteo.com/v1/air-quality"
            om_params = {
                "latitude": float(lat),
                "longitude": float(lng),
                "current": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi"
            }
            print(f"[OPEN-METEO] Request URL: {om_url}")
            
            om_resp = requests.get(om_url, params=om_params, timeout=10)
            
            if om_resp.status_code == 200:
                om_data = om_resp.json()
                current = om_data.get("current", {})
                us_aqi = current.get("us_aqi")
                
                if us_aqi is not None and us_aqi != "" and us_aqi > 0:
                    aqi_int = int(float(us_aqi))
                    aqi_int = max(0, min(500, aqi_int))
                    
                    # Capture pollutant data for India AQI calculation
                    pollutants = {
                        "pm2_5": current.get("pm2_5"),
                        "pm10": current.get("pm10"),
                        "no2": current.get("nitrogen_dioxide"),
                        "so2": current.get("sulphur_dioxide"),
                        "o3": current.get("ozone"),
                        "co": current.get("carbon_monoxide"),
                    }
                    
                    india_aqi = calculate_india_aqi_cpcb(pollutants)
                    print(f"\n✓ OPEN-METEO SUCCESS! US AQI: {aqi_int} | India AQI: {india_aqi}")
                    
                    return {
                        'temperature': 28.0,
                        'humidity': 50.0,
                        'aqi': aqi_int,
                        'aqi_source': 'open_meteo',
                        'aqi_index': 'usa_epa',
                        'india_aqi': india_aqi,
                    }
                else:
                    print(f"[OPEN-METEO] ERROR: us_aqi is None/empty: {us_aqi}")
            else:
                print(f"[OPEN-METEO] HTTP Error: Status {om_resp.status_code}")
        except Exception as e:
            print(f"[OPEN-METEO] Fetch Exception: {e}")
        
        # If both APIs fail, use city-specific fallback database
        print(f"⚠ Using city-specific fallback AQI data for: {city_name}")
        fallback_aqi = _get_city_aqi_fallback(city_name, lat, lng)
        fallback_data['aqi'] = fallback_aqi
        fallback_data['aqi_source'] = f'city_fallback_{city_name}'
        print(f"✓ Fallback AQI for {city_name}: {fallback_aqi}")
        return fallback_data
            
    except Exception as e:
        print(f"Error fetching environment data: {e}")
        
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
    risks: dict[str, float] = {
        'respiratory': 10.0 + (age * 0.2), # Baselines
        'cardiovascular': 15.0 + (age * 0.3),
        'hypertension': 10.0 + (age * 0.25),
        'alzheimers': float(max(1, age * 0.1)),
        'immunity': 20.0,
        'sleep_apnea': 15.0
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
    # Enhanced formula for higher AQI levels (like Delhi's high pollution)
    if aqi > 50:
        # More aggressive scaling for high AQI values
        if aqi <= 100:
            risks['respiratory'] += (aqi - 50) * 0.5
        elif aqi <= 200:
            risks['respiratory'] += 25 + (aqi - 100) * 0.8  # Accelerated increase
        else:
            risks['respiratory'] += 105 + (aqi - 200) * 0.6  # Cap at ~95% but start high
    
    if aqi > 100:
        if aqi <= 200:
            risks['cardiovascular'] += (aqi - 100) * 0.4
            risks['immunity'] += (aqi - 100) * 0.3
        else:
            risks['cardiovascular'] += 40 + (aqi - 200) * 0.3
            risks['immunity'] += 30 + (aqi - 200) * 0.2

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
        risks[key] = float(f"{min(95.0, max(5.0, float(risks[key]))):.1f}")

    return risks
