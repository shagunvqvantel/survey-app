@echo off
REM Start Survey Platform Development Server
REM This script activates the virtual environment and starts the Django development server

cd /d "C:\Users\shverma\OneDrive - Qvantel\Documents\survey app"

echo.
echo ============================================
echo Survey Platform - Development Server
echo ============================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start the Django development server
echo Starting Django development server...
echo Application will be available at: http://localhost:8000
echo.
echo Admin Interface: http://localhost:8000/admin/
echo.
echo Test Credentials:
echo - Admin: admin@example.com / admin123
echo - User: testuser@example.com / testuser123
echo.
echo Press Ctrl+C to stop the server
echo.

python manage.py runserver

pause
