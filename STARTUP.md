# Quick Startup Guide

## Step 1: Ensure Docker Desktop is Running

Make sure Docker Desktop is running before executing any commands.

## Step 2: Build and Start Services

```powershell
# Build and start all services
docker-compose up -d --build
```

The `--build` flag ensures images are built before starting containers.

## Step 3: Wait for Services

```powershell
# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

Wait until all services show as "Up" and healthy.

## Step 4: Test the APIs

### Option A: Use PowerShell Script
```powershell
.\test-api.ps1
```

### Option B: Manual Testing with Invoke-WebRequest

```powershell
# Test Flask Health
Invoke-RestMethod -Uri 'http://localhost:5000/api/health'

# Get customers from Flask
Invoke-RestMethod -Uri 'http://localhost:5000/api/customers?page=1&limit=5'

# Test FastAPI Health
Invoke-RestMethod -Uri 'http://localhost:8000/health'

# Ingest data into PostgreSQL
Invoke-RestMethod -Uri 'http://localhost:8000/api/ingest' -Method Post

# Get customers from database
Invoke-RestMethod -Uri 'http://localhost:8000/api/customers?page=1&limit=5'

# Get specific customer
Invoke-RestMethod -Uri 'http://localhost:8000/api/customers/CUST001'
```

### Option C: Use curl.exe (Native curl, not PowerShell alias)

```powershell
# Test Flask
curl.exe http://localhost:5000/api/customers

# Ingest data
curl.exe -X POST http://localhost:8000/api/ingest

# Get from database
curl.exe http://localhost:8000/api/customers
```

## Troubleshooting

### Docker Engine Not Found
```
Error: "open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified"
```
**Solution**: Start Docker Desktop application

### Services Not Starting
```powershell
# Stop all services
docker-compose down

# Remove volumes and rebuild
docker-compose down -v
docker-compose up -d --build
```

### Port Already in Use
```powershell
# Check what's using the port
netstat -ano | findstr :5000
netstat -ano | findstr :8000

# Kill the process or change ports in docker-compose.yml
```

### View Detailed Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f flask_mock_server
docker-compose logs -f fastapi_pipeline
docker-compose logs -f customer_postgres
```

## Interactive API Documentation

Once services are running:
- **FastAPI Swagger UI**: http://localhost:8000/docs
- **FastAPI ReDoc**: http://localhost:8000/redoc

## Stopping Services

```powershell
# Stop services (keeps data)
docker-compose down

# Stop and remove all data
docker-compose down -v
```

## Common Commands Reference

```powershell
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Rebuild and start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Restart a specific service
docker-compose restart mock-server
docker-compose restart pipeline-service

# Access PostgreSQL
docker-compose exec postgres psql -U postgres -d customer_db
```
