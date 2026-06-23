from flask import Flask, render_template, request, jsonify
from database import Database
import os

app = Flask(__name__)
db = Database()

@app.route('/')
def index():
    return render_template('database_viewer.html')

@app.route('/get_all_data')
def get_all_data():
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Get all Aadhaar data
        cursor.execute("SELECT aadhaar_id, name, dob, address, mobile, created_at FROM aadhaar")
        aadhaar_data = cursor.fetchall()
        
        # Get all Bank Accounts data
        cursor.execute("""
            SELECT ba.account_number, ba.aadhaar_id, ba.account_type, ba.balance, 
                   a.name, ba.created_at
            FROM bank_accounts ba 
            JOIN aadhaar a ON ba.aadhaar_id = a.aadhaar_id
        """)
        accounts_data = cursor.fetchall()
        
        # Get all Transactions data
        cursor.execute("""
            SELECT t.transaction_id, t.from_account, t.to_account, t.amount, 
                   t.transaction_date, t.status,
                   af.name as from_name, at.name as to_name
            FROM transactions t
            JOIN bank_accounts baf ON t.from_account = baf.account_number
            JOIN aadhaar af ON baf.aadhaar_id = af.aadhaar_id
            JOIN bank_accounts bat ON t.to_account = bat.account_number
            JOIN aadhaar at ON bat.aadhaar_id = at.aadhaar_id
            ORDER BY t.transaction_date DESC
        """)
        transactions_data = cursor.fetchall()
        
        # Get admin data
        cursor.execute("SELECT username, created_at FROM admin")
        admin_data = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'success': True,
            'aadhaar': aadhaar_data,
            'accounts': accounts_data,
            'transactions': transactions_data,
            'admin': admin_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_stats')
def get_stats():
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) FROM aadhaar")
        total_aadhaar = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bank_accounts WHERE account_type = 'Customer'")
        total_customers = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bank_accounts WHERE account_type = 'Merchant'")
        total_merchants = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions")
        total_transactions = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(amount) FROM transactions")
        total_amount = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_aadhaar': total_aadhaar,
                'total_customers': total_customers,
                'total_merchants': total_merchants,
                'total_transactions': total_transactions,
                'total_amount': total_amount
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/health')
def health():
    return jsonify({'status': 'Database Viewer Service Running', 'port': 5003})

# Create templates directory if it doesn't exist
templates_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

if __name__ == '__main__':
    app.run(debug=True, port=5003, host='0.0.0.0')
