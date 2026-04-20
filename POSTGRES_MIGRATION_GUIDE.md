# Migrating from SQLite to PostgreSQL

## Why PostgreSQL?
- ✅ Production-ready and scalable
- ✅ Better concurrency handling
- ✅ ACID compliant
- ✅ Advanced features (JSON, full-text search)
- ✅ Better for multi-user applications

---

## Option 1: PostgreSQL with Docker (Recommended - Easiest)

### Step 1: Start PostgreSQL Container
```bash
docker run -d \
  --name finsight-postgres \
  -e POSTGRES_USER=finsight \
  -e POSTGRES_PASSWORD=finsight123 \
  -e POSTGRES_DB=finsight \
  -p 5432:5432 \
  postgres:15-alpine
```

### Step 2: Verify PostgreSQL is Running
```bash
docker ps
# Should show finsight-postgres container running
```

### Step 3: Update Backend Requirements
Add to `backend/requirements.txt`:
```
psycopg2-binary==2.9.9  # Already there ✅
```

### Step 4: Update `.env` File
Change the `DATABASE_URL` in `backend/.env`:
```env
# Old SQLite
# DATABASE_URL=sqlite:///./finsight.db

# New PostgreSQL
DATABASE_URL=postgresql://finsight:finsight123@localhost:5432/finsight
```

### Step 5: Initialize Database
```bash
cd backend
python init_db.py
```

### Step 6: Start Backend
```bash
python main.py
```

Done! Your app now uses PostgreSQL.

---

## Option 2: Local PostgreSQL Installation

### Windows:
1. Download from: https://www.postgresql.org/download/windows/
2. Install PostgreSQL 15
3. During installation, set password for `postgres` user
4. Create database:
```sql
CREATE DATABASE finsight;
CREATE USER finsight WITH PASSWORD 'finsight123';
GRANT ALL PRIVILEGES ON DATABASE finsight TO finsight;
```

### Update `.env`:
```env
DATABASE_URL=postgresql://finsight:finsight123@localhost:5432/finsight
```

---

## Option 3: Cloud PostgreSQL (Production)

### Supabase (Free Tier)
1. Go to https://supabase.com
2. Create new project
3. Get connection string from Settings → Database
4. Update `.env`:
```env
DATABASE_URL=postgresql://postgres:[password]@[host]:5432/postgres
```

### Neon (Free Tier)
1. Go to https://neon.tech
2. Create new project
3. Copy connection string
4. Update `.env`:
```env
DATABASE_URL=postgresql://[user]:[password]@[host]/[database]?sslmode=require
```

### Railway (Free Tier)
1. Go to https://railway.app
2. Create PostgreSQL database
3. Copy connection string
4. Update `.env`

---

## Migration Steps (Detailed)

### 1. Backup Current SQLite Data (Optional)
```bash
# Export existing users
sqlite3 finsight.db "SELECT * FROM ClientData;" > users_backup.csv
```

### 2. Update database.py
The current code already supports PostgreSQL! Just change the `DATABASE_URL`.

### 3. Run Migration
```bash
cd backend
python init_db.py
```

This creates all tables in PostgreSQL.

### 4. Test Connection
```bash
python -c "from database import engine; print('✅ Connected to:', engine.url)"
```

---

## Quick Start Commands

### Using Docker PostgreSQL:
```bash
# Start PostgreSQL
docker run -d --name finsight-postgres \
  -e POSTGRES_USER=finsight \
  -e POSTGRES_PASSWORD=finsight123 \
  -e POSTGRES_DB=finsight \
  -p 5432:5432 \
  postgres:15-alpine

# Update .env
echo "DATABASE_URL=postgresql://finsight:finsight123@localhost:5432/finsight" >> backend/.env

# Initialize database
cd backend
python init_db.py

# Start backend
python main.py
```

### Stop/Start PostgreSQL:
```bash
# Stop
docker stop finsight-postgres

# Start
docker start finsight-postgres

# Remove (deletes all data)
docker rm -f finsight-postgres
```

---

## Troubleshooting

### "psycopg2 not found"
```bash
pip install psycopg2-binary
```

### "Connection refused"
- Check if PostgreSQL is running: `docker ps`
- Check port 5432 is not in use
- Verify credentials in `.env`

### "Database does not exist"
```bash
# Connect to PostgreSQL
docker exec -it finsight-postgres psql -U finsight

# Create database
CREATE DATABASE finsight;
\q
```

### "Permission denied"
```bash
# Grant permissions
docker exec -it finsight-postgres psql -U postgres
GRANT ALL PRIVILEGES ON DATABASE finsight TO finsight;
\q
```

---

## Comparison: SQLite vs PostgreSQL

| Feature | SQLite | PostgreSQL |
|---------|--------|------------|
| Setup | ✅ Easy (file-based) | ⚠️ Requires server |
| Concurrency | ❌ Limited | ✅ Excellent |
| Scalability | ❌ Small apps only | ✅ Enterprise-ready |
| Production | ❌ Not recommended | ✅ Industry standard |
| Backup | ✅ Copy file | ⚠️ Requires pg_dump |
| Performance | ✅ Fast for reads | ✅ Fast for everything |
| Data Types | ⚠️ Limited | ✅ Rich (JSON, Arrays) |

---

## Recommended: Docker PostgreSQL

For development and production, I recommend using Docker PostgreSQL because:
- ✅ Easy to set up (one command)
- ✅ Isolated from system
- ✅ Easy to reset/recreate
- ✅ Same setup on all machines
- ✅ Production-like environment

---

## After Migration

### Verify Everything Works:
1. ✅ Backend starts without errors
2. ✅ Registration works
3. ✅ Login works
4. ✅ AWS account connection works
5. ✅ Dashboard loads data

### Check Database:
```bash
# Connect to PostgreSQL
docker exec -it finsight-postgres psql -U finsight -d finsight

# List tables
\dt

# Check users
SELECT * FROM "ClientData";

# Exit
\q
```

---

## Production Deployment

For production, use a managed PostgreSQL service:
- **Supabase** - Free tier, easy setup
- **Neon** - Serverless PostgreSQL
- **Railway** - Simple deployment
- **AWS RDS** - Enterprise-grade
- **DigitalOcean** - Managed databases

All support the same connection string format:
```env
DATABASE_URL=postgresql://user:password@host:port/database
```

---

## Summary

**Quickest Way (Recommended):**
1. Run: `docker run -d --name finsight-postgres -e POSTGRES_USER=finsight -e POSTGRES_PASSWORD=finsight123 -e POSTGRES_DB=finsight -p 5432:5432 postgres:15-alpine`
2. Update `.env`: `DATABASE_URL=postgresql://finsight:finsight123@localhost:5432/finsight`
3. Run: `python init_db.py`
4. Run: `python main.py`

Done! You're now using PostgreSQL! 🎉
