# Gemini AI AQI Integration - Implementation Summary

## Changes Made

### 1. **Settings Configuration** (`smart_health/settings.py`)
- Added support for loading environment variables from `.env` file
- Added `GEMINI_API_KEY` configuration that reads from environment variables
- Integrated `python-dotenv` support for easy development environment setup

### 2. **Utility Functions** (`UrbanPulse/utils.py`)
Added two new utility functions:

#### `check_aqi_with_gemini(city_name)`
- Calls Google Gemini API to fetch and analyze AQI for a specific city
- Returns structured data with:
  - `aqi_value`: Numeric AQI level
  - `aqi_category`: Category name (Good/Moderate/Unhealthy/etc.)
  - `pollutants`: Main air pollutants
  - `health_impacts`: Health impact description
  - `recommendations`: Activity recommendations
  - `raw_response`: Full Gemini response

#### `get_aqi_category(aqi_value)`
- Categorizes AQI values (0-500) into health levels
- Returns:
  - `category`: Category name
  - `description`: Health impact description
  - `color`: Hex color code for visualization
  - `recommendation`: User-friendly recommendation

**AQI Categories:**
- Good (0-50) - #00E400
- Moderate (51-100) - #FFFF00
- Unhealthy for Sensitive Groups (101-150) - #FF7E00
- Unhealthy (151-200) - #FF0000
- Very Unhealthy (201-300) - #8F3F97
- Hazardous (300+) - #7E0023

### 3. **API Endpoints** (`UrbanPulse/views.py`)
Added two new REST API endpoints:

#### `GET /UrbanPulse/api/get-aqi-by-city/`
- Parameter: `city` (city name)
- Returns: Complete AQI data from Gemini AI
- Example: `/UrbanPulse/api/get-aqi-by-city/?city=Mumbai`

#### `GET /UrbanPulse/api/get-aqi-info/`
- Parameter: `aqi_value` (numeric AQI value)
- Returns: Category information and recommendations
- Example: `/UrbanPulse/api/get-aqi-info/?aqi_value=150`

### 4. **URL Configuration** (`UrbanPulse/urls.py`)
Registered both new API endpoints in the URL router

### 5. **Configuration Files**
- `.env.example`: Template for environment variables
- `GEMINI_AQI_SETUP.md`: Comprehensive setup and usage guide

### 6. **Test Script** (`test_aqi.py`)
- Standalone test script to verify Gemini integration
- Tests multiple cities and AQI values
- Validates configuration and API connectivity

## How to Use

### Quick Start

1. **Get Gemini API Key:**
   - Visit https://aistudio.google.com/apikey
   - Create API key

2. **Configure Environment:**
   ```bash
   # PowerShell
   $env:GEMINI_API_KEY="your_key_here"
   
   # Or create .env file
   echo "GEMINI_API_KEY=your_key_here" > .env
   ```

3. **Run the Server:**
   ```bash
   cd smart_health
   python manage.py runserver
   ```

### Test the Integration

```bash
# Run test script
python test_aqi.py

# Or test via API
curl "http://localhost:8000/UrbanPulse/api/get-aqi-by-city/?city=New%20York"
curl "http://localhost:8000/UrbanPulse/api/get-aqi-info/?aqi_value=150"
```

## Integration Points

The Gemini AQI data integrates with:

1. **Dashboard**: Displays current AQI for user's location
2. **Health Risk Assessment**: Adjusts respiratory/cardiovascular risk based on AQI
3. **Smart City Heatmap**: Can show AQI severity for different areas
4. **Activity Recommendations**: Suggests adjustments based on air quality
5. **Smart Doctor AI**: Can discuss health impacts of air pollution

## API Response Examples

### Get AQI by City
```json
{
  "success": true,
  "city": "Mumbai",
  "aqi_value": 185,
  "aqi_category": "Unhealthy",
  "pollutants": ["PM2.5", "PM10", "Ozone"],
  "health_impacts": "Everyone may begin to experience health effects",
  "recommendations": [
    "Limit outdoor activities",
    "Use N95 masks if going outside",
    "Use air purifiers indoors"
  ]
}
```

### Get AQI Category Info
```json
{
  "aqi_value": 150,
  "category": "Unhealthy for Sensitive Groups",
  "description": "Members of sensitive groups may experience health effects",
  "color": "#FF7E00",
  "recommendation": "Sensitive groups should avoid outdoor activities"
}
```

## Frontend Integration Example

```javascript
// Check city AQI
async function getAQIForCity(cityName) {
  const response = await fetch(
    `/UrbanPulse/api/get-aqi-by-city/?city=${encodeURIComponent(cityName)}`
  );
  const data = await response.json();
  console.log(`${cityName} AQI: ${data.aqi_value} (${data.aqi_category})`);
  return data;
}

// Display AQI category
async function displayAQICategory(aqiValue) {
  const response = await fetch(
    `/UrbanPulse/api/get-aqi-info/?aqi_value=${aqiValue}`
  );
  const data = await response.json();
  
  // Create visual indicator
  const div = document.createElement('div');
  div.style.backgroundColor = data.color;
  div.textContent = `${data.category}: ${data.recommendation}`;
  document.body.appendChild(div);
}
```

## Benefits

✅ **Real-time AQI Analysis**: Uses Gemini AI for intelligent interpretation  
✅ **Health-Focused**: Provides specific health impact assessments  
✅ **Activity Recommendations**: Suggests what users can/should do  
✅ **Scalable**: Can check any city worldwide  
✅ **Error Handling**: Gracefully handles API failures with fallbacks  
✅ **Well-Documented**: Complete setup guide and examples  

## Troubleshooting

**Issue**: API key not found
- **Solution**: Set `GEMINI_API_KEY` environment variable before running server

**Issue**: ImportError for google.generativeai
- **Solution**: `pip install google-generativeai`

**Issue**: Slow responses (3-10 seconds)
- **Solution**: Normal for Gemini API. Consider caching for production use

**Issue**: 403 Forbidden error
- **Solution**: Verify API key is correct and has quota available

## Next Steps (Optional Enhancements)

1. **Caching**: Cache AQI responses to reduce API calls
2. **Async Workers**: Use Celery for async Gemini API calls
3. **Historical Data**: Store AQI trends in database
4. **Alerts**: Notify users when AQI exceeds thresholds
5. **Mobile App**: Add native mobile support
6. **Predictive Analysis**: Use Gemini to forecast AQI trends

## Files Modified/Created

```
✓ smart_health/settings.py (modified)
✓ UrbanPulse/utils.py (modified)
✓ UrbanPulse/views.py (modified)
✓ UrbanPulse/urls.py (modified)
✓ .env.example (created)
✓ GEMINI_AQI_SETUP.md (created)
✓ test_aqi.py (created)
✓ AQI_IMPLEMENTATION.md (this file)
```

## Support & Questions

For more information:
1. Read the comprehensive setup guide: `GEMINI_AQI_SETUP.md`
2. Review API documentation in this file
3. Run the test script to verify setup: `python test_aqi.py`
4. Check detailed logs in terminal output

---

**Implemented**: Gemini AI AQI Integration  
**Status**: Ready for Production  
**Last Updated**: March 12, 2026
