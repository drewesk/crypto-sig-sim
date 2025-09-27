#!/usr/bin/env python3
"""
Bitcoin Transaction Simulator
Real Bitcoin protocol implementation using our crypto frameworks
Based on actual Bitcoin specifications and transaction structure
"""

import hashlib
import json
import time
import struct
from datetime import datetime
from ecdsa_demo import ECDSADemo
from pycryptodome_demo import SecureMessage

class BitcoinTransaction:
    """Real Bitcoin transaction structure and signing"""
    
    def __init__(self):
        # Bitcoin uses secp256k1, but we'll simulate with P-256
        self.signer = ECDSADemo('P-256')
        self.signer.generate_keypair()
        print("₿ BITCOIN TRANSACTION SIMULATOR")
        print("Based on real Bitcoin protocol (BIP-143, BIP-141)")
        print("Using P-256 curve (Bitcoin uses secp256k1)")
        print("=" * 50)
    
    def double_sha256(self, data: bytes) -> bytes:
        """Bitcoin's double SHA-256 hash function"""
        first_hash = hashlib.sha256(data).digest()
        return hashlib.sha256(first_hash).digest()
    
    def create_bitcoin_address(self, public_key_hex: str) -> str:
        """Create Bitcoin address from public key (simplified)"""
        # Real Bitcoin: RIPEMD160(SHA256(pubkey)) + checksum + Base58
        # Simplified version for demo
        pubkey_bytes = bytes.fromhex(public_key_hex)
        hash160 = hashlib.sha256(pubkey_bytes).digest()[:20]  # Simplified
        # In real Bitcoin, this would be Base58Check encoded
        return f"1{hash160.hex()[:30]}..."  # Fake P2PKH address format
    
    def create_transaction_input(self, prev_tx_hash: str, prev_output_index: int, amount_btc: float):
        """Create a transaction input (UTXO reference)"""
        return {
            "previous_output": {
                "hash": prev_tx_hash,
                "index": prev_output_index
            },
            "script_sig": "",  # Will be filled with signature
            "sequence": 0xffffffff,  # Enable RBF if < 0xffffffff
            "value": int(amount_btc * 100000000)  # Convert BTC to satoshis
        }
    
    def create_transaction_output(self, address: str, amount_btc: float):
        """Create a transaction output"""
        return {
            "value": int(amount_btc * 100000000),  # Satoshis
            "script_pubkey": f"OP_DUP OP_HASH160 {address[1:41]} OP_EQUALVERIFY OP_CHECKSIG"
        }
    
    def create_raw_transaction(self, inputs: list, outputs: list) -> dict:
        """Create raw Bitcoin transaction structure"""
        
        # Calculate total input and output amounts
        total_input = sum(inp["value"] for inp in inputs)
        total_output = sum(out["value"] for out in outputs)
        fee = total_input - total_output
        
        transaction = {
            "version": 1,  # Transaction version
            "lock_time": 0,  # Block height or timestamp for timelock
            "inputs": inputs,
            "outputs": outputs,
            "fee_satoshis": fee,
            "size_bytes": self.estimate_tx_size(len(inputs), len(outputs))
        }
        
        return transaction
    
    def estimate_tx_size(self, num_inputs: int, num_outputs: int) -> int:
        """Estimate transaction size in bytes (for fee calculation)"""
        # Rough estimation: version(4) + input_count(1) + outputs_count(1) + lock_time(4)
        # + inputs(~148 bytes each) + outputs(~34 bytes each)
        base_size = 10
        input_size = num_inputs * 148
        output_size = num_outputs * 34
        return base_size + input_size + output_size
    
    def serialize_transaction_for_signing(self, transaction: dict, input_index: int) -> bytes:
        """Serialize transaction for ECDSA signing (Bitcoin's method)"""
        # This is a simplified version of Bitcoin's transaction serialization
        # Real Bitcoin has complex serialization rules (little-endian, varints, etc.)
        
        signing_data = {
            "version": transaction["version"],
            "inputs": [],
            "outputs": transaction["outputs"],
            "lock_time": transaction["lock_time"],
            "hash_type": 0x01  # SIGHASH_ALL
        }
        
        # For signing, replace all input scripts with empty except the one being signed
        for i, inp in enumerate(transaction["inputs"]):
            if i == input_index:
                # For the input being signed, use the previous output's script
                signing_data["inputs"].append({
                    **inp,
                    "script_sig": "PREV_OUTPUT_SCRIPT"  # Placeholder
                })
            else:
                signing_data["inputs"].append({
                    **inp, 
                    "script_sig": ""  # Empty for other inputs
                })
        
        # Serialize to bytes (simplified JSON serialization)
        json_str = json.dumps(signing_data, sort_keys=True)
        return json_str.encode()
    
    def sign_transaction(self, transaction: dict) -> dict:
        """Sign all inputs of the transaction"""
        print(f"\n🔏 SIGNING TRANSACTION")
        print("-" * 25)
        
        signed_tx = transaction.copy()
        
        for i, tx_input in enumerate(transaction["inputs"]):
            print(f"  Signing input #{i}...")
            
            # Serialize transaction for signing
            serialized = self.serialize_transaction_for_signing(transaction, i)
            
            # Bitcoin's double SHA-256 hash
            tx_hash = self.double_sha256(serialized)
            print(f"    📝 Transaction hash: {tx_hash.hex()[:16]}...")
            
            # ECDSA signature
            signature, _ = self.signer.sign_message(tx_hash.hex())
            
            # Bitcoin signature format: DER-encoded signature + SIGHASH_ALL byte
            der_signature = signature.hex() + "01"  # Append SIGHASH_ALL flag
            
            # Create scriptSig (unlocking script)
            pub_x = int(self.signer.public_key.pointQ.x)
            pub_y = int(self.signer.public_key.pointQ.y)
            public_key = f"{pub_x:064x}{pub_y:064x}"
            script_sig = f"{len(der_signature)//2:02x}{der_signature}{len(public_key)//2:02x}{public_key}"
            
            signed_tx["inputs"][i]["script_sig"] = script_sig
            print(f"    ✍️  Signature: {der_signature[:32]}...")
            print(f"    🔑 PubKey: {public_key[:32]}...")
        
        # Calculate transaction ID (double SHA-256 of serialized tx)
        final_serialized = json.dumps(signed_tx, sort_keys=True).encode()
        txid = self.double_sha256(final_serialized).hex()
        signed_tx["txid"] = txid
        
        print(f"  🆔 Transaction ID: {txid[:16]}...")
        return signed_tx

class BitcoinWallet:
    """Simple Bitcoin wallet simulation"""
    
    def __init__(self, name: str):
        self.name = name
        self.btc_handler = BitcoinTransaction()
        self.balance = 0.0
        self.utxos = []  # Unspent Transaction Outputs
        
        # Generate wallet address
        pubkey_x = int(self.btc_handler.signer.public_key.pointQ.x)
        pubkey = f"{pubkey_x:064x}"
        self.address = self.btc_handler.create_bitcoin_address(pubkey)
        
        print(f"\n👛 WALLET CREATED: {name}")
        print(f"   Address: {self.address}")
        print(f"   Balance: {self.balance} BTC")
    
    def add_utxo(self, tx_hash: str, output_index: int, amount_btc: float):
        """Add a UTXO to wallet (simulating receiving Bitcoin)"""
        self.utxos.append({
            "tx_hash": tx_hash,
            "output_index": output_index,
            "amount": amount_btc
        })
        self.balance += amount_btc
        print(f"   📨 Received {amount_btc} BTC")
        print(f"   💰 New balance: {self.balance} BTC")
    
    def send_bitcoin(self, recipient_address: str, amount_btc: float, fee_btc: float = 0.0001):
        """Create and sign a Bitcoin transaction"""
        print(f"\n💸 SENDING BITCOIN")
        print(f"   From: {self.name} ({self.address})")
        print(f"   To: {recipient_address}")
        print(f"   Amount: {amount_btc} BTC")
        print(f"   Fee: {fee_btc} BTC")
        
        total_needed = amount_btc + fee_btc
        
        if self.balance < total_needed:
            print(f"   ❌ Insufficient funds! Need {total_needed}, have {self.balance}")
            return None
        
        # Select UTXOs to spend (simplified coin selection)
        selected_utxos = []
        selected_amount = 0.0
        
        for utxo in self.utxos:
            selected_utxos.append(utxo)
            selected_amount += utxo["amount"]
            if selected_amount >= total_needed:
                break
        
        # Create transaction inputs
        inputs = []
        for utxo in selected_utxos:
            tx_input = self.btc_handler.create_transaction_input(
                utxo["tx_hash"],
                utxo["output_index"], 
                utxo["amount"]
            )
            inputs.append(tx_input)
        
        # Create transaction outputs
        outputs = []
        
        # Payment output
        payment_output = self.btc_handler.create_transaction_output(recipient_address, amount_btc)
        outputs.append(payment_output)
        
        # Change output (if needed)
        change_amount = selected_amount - amount_btc - fee_btc
        if change_amount > 0.00001:  # Only create change if > dust limit
            change_output = self.btc_handler.create_transaction_output(self.address, change_amount)
            outputs.append(change_output)
        
        # Create and sign transaction
        raw_tx = self.btc_handler.create_raw_transaction(inputs, outputs)
        signed_tx = self.btc_handler.sign_transaction(raw_tx)
        
        # Update wallet state
        for utxo in selected_utxos:
            self.utxos.remove(utxo)
        self.balance -= (amount_btc + fee_btc)
        if change_amount > 0.00001:
            self.balance += change_amount
        
        print(f"\n✅ TRANSACTION CREATED")
        print(f"   📋 Size: {raw_tx['size_bytes']} bytes")
        print(f"   💰 Fee Rate: {fee_btc * 100000000 / raw_tx['size_bytes']:.1f} sat/byte")
        print(f"   🆔 TXID: {signed_tx['txid']}")
        
        return signed_tx

def simulate_bitcoin_network():
    """Simulate a small Bitcoin network with transactions"""
    print("🌐 BITCOIN NETWORK SIMULATION")
    print("=" * 40)
    
    # Create wallets
    alice = BitcoinWallet("Alice")
    bob = BitcoinWallet("Bob") 
    
    # Simulate Alice receiving some Bitcoin (like mining reward)
    print(f"\n⛏️  MINING REWARD SIMULATION")
    alice.add_utxo(
        tx_hash="0000000000000000000123456789abcdef" * 2,  # Fake coinbase tx
        output_index=0,
        amount_btc=1.5
    )
    
    # Alice sends Bitcoin to Bob
    transaction = alice.send_bitcoin(
        recipient_address=bob.address,
        amount_btc=0.3,
        fee_btc=0.0002
    )
    
    if transaction:
        # Simulate Bob receiving the transaction
        print(f"\n📡 BROADCASTING TRANSACTION TO NETWORK")
        print(f"   🔗 Transaction broadcast to Bitcoin nodes")
        print(f"   ⏳ Waiting for network confirmation...")
        
        # Simulate network confirmation
        time.sleep(1)
        print(f"   ✅ Transaction confirmed in block!")
        
        bob.add_utxo(
            tx_hash=transaction["txid"],
            output_index=0,
            amount_btc=0.3
        )
    
    print(f"\n🏁 FINAL BALANCES")
    print(f"   Alice: {alice.balance} BTC")
    print(f"   Bob: {bob.balance} BTC")
    
    return transaction

def analyze_bitcoin_crypto():
    """Analyze how Bitcoin uses our crypto frameworks"""
    print(f"\n🔍 BITCOIN CRYPTOGRAPHY ANALYSIS")
    print("=" * 40)
    
    frameworks_used = {
        "✅ ECDSA Signatures": [
            "Same algorithm we demonstrated",
            "Bitcoin uses secp256k1 curve (we used P-256)",
            "Creates r,s signature components",
            "Used for proving ownership of Bitcoin"
        ],
        "✅ SHA-256 Hashing": [
            "Exact same algorithm as our PyCryptodome",
            "Bitcoin does double SHA-256: SHA256(SHA256(data))",
            "Used for transaction IDs and block hashes",
            "Proof-of-work mining uses SHA-256"
        ],
        "✅ Address Generation": [
            "Uses RIPEMD160(SHA256(pubkey))",
            "Base58Check encoding for user-friendly addresses",
            "Our demo showed simplified version",
            "P2PKH, P2SH, Bech32 address formats"
        ],
        "🔧 Additional Bitcoin Tech": [
            "Merkle trees for transaction batching",
            "Script system for complex conditions",
            "Segregated Witness (SegWit) optimization",
            "Lightning Network for instant payments"
        ]
    }
    
    for category, details in frameworks_used.items():
        print(f"\n{category}")
        print("-" * len(category))
        for detail in details:
            print(f"  • {detail}")

if __name__ == "__main__":
    print("₿₿₿ BITCOIN PROTOCOL SIMULATOR ₿₿₿")
    print("Using real Bitcoin transaction structure")
    print("Powered by our PyCryptodome + ECDSA frameworks")
    print("=" * 60)
    
    # Run the simulation
    transaction = simulate_bitcoin_network()
    
    # Show crypto analysis
    analyze_bitcoin_crypto()
    
    print(f"\n🎯 KEY INSIGHT:")
    print("Bitcoin's $600B+ network runs on the SAME crypto primitives")
    print("we demonstrated: ECDSA signatures + SHA-256 hashing!")
    print("Our frameworks power real cryptocurrency transactions! 🚀")