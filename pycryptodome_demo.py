#!/usr/bin/env python3
"""
PyCryptodome Demo - Custom Cryptographic Protocol
Shows AES-GCM encryption with PBKDF2 key derivation and HMAC authentication
"""

from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256, HMAC
from Crypto.Random import get_random_bytes
import base64
import json

class SecureMessage:
    """Custom protocol using multiple crypto primitives"""
    
    def __init__(self, password: str):
        self.password = password.encode()
    
    def encrypt_message(self, plaintext: str) -> str:
        # Generate random salt and nonce
        salt = get_random_bytes(16)
        nonce = get_random_bytes(12)
        
        # Derive key using PBKDF2
        key = PBKDF2(self.password, salt, 32, count=100000, hmac_hash_module=SHA256)
        
        # Encrypt with AES-GCM
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ciphertext, auth_tag = cipher.encrypt_and_digest(plaintext.encode())
        
        # Create HMAC for additional authentication
        hmac = HMAC.new(key, digestmod=SHA256)
        hmac.update(salt + nonce + ciphertext + auth_tag)
        hmac_digest = hmac.digest()
        
        # Package everything
        encrypted_data = {
            'salt': base64.b64encode(salt).decode(),
            'nonce': base64.b64encode(nonce).decode(),
            'ciphertext': base64.b64encode(ciphertext).decode(),
            'auth_tag': base64.b64encode(auth_tag).decode(),
            'hmac': base64.b64encode(hmac_digest).decode()
        }
        
        return base64.b64encode(json.dumps(encrypted_data).encode()).decode()
    
    def decrypt_message(self, encrypted_message: str) -> str:
        # Unpack the data
        data = json.loads(base64.b64decode(encrypted_message).decode())
        salt = base64.b64decode(data['salt'])
        nonce = base64.b64decode(data['nonce'])
        ciphertext = base64.b64decode(data['ciphertext'])
        auth_tag = base64.b64decode(data['auth_tag'])
        received_hmac = base64.b64decode(data['hmac'])
        
        # Derive key
        key = PBKDF2(self.password, salt, 32, count=100000, hmac_hash_module=SHA256)
        
        # Verify HMAC
        hmac = HMAC.new(key, digestmod=SHA256)
        hmac.update(salt + nonce + ciphertext + auth_tag)
        hmac.verify(received_hmac)
        
        # Decrypt
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, auth_tag)
        
        return plaintext.decode()

if __name__ == "__main__":
    # Demo the custom protocol
    sm = SecureMessage("super_secret_password")
    
    message = "This is a secret message using custom crypto protocol!"
    print(f"Original: {message}")
    
    encrypted = sm.encrypt_message(message)
    print(f"Encrypted: {encrypted[:100]}...")
    
    decrypted = sm.decrypt_message(encrypted)
    print(f"Decrypted: {decrypted}")
    
    print("✅ Custom cryptographic protocol working!")