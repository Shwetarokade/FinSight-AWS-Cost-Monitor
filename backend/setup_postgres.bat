@echo off
echo Removing old PostgreSQL container...
docker rm -f finsight-postgres

echo.
echo Creating new PostgreSQL container...
docker run -d --name finsight-postgres -e POSTGRES_USER=finsight -e POSTGRES_PASSWORD=finsight123 -e POSTGRES_DB=finsight -p 5432:5432 postgres:15-alpine

echo.
echo Waiting for PostgreSQL to start...
timeout /t 5 /nobreak

echo.
echo PostgreSQL is ready!
echo.
echo Now run:
echo   python init_db.py
echo   python main.py
