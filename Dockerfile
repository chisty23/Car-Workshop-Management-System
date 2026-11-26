FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_USE_SQLITE=1 \
    DJANGO_DEBUG=False

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . /app/

# Collect static assets into staticfiles
WORKDIR /app/car_workshop
RUN python manage.py collectstatic --no-input

# Expose standard port
EXPOSE 8000

# Run migrations, seed default data, and launch Gunicorn
CMD sh -c "python manage.py migrate --no-input && DISABLE_KNOWLEDGE_SYNC=1 python manage.py seed_default_data && python manage.py reindex_chatbot_knowledge && gunicorn car_workshop.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 3"

