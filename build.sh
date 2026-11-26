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
DISABLE_KNOWLEDGE_SYNC=1 python manage.py seed_default_data || true

echo "Rebuilding chatbot knowledge index..."
python manage.py reindex_chatbot_knowledge || true

echo "Synchronizing data to Firebase (if configured)..."
python manage.py sync_to_firebase || true

echo "Build finished successfully!"

