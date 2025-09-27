#!/usr/bin/env python3
"""
ECDSA Demo - Elliptic Curve Digital Signatures
Shows key generation, signing, verification, and curve parameters
"""

from Crypto.PublicKey import ECC
from Crypto.Signature import DSS
from Crypto.Hash import SHA256
import hashlib
import binascii

class ECDSADemo:
    """ECDSA operations with different curves and formats"""
    
    def __init__(self, curve='P-256'):
        """Initialize with specified curve (P-256, P-384, P-521)"""
        self.curve = curve
        self.private_key = None
        self.public_key = None
        
    def generate_keypair(self):
        """Generate ECDSA key pair"""
        self.private_key = ECC.generate(curve=self.curve)
        self.public_key = self.private_key.public_key()
        return self.private_key, self.public_key
    
    def get_key_info(self):
        """Get detailed key information"""
        if not self.private_key:
            return "No key generated yet"
            
        # Get key size from curve name
        curve_sizes = {'P-256': 256, 'P-384': 384, 'P-521': 521}
        key_size = curve_sizes.get(self.curve, 256)
        
        info = {
            'curve': self.private_key.curve,
            'private_key_hex': hex(self.private_key.d),
            'public_key_x': hex(self.public_key.pointQ.x),
            'public_key_y': hex(self.public_key.pointQ.y),
            'key_size': key_size
        }
        return info
    
    def sign_message(self, message: str) -> tuple:
        """Sign a message and return signature + hash"""
        if not self.private_key:
            raise ValueError("No private key available")
            
        # Hash the message
        hash_obj = SHA256.new(message.encode())
        
        # Create signature
        signer = DSS.new(self.private_key, 'fips-186-3')
        signature = signer.sign(hash_obj)
        
        return signature, hash_obj.hexdigest()
    
    def verify_signature(self, message: str, signature: bytes) -> bool:
        """Verify a signature"""
        if not self.public_key:
            raise ValueError("No public key available")
            
        # Hash the message
        hash_obj = SHA256.new(message.encode())
        
        # Verify signature
        verifier = DSS.new(self.public_key, 'fips-186-3')
        try:
            verifier.verify(hash_obj, signature)
            return True
        except ValueError:
            return False
    
    def export_keys(self):
        """Export keys in PEM format"""
        if not self.private_key:
            return None, None
            
        private_pem = self.private_key.export_key(format='PEM')
        public_pem = self.public_key.export_key(format='PEM')
        
        return private_pem, public_pem
    
    def demonstrate_signature_components(self, message: str):
        """Show the mathematical components of ECDSA"""
        signature, msg_hash = self.sign_message(message)
        
        # DSS signatures are in DER format, let's parse them properly
        try:
            from Crypto.Util.asn1 import DerSequence
            seq = DerSequence()
            seq.decode(signature)
            r, s = seq[0], seq[1]
            signature_r = hex(r)
            signature_s = hex(s)
        except:
            # If DER parsing fails, show the raw signature
            signature_r = binascii.hexlify(signature[:len(signature)//2]).decode()
            signature_s = binascii.hexlify(signature[len(signature)//2:]).decode()
        
        return {
            'message': message,
            'message_hash': msg_hash,
            'signature_r': signature_r,
            'signature_s': signature_s,
            'signature_hex': binascii.hexlify(signature).decode(),
            'signature_length': len(signature),
            'curve_params': {
                'name': self.curve,
                'field_size': {'P-256': 256, 'P-384': 384, 'P-521': 521}.get(self.curve, 256)
            }
        }

def compare_curves():
    """Compare different ECDSA curves"""
    curves = ['P-256', 'P-384', 'P-521']
    message = "Test message for curve comparison"
    
    results = {}
    for curve in curves:
        ecdsa = ECDSADemo(curve)
        ecdsa.generate_keypair()
        signature, _ = ecdsa.sign_message(message)
        
        results[curve] = {
            'key_size_bits': {'P-256': 256, 'P-384': 384, 'P-521': 521}.get(curve, 256),
            'signature_length': len(signature),
            'verified': ecdsa.verify_signature(message, signature)
        }
    
    return results

if __name__ == "__main__":
    print("🔐 ECDSA Demonstration")
    print("=" * 50)
    
    # Create ECDSA instance
    ecdsa = ECDSADemo('P-256')
    ecdsa.generate_keypair()
    
    # Show key information
    print("📋 Key Information:")
    key_info = ecdsa.get_key_info()
    for key, value in key_info.items():
        print(f"  {key}: {value}")
    
    print("\n🔏 Signing and Verification:")
    message = "Hello, this is a message to sign with ECDSA!"
    
    # Sign message
    signature, msg_hash = ecdsa.sign_message(message)
    print(f"  Message: {message}")
    print(f"  SHA256 Hash: {msg_hash}")
    print(f"  Signature Length: {len(signature)} bytes")
    print(f"  Signature (hex): {binascii.hexlify(signature).decode()[:64]}...")
    
    # Verify signature
    is_valid = ecdsa.verify_signature(message, signature)
    print(f"  Signature Valid: {'✅' if is_valid else '❌'}")
    
    # Test with tampered message
    tampered = ecdsa.verify_signature("Tampered message", signature)
    print(f"  Tampered Message Valid: {'✅' if tampered else '❌'}")
    
    print("\n📊 Signature Components:")
    components = ecdsa.demonstrate_signature_components(message)
    print(f"  r: {components['signature_r'][:32]}...")
    print(f"  s: {components['signature_s'][:32]}...")
    
    print("\n🔄 Curve Comparison:")
    comparison = compare_curves()
    for curve, data in comparison.items():
        print(f"  {curve}: {data['key_size_bits']} bits, sig: {data['signature_length']} bytes")
    
    print("\n✅ ECDSA demonstration complete!")