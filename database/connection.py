import os
import logging
import psycopg2
from psycopg2 import pool
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection_pool = None
        self._initialize_pool()

    def _initialize_pool(self):
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 10,
                user=os.getenv("DB_USER", ""),
                password=os.getenv("DB_PASSWORD", ""),
                host=os.getenv("DB_HOST", ""),
                port=os.getenv("DB_PORT", ""),
                database=os.getenv("DB_NAME", "")
            )
        except Exception as e:
            logger.error(f"Error creating pool: {e}")
            raise

    @contextmanager
    def get_connection(self):
        conn = self.connection_pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise
        finally:
            self.connection_pool.putconn(conn)

# Initialize it ONCE right here at the bottom of the file
db = DatabaseManager()