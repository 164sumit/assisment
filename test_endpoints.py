"""
Backend Developer Technical Assessment - API Test Suite
Tests all endpoints and documents the complete workflow
"""

import requests
import json
import sys
from datetime import datetime

# Configuration
FLASK_BASE = "http://localhost:5000"
FASTAPI_BASE = "http://localhost:8000"

# Test counters
tests_passed = 0
tests_failed = 0

def print_separator(char="=", length=60):
    print(char * length)

def print_header(text):
    print_separator()
    print(f" {text}")
    print_separator()

def print_test(name, description):
    print(f"\n  Test: {name}")
    print(f"  Description: {description}")
    print_separator("-", 50)

def print_success():
    global tests_passed
    tests_passed += 1
    print("  Result: ✓ PASSED")

def print_failure(expected, got):
    global tests_failed
    tests_failed += 1
    print(f"  Result: ✗ FAILED (Expected: {expected}, Got: {got})")

def print_response(status_code, data):
    print(f"  Status Code: {status_code}")
    print("  Response Body:")
    try:
        if isinstance(data, dict) or isinstance(data, list):
            print(json.dumps(data, indent=4))
        else:
            print(json.dumps(json.loads(data), indent=4))
    except:
        print(data)
    print()

# ============================================
# PART 1: Flask Mock Server Tests
# ============================================
def test_flask_endpoints():
    global tests_passed, tests_failed

    print_header("PART 1: Flask Mock Server Tests")

    # Test 1: Health Check
    print_test("1", "Flask Health Check - Check if Flask mock server is healthy")
    try:
        resp = requests.get(f"{FLASK_BASE}/api/health")
        print_response(resp.status_code, resp.json())
        if resp.status_code == 200 and resp.json().get("status") == "healthy":
            print_success()
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 2: Get Customers Page 1
    print_test("2", "Get Customers Page 1 - Get first page with 5 records")
    try:
        resp = requests.get(f"{FLASK_BASE}/api/customers?page=1&limit=5")
        data = resp.json()
        print_response(resp.status_code, data)
        if resp.status_code == 200 and "data" in data and "total" in data:
            print_success()
            print(f"  Total customers: {data.get('total')}")
            print(f"  Total pages: {data.get('total_pages')}")
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 3: Get Single Customer (ID: 1)
    print_test("3", "Get Customer by ID 1 - Get John Doe's record")
    try:
        resp = requests.get(f"{FLASK_BASE}/api/customers/1")
        data = resp.json()
        print_response(resp.status_code, data)
        if resp.status_code == 200 and "data" in data:
            print_success()
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 4: Get Non-existent Customer (404)
    print_test("4", "Get Non-existent Customer (ID: 999) - Should return 404")
    try:
        resp = requests.get(f"{FLASK_BASE}/api/customers/999")
        print_response(resp.status_code, resp.json() if resp.status_code != 500 else {"error": "Server error"})
        if resp.status_code == 404:
            print_success()
        else:
            print_failure("404", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("404", "Error")

# ============================================
# PART 2: FastAPI Pipeline Tests
# ============================================
def test_fastapi_endpoints():
    global tests_passed, tests_failed

    print_header("PART 2: FastAPI Pipeline Tests")

    # Test 1: Ingest Data
    print_test("1", "Ingest Customers - Fetch from Flask and store in PostgreSQL")
    try:
        resp = requests.post(f"{FASTAPI_BASE}/api/ingest")
        data = resp.json()
        print_response(resp.status_code, data)
        if resp.status_code == 200 and data.get("status") == "success":
            print_success()
            print(f"  Records processed: {data.get('records_processed')}")
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 2: Get Customers from DB
    print_test("2", "Get Customers from DB - Paginated list from PostgreSQL")
    try:
        resp = requests.get(f"{FASTAPI_BASE}/api/customers?page=1&limit=5")
        data = resp.json()
        print_response(resp.status_code, data)
        if resp.status_code == 200 and isinstance(data, list):
            print_success()
            print(f"  Records returned: {len(data)}")
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 3: Get Single Customer from DB
    print_test("3", "Get Customer from DB by ID - Get customer 1 from PostgreSQL")
    try:
        resp = requests.get(f"{FASTAPI_BASE}/api/customers/1")
        data = resp.json()
        print_response(resp.status_code, data)
        if resp.status_code == 200 and data.get("customer_id") == "1":
            print_success()
        else:
            print_failure("200", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("200", "Error")

    # Test 4: Get Non-existent Customer from DB
    print_test("4", "Get Non-existent Customer from DB - Should return 404")
    try:
        resp = requests.get(f"{FASTAPI_BASE}/api/customers/999")
        print_response(resp.status_code, resp.json() if resp.status_code != 500 else {"error": "Server error"})
        if resp.status_code == 404:
            print_success()
        else:
            print_failure("404", resp.status_code)
    except Exception as e:
        print(f"  Error: {e}")
        print_failure("404", "Error")

# ============================================
# PART 3: Data Flow Verification
# ============================================
def test_data_flow():
    global tests_passed, tests_failed

    print_header("PART 3: Data Flow Verification")
    print("\n  Verifying: Flask -> FastAPI -> PostgreSQL")
    print_separator("-", 50)

    # Get customer 5 from Flask
    print("\n  Step 1: Get Customer 5 from Flask Mock Server")
    try:
        flask_resp = requests.get(f"{FLASK_BASE}/api/customers/5")
        flask_data = flask_resp.json()
        print("  Flask Response:")
        print(json.dumps(flask_data, indent=4))

        # Get customer 5 from FastAPI
        print("\n  Step 2: Get Customer 5 from FastAPI/PostgreSQL")
        fastapi_resp = requests.get(f"{FASTAPI_BASE}/api/customers/5")
        fastapi_data = fastapi_resp.json()
        print("  FastAPI Response:")
        print(json.dumps(fastapi_data, indent=4))

        # Compare
        flask_name = flask_data.get("data", {}).get("first_name", "")
        fastapi_name = fastapi_data.get("first_name", "")

        if flask_name == fastapi_name:
            print("\n  Result: ✓ PASSED - Data flows correctly from Flask to PostgreSQL")
            tests_passed += 1
        else:
            print(f"\n  Result: ✗ FAILED - Name mismatch (Flask: {flask_name}, FastAPI: {fastapi_name})")
            tests_failed += 1
    except Exception as e:
        print(f"  Error: {e}")
        tests_failed += 1

# ============================================
# Main
# ============================================
def main():
    print("\n")
    print_header("BACKEND DEVELOPER TECHNICAL ASSESSMENT")
    print(" Data Pipeline API Test Suite")
    print(f" Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_header("")
    print(f" Flask Base URL:  {FLASK_BASE}")
    print(f" FastAPI Base URL: {FASTAPI_BASE}")
    print_separator()
    print()

    # Run all tests
    test_flask_endpoints()
    test_fastapi_endpoints()
    test_data_flow()

    # Summary
    print_header("TEST SUMMARY")
    print(f"  Tests Passed: {tests_passed}")
    print(f"  Tests Failed: {tests_failed}")
    print_separator()

    if tests_failed == 0:
        print("\n  ✓ All tests passed! The assessment is working correctly.\n")
        return 0
    else:
        print("\n  ✗ Some tests failed. Please check the output above.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
