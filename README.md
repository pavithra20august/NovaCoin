# ⬡ NovaCoin (NVC)

A Bitcoin-like Proof-of-Work cryptocurrency built from scratch in Python — for learning how blockchains really work.

> **Educational project only.** NovaCoin has no monetary value and runs entirely on your local machine.

---

## What's Inside

```
crypto/
├── blockchain.py      # Core chain: blocks, PoW mining, transactions, validation
├── wallet.py          # Keypair generation, addresses, signing
├── demo.py            # CLI walkthrough of the full system
├── app.py             # Flask web dashboard (REST API)
└── templates/
    └── index.html     # Beautiful single-page frontend
```

---

## Quick Start

### CLI Demo
```bash
python3 demo.py
```
Runs a full walkthrough: genesis block → wallets → mining → transactions → tamper detection.

### Web Dashboard
```bash
pip install flask
python3 app.py
```
Open **http://127.0.0.1:5000** in your browser.

---

## Features

### Blockchain (`blockchain.py`)
- **Proof of Work** — SHA-256 mining loop; hash must start with `N` leading zeros
- **Difficulty adjustment** — recalculates every 5 blocks to target ~10s block time
- **Block reward + halving** — starts at 50 NVC, halves every 100 blocks
- **21,000,000 NVC hard cap** — mirrors Bitcoin's supply schedule
- **Mempool** — pending transactions queue before confirmation
- **Chain validation** — detects any tampering by re-hashing the entire chain

### Wallet (`wallet.py`)
- Private key → public key → address derivation (simplified, SHA-256 based)
- Digital signatures via HMAC-SHA256
- Wallet export/import as JSON

### Web Dashboard (`app.py` + `index.html`)
| Tab | What you can do |
|-----|----------------|
| Dashboard | Live stats, supply bar, top balances, recent blocks |
| Block Explorer | Browse every block and transaction on the chain |
| Wallets | View balances, create new wallets |
| Transactions | Send NVC between wallets, watch the mempool |
| Mining | Run real PoW mining with animated nonce ticker |
| Validation | One-click chain integrity check |

---

## How It Compares to Bitcoin

| Concept | NovaCoin | Bitcoin |
|---|---|---|
| Consensus | Proof of Work (SHA-256) | Proof of Work (SHA-256) |
| Block reward | 50 NVC → halves every 100 blocks | 50 BTC → halves every 210,000 blocks |
| Max supply | 21,000,000 NVC | 21,000,000 BTC |
| Signatures | HMAC-SHA256 (simplified) | ECDSA secp256k1 |
| Network | Local only | Global P2P (10,000+ nodes) |
| Storage | In-memory (RAM) | Persistent (disk, ~600 GB) |

---

## What's Missing for a "Real" Cryptocurrency

1. **P2P network** — nodes that discover peers, broadcast blocks, and sync the chain
2. **ECDSA signatures** — proper elliptic-curve cryptography (secp256k1)
3. **Persistent storage** — chain saved to disk, not lost on restart
4. **UTXO model** — unspent transaction outputs (Bitcoin's actual accounting model)
5. **Merkle trees** — efficient transaction integrity within a block
6. **Exchange listing** — requires legal registration, audits, liquidity, and market demand

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stats` | Blockchain stats (height, difficulty, supply…) |
| GET | `/api/chain` | Full chain (newest first) |
| GET | `/api/block/<index>` | Single block by index |
| GET | `/api/wallets` | All wallets with balances |
| POST | `/api/wallet/create` | Create a new wallet `{ "name": "..." }` |
| GET | `/api/balance/<address>` | Balance for an address |
| GET | `/api/mempool` | Pending transactions |
| POST | `/api/transaction` | Broadcast a transaction |
| POST | `/api/mine` | Mine a block `{ "miner_name": "..." }` |
| GET | `/api/validate` | Validate chain integrity |

---

## Next Steps to Explore

- Add **ECDSA digital signatures** (`cryptography` or `ecdsa` library)
- Build a **P2P network layer** with Python sockets or asyncio
- Implement the **UTXO model** for more accurate accounting
- Add a **Merkle tree** for transaction integrity
- Persist the chain to **SQLite or JSON on disk**
