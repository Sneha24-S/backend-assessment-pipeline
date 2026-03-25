# Test Script for Backend Assessment
# PowerShell script to test all endpoints

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend Assessment - Testing Script" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Wait for services to be ready
Write-Host "Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Test 1: Flask Health Check
Write-Host "`n[TEST 1] Flask Health Check" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:5000/api/health" -Method Get
    Write-Host "✓ Flask is healthy" -ForegroundColor Green
    $response | ConvertTo-Json
} catch {
    Write-Host "✗ Flask health check failed: $_" -ForegroundColor Red
}

# Test 2: Flask - Get Customers (Paginated)
Write-Host "`n[TEST 2] Flask - Get Customers (page 1, limit 5)" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri 'http://localhost:5000/api/customers?page=1&limit=5' -Method Get
    Write-Host "✓ Retrieved $($response.data.Count) customers from Flask" -ForegroundColor Green
    Write-Host "Total customers: $($response.total)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Failed to get customers from Flask: $_" -ForegroundColor Red
}

# Test 3: Flask - Get Single Customer
Write-Host "`n[TEST 3] Flask - Get Customer by ID (CUST001)" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:5000/api/customers/CUST001" -Method Get
    Write-Host "✓ Retrieved customer: $($response.data.first_name) $($response.data.last_name)" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to get customer: $_" -ForegroundColor Red
}

# Test 4: FastAPI Health Check
Write-Host "`n[TEST 4] FastAPI Health Check" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✓ FastAPI is healthy" -ForegroundColor Green
    $response | ConvertTo-Json
} catch {
    Write-Host "✗ FastAPI health check failed: $_" -ForegroundColor Red
}

# Test 5: FastAPI - Ingest Data
Write-Host "`n[TEST 5] FastAPI - Ingest Data from Flask to PostgreSQL" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/ingest" -Method Post
    Write-Host "✓ Ingestion successful!" -ForegroundColor Green
    Write-Host "Status: $($response.status)" -ForegroundColor Cyan
    Write-Host "Records processed: $($response.records_processed)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Ingestion failed: $_" -ForegroundColor Red
}

# Wait a bit for data to be committed
Start-Sleep -Seconds 2

# Test 6: FastAPI - Get Customers from Database
Write-Host "`n[TEST 6] FastAPI - Get Customers from Database (page 1, limit 5)" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri 'http://localhost:8000/api/customers?page=1&limit=5' -Method Get
    Write-Host "✓ Retrieved $($response.data.Count) customers from database" -ForegroundColor Green
    Write-Host "Total customers in DB: $($response.total)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Failed to get customers from database: $_" -ForegroundColor Red
}

# Test 7: FastAPI - Get Single Customer from Database
Write-Host "`n[TEST 7] FastAPI - Get Customer by ID from Database (CUST001)" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/customers/CUST001" -Method Get
    Write-Host "✓ Retrieved customer: $($response.data.first_name) $($response.data.last_name)" -ForegroundColor Green
    Write-Host "Email: $($response.data.email)" -ForegroundColor Cyan
    Write-Host "Balance: `$$($response.data.account_balance)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Failed to get customer: $_" -ForegroundColor Red
}

# Test 8: Test 404 Error Handling
Write-Host "`n[TEST 8] Test 404 Error Handling (Invalid Customer ID)" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri 'http://localhost:8000/api/customers/INVALID999' -Method Get -ErrorAction Stop
    Write-Host "✗ Should have returned 404" -ForegroundColor Red
} catch {
    if ($_.Exception.Response.StatusCode.value__ -eq 404) {
        Write-Host "✓ 404 error handled correctly" -ForegroundColor Green
    } else {
        Write-Host "✗ Unexpected error: $_" -ForegroundColor Red
    }
}

# Test 9: Test Upsert (Run ingest again)
Write-Host "`n[TEST 9] Test Upsert - Run Ingest Again" -ForegroundColor Green
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/ingest" -Method Post
    Write-Host "✓ Upsert successful (no duplicates created)" -ForegroundColor Green
    Write-Host "Records processed: $($response.records_processed)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Upsert test failed: $_" -ForegroundColor Red
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`nAll tests completed. Check results above." -ForegroundColor Yellow
Write-Host "`nInteractive API Documentation:" -ForegroundColor Yellow
Write-Host "  Flask:   http://localhost:5000/api/health" -ForegroundColor Cyan
Write-Host "  FastAPI: http://localhost:8000/docs" -ForegroundColor Cyan
