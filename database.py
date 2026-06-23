import sqlite3
import hashlib
import secrets
from datetime import datetime

class Database:
    def __init__(self, db_name='payment_system.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create Aadhaar table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aadhaar (
                aadhaar_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                dob TEXT NOT NULL,
                address TEXT NOT NULL,
                mobile TEXT NOT NULL,
                fingerprint_hash TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create Bank Accounts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bank_accounts (
                account_number TEXT PRIMARY KEY,
                aadhaar_id TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                account_type TEXT NOT NULL,
                balance REAL DEFAULT 0.0,
                upi_pin_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (aadhaar_id) REFERENCES aadhaar (aadhaar_id)
            )
        ''')
        
        # Create Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                from_account TEXT NOT NULL,
                to_account TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'SUCCESS',
                FOREIGN KEY (from_account) REFERENCES bank_accounts (account_number),
                FOREIGN KEY (to_account) REFERENCES bank_accounts (account_number)
            )
        ''')
        
        # Create Admin table (for bank admin)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Create default admin if not exists
        self.create_default_admin()
    
    def create_default_admin(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if admin exists
        cursor.execute('SELECT COUNT(*) FROM admin')
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            # Create default admin (username: admin, password: admin123)
            password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute('''
                INSERT INTO admin (username, password_hash) VALUES (?, ?)
            ''', ('admin', password_hash))
            conn.commit()
            print("Default admin created - Username: admin, Password: admin123")
        
        conn.close()
    
    def generate_aadhaar_id(self):
        """Generate a unique 12-digit Aadhaar ID"""
        while True:
            aadhaar_id = ''.join([str(secrets.randbelow(10)) for _ in range(12)])
            # Check if this ID already exists
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM aadhaar WHERE aadhaar_id = ?', (aadhaar_id,))
            if cursor.fetchone()[0] == 0:
                conn.close()
                return aadhaar_id
            conn.close()
    
    def generate_account_number(self):
        """Generate a unique account number"""
        while True:
            account_number = ''.join([str(secrets.randbelow(10)) for _ in range(10)])
            # Check if this account number already exists
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM bank_accounts WHERE account_number = ?', (account_number,))
            if cursor.fetchone()[0] == 0:
                conn.close()
                return account_number
            conn.close()
    
    def generate_transaction_id(self):
        """Generate a unique transaction ID"""
        return 'TXN' + ''.join([str(secrets.randbelow(10)) for _ in range(10)])
    
    def hash_fingerprint(self, fingerprint_data):
        """Hash fingerprint data for secure storage"""
        return hashlib.sha256(fingerprint_data.encode()).hexdigest()
    
    def hash_pin(self, pin):
        """Hash UPI PIN for secure storage"""
        return hashlib.sha256(pin.encode()).hexdigest()
    
    def register_aadhaar(self, name, dob, address, mobile, fingerprint_data):
        """Register new Aadhaar with fingerprint"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        fingerprint_hash = self.hash_fingerprint(fingerprint_data)
        
        # Check if fingerprint already exists
        cursor.execute('SELECT aadhaar_id FROM aadhaar WHERE fingerprint_hash = ?', (fingerprint_hash,))
        existing = cursor.fetchone()
        
        if existing:
            conn.close()
            return None, "Fingerprint already registered"
        
        aadhaar_id = self.generate_aadhaar_id()
        
        try:
            cursor.execute('''
                INSERT INTO aadhaar (aadhaar_id, name, dob, address, mobile, fingerprint_hash)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (aadhaar_id, name, dob, address, mobile, fingerprint_hash))
            conn.commit()
            conn.close()
            return aadhaar_id, "Registration successful"
        except Exception as e:
            conn.close()
            return None, f"Registration failed: {str(e)}"
    
    def create_bank_account(self, aadhaar_id, bank_name, account_type, upi_pin):
        """Create new bank account"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Verify Aadhaar exists
        cursor.execute('SELECT name FROM aadhaar WHERE aadhaar_id = ?', (aadhaar_id,))
        aadhaar_data = cursor.fetchone()
        
        if not aadhaar_data:
            conn.close()
            return None, "Invalid Aadhaar ID"
        
        account_number = self.generate_account_number()
        pin_hash = self.hash_pin(upi_pin)
        
        # Set initial balance (merchants get 50000, customers get 10000)
        initial_balance = 50000.0 if account_type.lower() == 'merchant' else 10000.0
        
        try:
            cursor.execute('''
                INSERT INTO bank_accounts (account_number, aadhaar_id, bank_name, account_type, balance, upi_pin_hash)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (account_number, aadhaar_id, bank_name, account_type, initial_balance, pin_hash))
            conn.commit()
            conn.close()
            return account_number, "Account created successfully"
        except Exception as e:
            conn.close()
            return None, f"Account creation failed: {str(e)}"
    
    def verify_fingerprint(self, fingerprint_data):
        """Verify fingerprint and return associated accounts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        fingerprint_hash = self.hash_fingerprint(fingerprint_data)
        
        cursor.execute('''
            SELECT a.aadhaar_id, a.name, ba.account_number, ba.account_type, ba.balance, ba.bank_name
            FROM aadhaar a
            JOIN bank_accounts ba ON a.aadhaar_id = ba.aadhaar_id
            WHERE a.fingerprint_hash = ?
        ''', (fingerprint_hash,))
        
        accounts = cursor.fetchall()
        conn.close()
        
        return accounts
    
    def verify_upi_pin(self, account_number, upi_pin):
        """Verify UPI PIN for an account"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        pin_hash = self.hash_pin(upi_pin)
        cursor.execute('SELECT account_number FROM bank_accounts WHERE account_number = ? AND upi_pin_hash = ?', 
                      (account_number, pin_hash))
        
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    
    def process_payment(self, from_account, to_account, amount):
        """Process payment transaction with comprehensive validation"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Validate amount
            if amount <= 0:
                conn.close()
                return None, "Amount must be greater than zero"
            
            if amount > 100000:  # Maximum transaction limit
                conn.close()
                return None, "Transaction amount exceeds maximum limit of ₹1,00,000"
            
            # Verify sender account exists and get balance
            cursor.execute('SELECT balance, account_type FROM bank_accounts WHERE account_number = ?', (from_account,))
            sender_data = cursor.fetchone()
            
            if not sender_data:
                conn.close()
                return None, "Sender account not found"
            
            sender_balance, sender_type = sender_data
            
            # Verify receiver account exists
            cursor.execute('SELECT account_type FROM bank_accounts WHERE account_number = ?', (to_account,))
            receiver_data = cursor.fetchone()
            
            if not receiver_data:
                conn.close()
                return None, "Merchant account not found"
            
            receiver_type = receiver_data[0]
            
            # Validate transaction types
            if sender_type.lower() != 'customer':
                conn.close()
                return None, "Only customer accounts can make payments"
            
            if receiver_type.lower() != 'merchant':
                conn.close()
                return None, "Payments can only be made to merchant accounts"
            
            # Check sender balance
            if sender_balance < amount:
                conn.close()
                return None, f"Insufficient balance. Available: ₹{sender_balance:.2f}, Required: ₹{amount:.2f}"
            
            # Prevent self-transaction
            if from_account == to_account:
                conn.close()
                return None, "Cannot transfer to the same account"
            
            # Update balances
            cursor.execute('UPDATE bank_accounts SET balance = balance - ? WHERE account_number = ?', 
                          (amount, from_account))
            cursor.execute('UPDATE bank_accounts SET balance = balance + ? WHERE account_number = ?', 
                          (amount, to_account))
            
            # Create transaction record
            transaction_id = self.generate_transaction_id()
            cursor.execute('''
                INSERT INTO transactions (transaction_id, from_account, to_account, amount)
                VALUES (?, ?, ?, ?)
            ''', (transaction_id, from_account, to_account, amount))
            
            conn.commit()
            conn.close()
            return transaction_id, f"Payment of ₹{amount:.2f} successful"
            
        except Exception as e:
            conn.rollback()
            conn.close()
            return None, f"Payment failed: {str(e)}"
    
    def get_account_details(self, account_number):
        """Get account details"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ba.account_number, ba.account_type, ba.balance, a.name, a.aadhaar_id, ba.bank_name
            FROM bank_accounts ba
            JOIN aadhaar a ON ba.aadhaar_id = a.aadhaar_id
            WHERE ba.account_number = ?
        ''', (account_number,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result
    
    def get_transaction_history(self, account_number):
        """Get transaction history for an account"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT transaction_id, from_account, to_account, amount, transaction_date, status
            FROM transactions
            WHERE from_account = ? OR to_account = ?
            ORDER BY transaction_date DESC
        ''', (account_number, account_number))
        
        transactions = cursor.fetchall()
        conn.close()
        
        return transactions
    
    def create_demo_data(self):
        """Create demo data for testing the system"""
        try:
            # Demo Aadhaar registrations with matching fingerprints
            demo_users = [
                {
                    'name': 'John Doe',
                    'dob': '1990-05-15',
                    'address': '123 Main Street, Mumbai, Maharashtra 400001',
                    'mobile': '9876543210',
                    'fingerprint': 'FP_000001'
                },
                {
                    'name': 'Jane Smith',
                    'dob': '1985-08-22',
                    'address': '456 Park Avenue, Delhi, Delhi 110001',
                    'mobile': '9876543211',
                    'fingerprint': 'FP_000002'
                },
                {
                    'name': 'Store Owner',
                    'dob': '1975-12-10',
                    'address': '789 Market Road, Bangalore, Karnataka 560001',
                    'mobile': '9876543212',
                    'fingerprint': 'FP_000003'
                },
                {
                    'name': 'Cafe Manager',
                    'dob': '1988-03-18',
                    'address': '321 Coffee Street, Pune, Maharashtra 411001',
                    'mobile': '9876543213',
                    'fingerprint': 'FP_000004'
                }
            ]
            
            created_accounts = []
            
            for user in demo_users:
                # Register Aadhaar
                aadhaar_id, message = self.register_aadhaar(
                    user['name'], user['dob'], user['address'], 
                    user['mobile'], user['fingerprint']
                )
                
                if aadhaar_id:
                    # Create customer account for first two users
                    if user['name'] in ['John Doe', 'Jane Smith']:
                        acc_num, acc_msg = self.create_bank_account(aadhaar_id, 'Customer', '1234')
                        if acc_num:
                            created_accounts.append(f"Customer: {user['name']} - {acc_num}")
                    
                    # Create merchant account for last two users
                    if user['name'] in ['Store Owner', 'Cafe Manager']:
                        acc_num, acc_msg = self.create_bank_account(aadhaar_id, 'Merchant', '5678')
                        if acc_num:
                            created_accounts.append(f"Merchant: {user['name']} - {acc_num}")
            
            return created_accounts
            
        except Exception as e:
            return [f"Demo data creation failed: {str(e)}"]

    def update_upi_pin(self, account_number: str, new_pin: str):
        """Update the UPI PIN for an account.
        Returns True on success, False if account not found or error.
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            new_hash = self.hash_pin(new_pin)
            cursor.execute('UPDATE bank_accounts SET upi_pin_hash = ? WHERE account_number = ?', (new_hash, account_number))
            if cursor.rowcount == 0:
                conn.close()
                return False
            conn.commit()
            conn.close()
            return True
        except Exception:
            try:
                conn.rollback()
                conn.close()
            except Exception:
                pass
            return False
