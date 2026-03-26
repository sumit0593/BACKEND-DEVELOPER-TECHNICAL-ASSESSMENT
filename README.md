# Customer Data Pipeline

This project contains a customer data pipeline built with Docker, containing:
1. **Flask API**: Mock customer data server
2. **FastAPI**: Data ingestion pipeline
3. **PostgreSQL**: Data storage

## Getting Started

1. **Start all services:**
   ```bash
   docker-compose up -d
   ```

2. **Test Flask API:**
   ```bash
   curl "http://localhost:5000/api/customers?page=1&limit=5"
   ```

3. **Ingest data:**
   ```bash
   curl -X POST http://localhost:8000/api/ingest
   ```

4. **Verify database records:**
   ```bash
   curl "http://localhost:8000/api/customers?page=1&limit=5"
   ```

## Design

- The mock-server uses standard Flask to load and serve json records.
- The pipeline-service is constructed with FastAPI and connects to a Postgres DB.
- Both use Docker Compose for unified orchestration.
- Integration uses standard python dependencies, including `dlt` library for data pipeline definitions.

## Run with Docker
docker compose up -d --build
