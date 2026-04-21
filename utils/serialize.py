import datetime

def serialize_sql_rows(rows: list) -> list:
    """
    Scans database rows and converts Python datetime objects 
    into frontend-friendly ISO strings.
    """
    sanitized_rows = []
    for row in rows:
        sanitized_row = {}
        for key, value in row.items():
            # If the value is a Date or Datetime, convert to string "YYYY-MM-DD"
            if isinstance(value, (datetime.date, datetime.datetime)):
                sanitized_row[key] = value.isoformat()
            else:
                sanitized_row[key] = value
        sanitized_rows.append(sanitized_row)
        
    return sanitized_rows