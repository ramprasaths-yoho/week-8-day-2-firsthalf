"""Small deterministic embedding encoder; offline and dependency-free."""
import hashlib
import math
import re

DIMENSION = 128

def embed(text: str) -> list[float]:
    """Map tokens into a normalized 128-dimensional feature vector."""
    vector = [0.0] * DIMENSION
    tokens = re.findall(r"[a-z0-9']+", text.lower())
    for token in tokens:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "little") % DIMENSION
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(value * value for value in vector))
    if norm:
        vector = [value / norm for value in vector]
    return vector
