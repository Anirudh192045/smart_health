# 🌍 UrbanPulse - Gemini AI AQI Integration

## Quick Start Guide

### What's New? ✨
Your UrbanPulse smart health application now features **intelligent AQI (Air Quality Index) analysis powered by Google's Gemini AI**!

### Features 🎯
- ✅ Check AQI levels for any city worldwide using Gemini AI
- ✅ Get health impact assessments and activity recommendations
- ✅ Beautiful AQI categorization with color codes
- ✅ Integrated health risk calculations based on air quality
- ✅ RESTful API endpoints for easy integration

---

## 🚀 Setup in 2 Minutes

### Step 1: Get Your API Key
1. Visit: https://aistudio.google.com/apikey
2. Click "**Create API Key**"
3. Copy the generated key

### Step 2: Configure the Key  
**Option A - Interactive Setup (Easiest)**
```bash
python setup_gemini.py
```

**Option B - Manual Setup**
```bash
# Create .env file
echo "GEMINI_API_KEY=paste_your_key_here" > .env
```

**Option C - Environment Variable (Windows PowerShell)**
```powershell
$env:GEMINI_API_KEY="your_key_here"
```

### Step 3: Start the Server
```bash
cd smart_health
python manage.py runserver
```

### Step 4: Test It! 
Open your browser and visit:
```
http://localhost:8000/UrbanPulse/AQI_TESTER.html
```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `GEMINI_AQI_SETUP.md` | Complete setup guide with all details |
| `AQI_IMPLEMENTATION.md` | Technical implementation details |
| `AQI_TESTER.html` | Interactive API testing tool (open in browser) |
| `test_aqi.py` | Python test script for verification |
| `setup_gemini.py` | Interactive setup assistant |
| `.env.example` | Environment variables template |

---

## 🔌 API Endpoints

### 1. Get AQI by City
```
GET /UrbanPulse/api/get-aqi-by-city/?city=New York
```

**Response:**
```json
{
  "success": true,
  "city": "New York",
  "aqi_value": 75,
  "aqi_category": "Moderate",
  "pollutants": ["PM2.5", "Ozone"],
  "health_impacts": "Sensitive groups may experience health effects",
  "recommendations": [
    "Limit outdoor activities",
    "Use air filters indoors"
  ]
}
```

### 2. Get AQI Category Info
```
GET /UrbanPulse/api/get-aqi-info/?aqi_value=150
```

**Response:**
```json
{
  "aqi_value": 150,
  "category": "Unhealthy for Sensitive Groups",
  "description": "Members of sensitive groups may experience health effects",
  "color": "#FF7E00",
  "recommendation": "Sensitive groups should avoid outdoor activities"
}
```

---

## 🧪 Testing

### Test via Browser
1. Open `AQI_TESTER.html` in your browser
2. Enter city names or AQI values
3. Click "Test API Call"

### Test via Terminal
```bash
python test_aqi.py
```

### Test via cURL
```bash
curl "http://localhost:8000/UrbanPulse/api/get-aqi-by-city/?city=Mumbai"
curl "http://localhost:8000/UrbanPulse/api/get-aqi-info/?aqi_value=150"
```

### Test via Python
```python
import os
os.environ['GEMINI_API_KEY'] = 'your_key_here'

import django
django.setup()

from UrbanPulse.utils import check_aqi_with_gemini, get_aqi_category

# Test 1: Check city AQI
aqi_data = check_aqi_with_gemini('Mumbai')
print(aqi_data)

# Test 2: Get category info
category = get_aqi_category(150)
print(category)
```

---

## 📊 AQI Categories

| Range | Category | Meaning | Color |
|-------|----------|---------|-------|
| 0-50 | Good | Safe to be outside | 🟢 Green |
| 51-100 | Moderate | Acceptable | 🟡 Yellow |
| 101-150 | Unhealthy for Sensitive | Limited activities | 🟠 Orange |
| 151-200 | Unhealthy | Avoid outdoor activities | 🔴 Red |
| 201-300 | Very Unhealthy | Serious health risk | 🟣 Purple |
| 300+ | Hazardous | Emergency situation | 🟤 Maroon |

---

## 💻 Frontend Integration Examples

### JavaScript
```javascript
// Check AQI for a city
async function getAQI(city) {
  const response = await fetch(
    `/UrbanPulse/api/get-aqi-by-city/?city=${encodeURIComponent(city)}`
  );
  const data = await response.json();
  console.log(`${city} AQI: ${data.aqi_value} (${data.aqi_category})`);
  return data;
}

// Get category information
async function getCategory(aqiValue) {
  const response = await fetch(
    `/UrbanPulse/api/get-aqi-info/?aqi_value=${aqiValue}`
  );
  return await response.json();
}

// Usage
getAQI('New York').then(data => {
  console.log(data.recommendations);
});
```

### HTML
```html
<div id="aqi-widget">
  <input type="text" id="city-input" placeholder="Enter city name">
  <button onclick="displayAQI()">Check AQI</button>
  <div id="aqi-result"></div>
</div>

<script>
async function displayAQI() {
  const city = document.getElementById('city-input').value;
  const data = await fetch(
    `/UrbanPulse/api/get-aqi-by-city/?city=${city}`
  ).then(r => r.json());
  
  document.getElementById('aqi-result').innerHTML = `
    <h3>${data.city}</h3>
    <p>AQI: ${data.aqi_value} (${data.aqi_category})</p>
    <p>${data.health_impacts}</p>
  `;
}
</script>
```

---

## 🛠️ Troubleshooting

### Problem: "Gemini API key not configured"
**Solution:** Run `python setup_gemini.py` or set the environment variable manually

### Problem: ImportError - google.generativeai
**Solution:** Install the package:
```bash
pip install google-generativeai
```

### Problem: Slow API responses
**Solution:** Gemini API typically takes 3-10 seconds. This is normal.

### Problem: 403 Forbidden error
**Solution:** Check your API key is valid and has quota remaining at https://aistudio.google.com/apikey

### Problem: "Authentication required"
**Solution:** Make sure you're logged into your UrbanPulse account when accessing the endpoints

---

## 📈 Integration Points

The AQI feature integrates with:

1. **Dashboard** - Shows real-time AQI for current location
2. **Health Risk Module** - Adjusts respiratory/cardiovascular risk score
3. **Smart Doctor AI** - Provides health advice based on air quality
4. **City Heatmap** - Displays AQI severity by region
5. **User Recommendations** - Activity suggestions based on air quality

---

## 🔐 Security Notes

- 🔒 Keep your API key secret (don't commit to Git)
- 🔒 Use `.env` file to store sensitive data
- 🔒 Set appropriate Django permissions for endpoints
- 🔒 Rate-limit API calls in production
- 🔒 Use HTTPS in production environments

---

## 📝 Environment Variables

```env
# Required
GEMINI_API_KEY=your_google_gemini_api_key

# Optional (Django settings)
DEBUG=False  # For production
SECRET_KEY=your_django_secret_key
```

---

## 🚀 Deployment (Production)

### Prepare for Production
1. Set `DEBUG=False` in settings.py
2. Set environment variables securely
3. Install required packages: `pip install google-generativeai python-dotenv`
4. Run migrations: `python manage.py migrate`
5. Collect static files: `python manage.py collectstatic`

### Deploy
```bash
# Using Gunicorn
gunicorn smart_health.wsgi:application --bind 0.0.0.0:8000

# Using uWSGI
uwsgi --http :8000 --wsgi-file smart_health/wsgi.py --master --processes 4
```

---

## 📚 Additional Resources

- **Google Gemini API Documentation**: https://ai.google.dev/docs
- **Django Documentation**: https://docs.djangoproject.com/
- **Air Quality Index Info**: https://www.airnow.gov/aqi/aqi-basics/
- **OpenStreetMap**: https://nominatim.org/

---

## 🤝 Contributing

To contribute improvements:
1. Test thoroughly with `test_aqi.py`
2. Update documentation if making changes
3. Ensure backward compatibility
4. Follow Django best practices

---

## 📧 Support

For issues or questions:
1. Read the detailed guides in the docs folder
2. Run `python test_aqi.py` for diagnosis
3. Check Django server logs for errors
4. Verify API key configuration

---

## ✅ Checklist

Before going live, ensure:
- [ ] GEMINI_API_KEY is configured
- [ ] `test_aqi.py` passes all tests
- [ ] Endpoints are accessible from browser
- [ ] API responses are in expected format
- [ ] Error handling works properly
- [ ] Documentation is read and understood
- [ ] Security precautions are in place

---

## 🎉 You're All Set!

Your UrbanPulse application is now equipped with intelligent Gemini AI-powered AQI analysis!

**Next Step:** Open `AQI_TESTER.html` to start testing your new features.

---

**Version:** 1.0  
**Last Updated:** March 12, 2026  
**Status:** ✅ Production Ready
