FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
RUN pip install --no-cache-dir \
    pandas==2.2.0 \
    pyarrow==15.0.0 \
    duckdb==0.9.2 \
    fastparquet==2024.2.0

# Copy application source
COPY . /app

CMD ["python3", "src/glue_migration_job.py"]
