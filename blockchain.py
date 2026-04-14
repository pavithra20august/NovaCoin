"""
╔══════════════════════════════════════════════════════════════╗
║              N O V A C O I N  (NVC)                         ║
║         A Proof-of-Work Cryptocurrency from Scratch         ║
║                   Educational Project                        ║
╚══════════════════════════════════════════════════════════════╝

NovaCoin is a simplified Bitcoin-like cryptocurrency built for
educational purposes. It implements the core ideas behind PoW
blockchains: hashing, mining, difficulty adjustment, transactions,
wallets, and chain validation.
"""

import hashlib
import json
import time
from typing import List, Optional


# ─────────────────────────────────────────────
#  TRANSACTION
#  Represents a transfer of NVC between wallets
# ─────────────────────────────────────────────

class Transaction:
    def __init__(self, sender: str, recipient: str, amount: float, fee: float = 0.001):
        """
        sender    : sender's wallet address (or 'NETWORK' for coinbase)
        recipient : recipient's wallet address
        amount    : NVC amount to transfer
        fee       : miner tip (default 0.001 NVC)
        """
        self.sender    = sender
        self.recipient = recipient
        self.amount    = amount
        self.fee       = fee
        self.timestamp = time.time()

    def to_dict(self) -> dict:
        return {
            "sender":    self.sender,
            "recipient": self.recipient,
            "amount":    self.amount,
            "fee":       self.fee,
            "timestamp": self.timestamp,
        }

    def __repr__(self):
        return f"Transaction({self.sender[:8]}… → {self.recipient[:8]}…  {self.amount} NVC)"


# ─────────────────────────────────────────────
#  BLOCK
#  The fundamental unit of the blockchain
# ─────────────────────────────────────────────

class Block:
    def __init__(
        self,
        index: int,
        transactions: List[Transaction],
        previous_hash: str,
        difficulty: int,
        miner_address: str,
    ):
        self.index         = index
        self.transactions  = transactions
        self.previous_hash = previous_hash
        self.difficulty    = difficulty
        self.miner_address = miner_address
        self.timestamp     = time.time()
        self.nonce         = 0          # ← miners change this to find a valid hash
        self.hash          = ""         # ← filled in after mining

    # ── Hashing ──────────────────────────────
    def compute_hash(self) -> str:
        """
        SHA-256 hash of all block data including the nonce.
        Changing even one character completely changes the hash.
        """
        block_data = {
            "index":         self.index,
            "transactions":  [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "difficulty":    self.difficulty,
            "miner_address": self.miner_address,
            "timestamp":     self.timestamp,
            "nonce":         self.nonce,
        }
        raw = json.dumps(block_data, sort_keys=True).encode()
        return hashlib.sha256(raw).hexdigest()

    # ── Proof of Work ─────────────────────────
    def mine(self) -> str:
        """
        Keep incrementing nonce until the hash starts with
        `difficulty` leading zeros.

        Example with difficulty=4 → hash must start with '0000…'
        This is computationally expensive on purpose — that's the 'work'.
        """
        target = "0" * self.difficulty          # e.g. "0000"
        while True:
            candidate = self.compute_hash()
            if candidate.startswith(target):    # ← puzzle solved!
                self.hash = candidate
                return candidate
            self.nonce += 1                     # try again

    def is_valid_hash(self) -> bool:
        """Verify that this block's stored hash is correct and meets difficulty."""
        target = "0" * self.difficulty
        return (
            self.hash == self.compute_hash()
            and self.hash.startswith(target)
        )

    def to_dict(self) -> dict:
        return {
            "index":         self.index,
            "hash":          self.hash,
            "previous_hash": self.previous_hash,
            "nonce":         self.nonce,
            "difficulty":    self.difficulty,
            "timestamp":     self.timestamp,
            "miner_address": self.miner_address,
            "transactions":  [tx.to_dict() for tx in self.transactions],
        }

    def __repr__(self):
        return (
            f"Block #{self.index}  "
            f"hash={self.hash[:16]}…  "
            f"nonce={self.nonce}  "
            f"txs={len(self.transactions)}"
        )


# ─────────────────────────────────────────────
#  BLOCKCHAIN
#  The full chain + mempool + rules
# ─────────────────────────────────────────────

class Blockchain:
    # ── NovaCoin constants ────────────────────
    BLOCK_REWARD      = 50.0      # NVC rewarded to the miner per block
    HALVING_INTERVAL  = 100       # reward halves every 100 blocks (Bitcoin uses 210,000)
    MAX_SUPPLY        = 21_000_000  # 21 million NVC — just like Bitcoin
    INITIAL_DIFFICULTY = 4        # leading zeros required in hash
    TARGET_BLOCK_TIME  = 10       # seconds between blocks (target)
    DIFFICULTY_WINDOW  = 5        # recalculate difficulty every 5 blocks

    def __init__(self):
        self.chain: List[Block] = []
        self.mempool: List[Transaction] = []   # pending transactions
        self.difficulty = self.INITIAL_DIFFICULTY
        self._create_genesis_block()

    # ── Genesis Block ─────────────────────────
    def _create_genesis_block(self):
        """
        Block #0 — the very first block. Hard-coded, with no
        previous hash ('0' * 64). Every blockchain needs one.
        """
        genesis_tx = Transaction(
            sender="NETWORK",
            recipient="NOVA_FOUNDATION",
            amount=0,
        )
        genesis = Block(
            index=0,
            transactions=[genesis_tx],
            previous_hash="0" * 64,
            difficulty=self.difficulty,
            miner_address="GENESIS",
        )
        genesis.timestamp = 0         # fixed timestamp for determinism
        genesis.nonce = 0
        genesis.hash = genesis.compute_hash()   # genesis skips PoW
        self.chain.append(genesis)
        print("⭐ Genesis block created.")

    # ── Properties ───────────────────────────
    @property
    def latest_block(self) -> Block:
        return self.chain[-1]

    @property
    def height(self) -> int:
        return len(self.chain) - 1

    # ── Block Reward (with halving) ───────────
    def get_block_reward(self) -> float:
        """
        Every HALVING_INTERVAL blocks the reward halves.
        Starts at 50 NVC → 25 → 12.5 → … → ~0
        This controls inflation and enforces the max supply cap.
        """
        halvings = self.height // self.HALVING_INTERVAL
        reward = self.BLOCK_REWARD / (2 ** halvings)
        # Never exceed max supply
        if self.get_total_supply() + reward > self.MAX_SUPPLY:
            reward = max(0.0, self.MAX_SUPPLY - self.get_total_supply())
        return reward

    def get_total_supply(self) -> float:
        """Count all coinbase rewards ever issued."""
        total = 0.0
        for block in self.chain:
            for tx in block.transactions:
                if tx.sender == "NETWORK":
                    total += tx.amount
        return total

    # ── Difficulty Adjustment ─────────────────
    def _adjust_difficulty(self):
        """
        If the last DIFFICULTY_WINDOW blocks were mined faster than
        TARGET_BLOCK_TIME → increase difficulty (add a leading zero).
        If slower → decrease difficulty.

        This is NovaCoin's version of Bitcoin's ~2-week adjustment.
        """
        if len(self.chain) < self.DIFFICULTY_WINDOW:
            return  # not enough data yet

        window = self.chain[-self.DIFFICULTY_WINDOW:]
        elapsed = window[-1].timestamp - window[0].timestamp
        avg_time = elapsed / (self.DIFFICULTY_WINDOW - 1) if elapsed > 0 else self.TARGET_BLOCK_TIME

        if avg_time < self.TARGET_BLOCK_TIME * 0.5:
            self.difficulty += 1
            print(f"  ⚡ Difficulty increased to {self.difficulty} (blocks coming too fast)")
        elif avg_time > self.TARGET_BLOCK_TIME * 2:
            self.difficulty = max(1, self.difficulty - 1)
            print(f"  🐢 Difficulty decreased to {self.difficulty} (blocks coming too slow)")

    # ── Mining ────────────────────────────────
    def mine_pending_transactions(self, miner_address: str) -> Block:
        """
        1. Collect pending transactions from mempool
        2. Add a coinbase transaction (miner reward + fees)
        3. Mine the block (find a valid nonce via PoW)
        4. Add the block to the chain
        5. Clear the mempool
        """
        # Coinbase reward
        fees = sum(tx.fee for tx in self.mempool)
        reward = self.get_block_reward()
        coinbase = Transaction(
            sender="NETWORK",
            recipient=miner_address,
            amount=round(reward + fees, 8),
        )

        transactions = [coinbase] + self.mempool[:]

        block = Block(
            index=len(self.chain),
            transactions=transactions,
            previous_hash=self.latest_block.hash,
            difficulty=self.difficulty,
            miner_address=miner_address,
        )

        print(f"\n⛏  Mining block #{block.index} with difficulty={self.difficulty}…")
        start = time.time()
        block.mine()
        elapsed = time.time() - start

        self.chain.append(block)
        self.mempool.clear()
        self._adjust_difficulty()

        print(f"✅ Block #{block.index} mined in {elapsed:.2f}s")
        print(f"   Hash : {block.hash}")
        print(f"   Nonce: {block.nonce}")
        print(f"   Reward: {reward} NVC + {fees:.6f} NVC fees = {reward+fees:.6f} NVC")
        return block

    # ── Transactions ──────────────────────────
    def add_transaction(self, tx: Transaction) -> bool:
        """
        Validate a transaction before adding it to the mempool.
        Checks: non-zero amount, sender has sufficient balance,
        not sending to yourself.
        """
        if tx.sender == "NETWORK":
            return False  # coinbase txs are added internally only

        if tx.amount <= 0:
            print("❌ Transaction rejected: amount must be positive.")
            return False

        if tx.sender == tx.recipient:
            print("❌ Transaction rejected: cannot send to yourself.")
            return False

        balance = self.get_balance(tx.sender)
        if balance < tx.amount + tx.fee:
            print(f"❌ Transaction rejected: insufficient balance "
                  f"({balance:.4f} NVC, need {tx.amount + tx.fee:.4f} NVC).")
            return False

        self.mempool.append(tx)
        print(f"📨 Transaction added to mempool: {tx}")
        return True

    # ── Balance ───────────────────────────────
    def get_balance(self, address: str) -> float:
        """
        Scan every confirmed transaction in every block to compute
        the balance of an address (UTXO-lite approach).
        """
        balance = 0.0
        for block in self.chain:
            for tx in block.transactions:
                if tx.recipient == address:
                    balance += tx.amount
                if tx.sender == address:
                    balance -= (tx.amount + tx.fee)
        return round(balance, 8)

    # ── Chain Validation ──────────────────────
    def is_chain_valid(self) -> bool:
        """
        Walk the chain and verify:
          1. Each block's stored hash matches its computed hash
          2. Each block's previous_hash matches the prior block's hash
          3. Every block meets the difficulty requirement
        If any check fails, the chain has been tampered with.
        """
        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]

            if not current.is_valid_hash():
                print(f"❌ Block #{i} has an invalid hash!")
                return False

            if current.previous_hash != previous.hash:
                print(f"❌ Block #{i} is disconnected from block #{i-1}!")
                return False

        print("✅ Blockchain integrity verified — all blocks are valid.")
        return True

    # ── Pretty Print ──────────────────────────
    def print_chain(self):
        print("\n" + "═" * 60)
        print(f"  NovaCoin (NVC) Blockchain — Height: {self.height}")
        print(f"  Total Supply  : {self.get_total_supply():.4f} / {self.MAX_SUPPLY:,} NVC")
        print(f"  Difficulty    : {self.difficulty}")
        print(f"  Mempool       : {len(self.mempool)} pending tx(s)")
        print("═" * 60)
        for block in self.chain:
            print(f"\n  Block #{block.index}")
            print(f"    Hash      : {block.hash[:32]}…")
            print(f"    Prev Hash : {block.previous_hash[:32]}…")
            print(f"    Nonce     : {block.nonce}")
            print(f"    Miner     : {block.miner_address}")
            print(f"    Transactions ({len(block.transactions)}):")
            for tx in block.transactions:
                print(f"      • {tx.sender[:12]:.<16} → {tx.recipient[:12]:.<16}  {tx.amount} NVC")
        print("\n" + "═" * 60 + "\n")
