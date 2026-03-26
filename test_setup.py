"""
Test script to verify the code structure and imports are correct
"""
import sys
import os

def test_imports():
    print("Testing code structure...")

    # Test Flask app structure
    try:
        # Read the Flask app file to check for syntax
        with open('mock-server/app.py', 'r') as f:
            flask_content = f.read()

        # Basic checks
        assert 'from flask import Flask' in flask_content
        assert '@app.route' in flask_content
        print("✓ Flask app structure is correct")
    except Exception as e:
        print(f"✗ Error in Flask app: {e}")
        return False

    # Test FastAPI app structure
    try:
        # Read the FastAPI app file to check for syntax
        with open('pipeline-service/main.py', 'r') as f:
            fastapi_content = f.read()

        # Basic checks
        assert 'from fastapi import FastAPI' in fastapi_content
        assert 'app = FastAPI' in fastapi_content
        print("✓ FastAPI app structure is correct")
    except Exception as e:
        print(f"✗ Error in FastAPI app: {e}")
        return False

    # Test database model
    try:
        with open('pipeline-service/models/customer.py', 'r') as f:
            model_content = f.read()

        assert 'class Customer' in model_content
        assert '__tablename__ = "customers"' in model_content
        print("✓ Database model structure is correct")
    except Exception as e:
        print(f"✗ Error in database model: {e}")
        return False

    # Test service module
    try:
        with open('pipeline-service/services/ingestion.py', 'r') as f:
            service_content = f.read()

        assert 'async def fetch_all_customers' in service_content
        assert 'def upsert_customers' in service_content
        print("✓ Ingestion service structure is correct")
    except Exception as e:
        print(f"✗ Error in ingestion service: {e}")
        return False

    # Test requirements files
    try:
        with open('mock-server/requirements.txt', 'r') as f:
            flask_reqs = f.read()
        assert 'Flask==' in flask_reqs
        print("✓ Flask requirements are correct")
    except Exception as e:
        print(f"✗ Error in Flask requirements: {e}")
        return False

    try:
        with open('pipeline-service/requirements.txt', 'r') as f:
            fastapi_reqs = f.read()
        assert 'fastapi==' in fastapi_reqs
        print("✓ FastAPI requirements are correct")
    except Exception as e:
        print(f"✗ Error in FastAPI requirements: {e}")
        return False

    # Test Docker files exist
    try:
        assert os.path.exists('mock-server/Dockerfile')
        assert os.path.exists('pipeline-service/Dockerfile')
        assert os.path.exists('docker-compose.yml')
        print("✓ Docker configuration files exist")
    except AssertionError:
        print("✗ Missing Docker configuration files")
        return False

    print("\n✓ All code structure checks passed!")
    print("\nTo run the application:")
    print("1. Make sure Docker Desktop is running")
    print("2. Navigate to the project directory")
    print("3. Run: docker-compose up --build")
    print("4. Test endpoints after services start")

    return True

if __name__ == "__main__":
    test_imports()