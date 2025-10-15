# Decentralized Blockchain (Educational Minimal Implementation)

This repository contains a **minimal decentralized blockchain** implemented in **Python 3** for academic purposes.

## Features
- `Block` with SHA-256 hash, timestamp, nonce, previous hash
- Simple **Proof-of-Work** mining (difficulty = 3 leading zeros)
- `Blockchain` with validation and required methods: `setBlock`, `getBlock`, `blocksExplorer`, `mineBlock`
- `Node` objects each holding a full copy of the chain, connected as peers
- **Consensus (Longest Valid Chain)** across nodes via chain exchange

## Run
```bash
python decentralized_blockchain.py
```

You will see three nodes (A, B, C) mining/adding blocks then syncing to the same longest valid chain.

## Files
- `decentralized_blockchain.py` – the full implementation
- `README.md` – instructions and overview

## Notes
This is an **educational** simulation: nodes are in the same process (no sockets) and share chains by method calls.
It still demonstrates decentralization concepts: each node stores its own chain and adopts the **longest valid chain**.
