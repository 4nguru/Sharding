# Define the shards of postgresql
# These shards should be created outside the program. If those shards changes, then it has to change here too

NUM_SHARDS = 4
SHARD_CONFIGS = {
    0: {"host": "localhost", "port": 5431, "database":"order_shard_0", "user":"postgres", "password":"secret"},
    1: {"host": "localhost", "port": 5432, "database":"order_shard_1", "user":"postgres", "password":"secret"},
    2: {"host": "localhost", "port": 5433, "database":"order_shard_2", "user":"postgres", "password":"secret"},
    3: {"host": "localhost", "port": 5434, "database":"order_shard_3", "user":"postgres", "password":"secret"},
}