#!/usr/bin/env bash
# Exit immediately if a command exits with a non-zero status
set -o errexit

echo "Installing project dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Collecting static assets..."
cd car_workshop
python manage.py collectstatic --no-input

echo "Applying database migrations..."
python manage.py migrate --no-input

echo "Seeding default accounts and catalog items..."
python manage.py seed_default_data || true

echo "Build finished successfully!"

