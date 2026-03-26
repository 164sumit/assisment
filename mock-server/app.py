from flask import Flask, jsonify, request
import json
import os
from werkzeug.exceptions import NotFound

app = Flask(__name__)

# Load customer data from JSON file
def load_customers():
    data_file = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    try:
        with open(data_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

# Helper function to paginate data
def paginate(data, page, limit):
    start = (page - 1) * limit
    end = start + limit
    return data[start:end]

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

@app.route('/api/customers', methods=['GET'])
def get_customers():
    try:
        customers = load_customers()

        # Get pagination parameters with validation
        try:
            page = int(request.args.get('page', 1))
            limit = int(request.args.get('limit', 10))
        except ValueError:
            return jsonify({"error": "Invalid page or limit parameters"}), 400

        if page < 1 or limit < 1:
            return jsonify({"error": "Page and limit must be positive integers"}), 400

        # Calculate total pages
        total = len(customers)
        total_pages = (total + limit - 1) // limit

        # Validate page number
        if page > total_pages and total > 0:
            return jsonify({"error": "Page number exceeds total pages"}), 400

        # Apply pagination
        paginated_data = paginate(customers, page, limit)

        return jsonify({
            "data": paginated_data,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages
        })
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500

@app.route('/api/customers/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    try:
        customers = load_customers()

        # Find customer by ID
        customer = next((c for c in customers if c['customer_id'] == customer_id), None)

        if customer is None:
            return jsonify({"error": "Customer not found"}), 404

        return jsonify({"data": customer})
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)