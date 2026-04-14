"""
╔══════════════════════════════════════════════════════════════╗
║               N O V A C O I N  —  Wallet                    ║
╚══════════════════════════════════════════════════════════════╝

A crypto wallet doesn't actually store coins — it stores
cryptographic KEY PAIRS. The public key becomes your address
(others send NVC to it), and the private key lets you authorize
(sign) outgoing transactions.

For simplicity in this educational version we use Python's
hashlib to derive addresses without a full ECDSA implementation.
In production (Bitcoin, Ethereum) wallets use elliptic-curve
cryptography (secp256k1).
"""

import hashlib
import os
import json
import time


class Wallet:
    def __init__(self, name: str = ""):
        """
        Generate a new keypair on creation.
        - private_key : 256-bit random secret — NEVER share this
        - public_key  : derived from private key — share freely
        - address     : shorter fingerprint of the public key (like a bank account number)
        """
        self.name        = name
        self.private_key = self._generate_private_key()
        self.public_key  = self._derive_public_key(self.private_key)
        self.address     = self._derive_address(self.public_key)

    # ── Key Generation ────────────────────────
    @staticmethod
    def _generate_private_key() -> str:
        """
        A private key is just a very large random number.
        os.urandom(32) = 32 cryptographically secure random bytes = 256 bits.
        """
        return os.urandom(32).hex()   # 64 hex characters

    @staticmethod
    def _derive_public_key(private_key: str) -> str:
        """
        In real Bitcoin this uses elliptic curve point multiplication.
        Here we use SHA-256 for simplicity — the key idea is that the
        process is ONE-WAY: you cannot reverse a public key to get the private key.
        """
        return hashlib.sha256(private_key.encode()).hexdigest()

    @staticmethod
    def _derive_address(public_key: str) -> str:
        """
        Bitcoin applies SHA-256 then RIPEMD-160 and adds a checksum.
        We simplify: SHA-256 → take first 40 hex chars → prefix with 'NVC'.
        """
        h = hashlib.sha256(public_key.encode()).hexdigest()
        return "NVC" + h[:40].upper()

    # ── Signing ───────────────────────────────
    def sign(self, data: str) -> str:
        """
        Create a digital signature: proves you own the private key
        WITHOUT revealing it.

        Real wallets use ECDSA. We use HMAC-SHA256 for demonstration.
        """
        import hmac
        key   = self.private_key.encode()
        msg   = data.encode()
        sig   = hmac.new(key, msg, hashlib.sha256).hexdigest()
        return sig

    @staticmethod
    def verify_signature(public_key: str, data: str, signature: str, private_key: str) -> bool:
        """
        Verify that a signature was made by the holder of this private key.
        (In a real system this works WITHOUT knowing the private key — using ECDSA math.)
        """
        import hmac
        expected = hmac.new(private_key.encode(), data.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    # ── Export / Import ───────────────────────
    def export_keyfile(self, path: str = None):
        """Save wallet keys to a JSON file (in real wallets, the private key is encrypted)."""
        if path is None:
            path = f"wallet_{self.address[:10]}.json"
        data = {
            "name":        self.name,
            "address":     self.address,
            "public_key":  self.public_key,
            "private_key": self.private_key,   # ⚠️  NEVER expose this in production!
            "created_at":  time.time(),
            "warning":     "Keep your private key secret. Anyone with it can spend your NVC."
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"💾 Wallet saved to {path}")
        return path

    @classmethod
    def from_keyfile(cls, path: str) -> "Wallet":
        """Load a wallet from a previously exported JSON file."""
        with open(path) as f:
            data = json.load(f)
        w = cls.__new__(cls)
        w.name        = data["name"]
        w.private_key = data["private_key"]
        w.public_key  = data["public_key"]
        w.address     = data["address"]
        print(f"🔑 Wallet loaded: {w.address}")
        return w

    # ── Display ───────────────────────────────
    def print_info(self, blockchain=None):
        balance_str = ""
        if blockchain:
            bal = blockchain.get_balance(self.address)
            balance_str = f"\n    Balance     : {bal:.8f} NVC"
        print(f"""
  ┌─ Wallet: {self.name or 'Unnamed'} ──────────────────────────────
  │  Address     : {self.address}
  │  Public Key  : {self.public_key[:32]}…{balance_str}
  │  Private Key : {self.private_key[:8]}{'*' * 24}  (hidden)
  └──────────────────────────────────────────────────────────""")

    def __repr__(self):
        return f"Wallet({self.name or self.address[:16]}…)"
