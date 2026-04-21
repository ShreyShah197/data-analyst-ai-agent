import logging
import psycopg2
from psycopg2.extras import RealDictCursor
import psycopg2.extras
from psycopg2 import sql
from database.connection import db  
from utils.serialize import serialize_sql_rows

logger = logging.getLogger(__name__)

def execute_single_sql(sql_query: str) -> list:
    """
    Executes a SINGLE SQL query and returns the results.
    Completely isolated from LangGraph state or Pydantic models.
    """
    try:
        # Uses your global db instance
        with db.get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql_query)
                rows = cur.fetchall()
                dict_rows = [dict(row) for row in rows]
                return serialize_sql_rows(dict_rows)
                
    except Exception as e:
        logger.error(f"Database execution failed for query: {sql_query} | Error: {e}")
        raise # Pass the error up to the node to handle

def get_live_table_context() -> str:
    """No arguments needed. It uses the globally imported 'db' instance."""
    tables = ['VoterData', 'CM', 'Government', 'AllianceData']
    context_lines = ["LIVE DATABASE CONTEXT:\n"]
    
    try:
        # We call db.get_connection() directly from the imported instance
        with db.get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                
                for table in tables:
                    # 1. Fetch Schema
                    cur.execute("""
                        SELECT column_name, data_type 
                        FROM information_schema.columns 
                        WHERE table_name = %s;
                    """, (table.lower(),))
                    columns = [f"{row['column_name']} ({row['data_type']})" for row in cur.fetchall()]
                    
                    # 2. Fetch Latest Data
                    query = sql.SQL("SELECT * FROM {} ORDER BY date DESC LIMIT 1;").format(
                        sql.Identifier(table)
                    )
                    cur.execute(query)
                    latest_row = cur.fetchone()
                    
                    # 3. Format Context
                    context_lines.append(f"--- TABLE: {table} ---")
                    context_lines.append(f"SCHEMA: {', '.join(columns)}")
                    
                    if latest_row:
                        date_val = latest_row.get('date', 'No Date Field')
                        context_lines.append(f"LATEST DATA SNAPSHOT (Date: {date_val}): {dict(latest_row)}\n")
                    else:
                        context_lines.append("LATEST DATA SNAPSHOT: Table is empty.\n")
                        
        return "\n".join(context_lines)
        
    except Exception as e:
        logger.error(f"Database error: {e}")
        raise


def log_request(
    user_id: int,               # integer
    question: str,              # text
    execution_time_ms: int,     # integer
    tokens_input: int,          # integer
    tokens_output: int,         # integer
    estimated_cost_usd: float,  # numeric
    status: str,                # varchar(20)  →  "success" | "out_of_domain" | "error"
    error_message: str = None   # text, nullable
) -> None:
    """
    Inserts a row into ai_request_logs for every incoming query.
    Never raises — a logging failure must not crash the API response.
    """
    try:
        with db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO ai_request_logs (
                        user_id, question, execution_time_ms,
                        tokens_input, tokens_output,
                        estimated_cost_usd, status, error_message, date_requested
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
                """, (
                    int(user_id),
                    str(question),
                    int(execution_time_ms),
                    int(tokens_input),
                    int(tokens_output),
                    float(estimated_cost_usd),
                    str(status)[:20],
                    error_message
                ))
    except Exception as e:
        logger.error(f"Failed to write to ai_request_logs: {e}")