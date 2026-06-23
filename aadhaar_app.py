from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import Database
from fingerprint_sensor import get_sensor
import os

app = Flask(__name__)
db = Database()

@app.route('/')
def index():
    return render_template('aadhaar_registration.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        name = request.form.get('name', '').strip()
        dob = request.form.get('dob', '').strip()
        address = request.form.get('address', '').strip()
        mobile = request.form.get('mobile', '').strip()
        
        # Validate all fields
        if not all([name, dob, address, mobile]):
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        # Validate name (at least 2 characters, only letters and spaces)
        if len(name) < 2 or not all(c.isalpha() or c.isspace() for c in name):
            return jsonify({'success': False, 'message': 'Name must be at least 2 characters and contain only letters'})
        
        # Validate mobile number
        if len(mobile) != 10 or not mobile.isdigit():
            return jsonify({'success': False, 'message': 'Mobile number must be exactly 10 digits'})
        
        # Check if mobile number already exists
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT aadhaar_id FROM aadhaar WHERE mobile = ?', (mobile,))
        existing_mobile = cursor.fetchone()
        conn.close()
        
        if existing_mobile:
            return jsonify({'success': False, 'message': 'Mobile number already registered with another Aadhaar'})
        
        # Validate address length
        if len(address) < 10:
            return jsonify({'success': False, 'message': 'Address must be at least 10 characters long'})
        
        # Validate date of birth (basic check)
        from datetime import datetime
        try:
            birth_date = datetime.strptime(dob, '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth_date.year
            if age < 0 or age > 120:
                return jsonify({'success': False, 'message': 'Invalid date of birth'})
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid date format'})
        
        return jsonify({'success': True, 'message': 'Data validated. Ready for fingerprint enrollment.'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Validation error: {str(e)}'})

@app.route('/enroll_fingerprint', methods=['POST'])
def enroll_fingerprint():
    try:
        # Get form data
        name = request.form.get('name')
        dob = request.form.get('dob')
        address = request.form.get('address')
        mobile = request.form.get('mobile')
        
        # Get fingerprint sensor
        sensor = get_sensor()
        
        # Enroll fingerprint
        fingerprint_data, message = sensor.enroll_fingerprint()
        
        if fingerprint_data is None:
            return jsonify({'success': False, 'message': message})
        
        # Register in database
        aadhaar_id, db_message = db.register_aadhaar(name, dob, address, mobile, fingerprint_data)
        
        if aadhaar_id is None:
            return jsonify({'success': False, 'message': db_message})
        
        # Store fingerprint in simulated sensor for future testing
        if hasattr(sensor, 'enrolled_fingerprints'):
            sensor.enrolled_fingerprints[fingerprint_data] = name
        
        return jsonify({
            'success': True, 
            'message': 'Aadhaar registration successful!',
            'aadhaar_id': aadhaar_id
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Registration error: {str(e)}'})

@app.route('/health')
def health():
    return jsonify({'status': 'Aadhaar Registration Service Running', 'port': 5001})

# Create templates directory if it doesn't exist
templates_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

if __name__ == '__main__':
    app.run(debug=True, port=5001, host='0.0.0.0')
