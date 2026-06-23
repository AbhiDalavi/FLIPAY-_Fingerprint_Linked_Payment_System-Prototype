from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from database import Database
from fingerprint_sensor import get_sensor
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Needed for session management
db = Database()

# --- Main Payment System ---
@app.route('/')
def index():
    return render_template('payment_new.html')

# --- Merchant Login System ---
@app.route('/merchant_login', methods=['POST'])
def merchant_login():
    """Merchant fingerprint login to access payment interface"""
    try:
        sensor = get_sensor()
        fingerprint_data, message = sensor.scan_fingerprint()
        
        if fingerprint_data is None:
            return jsonify({'success': False, 'message': message})
        
        # Verify fingerprint and get accounts
        accounts = db.verify_fingerprint(fingerprint_data)
        
        if not accounts:
            return jsonify({'success': False, 'message': 'Merchant fingerprint not recognized.'})
        
        # Filter for merchant accounts only
        merchant_accounts = [acc for acc in accounts if acc[3].lower() == 'merchant']
        
        if not merchant_accounts:
            return jsonify({'success': False, 'message': 'No merchant accounts found for this fingerprint.'})
        
        # Store merchant session data
        session['merchant_fingerprint'] = fingerprint_data
        session['merchant_accounts'] = [{
            'aadhaar_id': acc[0],
            'name': acc[1], 
            'account_number': acc[2], 
            'account_type': acc[3],
            'balance': acc[4],
            'bank_name': acc[5]
        } for acc in merchant_accounts]
        
        return jsonify({
            'success': True,
            'message': 'Merchant login successful',
            'merchant_accounts': session['merchant_accounts']
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/customer_scan', methods=['POST'])
def customer_scan():
    """Customer fingerprint scan during merchant-initiated payment"""
    try:
        # Check if merchant is logged in
        if 'merchant_fingerprint' not in session:
            return jsonify({'success': False, 'message': 'Merchant not logged in'})
        
        sensor = get_sensor()
        fingerprint_data, message = sensor.scan_fingerprint()
        
        if fingerprint_data is None:
            return jsonify({'success': False, 'message': message})
        
        # Verify customer fingerprint and get accounts
        accounts = db.verify_fingerprint(fingerprint_data)
        
        if not accounts:
            return jsonify({'success': False, 'message': 'Customer fingerprint not recognized.'})
        
        # Filter for customer accounts only
        customer_accounts = [acc for acc in accounts if acc[3].lower() == 'customer']
        
        if not customer_accounts:
            return jsonify({'success': False, 'message': 'No customer accounts found for this fingerprint.'})
        
        # Store customer session data
        session['customer_fingerprint'] = fingerprint_data
        session['customer_accounts'] = [{
            'aadhaar_id': acc[0],
            'name': acc[1], 
            'account_number': acc[2], 
            'account_type': acc[3],
            'balance': acc[4],
            'bank_name': acc[5]
        } for acc in customer_accounts]
        
        return jsonify({
            'success': True,
            'message': 'Customer fingerprint verified',
            'customer_accounts': session['customer_accounts']
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/merchant_logout', methods=['POST'])
def merchant_logout():
    """Clear merchant session"""
    session.pop('merchant_fingerprint', None)
    session.pop('merchant_accounts', None)
    session.pop('customer_fingerprint', None)
    session.pop('customer_accounts', None)
    return jsonify({'success': True, 'message': 'Merchant logged out successfully'})

@app.route('/clear_customer_session', methods=['POST'])
def clear_customer_session():
    """Clear only customer session, keep merchant logged in"""
    session.pop('customer_fingerprint', None)
    session.pop('customer_accounts', None)
    return jsonify({'success': True, 'message': 'Customer session cleared'})

@app.route('/check_merchant_balance', methods=['POST'])
def check_merchant_balance():
    """Check merchant account balance using UPI PIN"""
    try:
        # Check if merchant is logged in
        if 'merchant_fingerprint' not in session:
            return jsonify({'success': False, 'message': 'Merchant not logged in'})
        
        data = request.get_json()
        account_number = data.get('account_number')
        upi_pin = data.get('upi_pin')
        
        if not account_number or not upi_pin:
            return jsonify({'success': False, 'message': 'Account number and UPI PIN are required'})
        
        # Verify UPI PIN
        if not db.verify_upi_pin(account_number, upi_pin):
            return jsonify({'success': False, 'message': 'Invalid UPI PIN'})
        
        # Get account details
        account_details = db.get_account_details(account_number)
        
        if not account_details:
            return jsonify({'success': False, 'message': 'Account not found'})
        
        return jsonify({
            'success': True,
            'account_number': account_details[0],
            'account_type': account_details[1],
            'balance': account_details[2],
            'name': account_details[3],
            'bank_name': account_details[5]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})


@app.route('/scan_merchant_fingerprint', methods=['POST'])
def scan_merchant_fingerprint():
    try:
        sensor = get_sensor()
        fingerprint_data, message = sensor.scan_fingerprint()
        
        if fingerprint_data is None:
            return jsonify({'success': False, 'message': message})
        
        # Verify fingerprint and get accounts
        accounts = db.verify_fingerprint(fingerprint_data)
        
        if not accounts:
            return jsonify({'success': False, 'message': 'Merchant fingerprint not recognized.'})
        
        # Filter for merchant accounts
        merchant_accounts = [acc for acc in accounts if acc[3].lower() == 'merchant']
        
        if not merchant_accounts:
            return jsonify({'success': False, 'message': 'No merchant accounts found for this fingerprint.'})
        
        return jsonify({
            'success': True,
            'message': 'Merchant fingerprint verified',
            'merchants': [{'account_number': acc[2], 'name': acc[1], 'balance': acc[4]} for acc in merchant_accounts]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/get_all_merchants', methods=['GET'])
def get_all_merchants():
    """Get all merchant accounts for selection"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ba.account_number, ba.balance, a.name
            FROM bank_accounts ba
            JOIN aadhaar a ON ba.aadhaar_id = a.aadhaar_id
            WHERE ba.account_type = 'Merchant'
            ORDER BY a.name
        ''')
        merchants = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'success': True,
            'merchants': [{'account_number': m[0], 'name': m[2], 'balance': m[1]} for m in merchants]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/process_payment', methods=['POST'])
def process_payment():
    """Process payment with merchant and customer authentication"""
    try:
        # Check if merchant is logged in
        if 'merchant_fingerprint' not in session:
            return jsonify({'success': False, 'message': 'Merchant not logged in'})
        
        # Check if customer is verified
        if 'customer_fingerprint' not in session:
            return jsonify({'success': False, 'message': 'Customer not verified'})
        
        data = request.get_json()
        customer_account = data.get('customer_account')
        merchant_account = data.get('merchant_account')
        amount = float(data.get('amount'))
        upi_pin = data.get('upi_pin')
        
        if not all([customer_account, merchant_account, amount, upi_pin]):
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        # Verify customer account belongs to verified customer
        customer_account_valid = any(
            acc['account_number'] == customer_account 
            for acc in session.get('customer_accounts', [])
        )
        
        if not customer_account_valid:
            return jsonify({'success': False, 'message': 'Invalid customer account selection'})
        
        # Verify merchant account belongs to logged in merchant
        merchant_account_valid = any(
            acc['account_number'] == merchant_account 
            for acc in session.get('merchant_accounts', [])
        )
        
        if not merchant_account_valid:
            return jsonify({'success': False, 'message': 'Invalid merchant account selection'})
        
        # Verify UPI PIN
        if not db.verify_upi_pin(customer_account, upi_pin):
            return jsonify({'success': False, 'message': 'Invalid UPI PIN'})
        
        # Process payment
        transaction_id, message = db.process_payment(customer_account, merchant_account, amount)
        
        if transaction_id:
            # Update session balances
            for acc in session['customer_accounts']:
                if acc['account_number'] == customer_account:
                    acc['balance'] -= amount
            
            for acc in session['merchant_accounts']:
                if acc['account_number'] == merchant_account:
                    acc['balance'] += amount
            
            return jsonify({
                'success': True, 
                'message': message, 
                'transaction_id': transaction_id,
                'updated_customer_balance': next(
                    acc['balance'] for acc in session['customer_accounts'] 
                    if acc['account_number'] == customer_account
                ),
                'updated_merchant_balance': next(
                    acc['balance'] for acc in session['merchant_accounts'] 
                    if acc['account_number'] == merchant_account
                )
            })
        else:
            return jsonify({'success': False, 'message': message})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Payment processing error: {str(e)}'})

# --- Merchant Dashboard ---
@app.route('/merchant_dashboard')
def merchant_dashboard():
    # In a real app, you would have merchant authentication here
    # For simulation, we will just show a list of all merchant accounts
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT account_number, balance FROM bank_accounts WHERE account_type = 'Merchant'")
    merchants = cursor.fetchall()
    conn.close()
    
    return render_template('merchant_dashboard.html', merchants=merchants)

@app.route('/merchant_transactions/<account_number>')
def merchant_transactions(account_number):
    transactions = db.get_transaction_history(account_number)
    account_details = db.get_account_details(account_number)
    return render_template('transaction_history.html', transactions=transactions, account=account_details)

# --- Web Login ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        account_number = request.form.get('account_number')
        upi_pin = request.form.get('upi_pin')
        
        if not db.verify_upi_pin(account_number, upi_pin):
            return render_template('login.html', error="Invalid account number or UPI PIN")
        
        session['logged_in_account'] = account_number
        return redirect(url_for('transaction_history'))
        
    return render_template('login.html')

@app.route('/transaction_history')
def transaction_history():
    if 'logged_in_account' not in session:
        return redirect(url_for('login'))
    
    account_number = session['logged_in_account']
    transactions = db.get_transaction_history(account_number)
    account_details = db.get_account_details(account_number)
    
    return render_template('transaction_history.html', transactions=transactions, account=account_details)

@app.route('/logout')
def logout():
    session.pop('logged_in_account', None)
    return redirect(url_for('login'))

@app.route('/transaction_receipt/<transaction_id>')
def transaction_receipt(transaction_id):
    """Get transaction receipt details"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Get transaction details with account names
        cursor.execute('''
            SELECT t.transaction_id, t.from_account, t.to_account, t.amount, 
                   t.transaction_date, t.status,
                   af.name as from_name, at.name as to_name,
                   baf.account_type as from_type, bat.account_type as to_type
            FROM transactions t
            JOIN bank_accounts baf ON t.from_account = baf.account_number
            JOIN aadhaar af ON baf.aadhaar_id = af.aadhaar_id
            JOIN bank_accounts bat ON t.to_account = bat.account_number
            JOIN aadhaar at ON bat.aadhaar_id = at.aadhaar_id
            WHERE t.transaction_id = ?
        ''', (transaction_id,))
        
        transaction = cursor.fetchone()
        conn.close()
        
        if not transaction:
            return jsonify({'success': False, 'message': 'Transaction not found'})
        
        receipt_data = {
            'transaction_id': transaction[0],
            'from_account': transaction[1],
            'to_account': transaction[2],
            'amount': transaction[3],
            'transaction_date': transaction[4],
            'status': transaction[5],
            'from_name': transaction[6],
            'to_name': transaction[7],
            'from_type': transaction[8],
            'to_type': transaction[9]
        }
        
        return jsonify({'success': True, 'receipt': receipt_data})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error retrieving receipt: {str(e)}'})

@app.route('/verify_transaction', methods=['POST'])
def verify_transaction():
    """Verify transaction before processing"""
    try:
        data = request.get_json()
        customer_account = data.get('customer_account')
        merchant_account = data.get('merchant_account')
        amount = float(data.get('amount'))
        
        # Get current balances
        customer_details = db.get_account_details(customer_account)
        merchant_details = db.get_account_details(merchant_account)
        
        if not customer_details or not merchant_details:
            return jsonify({'success': False, 'message': 'Invalid account details'})
        
        customer_balance = customer_details[2]
        
        # Calculate final balances
        final_customer_balance = customer_balance - amount
        final_merchant_balance = merchant_details[2] + amount
        
        verification_data = {
            'customer_name': customer_details[3],
            'merchant_name': merchant_details[3],
            'amount': amount,
            'customer_current_balance': customer_balance,
            'customer_final_balance': final_customer_balance,
            'merchant_current_balance': merchant_details[2],
            'merchant_final_balance': final_merchant_balance,
            'sufficient_balance': customer_balance >= amount
        }
        
        return jsonify({'success': True, 'verification': verification_data})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Verification error: {str(e)}'})

@app.route('/health')
def health():
    return jsonify({'status': 'Main Payment Service Running', 'port': 5000})

@app.route('/session_state')
def session_state():
    """Return current session status for resuming flows on the front-end"""
    return jsonify({
        'merchant_logged_in': 'merchant_fingerprint' in session,
        'merchant_accounts': session.get('merchant_accounts', []),
        'customer_verified': 'customer_fingerprint' in session,
        'customer_accounts': session.get('customer_accounts', [])
    })

# ----- Forgot/Reset PIN Flow -----
@app.route('/reset_pin', methods=['GET'])
def reset_pin_page():
    # Clear any previous reset session
    session.pop('reset_fingerprint', None)
    session.pop('reset_accounts', None)
    return render_template('reset_pin.html')

@app.route('/reset_pin_scan', methods=['POST'])
def reset_pin_scan():
    try:
        sensor = get_sensor()
        fingerprint_data, message = sensor.scan_fingerprint()
        if fingerprint_data is None:
            return jsonify({'success': False, 'message': message})
        
        accounts = db.verify_fingerprint(fingerprint_data)
        if not accounts:
            return jsonify({'success': False, 'message': 'Fingerprint not recognized'})
        
        # Filter to customer accounts only
        customer_accounts = [acc for acc in accounts if acc[3].lower() == 'customer']
        if not customer_accounts:
            return jsonify({'success': False, 'message': 'No customer accounts linked to this fingerprint'})
        
        session['reset_fingerprint'] = fingerprint_data
        session['reset_accounts'] = [{
            'aadhaar_id': acc[0],
            'name': acc[1],
            'account_number': acc[2],
            'account_type': acc[3],
            'balance': acc[4],
            'bank_name': acc[5]
        } for acc in customer_accounts]
        
        return jsonify({'success': True, 'accounts': session['reset_accounts']})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/reset_pin_set', methods=['POST'])
def reset_pin_set():
    try:
        if 'reset_accounts' not in session:
            return jsonify({'success': False, 'message': 'Please verify fingerprint first'})
        data = request.get_json()
        account_number = data.get('account_number')
        new_pin = data.get('new_pin')
        
        if not account_number or not new_pin:
            return jsonify({'success': False, 'message': 'Account number and new PIN are required'})
        if not isinstance(new_pin, str) or not new_pin.isdigit() or len(new_pin) != 4:
            return jsonify({'success': False, 'message': 'PIN must be exactly 4 digits'})
        
        # Ensure account is part of verified accounts
        allowed = any(acc['account_number'] == account_number for acc in session['reset_accounts'])
        if not allowed:
            return jsonify({'success': False, 'message': 'Selected account not permitted'})
        
        ok = db.update_upi_pin(account_number, new_pin)
        if not ok:
            return jsonify({'success': False, 'message': 'Failed to update PIN'})
        
        # Clear reset session
        session.pop('reset_fingerprint', None)
        session.pop('reset_accounts', None)
        
        return jsonify({'success': True, 'message': 'PIN updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

# Create templates directory if it doesn't exist
templates_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
