"""
╔══════════════════════════════════════════════════════════════╗
║           N O V A C O I N  (NVC)  —  Live Demo              ║
║                                                              ║
║   Run this script to see a complete PoW cryptocurrency       ║
║   in action: wallets, mining, transactions, validation.      ║
╚══════════════════════════════════════════════════════════════╝

Run:  python demo.py
"""

import time
from blockchain import Blockchain, Transaction
from wallet import Wallet


def separator(title=""):
    width = 60
    if title:
        pad = (width - len(title) - 4) // 2
        print(f"\n{'─' * pad}  {title}  {'─' * pad}\n")
    else:
        print("\n" + "─" * width + "\n")


def main():
    print("""
    ███╗   ██╗ ██████╗ ██╗   ██╗ █████╗  ██████╗ ██████╗ ██╗███╗   ██╗
    ████╗  ██║██╔═══██╗██║   ██║██╔══██╗██╔════╝██╔═══██╗██║████╗  ██║
    ██╔██╗ ██║██║   ██║██║   ██║███████║██║     ██║   ██║██║██╔██╗ ██║
    ██║╚██╗██║██║   ██║╚██╗ ██╔╝██╔══██║██║     ██║   ██║██║██║╚██╗██║
    ██║ ╚████║╚██████╔╝ ╚████╔╝ ██║  ██║╚██████╗╚██████╔╝██║██║ ╚████║
    ╚═╝  ╚═══╝ ╚═════╝   ╚═══╝  ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═╝╚═╝  ╚═══╝
                           NVC  —  Proof of Work Demo
    """)
    time.sleep(0.5)

    # ═══════════════════════════════════════════
    # STEP 1: Create the blockchain
    # ═══════════════════════════════════════════
    separator("STEP 1: Boot the Blockchain")

    print("  Creating NovaCoin blockchain…")
    nvc = Blockchain()
    print(f"  Max Supply    : {nvc.MAX_SUPPLY:,} NVC")
    print(f"  Block Reward  : {nvc.BLOCK_REWARD} NVC (halves every {nvc.HALVING_INTERVAL} blocks)")
    print(f"  Difficulty    : {nvc.difficulty} (hash must start with {'0'*nvc.difficulty}…)")
    print(f"  Target Block  : ~{nvc.TARGET_BLOCK_TIME} seconds")

    # ═══════════════════════════════════════════
    # STEP 2: Create wallets
    # ═══════════════════════════════════════════
    separator("STEP 2: Create Wallets")

    print("  Generating wallets for Alice, Bob, and Miner Mike…\n")
    alice = Wallet("Alice")
    bob   = Wallet("Bob")
    mike  = Wallet("Miner Mike")

    alice.print_info()
    bob.print_info()
    mike.print_info()

    print("""
  📘 How wallets work:
     • Your ADDRESS  is like a bank account number — share it to receive NVC.
     • Your PRIVATE KEY is like a PIN — keep it secret or lose your coins.
     • The blockchain stores balances, not the wallet itself.
  """)

    # ═══════════════════════════════════════════
    # STEP 3: Mine the first real block
    # ═══════════════════════════════════════════
    separator("STEP 3: Mine Block #1 (Coinbase Reward)")

    print("  Miner Mike mines an empty block to earn his first NVC reward…")
    print(f"""
  📘 What is mining?
     • The miner repeatedly hashes the block data with a changing 'nonce'
     • Goal: find a hash that starts with {nvc.difficulty} zeros → '{'0'*nvc.difficulty}…'
     • This is computationally hard but easy to verify — that's the 'proof of work'
     • First miner to solve it wins the block reward ({nvc.get_block_reward()} NVC)
  """)
    nvc.mine_pending_transactions(mike.address)

    separator("Balances after Block #1")
    print(f"  Mike  : {nvc.get_balance(mike.address):.8f} NVC")
    print(f"  Alice : {nvc.get_balance(alice.address):.8f} NVC")
    print(f"  Bob   : {nvc.get_balance(bob.address):.8f} NVC")

    # ═══════════════════════════════════════════
    # STEP 4: Transactions
    # ═══════════════════════════════════════════
    separator("STEP 4: Mike sends NVC to Alice & Bob")

    print("""  📘 How transactions work:
     • You broadcast a transaction to the network (here: the mempool)
     • Miners pick it up, verify it, and include it in the next block
     • Until it's mined, it's unconfirmed (pending)
  """)

    tx1 = Transaction(sender=mike.address, recipient=alice.address, amount=10.0, fee=0.01)
    tx2 = Transaction(sender=mike.address, recipient=bob.address,   amount=5.0,  fee=0.01)
    tx3 = Transaction(sender=mike.address, recipient=bob.address,   amount=200.0, fee=0.01)  # should fail

    print("  Adding transactions to mempool…")
    nvc.add_transaction(tx1)
    nvc.add_transaction(tx2)
    nvc.add_transaction(tx3)   # ← should be rejected (insufficient funds)

    print(f"\n  Mempool now has {len(nvc.mempool)} valid transaction(s).")

    # Mine block 2
    separator("STEP 5: Mine Block #2 (includes transactions)")
    nvc.mine_pending_transactions(mike.address)

    separator("Balances after Block #2")
    print(f"  Mike  : {nvc.get_balance(mike.address):.8f} NVC")
    print(f"  Alice : {nvc.get_balance(alice.address):.8f} NVC")
    print(f"  Bob   : {nvc.get_balance(bob.address):.8f} NVC")

    # ═══════════════════════════════════════════
    # STEP 5: Alice sends to Bob
    # ═══════════════════════════════════════════
    separator("Alice sends 3 NVC to Bob")
    tx4 = Transaction(sender=alice.address, recipient=bob.address, amount=3.0, fee=0.005)
    nvc.add_transaction(tx4)
    nvc.mine_pending_transactions(mike.address)

    separator("Balances after Block #3")
    print(f"  Mike  : {nvc.get_balance(mike.address):.8f} NVC")
    print(f"  Alice : {nvc.get_balance(alice.address):.8f} NVC")
    print(f"  Bob   : {nvc.get_balance(bob.address):.8f} NVC")
    print(f"\n  Total NVC in circulation: {nvc.get_total_supply():.4f} NVC")

    # ═══════════════════════════════════════════
    # STEP 6: Chain Validation
    # ═══════════════════════════════════════════
    separator("STEP 6: Validate the Chain")

    print("""  📘 Tamper-proofing:
     • Every block contains the hash of the previous block
     • If you change block #1, its hash changes → block #2's 'previous_hash'
       no longer matches → the chain is broken
     • An attacker would need to re-mine ALL subsequent blocks (practically impossible)
  """)
    nvc.is_chain_valid()

    # Simulate tampering
    separator("Simulating a Tamper Attack…")
    print("  Attempting to change Alice's balance in block #2…")
    nvc.chain[2].transactions[1].amount = 9999.0   # sneaky!
    result = nvc.is_chain_valid()
    if not result:
        print("  🛡  Attack detected! Blockchain rejected the tampered chain.\n")

    # Restore (for demo)
    nvc.chain[2].transactions[1].amount = 10.0

    # ═══════════════════════════════════════════
    # STEP 7: Full chain display
    # ═══════════════════════════════════════════
    separator("STEP 7: Full Blockchain")
    nvc.print_chain()

    # ═══════════════════════════════════════════
    # STEP 8: Wallet export
    # ═══════════════════════════════════════════
    separator("STEP 8: Export Alice's Wallet")
    alice.export_keyfile("alice_wallet.json")
    print("\n  In a real app, the private key would be encrypted with a passphrase.")
    print("  This is what cryptocurrency wallets (MetaMask, Electrum) do internally.")

    # ═══════════════════════════════════════════
    # Summary
    # ═══════════════════════════════════════════
    separator("🎓 What You Just Saw")
    print("""
  Concept                 NovaCoin Implementation
  ─────────────────────── ─────────────────────────────────────────────
  Distributed ledger      Blockchain list — append-only, hash-linked
  Proof of Work           SHA-256 mining loop until hash starts with 0s
  Block reward + halving  50 NVC → 25 → 12.5 … capped at 21M NVC
  Wallets                 Keypairs (private → public → address)
  Transactions            Mempool → mined into blocks → confirmed
  Immutability            Changing data breaks the hash chain
  Difficulty adjustment   Targets ~10s per block based on recent speed

  NovaCoin files:
    blockchain.py  — core chain, blocks, PoW, validation
    wallet.py      — keypair generation, signing
    demo.py        — this script

  Next steps to explore:
    → Add ECDSA digital signatures (secp256k1)
    → Build a P2P network layer (sockets / asyncio)
    → Implement a UTXO (unspent transaction output) model
    → Add a Merkle tree for transaction integrity
    → Create a REST API so wallets can connect remotely
  """)


if __name__ == "__main__":
    main()
