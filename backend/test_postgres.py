"""
Test PostgreSQL connection directly
"""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

print("Testing PostgreSQL connection...")
print(f"DATABASE_URL from .env: {os.getenv('DATABASE_URL')}")

try:
    # Try connecting with explicit credentials
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="finsight",
        user="finsight",
        password="finsight123"
    )
    print("✅ Connected successfully!")
    
    # Test query
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    print(f"PostgreSQL version: {version[0]}")
    
    cursor.close()
    conn.close()
    
    print("\n✅ PostgreSQL is working correctly!")
    print("The issue might be with how database.py reads the .env file.")
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\nTroubleshooting:")
    print("1. Check if PostgreSQL container is running: docker ps")
    print("2. Wait a few more seconds for PostgreSQL to fully start")
    print("3. Try: docker logs finsight-postgres")
