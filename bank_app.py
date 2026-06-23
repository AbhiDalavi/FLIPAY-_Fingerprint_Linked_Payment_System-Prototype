from flask import Flask, render_template, request, jsonify
from database import Database
import os

app = Flask(__name__)
db = Database()

@app.route('/')
def index():
    return render_template('bank_account.html')

@app.route('/create_account', methods=['POST'])
def create_account():
    try:
        aadhaar_id = request.form.get('aadhaar_id', '').strip()
        bank_name = request.form.get('bank_name', '').strip()
        account_type = request.form.get('account_type', '').strip()
        upi_pin = request.form.get('upi_pin', '').strip()
        confirm_pin = request.form.get('confirm_pin', '').strip()
        
        # Validate all fields
        if not all([aadhaar_id, bank_name, account_type, upi_pin, confirm_pin]):
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        # Validate Aadhaar ID format
        if len(aadhaar_id) != 12 or not aadhaar_id.isdigit():
            return jsonify({'success': False, 'message': 'Aadhaar ID must be exactly 12 digits'})
        
        # Validate bank name
        valid_banks = ['SBI', 'BOI', 'Federal Bank', 'BOM', 'BOB']
        if bank_name not in valid_banks:
            return jsonify({'success': False, 'message': 'Please select a valid bank'})
        
        # Validate UPI PIN
        if len(upi_pin) != 4 or not upi_pin.isdigit():
            return jsonify({'success': False, 'message': 'UPI PIN must be exactly 4 digits'})
        
        # Check PIN confirmation
        if upi_pin != confirm_pin:
            return jsonify({'success': False, 'message': 'UPI PIN and confirmation do not match'})
        
        # Validate account type
        if account_type not in ['Customer', 'Merchant']:
            return jsonify({'success': False, 'message': 'Please select a valid account type (Customer or Merchant)'})
        
        # Check if account already exists for this Aadhaar, bank, and type combination
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM bank_accounts WHERE aadhaar_id = ? AND bank_name = ? AND account_type = ?', 
                      (aadhaar_id, bank_name, account_type))
        existing_count = cursor.fetchone()[0]
        conn.close()
        
        if existing_count > 0:
            return jsonify({'success': False, 'message': f'A {account_type.lower()} account already exists for this Aadhaar ID in {bank_name}'})
        
        # Create account
        account_number, message = db.create_bank_account(aadhaar_id, bank_name, account_type, upi_pin)
        
        if account_number is None:
            return jsonify({'success': False, 'message': message})
        
        initial_balance = 50000.0 if account_type.lower() == 'merchant' else 10000.0
        
        return jsonify({
            'success': True,
            'message': f'🎉 {account_type} account created successfully!\n\n🏦 Bank: {bank_name}\n📄 Account Number: {account_number}\n💰 Initial Balance: ₹{initial_balance:,.2f}',
            'account_number': account_number,
            'bank_name': bank_name,
            'initial_balance': initial_balance
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Account creation error: {str(e)}'})

@app.route('/verify_aadhaar', methods=['POST'])
def verify_aadhaar():
    try:
        aadhaar_id = request.form.get('aadhaar_id')
        
        if not aadhaar_id:
            return jsonify({'success': False, 'message': 'Aadhaar ID is required'})
        
        if len(aadhaar_id) != 12 or not aadhaar_id.isdigit():
            return jsonify({'success': False, 'message': 'Aadhaar ID must be 12 digits'})
        
        # Check if Aadhaar exists
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name, mobile FROM aadhaar WHERE aadhaar_id = ?', (aadhaar_id,))
        aadhaar_data = cursor.fetchone()
        conn.close()
        
        if aadhaar_data:
            return jsonify({
                'success': True,
                'message': 'Aadhaar ID verified',
                'name': aadhaar_data[0],
                'mobile': aadhaar_data[1]
            })
        else:
            return jsonify({'success': False, 'message': 'Aadhaar ID not found. Please register first.'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Verification error: {str(e)}'})

@app.route('/health')
def health():
    return jsonify({'status': 'Bank Account Service Running', 'port': 5002})

# Create templates directory if it doesn't exist
templates_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

if __name__ == '__main__':
    app.run(debug=True, port=5002, host='0.0.0.0')
