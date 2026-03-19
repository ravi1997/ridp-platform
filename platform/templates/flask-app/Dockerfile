# Use the lightweight python base image (can be swapped for local/ai-base if needed)
FROM local/python-uv-base:latest

WORKDIR /app

# Copy requirement files and install dependencies globally using uv
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt

# Application code mapping is handled via docker-compose volumes in development
# but copied here for potentially creating a standalone image.
COPY . .
