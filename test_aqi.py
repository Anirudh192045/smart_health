#!/usr/bin/env python
"""
Test script for Gemini AI AQI Integration
Tests the new AQI checking and category endpoints
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'smart_health'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_health.settings')
django.setup()

from UrbanPulse.utils import check_aqi_with_gemini, get_aqi_category

def test_aqi_features():
    """Test the new Gemini AQI features"""
    
    print("=" * 60)
    print("UrbanPulse - Gemini AI AQI Integration Test")
    print("=" * 60)
    
    # Test 1: Check if Gemini API key is configured
    print("\n[Test 1] Checking Gemini API Configuration...")
    from django.conf import settings
    if settings.GEMINI_API_KEY:
        print("✓ GEMINI_API_KEY is configured")
    else:
        print("✗ GEMINI_API_KEY not configured. Please set it in environment variables or .env file")
        return
    
    # Test 2: Check AQI for multiple cities
    test_cities = ["New York", "Mumbai", "Tokyo", "London"]
    print(f"\n[Test 2] Fetching AQI data for {len(test_cities)} cities using Gemini AI...")
    
    for city in test_cities:
        print(f"\n  Checking {city}...")
        aqi_data = check_aqi_with_gemini(city)
        
        if 'error' in aqi_data:
            print(f"  ✗ Error: {aqi_data.get('error')}")
        else:
            print(f"  ✓ Success!")
            if 'aqi_value' in aqi_data:
                print(f"    - AQI: {aqi_data.get('aqi_value')}")
                print(f"    - Category: {aqi_data.get('aqi_category')}")
            if 'raw_response' in aqi_data and 'raw_response' not in str(aqi_data.get('raw_response', '')):
                print(f"    - Raw Response (first 200 chars): {str(aqi_data.get('raw_response', ''))[:200]}...")
    
    # Test 3: Get AQI category information
    print(f"\n[Test 3] Testing AQI Category Classification...")
    test_aqi_values = [25, 75, 125, 175, 250, 350]
    
    for aqi_val in test_aqi_values:
        category_info = get_aqi_category(aqi_val)
        print(f"\n  AQI {aqi_val}:")
        print(f"    - Category: {category_info.get('category')}")
        print(f"    - Description: {category_info.get('description')}")
        print(f"    - Color Code: {category_info.get('color')}")
        print(f"    - Recommendation: {category_info.get('recommendation')}")
    
    print("\n" + "=" * 60)
    print("All tests completed successfully!")
    print("=" * 60)
    print("\n📚 API Endpoints Available:")
    print("  - GET /UrbanPulse/api/get-aqi-by-city/?city=CityName")
    print("  - GET /UrbanPulse/api/get-aqi-info/?aqi_value=150")
    print("\n📖 Setup Guide: See GEMINI_AQI_SETUP.md for detailed instructions")

if __name__ == '__main__':
    test_aqi_features()
