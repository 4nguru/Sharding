from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from config import SHARD_CONFIGS

class ConnectionManager:
    def __init__(self):
        self.pools = {}

    def initialize_pools(self):
        """Called on application startup to warm up connections."""
        for shard_id, config in SHARD_CONFIGS.items():
            self.pools[shard_id] = pool.ThreadedConnectionPool(minconn=1, maxconn=10, **config)

    def close_pools(self):
        """Called on application shutdown to clean up."""
        for p in self.pools.values():
            p.closeall()

    def execute_query(self, shard_id: int, query: str, params: tuple = (), fetch: bool = True):
        """Borrows a connection from the specific shard's pool to execute a query."""
        connection_pool = self.pools[shard_id]
        conn = connection_pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                if fetch:
                    result = cursor.fetchall()
                else:
                    conn.commit()
                    result = None
            return result
        finally:
            connection_pool.putconn(conn)

# Singleton instance to be imported by the main app
db_manager = ConnectionManager()