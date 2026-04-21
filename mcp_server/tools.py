import logging
import psycopg2
from psycopg2.extras import RealDictCursor
import psycopg2.extras
from psycopg2 import sql
from database.connection import db  # Assuming we are using the DatabaseManager class from the previous answer

logger = logging.getLogger(__name__)

class DatabaseQueryError(Exception):
    """Custom exception raised when a database query fails."""
    pass

def get_ap_election_schema() -> str:
    """Returns a hardcoded string of the DDL for our allowed semantic views."""
    return """
        CREATE VIEW v_survey_gpt_election_results AS
        SELECT region, party, votes, total_votes, (votes::float / total_votes) * 100 as vote_share
        FROM raw_election_data;

        CREATE VIEW v_demographic_crosstabs AS
        SELECT region, age_group, caste, gender, preferred_party, count(*) as voter_count
        FROM raw_demographic_data
        GROUP BY region, age_group, caste, gender, preferred_party;
    """

def execute_read_only_sql(query: str) -> list[dict]:
    """
    Executes an arbitrary SELECT query.
    
    WARNING: The startswith("SELECT") check is rudimentary and does not prevent 
    stacked queries (e.g., "SELECT 1; DROP TABLE X;"). 
    Ensure the DB user configured in the connection pool has strictly read-only permissions.
    """
    if not query.strip().upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are permitted.")
    
    try:
        with db.get_connection() as conn:
            # Save the original state to prevent pool poisoning
            original_readonly = conn.readonly
            original_autocommit = conn.autocommit
            
            try:
                # Set safely for this specific transaction
                conn.readonly = True
                conn.autocommit = True
                
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute(query)
                    if cur.description is None:
                        return [] # No rows to fetch
                    
                    return [dict(row) for row in cur.fetchall()]
            finally:
                # CRITICAL: Restore the connection state before it goes back to the pool
                conn.readonly = original_readonly
                conn.autocommit = original_autocommit
                
    except psycopg2.Error as e:
        logger.error(f"PostgreSQL Error executing raw SQL: {e}")
        raise DatabaseQueryError("A database error occurred while executing the query.") from e
    except Exception as e:
        logger.error(f"Unexpected Error in execute_read_only_sql: {e}")
        raise
        
def fetch_demographic_cube(region: str) -> list[dict]:
    return {}