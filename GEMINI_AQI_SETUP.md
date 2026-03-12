# UrbanPulse - Gemini AI AQI Integration Setup Guide

## Overview
This project now integrates Google's **Gemini AI** to provide intelligent Air Quality Index (AQI) analysis for cities. The system can:

- ✅ Check AQI levels for any city using Gemini AI
- ✅ Provide health impact assessments based on AQI values
- ✅ Give activity recommendations based on air quality
- ✅ Categorize air quality (Good/Moderate/Unhealthy/etc.)

## Setup Instructions

### 1. Get a Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated API key

### 2. Configure Environment Variables

#### Option A: Using .env file (Recommended for development)

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit the `.env` file and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

3. Load environment variables before running the server:
   ```bash
   # On Windows PowerShell
   $env:GEMINI_API_KEY="your_api_key_here"
   
   # On macOS/Linux
   export GEMINI_API_KEY="your_api_key_here"
   ```

#### Option B: Direct Environment Variable (Production)

```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"
python manage.py runserver

# macOS/Linux
GEMINI_API_KEY="your_api_key_here" python manage.py runserver
```

### 3. Install Required Python Package (if not already installed)

```bash
pip install google-generativeai
```

## API Endpoints

### Check AQI for a City

**Endpoint:** `/UrbanPulse/api/get-aqi-by-city/`
**Method:** GET or POST
**Parameters:**
- `city` (required): City name (e.g., "New York", "London", "Mumbai")

**Example Request:**
```javascript
fetch('/UrbanPulse/api/get-aqi-by-city/?city=New York')
  .then(response => response.json())
  .then(data => console.log(data));
```

**Example Response:**
```json
{
  "success": true,
  "city": "New York",
  "aqi_value": 65,
  "aqi_category": "Moderate",
  "pollutants": ["PM2.5", "Ozone"],
  "health_impacts": "Sensitive groups may experience health effects",
  "recommendations": [
    "Limit outdoor activities",
    "Use air purifiers indoors",
    "Keep windows closed"
  ]
}
```

### Get AQI Category Info

**Endpoint:** `/UrbanPulse/api/get-aqi-info/`
**Method:** GET or POST
**Parameters:**
- `aqi_value` (required): Numeric AQI value (0-500)

**Example Request:**
```javascript
fetch('/UrbanPulse/api/get-aqi-info/?aqi_value=150')
  .then(response => response.json())
  .then(data => console.log(data));
```

**Example Response:**
```json
{
  "aqi_value": 150,
  "category": "Unhealthy for Sensitive Groups",
  "description": "Members of sensitive groups may experience health effects",
  "color": "#FF7E00",
  "recommendation": "Sensitive groups should avoid outdoor activities"
}
```

## AQI Categories

| AQI Range | Category | Health Level | Recommendation |
|-----------|----------|--------------|---|
| 0-50 | Good | Safe | Enjoy outdoor activities |
| 51-100 | Moderate | Acceptable | Sensitive groups should limit exposure |
| 101-150 | Unhealthy for Sensitive Groups | Compromised | Avoid outdoor activities (sensitive groups) |
| 151-200 | Unhealthy | Concerning | Limit outdoor activities |
| 201-300 | Very Unhealthy | Severe | Stay indoors with filters |
| 300+ | Hazardous | Emergency | Avoid all outdoor exposure |

## Integration Examples

### JavaScript/Frontend

```javascript
// Check AQI for a city
async function checkCityAQI(cityName) {
  try {
    const response = await fetch(`/UrbanPulse/api/get-aqi-by-city/?city=${cityName}`);
    const data = await response.json();
    
    if (data.success) {
      console.log(`${cityName} AQI: ${data.aqi_value} (${data.aqi_category})`);
      console.log('Health Impacts:', data.health_impacts);
      console.log('Recommendations:', data.recommendations);
    } else {
      console.error('Error:', data.error);
    }
  } catch (error) {
    console.error('Request failed:', error);
  }
}

// Get category info
async function getAQICategory(aqiValue) {
  const response = await fetch(`/UrbanPulse/api/get-aqi-info/?aqi_value=${aqiValue}`);
  const data = await response.json();
  return data;
}

// Usage
checkCityAQI('Mumbai');
getAQICategory(120).then(info => {
  console.log(`AQI ${info.aqi_value} is ${info.category}`);
  console.log(`Color: ${info.color}`);
  console.log(`Recommendation: ${info.recommendation}`);
});
```

### Python/Backend

```python
from UrbanPulse.utils import check_aqi_with_gemini, get_aqi_category

# Check AQI using Gemini
aqi_data = check_aqi_with_gemini('New York')
print(aqi_data)

# Get category information
category_info = get_aqi_category(150)
print(f"Category: {category_info['category']}")
print(f"Recommendation: {category_info['recommendation']}")
```

## Troubleshooting

### Issue: "Gemini API key not configured"
**Solution:** Make sure you've set the `GEMINI_API_KEY` environment variable and it's loaded before starting the server.

### Issue: "ImportError: No module named 'google.generativeai'"
**Solution:** Install the package:
```bash
pip install google-generativeai
```

### Issue: "API Error 403"
**Solution:** Verify your API key is correct and active in the Google AI Studio dashboard.

### Issue: Slow responses
**Solution:** Gemini API calls can take 3-10 seconds. Consider implementing caching or async requests on the frontend.

## Health Features Integration

The AQI data automatically integrates with:

- **Dashboard:** Shows current city AQI
- **Health Risk Assessment:** Adjusts cardiovascular and respiratory risk based on AQI
- **Activity Recommendations:** Suggests adjustments based on air quality
- **Smart Doctor AI:** Can discuss health impacts of air pollution

## Notes

- The Gemini API is called synchronously; for high-traffic applications, consider async workers (Celery)
- API responses are not cached by default; implement caching for frequently checked cities
- Free tier of Gemini API has rate limits (~100 requests/minute)
- Always show disclaimers that AI recommendations are not medical advice

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Django logs for detailed error messages
3. Verify API key validity in Google AI Studio
4. Check internet connectivity for API calls
