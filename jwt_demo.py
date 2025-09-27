#!/usr/bin/env python3
"""
JWT Demo - JSON Web Tokens
Shows token creation, verification, claims, and security features
"""

import json
import base64
import hmac
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class JWTDemo:
    """JWT implementation with various algorithms and security features"""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode()
        
    def base64url_encode(self, data: bytes) -> str:
        """Base64URL encoding (RFC 7515)"""
        return base64.urlsafe_b64encode(data).decode().rstrip('=')
    
    def base64url_decode(self, data: str) -> bytes:
        """Base64URL decoding with padding"""
        # Add padding if needed
        missing_padding = len(data) % 4
        if missing_padding:
            data += '=' * (4 - missing_padding)
        return base64.urlsafe_b64decode(data)
    
    def create_jwt(self, payload: Dict[str, Any], algorithm: str = 'HS256', 
                   expires_in_minutes: int = 60) -> str:
        """Create a JWT token with specified claims"""
        
        # JWT Header
        header = {
            "alg": algorithm,
            "typ": "JWT"
        }
        
        # Add standard claims to payload
        now = int(time.time())
        payload.update({
            "iat": now,  # Issued at
            "exp": now + (expires_in_minutes * 60),  # Expiration
            "nbf": now,  # Not before
        })
        
        # Encode header and payload
        header_encoded = self.base64url_encode(json.dumps(header).encode())
        payload_encoded = self.base64url_encode(json.dumps(payload).encode())
        
        # Create signature
        message = f"{header_encoded}.{payload_encoded}"
        
        if algorithm == 'HS256':
            signature = hmac.new(
                self.secret_key,
                message.encode(),
                hashlib.sha256
            ).digest()
        elif algorithm == 'HS512':
            signature = hmac.new(
                self.secret_key,
                message.encode(),
                hashlib.sha512
            ).digest()
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        signature_encoded = self.base64url_encode(signature)
        
        return f"{message}.{signature_encoded}"
    
    def decode_jwt(self, token: str, verify_signature: bool = True) -> Dict[str, Any]:
        """Decode and verify JWT token"""
        try:
            header_b64, payload_b64, signature_b64 = token.split('.')
        except ValueError:
            raise ValueError("Invalid JWT format")
        
        # Decode header and payload
        header = json.loads(self.base64url_decode(header_b64))
        payload = json.loads(self.base64url_decode(payload_b64))
        
        if verify_signature:
            # Verify signature
            message = f"{header_b64}.{payload_b64}"
            algorithm = header.get('alg')
            
            if algorithm == 'HS256':
                expected_sig = hmac.new(
                    self.secret_key,
                    message.encode(),
                    hashlib.sha256
                ).digest()
            elif algorithm == 'HS512':
                expected_sig = hmac.new(
                    self.secret_key,
                    message.encode(),
                    hashlib.sha512
                ).digest()
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            received_sig = self.base64url_decode(signature_b64)
            
            if not hmac.compare_digest(expected_sig, received_sig):
                raise ValueError("Invalid signature")
            
            # Check expiration
            if 'exp' in payload:
                if time.time() > payload['exp']:
                    raise ValueError("Token has expired")
            
            # Check not before
            if 'nbf' in payload:
                if time.time() < payload['nbf']:
                    raise ValueError("Token not yet valid")
        
        return {
            'header': header,
            'payload': payload,
            'signature_valid': verify_signature
        }
    
    def inspect_token(self, token: str) -> Dict[str, Any]:
        """Inspect token without verification (for debugging)"""
        parts = token.split('.')
        if len(parts) != 3:
            return {"error": "Invalid JWT format"}
        
        try:
            header = json.loads(self.base64url_decode(parts[0]))
            payload = json.loads(self.base64url_decode(parts[1]))
            
            # Add human-readable timestamps
            if 'iat' in payload:
                payload['iat_readable'] = datetime.fromtimestamp(payload['iat']).isoformat()
            if 'exp' in payload:
                payload['exp_readable'] = datetime.fromtimestamp(payload['exp']).isoformat()
            if 'nbf' in payload:
                payload['nbf_readable'] = datetime.fromtimestamp(payload['nbf']).isoformat()
            
            return {
                'header': header,
                'payload': payload,
                'signature_length': len(parts[2])
            }
        except Exception as e:
            return {"error": f"Failed to decode: {str(e)}"}
    
    def create_refresh_token_pair(self, user_data: Dict[str, Any]) -> Dict[str, str]:
        """Create access and refresh token pair"""
        # Short-lived access token (15 minutes)
        access_payload = {
            **user_data,
            'token_type': 'access'
        }
        access_token = self.create_jwt(access_payload, expires_in_minutes=15)
        
        # Long-lived refresh token (7 days)
        refresh_payload = {
            'user_id': user_data.get('user_id'),
            'token_type': 'refresh'
        }
        refresh_token = self.create_jwt(refresh_payload, expires_in_minutes=7*24*60)
        
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'expires_in': 15 * 60  # seconds
        }

def demonstrate_jwt_security():
    """Demonstrate various JWT security scenarios"""
    jwt_handler = JWTDemo("super_secret_key_that_should_be_strong")
    
    print("🔐 JWT Security Demonstration")
    print("=" * 50)
    
    # Create a token
    user_payload = {
        "user_id": "12345",
        "username": "alice",
        "role": "admin",
        "permissions": ["read", "write", "delete"]
    }
    
    token = jwt_handler.create_jwt(user_payload, algorithm='HS256')
    print(f"📝 Created JWT Token:\n  {token[:50]}...\n")
    
    # Inspect token
    inspection = jwt_handler.inspect_token(token)
    print("🔍 Token Inspection:")
    print(f"  Algorithm: {inspection['header']['alg']}")
    print(f"  User: {inspection['payload']['username']}")
    print(f"  Role: {inspection['payload']['role']}")
    print(f"  Issued: {inspection['payload']['iat_readable']}")
    print(f"  Expires: {inspection['payload']['exp_readable']}")
    
    # Verify token
    print(f"\n✅ Token Verification:")
    try:
        decoded = jwt_handler.decode_jwt(token)
        print(f"  Valid: ✅")
        print(f"  User ID: {decoded['payload']['user_id']}")
        print(f"  Permissions: {decoded['payload']['permissions']}")
    except ValueError as e:
        print(f"  Valid: ❌ ({e})")
    
    # Test tampering
    print(f"\n🚫 Tampering Test:")
    tampered_token = token[:-10] + "tampered123"
    try:
        jwt_handler.decode_jwt(tampered_token)
        print(f"  Tampered token accepted: ❌ (SECURITY BUG!)")
    except ValueError:
        print(f"  Tampered token rejected: ✅")
    
    # Test different algorithms
    print(f"\n🔄 Algorithm Comparison:")
    for alg in ['HS256', 'HS512']:
        test_token = jwt_handler.create_jwt({"test": "data"}, algorithm=alg)
        decoded = jwt_handler.decode_jwt(test_token)
        print(f"  {alg}: Token length {len(test_token)}, Valid: ✅")
    
    # Create token pair
    print(f"\n🔑 Token Pair (Access + Refresh):")
    token_pair = jwt_handler.create_refresh_token_pair(user_payload)
    print(f"  Access Token: {token_pair['access_token'][:40]}...")
    print(f"  Refresh Token: {token_pair['refresh_token'][:40]}...")
    print(f"  Expires in: {token_pair['expires_in']} seconds")

if __name__ == "__main__":
    demonstrate_jwt_security()