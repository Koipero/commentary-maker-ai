FROM python:3.9-slim

# Install system dependencies (FFmpeg is required for MoviePy)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads output assets

# Expose the port
EXPOSE 5001

# Run the application
# Using gunicorn for production usage would be better, but app.run is set in main.
# For simplicity in this demo, we run python app.py, but ideally we should use gunicorn.
# Since app.py uses app.run(), we will just execute it directly or update app.py to simple run.
CMD ["python", "app.py"]
