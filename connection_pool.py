# Create connection pools to each shard and implement query execution
from enum import nonmember

from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from config import SHARD_CONFIGS

class ConnectionManager:
    def __init__(self):
        self.pools = {}

    def initialize_pools(self):
        """initialise connection pool to the shards and execute it at startup"""
        for shard_id, config in SHARD_CONFIGS.items():
            self.pools[shard_id] =pool.ThreadedConnectionPool(minconn=1, maxconn=10, **config)

    def close_pools(self):
        """ clean-up"""
        for p in self.pools.values():
            p.closeall()

    def execute_query(self, shard_id: int, query: str, params: tuple = (), fetch: bool= True):
        connection_pool = self.pools[shard_id]
        conn = connection_pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.exectute(query,params)
                if fetch:
                    result = cursor.fetchall()
                else:
                    conn.commit()
                    result = None
            return result
        finally:
            connection_pool.putconn(conn)