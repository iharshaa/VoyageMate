FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV USE_MOCK_LLM=true
ENV PORT=8000

# Expose port
EXPOSE 8000

# Run the FastAPI server
CMD ["python", "-m", "orchestrator.api_server"]
