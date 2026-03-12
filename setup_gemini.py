#!/usr/bin/env python
"""
Quick Setup Script for Gemini API Configuration
Helps users set up their Gemini API key for AQI feature
"""

import os
import sys
import platform

def setup_gemini_api():
    """Interactive setup for Gemini API"""
    
    print("\n" + "=" * 60)
    print("🔧 UrbanPulse - Gemini AI AQI Setup Assistant")
    print("=" * 60)
    
    print("\n📋 This script will help you configure the Gemini API key")
    print("   for the AQI (Air Quality Index) feature.\n")
    
    # Step 1: Get API Key
    print("Step 1️⃣  Get Your Gemini API Key")
    print("-" * 60)
    print("1. Go to: https://aistudio.google.com/apikey")
    print("2. Click 'Create API Key'")
    print("3. Copy the generated API key")
    print("4. Paste it below\n")
    
    api_key = input("Enter your Gemini API Key: ").strip()
    
    if not api_key:
        print("❌ API key cannot be empty. Exiting setup.")
        return False
    
    # Step 2: Choose configuration method
    print("\n\nStep 2️⃣  Choose Configuration Method")
    print("-" * 60)
    print("1. Create .env file (Recommended for development)")
    print("2. Set environment variable (For this session only)")
    print("3. Both")
    
    choice = input("Choose option (1/2/3): ").strip()
    
    success = False
    
    if choice in ['1', '3']:
        # Create .env file
        print("\n📝 Creating .env file...")
        try:
            env_content = f"# Gemini API Configuration\n# Get your API key from: https://aistudio.google.com/apikey\n\nGEMINI_API_KEY={api_key}\n"
            with open('.env', 'w') as f:
                f.write(env_content)
            print("✅ .env file created successfully!")
            success = True
        except Exception as e:
            print(f"❌ Error creating .env file: {e}")
    
    if choice in ['2', '3']:
        # Set environment variable
        print("\n🖥️  Setting environment variable...")
        try:
            os.environ['GEMINI_API_KEY'] = api_key
            print("✅ Environment variable set for this session!")
            
            # Show how to set it permanently
            if platform.system() == 'Windows':
                print("\n💡 To set permanently on Windows PowerShell:")
                print(f'   [Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "{api_key}", "User")')
            else:
                print("\n💡 To set permanently on macOS/Linux:")
                print(f'   echo \'export GEMINI_API_KEY="{api_key}"\' >> ~/.bashrc')
                print(f'   source ~/.bashrc')
            
            success = True
        except Exception as e:
            print(f"❌ Error setting environment variable: {e}")
    
    if not success:
        print("\n❌ Setup failed. Please try again.")
        return False
    
    # Step 3: Test the configuration
    print("\n\nStep 3️⃣  Testing Configuration")
    print("-" * 60)
    
    test_choice = input("Run test now? (y/n): ").strip().lower()
    
    if test_choice == 'y':
        print("\n🧪 Running tests...")
        try:
            import subprocess
            result = subprocess.run([sys.executable, 'test_aqi.py'], 
                                  capture_output=False)
            if result.returncode == 0:
                print("\n✅ Tests passed! Your setup is ready.")
            else:
                print("\n⚠️  Tests encountered issues. See details above.")
        except Exception as e:
            print(f"\n❌ Error running tests: {e}")
    
    # Step 4: Summary
    print("\n\n" + "=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    
    print("\n📚 Next Steps:")
    print("1. Start your Django server:")
    print("   cd smart_health")
    print("   python manage.py runserver")
    print("\n2. Test the API endpoints:")
    print("   http://localhost:8000/UrbanPulse/api/get-aqi-by-city/?city=NewYork")
    print("\n3. Read the documentation:")
    print("   - GEMINI_AQI_SETUP.md - Complete setup guide")
    print("   - AQI_IMPLEMENTATION.md - Technical implementation details")
    
    print("\n📖 API Endpoints:")
    print("   - GET /UrbanPulse/api/get-aqi-by-city/?city=CityName")
    print("   - GET /UrbanPulse/api/get-aqi-info/?aqi_value=150")
    
    print("\n" + "=" * 60 + "\n")
    
    return True

if __name__ == '__main__':
    try:
        setup_gemini_api()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
