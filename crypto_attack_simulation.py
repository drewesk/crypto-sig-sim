#!/usr/bin/env python3
"""
Crypto Attack Simulation - Red Team vs Blue Team
Shows common attack vectors and how to defend against them
"""

import json
import time
import hashlib
import random
import string
from datetime import datetime, timedelta
from secure_transaction_demo import SecureTransactionSystem
from jwt_demo import JWTDemo
from ecdsa_demo import ECDSADemo
from pycryptodome_demo import SecureMessage

class CryptoAttacker:
    """Simulates various crypto attacks (Red Team)"""
    
    def __init__(self):
        self.attack_results = []
        print("🔴 RED TEAM: Crypto Attacker Initialized")
        print("Target: Secure Transaction System")
    
    def attack_1_weak_passwords(self, system):
        """Attack #1: Weak Password/Key Attacks"""
        print("\n🎯 ATTACK #1: Weak Password Brute Force")
        print("-" * 45)
        
        # Common weak passwords hackers try
        common_passwords = [
            "password", "123456", "admin", "root", "test",
            "password123", "qwerty", "letmein", "welcome"
        ]
        
        print("🔍 Attempting to crack encryption with weak passwords...")
        
        # Try to decrypt with common passwords
        test_message = "Secret bank account: 123-456-789"
        weak_vault = SecureMessage("password123")  # Weak password
        encrypted = weak_vault.encrypt_message(test_message)
        
        start_time = time.time()
        for password in common_passwords:
            try:
                attacker_vault = SecureMessage(password)
                decrypted = attacker_vault.decrypt_message(encrypted)
                print(f"  💀 CRACKED! Password: '{password}' -> '{decrypted}'")
                return {"success": True, "method": "weak_password", "time": time.time() - start_time}
            except:
                continue
        
        print("  ✅ Attack failed - strong password protected the data")
        return {"success": False, "method": "weak_password"}
    
    def attack_2_jwt_vulnerabilities(self):
        """Attack #2: JWT Token Attacks"""
        print("\n🎯 ATTACK #2: JWT Token Manipulation")
        print("-" * 42)
        
        # Create a legitimate JWT
        auth = JWTDemo("secret_key")
        legit_token = auth.create_jwt({"user": "alice", "role": "user"})
        
        print("🔍 Original token role: user")
        
        # Attack 2a: Try to change algorithm to "none" 
        print("\n  Attack 2a: Algorithm Confusion (alg: none)")
        try:
            # Split token parts
            header, payload, signature = legit_token.split('.')
            
            # Decode and modify header
            import base64
            header_decoded = json.loads(base64.urlsafe_b64decode(header + '=='))
            header_decoded['alg'] = 'none'  # Dangerous!
            
            # Create malicious token with no signature
            malicious_header = base64.urlsafe_b64encode(
                json.dumps(header_decoded).encode()
            ).decode().rstrip('=')
            
            malicious_token = f"{malicious_header}.{payload}."
            print(f"    💀 Malicious token created (no signature)")
            
            # Try to use it (should fail with good implementation)
            try:
                decoded = auth.decode_jwt(malicious_token)
                print("    💀 CRITICAL: Attack succeeded! System vulnerable!")
            except:
                print("    ✅ Attack blocked - good signature verification")
        except Exception as e:
            print(f"    ✅ Attack failed: {e}")
        
        # Attack 2b: Try to modify payload (privilege escalation)
        print("\n  Attack 2b: Payload Modification (privilege escalation)")
        try:
            header, payload, signature = legit_token.split('.')
            
            # Decode payload
            payload_decoded = json.loads(base64.urlsafe_b64decode(payload + '=='))
            print(f"    Original role: {payload_decoded.get('role', 'N/A')}")
            
            # Modify role to admin
            payload_decoded['role'] = 'admin'
            malicious_payload = base64.urlsafe_b64encode(
                json.dumps(payload_decoded).encode()
            ).decode().rstrip('=')
            
            malicious_token = f"{header}.{malicious_payload}.{signature}"
            
            # Try to verify (should fail)
            try:
                decoded = auth.decode_jwt(malicious_token)
                print("    💀 CRITICAL: Privilege escalation succeeded!")
            except:
                print("    ✅ Attack blocked - signature verification caught tampering")
        except Exception as e:
            print(f"    ✅ Attack failed: {e}")
    
    def attack_3_timing_attacks(self):
        """Attack #3: Timing Side-Channel Attacks"""
        print("\n🎯 ATTACK #3: Timing Side-Channel Analysis")
        print("-" * 47)
        
        print("🔍 Measuring signature verification times...")
        
        signer = ECDSADemo('P-256')
        signer.generate_keypair()
        
        message = "Transfer $1000 to attacker account"
        signature, _ = signer.sign_message(message)
        
        # Time valid signature verification
        valid_times = []
        for i in range(100):
            start = time.perf_counter()
            result = signer.verify_signature(message, signature)
            end = time.perf_counter()
            valid_times.append(end - start)
        
        # Time invalid signature verification
        invalid_signature = b'fake_signature_data_' + signature[20:]
        invalid_times = []
        for i in range(100):
            start = time.perf_counter()
            try:
                result = signer.verify_signature(message, invalid_signature)
            except:
                pass
            end = time.perf_counter()
            invalid_times.append(end - start)
        
        avg_valid = sum(valid_times) / len(valid_times)
        avg_invalid = sum(invalid_times) / len(invalid_times)
        
        print(f"  Valid signature avg time:   {avg_valid*1000000:.2f} μs")
        print(f"  Invalid signature avg time: {avg_invalid*1000000:.2f} μs")
        
        if abs(avg_valid - avg_invalid) > 0.00001:  # 10μs difference
            print("  ⚠️  Timing difference detected - potential side channel!")
        else:
            print("  ✅ No significant timing difference - well protected")
    
    def attack_4_replay_attacks(self, system):
        """Attack #4: Replay Attacks"""
        print("\n🎯 ATTACK #4: Transaction Replay Attack")
        print("-" * 43)
        
        print("🔍 Intercepting and replaying transaction...")
        
        # Simulate intercepting a transaction
        tokens = system.user_login("victim_alice", "password")
        original_tx = system.create_transaction(
            tokens['access_token'], 
            "attacker@evil.com", 
            50.00
        )
        
        print(f"  📡 Intercepted transaction: ${original_tx['amount']}")
        
        # Attempt replay attack (send same transaction again)
        print("  🔄 Attempting replay attack...")
        time.sleep(2)  # Wait a bit
        
        # Check if transaction has timestamp/nonce protection
        if 'timestamp' in original_tx:
            tx_time = datetime.fromisoformat(original_tx['timestamp'])
            now = datetime.now()
            age_seconds = (now - tx_time).total_seconds()
            
            if age_seconds > 30:  # Transaction too old
                print("  ✅ Replay blocked - transaction timestamp expired")
            else:
                print("  ⚠️  Replay might succeed - weak timestamp validation")
        else:
            print("  💀 No timestamp protection - vulnerable to replay!")
    
    def attack_5_key_extraction(self):
        """Attack #5: Private Key Extraction Attempts"""
        print("\n🎯 ATTACK #5: Private Key Extraction")
        print("-" * 40)
        
        signer = ECDSADemo('P-256')
        signer.generate_keypair()
        
        print("🔍 Attempting to extract private key from signatures...")
        
        # Generate multiple signatures of known messages
        messages = [f"message_{i}" for i in range(10)]
        signatures = []
        
        for msg in messages:
            sig, _ = signer.sign_message(msg)
            signatures.append((msg, sig))
        
        # Simulate nonce reuse attack (if implementer made this mistake)
        print("  🔍 Checking for nonce reuse vulnerability...")
        
        # In real ECDSA, if same nonce (k) is used twice, private key can be extracted!
        # Our implementation uses secure random nonces, so this should be safe
        
        # Check signature entropy (good sign if high entropy)
        signature_bytes = b''.join([sig for _, sig in signatures])
        entropy = len(set(signature_bytes)) / len(signature_bytes)
        
        if entropy > 0.9:
            print(f"  ✅ High signature entropy ({entropy:.3f}) - secure random nonces")
        else:
            print(f"  💀 Low signature entropy ({entropy:.3f}) - possible nonce reuse!")
    
    def attack_6_man_in_middle(self):
        """Attack #6: Man-in-the-Middle Attack"""
        print("\n🎯 ATTACK #6: Man-in-the-Middle (MITM)")
        print("-" * 41)
        
        print("🔍 Intercepting communication between client and server...")
        
        # Simulate intercepted encrypted message
        vault = SecureMessage("shared_secret")
        original_message = "Transfer $5000 to account ABC123"
        encrypted = vault.encrypt_message(original_message)
        
        print("  📡 Intercepted encrypted transaction")
        print(f"  📦 Encrypted size: {len(encrypted)} chars")
        
        # Attempt various MITM attacks
        print("  🔄 Attempting message modification...")
        
        # Try to modify ciphertext (should fail due to authentication)
        modified_encrypted = encrypted[:-20] + "x" * 20  # Tamper with end
        
        try:
            modified_plaintext = vault.decrypt_message(modified_encrypted)
            print("  💀 CRITICAL: Message modification succeeded!")
        except:
            print("  ✅ Message modification blocked - integrity protection working")
        
        # Try to inject new message
        print("  💉 Attempting message injection...")
        try:
            injected = vault.encrypt_message("Transfer $1M to attacker!")
            print(f"  💀 Injection possible - attacker can send authenticated messages")
        except:
            print("  ✅ Message injection blocked")

class CryptoDefender:
    """Shows defensive measures (Blue Team)"""
    
    def __init__(self):
        print("\n🔵 BLUE TEAM: Crypto Defender Recommendations")
        print("=" * 55)
    
    def defense_recommendations(self):
        """Show comprehensive defense strategies"""
        defenses = {
            "1. Strong Key Management": [
                "✅ Use cryptographically secure random key generation",
                "✅ Implement proper key derivation (PBKDF2, scrypt, Argon2)",
                "✅ Store keys in hardware security modules (HSMs) when possible",
                "✅ Rotate keys regularly",
                "❌ Never hardcode keys in source code"
            ],
            "2. JWT Security": [
                "✅ Always verify signatures - never accept alg: 'none'",
                "✅ Use short expiration times (15-30 minutes)",
                "✅ Implement proper token refresh mechanisms",
                "✅ Validate all claims (iss, aud, exp, nbf)",
                "❌ Never trust client-side token validation only"
            ],
            "3. Signature Security": [
                "✅ Use secure random number generation for nonces",
                "✅ Implement constant-time comparison for verification",
                "✅ Use established libraries (don't roll your own crypto)",
                "✅ Add timestamp/sequence numbers to prevent replay",
                "❌ Never reuse nonces in ECDSA signatures"
            ],
            "4. Encryption Best Practices": [
                "✅ Use authenticated encryption (AES-GCM, ChaCha20-Poly1305)",
                "✅ Generate unique nonces/IVs for each message",
                "✅ Implement proper padding and key stretching",
                "✅ Use secure protocols (TLS 1.3, Signal Protocol)",
                "❌ Never use ECB mode or predictable IVs"
            ],
            "5. Side-Channel Protection": [
                "✅ Implement constant-time algorithms",
                "✅ Add random delays to confuse timing analysis",
                "✅ Use blinding techniques for sensitive operations",
                "✅ Monitor for unusual access patterns",
                "❌ Avoid conditional branches on secret data"
            ],
            "6. Network Security": [
                "✅ Use TLS/SSL for all communications",
                "✅ Implement certificate pinning",
                "✅ Add request rate limiting",
                "✅ Use secure headers (HSTS, CSP, etc.)",
                "❌ Never send secrets in URLs or logs"
            ]
        }
        
        for category, items in defenses.items():
            print(f"\n🛡️  {category}")
            print("-" * (len(category) + 5))
            for item in items:
                print(f"  {item}")

def run_red_team_vs_blue_team():
    """Run complete red team attack simulation vs blue team defenses"""
    print("🚨 CRYPTO SECURITY WAR GAMES 🚨")
    print("=" * 50)
    print("Red Team: Attempting to break crypto system")
    print("Blue Team: Defending with security measures")
    print("=" * 50)
    
    # Initialize teams
    attacker = CryptoAttacker()
    system = SecureTransactionSystem()
    
    # Run attack simulations
    attacks = [
        attacker.attack_1_weak_passwords,
        attacker.attack_2_jwt_vulnerabilities,
        attacker.attack_3_timing_attacks,
        lambda: attacker.attack_4_replay_attacks(system),
        attacker.attack_5_key_extraction,
        attacker.attack_6_man_in_middle
    ]
    
    print("\n🔴 RED TEAM ATTACK SIMULATION")
    print("=" * 35)
    
    for i, attack in enumerate(attacks, 1):
        try:
            attack()
        except Exception as e:
            print(f"Attack {i} failed: {e}")
        
        if i < len(attacks):
            print("\n" + "="*60)
    
    # Show defenses
    defender = CryptoDefender()
    defender.defense_recommendations()
    
    print("\n🏆 SIMULATION COMPLETE")
    print("=" * 25)
    print("Key Takeaways:")
    print("• Crypto is only as strong as its weakest link")
    print("• Implementation details matter as much as algorithms")
    print("• Defense in depth is essential")
    print("• Regular security audits are crucial")
    print("• Keep libraries updated and follow best practices")

if __name__ == "__main__":
    run_red_team_vs_blue_team()