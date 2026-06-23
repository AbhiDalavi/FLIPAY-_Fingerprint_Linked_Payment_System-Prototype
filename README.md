# 🏦 Fingerprint-Based Payment System Prototype

A comprehensive prototype of a fingerprint-based payment system built with Python, Flask, SQLite, and ESP8266/R307 fingerprint sensor. This system simulates a complete payment infrastructure without requiring real bank APIs or internet connectivity.

## 🚀 Features

### Core Functionality
- **Aadhaar Registration** with fingerprint enrollment
- **Bank Account Creation** linked to Aadhaar ID
- **Fingerprint-based Authentication** for secure payments
- **Multi-step Payment Process** with merchant and customer verification
- **Transaction History** and receipt generation
- **Real-time Database Viewing** and management

### Technical Features
- **4 Separate Flask Services** running on different ports
- **SQLite Database** with relational data structure
- **Hardware Integration** with ESP8266 and R307 fingerprint sensor
- **Simulation Mode** for testing without hardware
- **Responsive Web Interface** with modern design
- **Demo Data Generation** for quick testing

## 🏗️ System Architecture

### Services Overview
| Service | Port | Purpose |
|---------|------|----------|
| Aadhaar Registration | 5001 | User registration with fingerprint |
| Bank Account Creation | 5002 | Create customer/merchant accounts |
| **Main Payment System** | 5000 | Process payments, dashboards, login |
| Database Viewer | 5003 | View and manage database |

### Database Schema
```sql
-- Aadhaar Details
aadhaar (aadhaar_id, name, dob, address, mobile, fingerprint_hash, created_at)

-- Bank Accounts  
bank_accounts (account_number, aadhaar_id, account_type, balance, upi_pin_hash, created_at)

-- Transactions
transactions (transaction_id, from_account, to_account, amount, transaction_date, status)

-- Admin Users
admin (admin_id, username, password_hash, created_at)
```

## ⚡ Quick Start

### 1. Installation
```bash
# Clone or download the project
cd "Hackthon Project"

# Install dependencies
pip install -r requirements.txt

# Start the system
python start_system.py
# OR
python main.py
```

### 2. First Time Setup
When you first run the system:
1. Choose hardware mode (y) or simulation mode (n)
2. Choose to create demo data (y) for quick testing
3. Wait for all services to start
4. Open your browser to the provided URLs

### 3. Testing Flow
1. **Register Aadhaar** → http://localhost:5001
2. **Create Bank Accounts** → http://localhost:5002
3. **Make Payments** → http://localhost:5000
4. **View Database** → http://localhost:5003

## 🔧 Hardware Setup (Optional)

### ESP8266 + R307 Connections
```
ESP8266 NodeMCU ↔ R307 Fingerprint Sensor
├── 3.3V → VCC (Red wire)
├── GND → GND (Black wire)
├── D1 (GPIO5) → TX (White wire)
└── D2 (GPIO4) → RX (Green wire)
```

### Arduino IDE Setup
1. Install ESP8266 board package
2. Install Adafruit Fingerprint library
3. Upload `esp8266_fingerprint_sensor.ino` to ESP8266
4. Connect hardware as shown above
5. Run system and select hardware mode

## 📱 Usage Guide

### Step 1: Aadhaar Registration (Port 5001)
1. Fill personal details (name, DOB, address, mobile)
2. Click "Proceed to Fingerprint Registration"
3. Follow fingerprint enrollment process
4. Note down the generated 12-digit Aadhaar ID

### Step 2: Bank Account Creation (Port 5002)
1. Enter the Aadhaar ID from Step 1
2. Click "Verify Aadhaar" to load details
3. Select account type (Customer/Merchant)
4. Set a 4-digit UPI PIN
5. Note down the generated account number

### Step 3: Making Payments (Port 5000)
1. **Customer**: Scan fingerprint to authenticate
2. **Customer**: Select account for payment
3. **Merchant**: Choose identification method:
   - Scan merchant fingerprint, OR
   - Select from merchant list
4. **Merchant**: Enter payment amount
5. **Customer**: Enter UPI PIN to confirm
6. View transaction receipt

### Additional Features
- **Merchant Dashboard**: View transaction history and balance
- **Web Login**: Access account details with account number + PIN
- **Database Viewer**: Real-time view of all system data

## 🧪 Demo Data

When you choose to create demo data, the system creates:

### Demo Users
| Name | Type | Fingerprint ID | UPI PIN |
|------|------|---------------|----------|
| John Doe | Customer | FP_000001 | 1234 |
| Jane Smith | Customer | FP_000002 | 1234 |
| Store Owner | Merchant | FP_000003 | 5678 |
| Cafe Manager | Merchant | FP_000004 | 5678 |

### Initial Balances
- **Customer Accounts**: ₹10,000
- **Merchant Accounts**: ₹50,000
- **Admin Login**: admin / admin123

## 🛠️ Development

### Project Structure
```
Hackthon Project/
├── main.py                 # Main launcher
├── start_system.py         # Enhanced startup script
├── database.py             # Database operations
├── fingerprint_sensor.py   # Sensor management
├── aadhaar_app.py         # Aadhaar registration service
├── bank_app.py            # Bank account service
├── payment_app.py         # Main payment service
├── database_viewer.py     # Database viewer service
├── templates/             # HTML templates
│   ├── aadhaar_registration.html
│   ├── bank_account.html
│   ├── payment.html
│   ├── merchant_dashboard.html
│   ├── login.html
│   ├── transaction_history.html
│   └── database_viewer.html
├── esp8266_fingerprint_sensor/
│   └── esp8266_fingerprint_sensor.ino
├── requirements.txt
├── payment_system.db      # SQLite database (auto-created)
└── README.md
```

### Key Improvements Made
1. **Enhanced Simulation**: Better UX with emoji feedback and demo data
2. **Merchant Selection**: Fingerprint scanning or manual selection
3. **Better Validation**: Comprehensive input validation and error handling
4. **Transaction Verification**: Pre-payment verification step
5. **Receipt Generation**: Detailed transaction receipts
6. **Demo Data**: Pre-loaded test accounts for easy demonstration

## 🔒 Security Features

- **Fingerprint Hashing**: SHA-256 hashing of fingerprint data
- **PIN Security**: SHA-256 hashing of UPI PINs
- **Transaction Validation**: Multi-step validation before processing
- **Account Type Verification**: Strict customer-to-merchant payment flow
- **Balance Verification**: Real-time balance checking
- **Session Management**: Secure Flask sessions for web login

## 📊 System Monitoring

### Health Endpoints
- Aadhaar Service: http://localhost:5001/health
- Bank Service: http://localhost:5002/health
- Payment Service: http://localhost:5000/health
- Database Service: http://localhost:5003/health

### Database Viewer Features
- Real-time data visualization
- Transaction statistics
- Account summaries
- System health monitoring

## 🚨 Troubleshooting

### Common Issues
1. **Port Already in Use**: Stop any existing Python processes
2. **Hardware Connection**: Check ESP8266 wiring and COM port
3. **Fingerprint Simulation**: Use demo fingerprints 1-4 for testing
4. **Database Issues**: Delete `payment_system.db` to reset

### System Requirements
- **Python 3.7+**
- **Windows/Linux/macOS**
- **2GB RAM minimum**
- **ESP8266 + R307** (optional, simulation available)

## 🎯 Demo Scenarios

### Scenario 1: Customer Payment
1. Start system with demo data
2. Go to Payment System (Port 5000)
3. Scan fingerprint → Select "1" (John Doe)
4. Select account → Choose merchant (Store Owner)
5. Enter amount → Enter PIN 1234 → Complete payment

### Scenario 2: New User Registration
1. Go to Aadhaar Registration (Port 5001)
2. Fill details → Enroll new fingerprint
3. Go to Bank Account Creation (Port 5002)
4. Use new Aadhaar ID → Create account
5. Test payment flow

## 📈 Future Enhancements

- QR code generation for merchant identification
- SMS/Email notifications for transactions
- Multi-language support
- Advanced fraud detection
- Integration with real payment gateways
- Mobile app development
- Biometric template encryption

## 🤝 Contributing

This is a prototype system for educational and demonstration purposes. Feel free to:
- Report bugs or issues
- Suggest improvements
- Add new features
- Enhance security measures

## ⚠️ Disclaimer

This is a **PROTOTYPE SYSTEM** for demonstration purposes only. Do not use in production environments or with real financial data. The system uses simulated banking operations and should not be connected to real banking infrastructure.

---

**Built with ❤️ for hackathon demonstration**

# Fingerprint Payment System Prototype

A comprehensive fingerprint-based payment system prototype built with Python Flask, SQLite, and ESP8266/R307 fingerprint sensor. This system simulates a real-world payment infrastructure with separate services for Aadhaar registration, bank account creation, and payment processing.

## 🚀 Features

- **Multi-Port Architecture**: 4 separate Flask applications running simultaneously
- **Fingerprint Authentication**: Real R307 sensor integration with simulation mode
- **Complete Database System**: SQLite with Aadhaar, Bank Accounts, and Transactions
- **Web-Based GUIs**: Responsive HTML interfaces for all services
- **Admin Dashboard**: Database viewer and merchant management
- **Simulation Mode**: Test without hardware using simulated fingerprint data
- **Mobile-Friendly**: All interfaces work on mobile devices

## 🏗️ System Architecture

```
Port 5001 → Aadhaar Registration GUI
Port 5002 → Bank Account Creation GUI  
Port 5000 → Main Payment System (Customer/Merchant)
Port 5003 → Database Viewer & Admin Panel
```

## 📋 Prerequisites

### Software Requirements
- Python 3.7 or higher
- Flask 2.3.3
- pyserial 3.5 (for hardware communication)
- SQLite3 (included with Python)

### Hardware Requirements (Optional)
- ESP8266 NodeMCU development board
- R307 Fingerprint Sensor
- Jumper wires
- Breadboard (optional)
- USB cable for ESP8266

## 🔧 Installation & Setup

### Step 1: Install Python Dependencies

```bash
# Navigate to project directory
cd "D:\Hackthon Project"

# Install required packages
pip install Flask==2.3.3 pyserial==3.5
```

### Step 2: Hardware Setup (Optional - Skip for Simulation)

#### ESP8266 to R307 Connections:
```
ESP8266 NodeMCU  →  R307 Fingerprint Sensor
3.3V             →  VCC (Red wire)
GND              →  GND (Black wire)
D1 (GPIO5)       →  TX (White wire)
D2 (GPIO4)       →  RX (Green wire)
```

#### Arduino IDE Setup:
1. Install Arduino IDE
2. Add ESP8266 board support:
   - File → Preferences
   - Add: `http://arduino.esp8266.com/stable/package_esp8266com_index.json`
3. Install Adafruit Fingerprint library:
   - Tools → Manage Libraries
   - Search "Adafruit Fingerprint" and install
4. Upload `esp8266_fingerprint_sensor.ino` to ESP8266
5. Note the COM port (e.g., COM3)

### Step 3: Start the System

```bash
# Run the main application
python main.py
```

### Step 4: System Configuration

When prompted:
- Choose 'n' for simulation mode (no hardware required)
- Choose 'y' if you have ESP8266/R307 hardware connected
- Enter COM port if using hardware (default: COM3)

## 🌐 Accessing the System

Once started, you'll see all URLs in the terminal:

### Local Access (Same Computer):
- **Aadhaar Registration**: http://localhost:5001
- **Bank Account Creation**: http://localhost:5002  
- **Main Payment System**: http://localhost:5000
- **Database Viewer**: http://localhost:5003

### Network Access (Other Devices):
Replace `localhost` with your computer's IP address:
- **Aadhaar Registration**: http://192.168.1.X:5001
- **Bank Account Creation**: http://192.168.1.X:5002
- **Main Payment System**: http://192.168.1.X:5000
- **Database Viewer**: http://192.168.1.X:5003

## 📖 Usage Guide

### 1. Aadhaar Registration (Port 5001)
1. Fill in personal details (Name, DOB, Address, Mobile)
2. Click "Proceed to Fingerprint Registration"
3. Follow fingerprint enrollment instructions
4. Save the generated 12-digit Aadhaar ID

### 2. Bank Account Creation (Port 5002)
1. Enter the Aadhaar ID from step 1
2. Click "Verify Aadhaar ID"
3. Select account type:
   - **Customer Account**: ₹10,000 initial balance (for payments)
   - **Merchant Account**: ₹50,000 initial balance (receives payments)
4. Create a 4-digit UPI PIN
5. Save the generated account number

### 3. Making Payments (Port 5000)
1. Customer scans fingerprint
2. Select customer account for payment
3. Merchant enters their account number and amount
4. Customer enters UPI PIN to confirm
5. Payment is processed instantly

### 4. Database Viewer (Port 5003)
- View all Aadhaar registrations
- Monitor bank accounts and balances
- Track transaction history
- System statistics

## 🔐 Default Credentials

- **Admin Username**: `admin`
- **Admin Password**: `admin123`
- **Initial Balances**: 
  - Customer: ₹10,000
  - Merchant: ₹50,000

## 📁 Project Structure

```
D:\Hackthon Project\
├── main.py                           # Main application launcher
├── database.py                       # Database operations
├── fingerprint_sensor.py             # Sensor communication
├── aadhaar_app.py                    # Aadhaar service (Port 5001)
├── bank_app.py                       # Bank service (Port 5002)
├── payment_app.py                    # Payment service (Port 5000)
├── database_viewer.py                # Database viewer (Port 5003)
├── esp8266_fingerprint_sensor.ino    # Arduino code for ESP8266
├── requirements.txt                  # Python dependencies
├── payment_system.db                 # SQLite database (auto-created)
└── templates/                        # HTML templates
    ├── aadhaar_registration.html
    ├── bank_account.html
    ├── payment.html
    ├── merchant_dashboard.html
    ├── login.html
    ├── transaction_history.html
    └── database_viewer.html
```

## 🗄️ Database Schema

### Aadhaar Table
- `aadhaar_id` (Primary Key): 12-digit unique ID
- `name`: Full name
- `dob`: Date of birth
- `address`: Complete address
- `mobile`: 10-digit mobile number
- `fingerprint_hash`: Encrypted fingerprint data

### Bank Accounts Table
- `account_number` (Primary Key): 10-digit account number
- `aadhaar_id` (Foreign Key): Links to Aadhaar table
- `account_type`: Customer/Merchant
- `balance`: Current account balance
- `upi_pin_hash`: Encrypted UPI PIN

### Transactions Table
- `transaction_id` (Primary Key): Unique transaction ID
- `from_account`: Sender account number
- `to_account`: Receiver account number
- `amount`: Transaction amount
- `transaction_date`: Timestamp
- `status`: SUCCESS/FAILED

### Admin Table
- `admin_id`: Auto-increment ID
- `username`: Admin username
- `password_hash`: Encrypted password

## 🔧 Advanced Configuration

### Changing Ports
Edit the respective app files and update port numbers in:
- `main.py` (line ~40-80)
- Each Flask app's `app.run()` call

### Database Location
Change database path in `database.py`:
```python
def __init__(self, db_name='custom_path/payment_system.db'):
```

### Hardware Configuration
Update COM port in `fingerprint_sensor.py`:
```python
def set_real_sensor(port='COM3', baudrate=9600):
```

## 🐛 Troubleshooting

### Common Issues

1. **"Port already in use" error**
   - Close any running Flask apps
   - Change port numbers if needed
   - Restart terminal/command prompt

2. **Fingerprint sensor not detected**
   - Check ESP8266 connections
   - Verify COM port in Device Manager
   - Try different baud rates (9600, 57600, 115200)
   - Ensure R307 power supply is adequate

3. **Database errors**
   - Delete `payment_system.db` to reset
   - Check file permissions
   - Ensure SQLite is properly installed

4. **Network access issues**
   - Check firewall settings
   - Ensure all devices are on same network
   - Use correct IP address (not 192.168.1.X)

### Hardware Debugging
1. Open Arduino Serial Monitor (9600 baud)
2. Look for "SENSOR_READY" message
3. Check LED status on ESP8266:
   - ON (solid): Ready for commands
   - Fast blink: Processing operation
   - Slow blink: Error state

## 🚀 Production Deployment

This is a prototype system. For production deployment:

1. **Security Enhancements**
   - Use proper encryption for fingerprint data
   - Implement HTTPS with SSL certificates
   - Add input validation and sanitization
   - Use environment variables for secrets

2. **Database Upgrades**
   - Migrate to PostgreSQL or MySQL
   - Implement proper indexing
   - Add backup and recovery systems

3. **Scaling Considerations**
   - Use proper WSGI server (Gunicorn, uWSGI)
   - Add load balancing
   - Implement caching (Redis)
   - Add monitoring and logging

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For questions and support:
- Check the troubleshooting section above
- Review hardware connections diagram
- Ensure all prerequisites are met
- Test with simulation mode first

## 🙏 Acknowledgments

- **Adafruit** for the fingerprint sensor library
- **Flask** team for the web framework
- **SQLite** for the embedded database
- **ESP8266** community for hardware support

---

## 🎯 Quick Start Summary

1. Install Python and dependencies
2. Run `python main.py`
3. Choose simulation mode (n)
4. Open http://localhost:5001 in browser
5. Follow the step-by-step registration process
6. Test payments at http://localhost:5000

**Happy coding! 🚀**
