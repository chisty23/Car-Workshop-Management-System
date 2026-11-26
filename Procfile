web: cd car_workshop && python manage.py migrate --no-input && DISABLE_KNOWLEDGE_SYNC=1 python manage.py seed_default_data && python manage.py reindex_chatbot_knowledge && gunicorn car_workshop.wsgi:application --log-file -

