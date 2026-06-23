import serial
import time
import threading

class FingerprintSensor:
    def __init__(self, port='COM3', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None
        self.is_connected = False
        
    def connect(self):
        """Connect to ESP8266"""
        try:
            # Close any existing connection first
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
                time.sleep(1)
            
            # Try to open the serial connection
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=2,
                write_timeout=2,
                exclusive=True  # Prevent other processes from using this port
            )
            
            time.sleep(2)  # Wait for connection to establish
            
            # Test the connection
            if self.serial_connection.is_open:
                self.is_connected = True
                print(f"✅ Connected to ESP8266 on {self.port}")
                return True
            else:
                raise serial.SerialException("Port opened but not available")
                
        except serial.SerialException as e:
            print(f"❌ Serial connection error: {str(e)}")
            print(f"💡 Suggestions:")
            print(f"   - Check if {self.port} is the correct port")
            print(f"   - Close Arduino IDE if it's open")
            print(f"   - Try a different COM port (COM1, COM3, COM4, etc.)")
            print(f"   - Disconnect and reconnect the ESP8266")
            self.is_connected = False
            return False
        except PermissionError as e:
            print(f"❌ Permission denied for port {self.port}")
            print(f"💡 Suggestions:")
            print(f"   - Close any other applications using {self.port}")
            print(f"   - Run this program as Administrator")
            print(f"   - Check Windows Device Manager for port conflicts")
            self.is_connected = False
            return False
        except Exception as e:
            print(f"❌ Unexpected error connecting to ESP8266: {str(e)}")
            print(f"💡 Falling back to simulation mode...")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from ESP8266"""
        if self.serial_connection:
            self.serial_connection.close()
            self.is_connected = False
            print("Disconnected from ESP8266")
    
    def scan_fingerprint(self):
        """Scan fingerprint and return fingerprint data"""
        if not self.is_connected:
            if not self.connect():
                return None, "Sensor not connected"
        
        try:
            # Send scan command to ESP8266
            self.serial_connection.write(b'SCAN_FINGERPRINT\n')
            
            # Wait for response
            timeout = 12  # shorter client-side timeout
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                if self.serial_connection.in_waiting > 0:
                    try:
                        data = self.serial_connection.readline().decode(errors='ignore').strip()
                    except Exception:
                        data = ""
                    
                    # Handle various responses from firmware
                    if "FINGERPRINT_DATA:" in data:
                        fingerprint_data = data.split("FINGERPRINT_DATA:")[1].strip()
                        return fingerprint_data, "Scan successful"
                    if "NO_MATCH_FOUND" in data:
                        return None, "Fingerprint not recognized"
                    if "SCAN_FAILED" in data:
                        return None, "Fingerprint scan failed"
                    if "SCAN_TIMEOUT" in data:
                        return None, "Scan timeout - Please place finger on sensor"
                    if "CONVERSION_ERROR" in data:
                        return None, "Sensor conversion error"
                    if "SENSOR_NOT_READY" in data:
                        return None, "Sensor not ready"
                    # Ignore other status lines like FINGER_DETECTED/SCAN_START
                
                time.sleep(0.05)
            
            return None, "Scan timeout - Please place finger on sensor"
            
        except Exception as e:
            return None, f"Scan error: {str(e)}"
    
    def enroll_fingerprint(self):
        """Enroll new fingerprint (for registration)"""
        if not self.is_connected:
            if not self.connect():
                return None, "Sensor not connected"
        
        try:
            # Send enroll command to ESP8266
            self.serial_connection.write(b'ENROLL_FINGERPRINT\n')
            
            # Wait for response
            timeout = 60  # 60 second timeout for enrollment
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                if self.serial_connection.in_waiting > 0:
                    data = self.serial_connection.readline().decode().strip()
                    
                    if "ENROLLMENT_COMPLETE:" in data:
                        # Extract fingerprint data
                        fingerprint_data = data.split("ENROLLMENT_COMPLETE:")[1].strip()
                        return fingerprint_data, "Enrollment successful"
                    elif "ENROLLMENT_FAILED" in data:
                        return None, "Fingerprint enrollment failed"
                    elif "PLACE_FINGER" in data:
                        print("Place finger on sensor...")
                    elif "REMOVE_FINGER" in data:
                        print("Remove finger from sensor...")
                    elif "PLACE_AGAIN" in data:
                        print("Place same finger again...")
                
                time.sleep(0.1)
            
            return None, "Enrollment timeout"
            
        except Exception as e:
            return None, f"Enrollment error: {str(e)}"

# Simulated fingerprint sensor (for testing without hardware)
class SimulatedFingerprintSensor:
    def __init__(self):
        self.enrolled_fingerprints = {}
        self.fingerprint_counter = 1
        # Preload some test fingerprints for demo
        self._load_demo_fingerprints()
    
    def _load_demo_fingerprints(self):
        """Load some demo fingerprints for testing"""
        demo_prints = [
            ("FP_000001", "John Doe"),
            ("FP_000002", "Jane Smith"),
            ("FP_000003", "Store Owner"),
            ("FP_000004", "Cafe Manager")
        ]
        
        for fp_id, name in demo_prints:
            self.enrolled_fingerprints[fp_id] = name
        
        self.fingerprint_counter = 5  # Start counter after demo prints
    
    def connect(self):
        """Simulate connection"""
        print("🔌 Simulated fingerprint sensor connected")
        print(f"📋 {len(self.enrolled_fingerprints)} demo fingerprints loaded")
        return True
    
    def disconnect(self):
        """Simulate disconnection"""
        print("🔌 Simulated fingerprint sensor disconnected")
    
    def scan_fingerprint(self):
        """Simulate fingerprint scanning with better UX"""
        print("\n" + "="*50)
        print("👆 FINGERPRINT SCAN SIMULATION")
        print("="*50)
        
        if not self.enrolled_fingerprints:
            print("❌ No fingerprints enrolled yet")
            return None, "No enrolled fingerprints"
        
        print("📋 Available test fingerprints:")
        fingerprint_list = list(self.enrolled_fingerprints.items())
        
        for i, (fp_id, name) in enumerate(fingerprint_list, 1):
            print(f"  {i}. {name} ({fp_id})")
        
        print(f"  {len(fingerprint_list) + 1}. 🆕 New user (unregistered fingerprint)")
        print("  0. ❌ Cancel scan")
        print("-" * 50)
        
        try:
            choice = input("👆 Simulate placing finger (enter number): ").strip()
            
            if choice == "0":
                print("❌ Scan cancelled")
                return None, "Scan cancelled"
            elif choice == str(len(fingerprint_list) + 1) or choice == "":
                # Generate new fingerprint for unregistered user
                fingerprint_id = f"FP_NEW_{self.fingerprint_counter:06d}"
                self.fingerprint_counter += 1
                print("🆕 New fingerprint detected (not in database)")
                return fingerprint_id, "New fingerprint detected"
            else:
                choice_num = int(choice)
                if 1 <= choice_num <= len(fingerprint_list):
                    fingerprint_id, name = fingerprint_list[choice_num - 1]
                    print(f"✅ Fingerprint matched: {name}")
                    return fingerprint_id, "Scan successful"
                else:
                    print("❌ Invalid choice")
                    return None, "Invalid choice"
        except ValueError:
            print("❌ Invalid input")
            return None, "Invalid input"
        except KeyboardInterrupt:
            print("\n❌ Scan cancelled")
            return None, "Scan cancelled"
    
    def enroll_fingerprint(self):
        """Simulate fingerprint enrollment with better UX"""
        print("\n" + "="*50)
        print("📝 FINGERPRINT ENROLLMENT SIMULATION")
        print("="*50)
        
        try:
            print("👤 Enrolling fingerprint for Aadhaar registration...")
            print("🔄 Step 1: Place finger on sensor...")
            input("   Press Enter to simulate finger placement: ")
            
            print("✅ First scan complete")
            print("🔄 Step 2: Remove finger and place again...")
            input("   Press Enter to simulate second placement: ")
            
            # Generate unique fingerprint ID
            fingerprint_id = f"FP_{self.fingerprint_counter:06d}"
            self.fingerprint_counter += 1
            
            print("✅ Second scan complete")
            print("🔄 Processing and storing fingerprint template...")
            
            # Simulate processing time
            import time
            time.sleep(1)
            
            print(f"✅ Fingerprint enrolled successfully with ID: {fingerprint_id}")
            return fingerprint_id, "Enrollment successful"
            
        except KeyboardInterrupt:
            print("\n❌ Enrollment cancelled")
            return None, "Enrollment cancelled"

# Global sensor instance (use simulated by default)
sensor = SimulatedFingerprintSensor()

def get_sensor():
    """Get the current sensor instance"""
    return sensor

def list_available_ports():
    """List all available COM ports"""
    import serial.tools.list_ports
    
    ports = serial.tools.list_ports.comports()
    available_ports = []
    
    print("\n🔌 Available COM Ports:")
    print("-" * 40)
    
    if not ports:
        print("❌ No COM ports found")
        return available_ports
    
    for i, port in enumerate(ports, 1):
        port_info = f"COM{port.name.replace('COM', '')}" if 'COM' in port.name else port.name
        device_desc = port.description or "Unknown Device"
        print(f"{i}. {port_info} - {device_desc}")
        available_ports.append(port_info)
    
    return available_ports

def test_port_connection(port, baudrate=9600):
    """Test if a specific port can be opened"""
    try:
        test_connection = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=1,
            exclusive=True
        )
        test_connection.close()
        return True
    except (serial.SerialException, PermissionError, OSError):
        return False

def set_real_sensor(port='COM3', baudrate=9600):
    """Switch to real hardware sensor with improved port handling"""
    global sensor
    
    # If port is None or empty, try to detect available ports
    if not port or port == 'auto':
        available_ports = list_available_ports()
        if not available_ports:
            print("❌ No COM ports detected. Falling back to simulation mode.")
            return False
        
        print("\n🔍 Testing ports for ESP8266...")
        for test_port in available_ports:
            print(f"Testing {test_port}...", end=" ")
            if test_port_connection(test_port, baudrate):
                print("✅ Available")
                port = test_port
                break
            else:
                print("❌ In use or not accessible")
        
        if not port or port == 'auto':
            print("❌ No available ports found. Falling back to simulation mode.")
            return False
    
    print(f"\n🔧 Attempting to connect to {port}...")
    sensor = FingerprintSensor(port, baudrate)
    
    connection_result = sensor.connect()
    if not connection_result:
        print(f"\n💡 Hardware connection failed. Suggestions:")
        print(f"   1. Make sure ESP8266 is connected to {port}")
        print(f"   2. Close Arduino IDE or Serial Monitor if open")
        print(f"   3. Try running as Administrator")
        print(f"   4. Check Device Manager for port conflicts")
        print(f"   5. Try a different COM port")
        print(f"\n🔄 Available alternatives:")
        list_available_ports()
        print(f"\n⚡ Falling back to simulation mode for now...")
        sensor = SimulatedFingerprintSensor()
        sensor.connect()
    
    return connection_result
