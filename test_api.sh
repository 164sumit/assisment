#!/bin/bash

# Backend Developer Technical Assessment - API Test Script
# This script tests all endpoints and documents the workflow

echo "=============================================="
echo "BACKEND DEVELOPER TECHNICAL ASSESSMENT"
echo "Data Pipeline API Test Suite"
echo "=============================================="
echo ""
echo "Testing services running at:"
echo "  - Flask Mock Server: http://localhost:5000"
echo "  - FastAPI Pipeline:  http://localhost:8000"
echo "  - PostgreSQL:        localhost:5432"
echo ""
echo "=============================================="
echo ""

# Colors for output (if terminal supports it)
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counter for tests
TESTS_PASSED=0
TESTS_FAILED=0

# Function to test endpoint
test_endpoint() {
    local test_name="$1"
    local method="$2"
    local url="$3"
    local expected_status="$4"
    local description="$5"

    echo -e "${YELLOW}Test: ${test_name}${NC}"
    echo "Description: ${description}"
    echo "Method: ${method}"
    echo "URL: ${url}"
    echo "---"

    if [ "$method" == "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$url")
    elif [ "$method" == "POST" ]; then
        response=$(curl -s -w "\n%{http_code}" -X POST "$url")
    fi

    status_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')

    echo "Response Status: ${status_code}"
    echo "Response Body:"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    echo ""

    if [ "$status_code" == "$expected_status" ]; then
        echo -e "${GREEN}✓ PASSED${NC}"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED (Expected: ${expected_status}, Got: ${status_code})${NC}"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi

    echo ""
    echo "=============================================="
    echo ""
}

# ============================================
# PART 1: Flask Mock Server Tests
# ============================================
echo "PART 1: Flask Mock Server Tests"
echo "=============================================="
echo ""

# Test 1.1: Flask Health Check
test_endpoint "Flask Health Check" \
    "GET" \
    "http://localhost:5000/api/health" \
    "200" \
    "Check if Flask mock server is healthy"

# Test 1.2: Get All Customers (Paginated)
test_endpoint "Flask - Get Customers Page 1" \
    "GET" \
    "http://localhost:5000/api/customers?page=1&limit=5" \
    "200" \
    "Get first page of customers with 5 records per page"

# Test 1.3: Get All Customers - Page 2
test_endpoint "Flask - Get Customers Page 2" \
    "GET" \
    "http://localhost:5000/api/customers?page=2&limit=5" \
    "200" \
    "Get second page of customers"

# Test 1.4: Get Single Customer (ID: 1)
test_endpoint "Flask - Get Customer by ID (1)" \
    "GET" \
    "http://localhost:5000/api/customers/1" \
    "200" \
    "Get single customer with ID 1 (John Doe)"

# Test 1.5: Get Single Customer (ID: 20)
test_endpoint "Flask - Get Customer by ID (20)" \
    "GET" \
    "http://localhost:5000/api/customers/20" \
    "200" \
    "Get single customer with ID 20 (Margaret Robinson)"

# Test 1.6: Get Non-existent Customer (404)
test_endpoint "Flask - Get Non-existent Customer" \
    "GET" \
    "http://localhost:5000/api/customers/999" \
    "404" \
    "Try to get customer with non-existent ID (should return 404)"

# ============================================
# PART 2: FastAPI Pipeline Tests
# ============================================
echo ""
echo "PART 2: FastAPI Pipeline Tests"
echo "=============================================="
echo ""

# Test 2.1: Ingest Data from Flask
test_endpoint "FastAPI - Ingest Customers" \
    "POST" \
    "http://localhost:8000/api/ingest" \
    "200" \
    "Ingest all customers from Flask mock server into PostgreSQL"

# Test 2.2: Get Customers from Database
test_endpoint "FastAPI - Get Customers from DB" \
    "GET" \
    "http://localhost:8000/api/customers?page=1&limit=5" \
    "200" \
    "Get customers from PostgreSQL database (page 1)"

# Test 2.3: Get Single Customer from DB
test_endpoint "FastAPI - Get Customer from DB by ID" \
    "GET" \
    "http://localhost:8000/api/customers/1" \
    "200" \
    "Get single customer from database by ID"

# Test 2.4: Get Non-existent Customer from DB
test_endpoint "FastAPI - Get Non-existent Customer from DB" \
    "GET" \
    "http://localhost:8000/api/customers/999" \
    "404" \
    "Try to get non-existent customer from database"

# ============================================
# PART 3: Data Flow Verification
# ============================================
echo ""
echo "PART 3: Data Flow Verification"
echo "=============================================="
echo ""

echo "Verifying data flow: Flask -> FastAPI -> PostgreSQL"
echo ""

# Get customer 5 from Flask
echo "Step 1: Get Customer 5 from Flask Mock Server:"
flask_customer=$(curl -s "http://localhost:5000/api/customers/5")
echo "$flask_customer" | python3 -m json.tool 2>/dev/null || echo "$flask_customer"
echo ""

# Get customer 5 from FastAPI
echo "Step 2: Get Customer 5 from FastAPI/PostgreSQL:"
fastapi_customer=$(curl -s "http://localhost:8000/api/customers/5")
echo "$fastapi_customer" | python3 -m json.tool 2>/dev/null || echo "$fastapi_customer"
echo ""

# Compare names
flask_name=$(echo "$flask_customer" | grep -o '"first_name": "[^"]*"' | head -1)
fastapi_name=$(echo "$fastapi_customer" | grep -o '"first_name": "[^"]*"' | head -1)

if [ "$flask_name" == "$fastapi_name" ]; then
    echo -e "${GREEN}✓ Data Flow Verification PASSED${NC}"
    echo "  Customer data successfully flows from Flask -> FastAPI -> PostgreSQL"
else
    echo -e "${RED}✗ Data Flow Verification FAILED${NC}"
fi

echo ""
echo "=============================================="
echo ""

# ============================================
# Summary
# ============================================
echo ""
echo "=============================================="
echo "TEST SUMMARY"
echo "=============================================="
echo -e "Tests Passed: ${GREEN}${TESTS_PASSED}${NC}"
echo -e "Tests Failed: ${RED}${TESTS_FAILED}${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! The assessment is working correctly.${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed. Please check the output above.${NC}"
    exit 1
fi
