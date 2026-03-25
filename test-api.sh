#!/bin/bash

# Test Script for Backend Assessment
# Bash script to test all endpoints

echo "========================================"
echo "Backend Assessment - Testing Script"
echo "========================================"
echo ""

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 5

# Test 1: Flask Health Check
echo ""
echo "[TEST 1] Flask Health Check"
echo "----------------------------"
curl -s http://localhost:5000/api/health | python -m json.tool

# Test 2: Flask - Get Customers (Paginated)
echo ""
echo "[TEST 2] Flask - Get Customers (page=1, limit=5)"
echo "------------------------------------------------"
curl -s "http://localhost:5000/api/customers?page=1&limit=5" | python -m json.tool | head -20

# Test 3: Flask - Get Single Customer
echo ""
echo "[TEST 3] Flask - Get Customer by ID (CUST001)"
echo "--------------------------------------------"
curl -s http://localhost:5000/api/customers/CUST001 | python -m json.tool

# Test 4: FastAPI Health Check
echo ""
echo "[TEST 4] FastAPI Health Check"
echo "----------------------------"
curl -s http://localhost:8000/health | python -m json.tool

# Test 5: FastAPI - Ingest Data
echo ""
echo "[TEST 5] FastAPI - Ingest Data from Flask to PostgreSQL"
echo "------------------------------------------------------"
curl -s -X POST http://localhost:8000/api/ingest | python -m json.tool

# Wait for data to be committed
sleep 2

# Test 6: FastAPI - Get Customers from Database
echo ""
echo "[TEST 6] FastAPI - Get Customers from Database (page=1, limit=5)"
echo "---------------------------------------------------------------"
curl -s "http://localhost:8000/api/customers?page=1&limit=5" | python -m json.tool | head -20

# Test 7: FastAPI - Get Single Customer from Database
echo ""
echo "[TEST 7] FastAPI - Get Customer by ID from Database (CUST001)"
echo "------------------------------------------------------------"
curl -s http://localhost:8000/api/customers/CUST001 | python -m json.tool

# Test 8: Test 404 Error Handling
echo ""
echo "[TEST 8] Test 404 Error Handling (Invalid Customer ID)"
echo "-----------------------------------------------------"
curl -s -w "\nHTTP Status: %{http_code}\n" http://localhost:8000/api/customers/INVALID999

# Test 9: Test Upsert (Run ingest again)
echo ""
echo "[TEST 9] Test Upsert - Run Ingest Again"
echo "---------------------------------------"
curl -s -X POST http://localhost:8000/api/ingest | python -m json.tool

# Summary
echo ""
echo "========================================"
echo "Testing Complete!"
echo "========================================"
echo ""
echo "Interactive API Documentation:"
echo "  Flask:   http://localhost:5000/api/health"
echo "  FastAPI: http://localhost:8000/docs"
echo ""
