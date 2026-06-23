#!/usr/bin/env python3
"""
Enhanced Startup Script for Fingerprint Payment System
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import serial
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("📦 Installing required packages...")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False

def main():
    print("=" * 60)
    print("🚀 FINGERPRINT PAYMENT SYSTEM LAUNCHER")
    print("=" * 60)
    
    # Check if we're in the correct directory
    if not os.path.exists("main.py"):
        print("❌ main.py not found. Please run this script from the project directory.")
        return
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Cannot start system due to missing dependencies")
        return
    
    print("🎯 Starting Fingerprint Payment System...")
    print("📋 This will start all 4 services simultaneously:")
    print("   🆔 Aadhaar Registration (Port 5001)")
    print("   🏦 Bank Account Creation (Port 5002)") 
    print("   💳 Main Payment System (Port 5000)")
    print("   📊 Database Viewer (Port 5003)")
    print()
    
    # Run the main system
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 System stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ System error: {e}")

if __name__ == "__main__":
    main()
