"""
Database Initialization Script
Creates all missing tables in the database
"""

import sys
sys.path.insert(0, '.')

from database import Base, engine
from models.db_models import Client, Budget
from models.aws_account import AWSAccount
from models.report_history import ReportHistory

def init_database():
    """Create all tables defined in models"""
    print("🔄 Creating database tables...")
    
    # This will create all tables that don't exist yet
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database tables created successfully!")
    print("\nTables created:")
    print("  - ClientData (users)")
    print("  - budgets")
    print("  - aws_accounts")
    print("  - report_history")

if __name__ == "__main__":
    init_database()
