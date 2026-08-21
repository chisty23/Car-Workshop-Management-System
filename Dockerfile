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

# Copy project
COPY . /app/

# Collect static files & run migrations
WORKDIR /app/car_workshop
RUN python manage.py collectstatic --no-input

# Expose port
EXPOSE 8000

# Start server
CMD ["gunicorn", "car_workshop.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
