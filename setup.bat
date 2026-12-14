@echo off
cd /d "C:\Users\shverma\OneDrive - Qvantel\Documents\survey app"
call venv\Scripts\activate.bat
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser --noinput --username admin --email admin@example.com
python manage.py shell < setup_users.py
echo Setup complete!
pause
