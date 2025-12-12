FROM python:3.10-slim

WORKDIR /app

# Install system dependencies (if any needed for mongo/build)
# RUN apt-get update && apt-get install -y gcc

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Set python path to include the app directory
ENV PYTHONPATH=/app/app

# Command to run the application
# We'll use the 'app' directory as the working directory for the command or adjust path
WORKDIR /app/app
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "core.wsgi:application"]
