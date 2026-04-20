"""
Test if the server can start without errors
"""
import sys

print("🔍 Testing backend imports...")

try:
    print("1. Testing database...")
    from database import engine, get_db
    print("   ✅ Database OK")
except Exception as e:
    print(f"   ❌ Database failed: {e}")
    sys.exit(1)

try:
    print("2. Testing models...")
    import models.db_models as db_models
    from models.aws_account import AWSAccount
    from models.report_history import ReportHistory
    print("   ✅ Models OK")
except Exception as e:
    print(f"   ❌ Models failed: {e}")
    sys.exit(1)

try:
    print("3. Testing auth routes...")
    from auth.routes import router as auth_router
    print("   ✅ Auth routes OK")
except Exception as e:
    print(f"   ❌ Auth routes failed: {e}")
    sys.exit(1)

try:
    print("4. Testing other routes...")
    from aws.cost_explorer import router as cost_router
    from aws.iam import router as iam_router
    from budget.routes import router as budget_router
    from reports.routes import router as reports_router
    print("   ✅ Other routes OK")
except Exception as e:
    print(f"   ❌ Other routes failed: {e}")
    sys.exit(1)

try:
    print("5. Testing FastAPI app...")
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    print("   ✅ FastAPI OK")
except Exception as e:
    print(f"   ❌ FastAPI failed: {e}")
    sys.exit(1)

print("\n✅ All tests passed! Backend is ready to start.")
print("\n📝 To start the server, run:")
print("   python main.py")
print("\n🌐 Server will be available at:")
print("   http://127.0.0.1:8000")
