#!/usr/bin/env bash
# Render Build Script
# This script runs on every deploy to Render

set -o errexit

echo "🔨 Installing dependencies..."
pip install -r requirements.txt

echo "📦 Collecting static files..."
python manage.py collectstatic --noinput

echo "🗄️ Running migrations..."
python manage.py migrate --noinput

echo "✅ Build complete!"
