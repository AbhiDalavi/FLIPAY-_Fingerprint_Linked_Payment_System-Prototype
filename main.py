import threading
import time
import webbrowser
from database import Database
from fingerprint_sensor import get_sensor, set_real_sensor

def run_aadhaar_app():
    """Run Aadhaar Registration app on port 5001"""
    from aadhaar_app import app
    app.run(debug=False, port=5001, host='0.0.0.0', use_reloader=False)

def run_bank_app():
    """Run Bank Account Creation app on port 5002"""
    from bank_app import app
    app.run(debug=False, port=5002, host='0.0.0.0', use_reloader=False)

def run_payment_app():
    """Run Main Payment System app on port 5000"""
    from payment_app import app
    app.run(debug=False, port=5000, host='0.0.0.0', use_reloader=False)

def run_database_viewer():
    """Run Database Viewer app on port 5003"""
    from database_viewer import app
    app.run(debug=False, port=5003, host='0.0.0.0', use_reloader=False)

def main():
    print("="*60)
    print("🏦 FINGERPRINT PAYMENT SYSTEM PROTOTYPE")
    print("="*60)
    
    # Initialize database
    print("📊 Initializing database...")
    db = Database()
    
    # Connect to fingerprint sensor (use simulated by default)
    print("👆 Initializing fingerprint sensor...")
    sensor = get_sensor()
    sensor.connect()
    
    # Ask user if they want to use real hardware
    use_real_hardware = input("Do you want to use real ESP8266/R307 hardware? (y/n): ").lower().strip() == 'y'
    
    if use_real_hardware:
        print("\n🔌 Hardware Setup Options:")
        print("1. Auto-detect COM port")
        print("2. Specify COM port manually")
        print("3. Cancel and use simulation")
        
        choice = input("Choose option (1-3): ").strip()
        
        if choice == '1':
            print("\n🔍 Auto-detecting COM ports...")
            if set_real_sensor('auto'):
                print("✅ Successfully connected to hardware!")
            else:
                print("⚠️  Auto-detection failed. Using simulation mode.")
        elif choice == '2':
            from fingerprint_sensor import list_available_ports
            available_ports = list_available_ports()
            
            if available_ports:
                port = input(f"\nEnter COM port (e.g., {available_ports[0]}): ").strip().upper()
                if not port.startswith('COM'):
                    port = f"COM{port}"  # Add COM prefix if missing
            else:
                port = input("Enter COM port (e.g., COM3): ").strip().upper()
            
            if port and set_real_sensor(port):
                print(f"✅ Connected to hardware on {port}")
            else:
                print("⚠️  Failed to connect to hardware. Using simulation mode.")
        else:
            print("⚡ Using simulation mode for fingerprint sensor")
    else:
        print("🔧 Using simulation mode for fingerprint sensor")
    
    # Ask user if they want to create demo data
    create_demo = input("\nDo you want to create demo data for testing? (y/n): ").lower().strip() == 'y'
    
    if create_demo:
        print("📝 Creating demo data...")
        demo_results = db.create_demo_data()
        print("✅ Demo data created:")
        for result in demo_results:
            print(f"   - {result}")
        print("\n🔑 Demo Login Details:")
        print("   Customer Accounts: PIN 1234")
        print("   Merchant Accounts: PIN 5678")
    
    print("\n🚀 Starting Flask applications...")
    
    # Create and start threads for each Flask app
    threads = []
    
    # Thread for Aadhaar Registration (Port 5001)
    thread1 = threading.Thread(target=run_aadhaar_app, daemon=True)
    threads.append(thread1)
    
    # Thread for Bank Account Creation (Port 5002)
    thread2 = threading.Thread(target=run_bank_app, daemon=True)
    threads.append(thread2)
    
    # Thread for Main Payment System (Port 5000)
    thread3 = threading.Thread(target=run_payment_app, daemon=True)
    threads.append(thread3)
    
    # Thread for Database Viewer (Port 5003)
    thread4 = threading.Thread(target=run_database_viewer, daemon=True)
    threads.append(thread4)
    
    # Start all threads
    for thread in threads:
        thread.start()
    
    # Wait a moment for servers to start
    time.sleep(3)
    
    # Print all available URLs
    print("\n" + "="*60)
    print("🌐 ALL SERVICES ARE RUNNING!")
    print("="*60)
    print("🆔 Aadhaar Registration:     http://localhost:5001")
    print("🏦 Bank Account Creation:    http://localhost:5002")
    print("💳 Main Payment System:      http://localhost:5000")
    print("📊 Database Viewer:          http://localhost:5003")
    print("="*60)
    print("\n📱 MOBILE-FRIENDLY URLS:")
    print("🆔 Aadhaar Registration:     http://192.168.1.X:5001")
    print("🏦 Bank Account Creation:    http://192.168.1.X:5002")
    print("💳 Main Payment System:      http://192.168.1.X:5000")
    print("📊 Database Viewer:          http://192.168.1.X:5003")
    print("\n(Replace X with your computer's IP address)")
    print("="*60)
    
    print("\n📋 SYSTEM INFORMATION:")
    print("👤 Default Admin Login: admin / admin123")
    print("💰 Customer Initial Balance: ₹10,000")
    print("🏪 Merchant Initial Balance: ₹50,000")
    print("🔒 All PINs are 4-digit numbers")
    
    print("\n⚡ QUICK START GUIDE:")
    print("1. Register Aadhaar with fingerprint (Port 5001)")
    print("2. Create bank accounts using Aadhaar ID (Port 5002)")
    print("3. Make payments using fingerprint (Port 5000)")
    print("4. View database and transactions (Port 5003)")
    
    # Open browser to main payment system
    auto_open = input("\nOpen main payment system in browser? (y/n): ").lower().strip() == 'y'
    if auto_open:
        webbrowser.open('http://localhost:5000')
    
    print("\n🔄 Press Ctrl+C to stop all servers")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down all services...")
        print("👋 Thank you for using Fingerprint Payment System!")

if __name__ == "__main__":
    main()
