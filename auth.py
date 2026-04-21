import os
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import psycopg2.extras

# Import your database connection manager (adjust this import based on your actual file structure)
from database.executor import db

# FastAPI's built-in tool that automatically extracts the "Bearer <token>" header
security = HTTPBearer()

# Load the secret from your .env file
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-here")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    FastAPI Dependency that verifies a JWT and fetches the user from PostgreSQL.
    """
    token = credentials.credentials

    try:
        # 1. Verify JWT
        # PyJWT requires you to explicitly state the algorithm (usually HS256)
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("id")

        if not user_id:
            raise HTTPException(
                status_code= status.HTTP_401_UNAUTHORIZED,
                detail="Token payload is invalid"
            )

        # 2. Query user from PostgreSQL (Notice the exact case-matching quotes)
        with db.get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                query = 'SELECT id, name, email, "createdAt", "lastLoginAt" FROM "User" WHERE id = %s'
                cur.execute(query, (user_id,))
                user = cur.fetchone()

        # 3. Check if user exists
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token is invalid or user not found"
            )

        # Return the user dictionary so the API route can use it
        return dict(user)

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception as e:
        print(f"Authentication Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )