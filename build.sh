#!/usr/bin/env bash

set -o errexit
set -o nounset
set -o pipefail


# Install Python Dependencies

echo "Installing Python dependencies..."

python -m pip install -r requirements.txt

python -m pip check


# Build React Frontend

echo "Building React frontend..."

cd frontend

npm ci --include=dev

VITE_API_BASE_URL=/api/ npm run build

cd ..


# Collect Django Static Files

echo "Collecting static files..."

python manage.py collectstatic --noinput


# Django System Check

echo "Checking Django configuration..."

python manage.py check


echo "EduTrack build completed successfully."