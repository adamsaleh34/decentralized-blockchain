# -*- coding: utf-8 -*-
"""
Decentralized Blockchain (Educational Minimal Implementation)
-------------------------------------------------------------
- Programming Language: Python 3
- Features: Block, Blockchain, simple Proof-of-Work mining, Node & Network sync (longest valid chain)
- Required methods for assignment: setBlock, getBlock, blocksExplorer, mineBlock
- Run: python decentralized_blockchain.py

Note: This is a didactic model (no networking sockets). Nodes are simulated in-process and
share state by exchanging chains. The 'decentralization' here means each node holds its
own full copy of the chain and consensus is resolved via longest valid chain.
"""

import hashlib
import time
from typing import List, Optional


DIFFICULTY = 3  # number of leading zeros required in a valid block hash


class Block:
    def __init__(self, index: int, data: str, previous_hash: str, timestamp: Optional[float] = None):
        self.index = index
        self.timestamp = time.time() if timestamp is None else timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.mineBlock()

    def calculate_hash(self) -> str:
        content = f"{self.index}{self.timestamp}{self.data}{self.previous_hash}{self.nonce}"
        return hashlib.sha256(content.encode()).hexdigest()

    def mineBlock(self, difficulty: int = DIFFICULTY) -> str:
        prefix = "0" * difficulty
        while True:
            h = self.calculate_hash()
            if h.startswith(prefix):
                return h
            self.nonce += 1


class Blockchain:
    def __init__(self):
        self.chain: List[Block] = [self._genesis()]

    def _genesis(self) -> Block:
        # Fixed timestamp for stable hashes across nodes (helps with consensus in this toy example)
        return Block(0, "Genesis Block", "0", timestamp=1.0)

    def get_latest_block(self) -> Block:
        return self.chain[-1]

    # ---- Required by the assignment ----
    def setBlock(self, data: str) -> None:
        """Create a new block with the given data and append it (mines it first)."""
        latest = self.get_latest_block()
        new_block = Block(len(self.chain), data, latest.hash)
        self.chain.append(new_block)

    def getBlock(self, index: int):
        if 0 <= index < len(self.chain):
            b = self.chain[index]
            return {
                "index": b.index,
                "timestamp": b.timestamp,
                "data": b.data,
                "previous_hash": b.previous_hash,
                "nonce": b.nonce,
                "hash": b.hash,
            }
        return "Block not found"

    def blocksExplorer(self) -> None:
        for b in self.chain:
            print(f"\nIndex: {b.index}")
            print(f"Timestamp: {time.ctime(b.timestamp)}")
            print(f"Data: {b.data}")
            print(f"Nonce: {b.nonce}")
            print(f"Hash: {b.hash}")
            print(f"Previous Hash: {b.previous_hash}")

    def mineBlock(self) -> None:
        """Mine a generic block (no external data), mainly to satisfy the required method name."""
        self.setBlock("Mined Block")  # reuses mining inside Block

    # ---- Validation & consensus helpers ----
    def is_valid(self, difficulty: int = DIFFICULTY) -> bool:
        prefix = "0" * difficulty
        # validate genesis
        g = self.chain[0]
        if g.index != 0 or g.previous_hash != "0" or not g.hash.startswith(prefix):
            return False
        # validate links
        for i in range(1, len(self.chain)):
            cur, prev = self.chain[i], self.chain[i - 1]
            if cur.previous_hash != prev.hash:
                return False
            # recompute hash with stored nonce
            if cur.calculate_hash() != cur.hash or not cur.hash.startswith(prefix):
                return False
        return True


class Node:
    """A decentralized full node holding its own copy of the blockchain."""
    def __init__(self, name: str):
        self.name = name
        self.blockchain = Blockchain()
        self.peers: List["Node"] = []

    def connect(self, other: "Node") -> None:
        if other is self or other in self.peers:
            return
        self.peers.append(other)
        other.peers.append(self)  # undirected link

    def broadcast_chain(self) -> None:
        for p in self.peers:
            p.receive_chain(self.blockchain)

    def receive_chain(self, other_chain: Blockchain) -> None:
        """Adopt peer chain if it's longer and valid (Longest-Chain rule)."""
        if len(other_chain.chain) > len(self.blockchain.chain) and other_chain.is_valid():
            # deep copy by reconstructing blocks (keeps it simple and safe)
            new = Blockchain()
            new.chain = []
            for b in other_chain.chain:
                nb = Block(b.index, b.data, b.previous_hash, timestamp=b.timestamp)
                nb.nonce = b.nonce
                nb.hash = b.hash
                new.chain.append(nb)
            self.blockchain = new

    # Convenience wrappers mapping to assignment methods
    def setBlock(self, data: str) -> None:
        self.blockchain.setBlock(data)
        self.broadcast_chain()

    def getBlock(self, index: int):
        return self.blockchain.getBlock(index)

    def blocksExplorer(self) -> None:
        print(f"\n==== Node {self.name} - Chain Length: {len(self.blockchain.chain)} ====")
        self.blockchain.blocksExplorer()

    def mineBlock(self) -> None:
        self.blockchain.mineBlock()
        self.broadcast_chain()


if __name__ == "__main__":
    # Demo: simulate 3 decentralized nodes adding blocks independently, then syncing.
    a = Node("A")
    b = Node("B")
    c = Node("C")

    # fully connect the small network
    a.connect(b); b.connect(c); a.connect(c)

    # nodes add blocks independently
    a.setBlock("Tx1: Adam -> Bob 10 COIN")
    b.setBlock("Tx2: Bob -> Alice 5 COIN")
    c.mineBlock()  # generic mined block

    # show chains before additional sync
    a.blocksExplorer()
    b.blocksExplorer()
    c.blocksExplorer()

    # extra mining on node A to make its chain longest
    a.mineBlock()

    # one more broadcast to propagate the longest valid chain
    a.broadcast_chain(); b.broadcast_chain(); c.broadcast_chain()

    print("\nAfter consensus (Longest Valid Chain adopted):")
    a.blocksExplorer()
    b.blocksExplorer()
    c.blocksExplorer()
