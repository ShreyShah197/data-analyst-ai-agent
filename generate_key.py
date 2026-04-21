import jwt
import os
from dotenv import load_dotenv

load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")

# Put a REAL 'id' from your PostgreSQL "User" table here
user_payload = {"id": "1"} 

token = jwt.encode(user_payload, JWT_SECRET, algorithm="HS256")
print(f"\n🔑 Your Test Bearer Token:\n\n{token}\n")