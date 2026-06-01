import os
from dotenv import load_dotenv

load_dotenv() 

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "mathlite")
COLLECTION = os.getenv("COLLECTION", "test_cases")

origins_env = os.getenv("ALLOWED_ORIGINS", "")

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in origins_env.split(",")
    if origin.strip()
] or ["*"]
