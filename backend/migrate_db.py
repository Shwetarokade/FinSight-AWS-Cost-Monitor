"""
Add email verification columns to existing database
"""
import sqlite3
import os

DB_PATH = "finsight.db"

def migrate_database():
    """Add email_verified and verification_token columns to ClientData table"""
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database file {DB_PATH} not found!")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(ClientData)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print(f"📋 Current columns: {columns}")
        
        # Add email_verified column if it doesn't exist
        if 'email_verified' not in columns:
            print("➕ Adding email_verified column...")
            cursor.execute("""
                ALTER TABLE ClientData 
                ADD COLUMN email_verified INTEGER DEFAULT 0
            """)
            print("   ✅ email_verified column added")
        else:
            print("   ℹ️  email_verified column already exists")
        
        # Add verification_token column if it doesn't exist
        if 'verification_token' not in columns:
            print("➕ Adding verification_token column...")
            cursor.execute("""
                ALTER TABLE ClientData 
                ADD COLUMN verification_token VARCHAR
            """)
            print("   ✅ verification_token column added")
        else:
            print("   ℹ️  verification_token column already exists")
        
        conn.commit()
        
        # Verify the changes
        cursor.execute("PRAGMA table_info(ClientData)")
        new_columns = [col[1] for col in cursor.fetchall()]
        print(f"\n📋 Updated columns: {new_columns}")
        
        print("\n✅ Database migration completed successfully!")
        print("\n⚠️  IMPORTANT: All existing users have email_verified=0")
        print("   You can manually set them to 1 if needed:")
        print("   UPDATE ClientData SET email_verified = 1;")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔄 Starting database migration...\n")
    migrate_database()
