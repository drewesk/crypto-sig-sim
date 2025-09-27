#!/usr/bin/env python3
"""
Complete Secure Transaction Demo
Shows how PyCryptodome, ECDSA, and JWT work together in a real system
"""

import json
import time
from datetime import datetime
from pycryptodome_demo import SecureMessage
from ecdsa_demo import ECDSADemo
from jwt_demo import JWTDemo

class SecureTransactionSystem:
    """Simulates a complete secure transaction system"""
    
    def __init__(self):
        # Initialize our three crypto systems
        self.vault = SecureMessage("bank_master_key_2024")  # PyCryptodome for data encryption
        self.signer = ECDSADemo('P-256')                    # ECDSA for transaction signatures  
        self.auth = JWTDemo("jwt_secret_key_2024")          # JWT for user authentication
        
        # Generate signing keys
        self.signer.generate_keypair()
        
        print("🏦 Secure Transaction System Initialized")
        print("=" * 50)
    
    def user_login(self, username: str, password: str) -> dict:
        """Step 1: User authentication - Returns JWT token"""
        print(f"👤 User Login: {username}")
        
        # In real system, verify password against database
        # For demo, we'll assume login is successful
        
        user_data = {
            "user_id": "user_12345",
            "username": username,
            "role": "customer",
            "account_balance": 10000.00,
            "permissions": ["view_balance", "transfer_funds"]
        }
        
        # Create JWT token (this is like getting a digital ID badge)
        token_pair = self.auth.create_refresh_token_pair(user_data)
        
        print(f"  ✅ Login successful")
        print(f"  🎫 Access token issued (expires in 15 min)")
        print(f"  🔄 Refresh token issued (expires in 7 days)")
        
        return token_pair
    
    def create_transaction(self, access_token: str, recipient: str, amount: float) -> dict:
        """Step 2: Create a signed transaction"""
        print(f"\n💸 Creating Transaction")
        print(f"  To: {recipient}")
        print(f"  Amount: ${amount:.2f}")
        
        # Verify the access token first
        try:
            token_data = self.auth.decode_jwt(access_token)
            user_info = token_data['payload']
            print(f"  👤 Authorized user: {user_info['username']}")
        except ValueError as e:
            print(f"  ❌ Authentication failed: {e}")
            return {"error": "Invalid token"}
        
        # Create transaction data
        transaction = {
            "transaction_id": f"txn_{int(time.time())}",
            "from_user": user_info['user_id'], 
            "to_recipient": recipient,
            "amount": amount,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"
        }
        
        # Sign the transaction (prevents tampering/forgery)
        transaction_json = json.dumps(transaction, sort_keys=True)
        signature, tx_hash = self.signer.sign_message(transaction_json)
        
        transaction["signature"] = signature.hex()
        transaction["hash"] = tx_hash
        
        print(f"  📝 Transaction created: {transaction['transaction_id']}")
        print(f"  🔒 Transaction signed with ECDSA")
        print(f"  #️⃣ Hash: {tx_hash[:16]}...")
        
        return transaction
    
    def encrypt_sensitive_data(self, transaction: dict) -> str:
        """Step 3: Encrypt transaction for storage/transmission"""
        print(f"\n🔐 Encrypting Transaction Data")
        
        # Convert transaction to JSON
        transaction_data = json.dumps(transaction)
        
        # Encrypt using our secure vault (PyCryptodome)
        encrypted_data = self.vault.encrypt_message(transaction_data)
        
        print(f"  ✅ Transaction encrypted for secure storage")
        print(f"  📦 Encrypted size: {len(encrypted_data)} characters")
        
        return encrypted_data
    
    def verify_and_decrypt_transaction(self, encrypted_data: str) -> dict:
        """Step 4: Decrypt and verify transaction integrity"""
        print(f"\n🔍 Verifying and Decrypting Transaction")
        
        # Decrypt the data
        decrypted_json = self.vault.decrypt_message(encrypted_data)
        transaction = json.loads(decrypted_json)
        
        print(f"  ✅ Transaction decrypted successfully")
        print(f"  📄 Transaction ID: {transaction['transaction_id']}")
        
        # Verify the signature
        signature_bytes = bytes.fromhex(transaction['signature'])
        transaction_copy = transaction.copy()
        
        # Remove signature for verification (sign original data)
        del transaction_copy['signature'] 
        del transaction_copy['hash']
        transaction_json = json.dumps(transaction_copy, sort_keys=True)
        
        is_valid = self.signer.verify_signature(transaction_json, signature_bytes)
        
        print(f"  🔏 Signature verification: {'✅ Valid' if is_valid else '❌ Invalid'}")
        
        return transaction
    
    def complete_secure_transaction_flow(self):
        """Demonstrate complete secure transaction flow"""
        print("🚀 COMPLETE SECURE TRANSACTION SIMULATION")
        print("=" * 60)
        
        # Step 1: User Authentication (JWT)
        tokens = self.user_login("alice_doe", "secure_password_123")
        
        # Step 2: Create & Sign Transaction (ECDSA) 
        transaction = self.create_transaction(
            tokens['access_token'], 
            "bob_smith@bank.com", 
            250.00
        )
        
        if 'error' in transaction:
            return
        
        # Step 3: Encrypt for Storage (PyCryptodome)
        encrypted_tx = self.encrypt_sensitive_data(transaction)
        
        # Simulate storing/transmitting encrypted data...
        print(f"\n📡 Transmitting encrypted transaction to secure server...")
        time.sleep(1)
        
        # Step 4: Decrypt and Verify on Server Side
        verified_tx = self.verify_and_decrypt_transaction(encrypted_tx)
        
        print(f"\n🎉 TRANSACTION COMPLETE!")
        print(f"  💰 Amount: ${verified_tx['amount']:.2f}")
        print(f"  👤 From: {verified_tx['from_user']}")
        print(f"  📧 To: {verified_tx['to_recipient']}")
        print(f"  ⏰ Time: {verified_tx['timestamp']}")
        print(f"  🔒 Security: Authenticated ✅ Signed ✅ Encrypted ✅")

if __name__ == "__main__":
    # Run the complete simulation
    system = SecureTransactionSystem()
    system.complete_secure_transaction_flow()