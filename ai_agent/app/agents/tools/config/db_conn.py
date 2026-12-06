import json
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

def connect():
    try:
        con = psycopg2.connect(
            host=os.getenv('POSTGRES_HOST'),
            database=os.getenv('POSTGRES_DB'),
            user=os.getenv('SQL_AGENT_USERNAME'),
            password=os.getenv('SQL_AGENT_PASSWORD'),
            port=os.getenv('POSTGRES_PORT', 5432)
        )
        return con
    except psycopg2.Error as e:
        print(f"Error connecting to PostgreSQL: {e}")
        raise

