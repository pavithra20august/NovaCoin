"""
NovaCoin (NVC) — Flask Web Dashboard
Wraps blockchain.py + wallet.py with a REST API
"""

import sys
import os
import time
import threading

sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, jsonify, request, render_template
from blockchain import Blockchain, Transaction
from wallet import Wallet

app = Flask(__name__)

# ── Global state (in-memory for demo) ────────────────────────────
nvc      = Blockchain()
wallets  = {}          # name -> Wallet
_mining_lock = threading.Lock()
_mining_log  = []      # list of log lines for the UI

# ── Seed demo wallets & mine a couple of blocks ─────────────────
def _seed():
    global nvc, wallets, _mining_log

    alice = Wallet("Alice")
    bob   = Wallet("Bob")
    mike  = Wallet("Miner Mike")

    wallets["Alice"]      = alice
    wallets["Bob"]        = bob
    wallets["Miner Mike"] = mike

    # Mine block #1 → Mike earns reward
    nvc.mine_pending_transactions(mike.address)

    # Mike sends to Alice & Bob
    nvc.add_transaction(Transaction(mike.address, alice.address, 10.0, 0.01))
    nvc.add_transaction(Transaction(mike.address, bob.address,   5.0,  0.01))
    nvc.mine_pending_transactions(mike.address)

    # Alice sends to Bob
    nvc.add_transaction(Transaction(alice.address, bob.address, 2.5, 0.005))
    nvc.mine_pending_transactions(mike.address)

_seed()


# ── Helpers ──────────────────────────────────────────────────────

def _block_to_dict(block):
    return {
        "index":         block.index,
        "hash":          block.hash,
        "previous_hash": block.previous_hash,
        "nonce":         block.nonce,
        "difficulty":    block.difficulty,
        "timestamp":     block.timestamp,
        "miner_address": block.miner_address,
        "transactions": [
            {
                "sender":    tx.sender,
                "recipient": tx.recipient,
                "amount":    tx.amount,
                "fee":       tx.fee,
                "timestamp": tx.timestamp,
            }
            for tx in block.transactions
        ],
    }

def _wallet_to_dict(w, blockchain=None):
    d = {
        "name":       w.name,
        "address":    w.address,
        "public_key": w.public_key,
    }
    if blockchain:
        d["balance"] = blockchain.get_balance(w.address)
    return d


# ── Routes ───────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def api_stats():
    return jsonify({
        "height":       nvc.height,
        "difficulty":   nvc.difficulty,
        "total_supply": nvc.get_total_supply(),
        "max_supply":   nvc.MAX_SUPPLY,
        "block_reward": nvc.get_block_reward(),
        "mempool_size": len(nvc.mempool),
        "chain_length": len(nvc.chain),
        "is_valid":     nvc.is_chain_valid(),
    })


@app.route("/api/chain")
def api_chain():
    return jsonify([_block_to_dict(b) for b in reversed(nvc.chain)])


@app.route("/api/block/<int:index>")
def api_block(index):
    if index < 0 or index >= len(nvc.chain):
        return jsonify({"error": "Block not found"}), 404
    return jsonify(_block_to_dict(nvc.chain[index]))


@app.route("/api/wallets")
def api_wallets():
    return jsonify([_wallet_to_dict(w, nvc) for w in wallets.values()])


@app.route("/api/wallet/create", methods=["POST"])
def api_wallet_create():
    data = request.json or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400
    if name in wallets:
        return jsonify({"error": f"Wallet '{name}' already exists"}), 400
    w = Wallet(name)
    wallets[name] = w
    return jsonify({**_wallet_to_dict(w, nvc), "balance": 0.0}), 201


@app.route("/api/balance/<address>")
def api_balance(address):
    return jsonify({"address": address, "balance": nvc.get_balance(address)})


@app.route("/api/mempool")
def api_mempool():
    return jsonify([
        {
            "sender":    tx.sender,
            "recipient": tx.recipient,
            "amount":    tx.amount,
            "fee":       tx.fee,
            "timestamp": tx.timestamp,
        }
        for tx in nvc.mempool
    ])


@app.route("/api/transaction", methods=["POST"])
def api_transaction():
    data = request.json or {}
    sender_name    = data.get("sender_name", "")
    recipient_addr = data.get("recipient_address", "")
    amount         = float(data.get("amount", 0))
    fee            = float(data.get("fee", 0.001))

    sender_wallet = wallets.get(sender_name)
    if not sender_wallet:
        return jsonify({"error": f"Sender wallet '{sender_name}' not found"}), 400

    tx = Transaction(
        sender    = sender_wallet.address,
        recipient = recipient_addr,
        amount    = amount,
        fee       = fee,
    )
    ok = nvc.add_transaction(tx)
    if not ok:
        return jsonify({"error": "Transaction rejected — check balance or amount"}), 400

    return jsonify({
        "message":   "Transaction added to mempool",
        "sender":    tx.sender,
        "recipient": tx.recipient,
        "amount":    tx.amount,
        "fee":       tx.fee,
    })


@app.route("/api/mine", methods=["POST"])
def api_mine():
    data         = request.json or {}
    miner_name   = data.get("miner_name", "")
    miner_wallet = wallets.get(miner_name)
    if not miner_wallet:
        return jsonify({"error": f"Miner wallet '{miner_name}' not found"}), 400

    with _mining_lock:
        start = time.time()
        block = nvc.mine_pending_transactions(miner_wallet.address)
        elapsed = round(time.time() - start, 3)

    return jsonify({
        "message":    f"Block #{block.index} mined successfully",
        "block":      _block_to_dict(block),
        "elapsed_s":  elapsed,
        "new_balance": nvc.get_balance(miner_wallet.address),
    })


@app.route("/api/validate")
def api_validate():
    valid = nvc.is_chain_valid()
    return jsonify({"valid": valid, "height": nvc.height})


if __name__ == "__main__":
    print("\n  NovaCoin Dashboard → http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
