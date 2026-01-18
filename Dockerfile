FROM python:3.10-slim

# Install system dependencies for pillow-heif
RUN apt-get update && apt-get install -y \
    libheif-dev \
    libde265-dev \
    libx265-dev \
    libaom-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY heic_converter.py .
COPY templates/ templates/

# Create directories for file handling
RUN mkdir -p heic-images output

# Expose Flask port
EXPOSE 5000

# Run the Flask app
CMD ["python", "app.py"]
