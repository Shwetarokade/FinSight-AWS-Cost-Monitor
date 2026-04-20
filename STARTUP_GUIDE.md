# FinSight - Quick Startup Guide

## Issue Fixed ✅
- Added missing `JWTError` import in `backend/auth/routes.py`
- Database tables updated with email verification fields

## How to Start the Application

### 1. Start Redis (Already Running ✅)
Redis is already running in Docker. Verify with:
```bash
docker ps
```

### 2. Start Backend Server
Open a terminal in the `backend` folder:
```bash
cd backend
python main.py
```

You should see:
```
✅ Database Connected
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 3. Start Frontend
Open another terminal in the `frontend` folder:
```bash
cd frontend
npm run dev
```

You should see:
```
VITE ready in XXX ms
Local: http://localhost:5173/
```

### 4. Test Registration
1. Go to http://localhost:5173/register
2. Fill in the form with:
   - Name: Test User
   - Email: your-email@gmail.com
   - Password: TestPass123! (must meet all requirements)
   - Organization: Test Org
3. Click "Create Account"
4. Check your email for verification link
5. Click the verification link
6. Log in with your credentials

## Troubleshooting

### Backend won't start
- Make sure you're in the `backend` folder
- Check if port 8000 is already in use
- Run `python init_db.py` first to ensure database is set up

### Frontend shows "Failed to fetch"
- Make sure backend is running on http://localhost:8000
- Check browser console for errors
- Verify CORS is enabled in backend

### Email not received
- Check spam folder
- Verification link will be printed in backend console if email fails
- Verify EMAIL_USER and EMAIL_PASS in `.env` file

### "Email not verified" error on login
- Check your email inbox for verification link
- Link expires after 24 hours
- Register again if link expired

## What's New

### Email Verification System
- ✅ Users must verify email before logging in
- ✅ Verification emails sent automatically
- ✅ 24-hour token expiration
- ✅ Professional HTML email template

### Strong Password Requirements
- ✅ Minimum 8 characters
- ✅ At least one uppercase letter (A-Z)
- ✅ At least one lowercase letter (a-z)
- ✅ At least one number (0-9)
- ✅ At least one special character (!@#$%^&*)
- ✅ Real-time visual feedback

### Email Validation
- ✅ Format validation (user@domain.com)
- ✅ Prevents invalid email addresses

## Quick Commands

### Backend
```bash
# Start backend
cd backend
python main.py

# Initialize database
python init_db.py

# Stop backend
Ctrl+C
```

### Frontend
```bash
# Start frontend
cd frontend
npm run dev

# Build for production
npm run build

# Stop frontend
Ctrl+C
```

### Redis
```bash
# Check if running
docker ps

# Start Redis
docker start redis

# Stop Redis
docker stop redis

# View logs
docker logs redis
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/verify-email?token=...` - Verify email

### AWS Costs
- `GET /costs/monthly` - Monthly cost trends
- `GET /costs/by-service` - Service breakdown
- `GET /costs/daily` - Daily costs
- `GET /costs/stats` - Dashboard statistics
- `GET /costs/ml-insights` - ML predictions

### IAM Integration
- `POST /iam/connect` - Connect AWS account
- `GET /iam/connection` - Get connection status
- `DELETE /iam/disconnect` - Disconnect AWS account

### Budgets
- `POST /budget` - Create budget
- `GET /budget` - Get budgets
- `GET /budget/check` - Check budget alerts

## Environment Variables

### Backend (.env)
```env
# AWS Credentials
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1

# Email (Gmail)
EMAIL_USER=your-email@gmail.com
EMAIL_PASS=your-app-password

# Google OAuth (optional)
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret

# JWT
JWT_SECRET_KEY=your-secret-key
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## Next Steps

1. ✅ Start backend and frontend
2. ✅ Register a new account
3. ✅ Verify your email
4. ✅ Log in
5. Connect AWS account via IAM Integration
6. View your AWS cost data on the dashboard

## Support

For issues or questions:
1. Check backend console for error messages
2. Check frontend browser console
3. Review the EMAIL_VERIFICATION_GUIDE.md
4. Check AWS_SETUP_GUIDE.md for AWS integration

---

**Status:** All systems ready! 🚀
