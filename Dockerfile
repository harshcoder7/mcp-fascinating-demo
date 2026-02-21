FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy server code
COPY server/ ./server/

# Expose SSE port
EXPOSE 8050

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the server with SSE transport
CMD ["python", "-m", "server.server", "--transport", "sse", "--host", "0.0.0.0", "--port", "8050"]
