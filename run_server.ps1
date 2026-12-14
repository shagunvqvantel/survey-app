# Survey Platform Development Server Startup Script
# This script activates the virtual environment and starts Django

$basePath = "C:\Users\shverma\OneDrive - Qvantel\Documents\survey app"
Set-Location $basePath

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Survey Platform - Development Server" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

Write-Host "Starting Django development server..." -ForegroundColor Green
Write-Host ""
Write-Host "Application will be available at: http://localhost:8000" -ForegroundColor Yellow
Write-Host "Admin Interface: http://localhost:8000/admin/" -ForegroundColor Yellow
Write-Host ""
Write-Host "Test Credentials:" -ForegroundColor Cyan
Write-Host "  Admin: admin@example.com / admin123" -ForegroundColor Gray
Write-Host "  User: testuser@example.com / testuser123" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start Django development server
& python manage.py runserver
