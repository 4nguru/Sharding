# Algorithm for determining, generating shard number for given user

import hashlib
import uuid
from config import NUM_SHARDS

def get_shard_id(shard_key: str) -> int:
    """Deterministic hashing for shard selection."""
    hash_hex = hashlib.md5(shard_key.encode()).hexdigest()
    return int(hash_hex[:8], 16) % NUM_SHARDS

def generate_sharded_id(shard_key: str, prefix: str = "ord") -> tuple[str, int]:
    """Generates a unique ID with the shard encoded into the string."""
    shard_id = get_shard_id(shard_key)
    base_id = str(uuid.uuid4())[:8]
    entity_id = f"{prefix}_{base_id}_s{shard_id}"
    return entity_id, shard_id

def extract_shard_from_id(entity_id: str) -> int:
    """Extracts shard ID from an encoded string (e.g., ord_abc_s2 -> 2)."""
    try:
        return int(entity_id.split("_s")[-1])
    except ValueError:
        raise ValueError("Invalid ID format. Expected suffix _s<shard_id>")