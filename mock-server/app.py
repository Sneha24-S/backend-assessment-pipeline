from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Load customer data from JSON file
def load_customers():
    """Load customer data from the JSON file"""
    json_path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    with open(json_path, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Flask Mock Server"
    }), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get paginated list of customers"""
    try:
        # Load customers from JSON
        customers = load_customers()
        
        # Get pagination parameters from query string
        page = request.args.get('page', default=1, type=int)
        limit = request.args.get('limit', default=10, type=int)
        
        # Validate pagination parameters
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        if limit > 100:
            limit = 100
        
        # Calculate pagination
        total = len(customers)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        
        # Get paginated data
        paginated_customers = customers[start_idx:end_idx]
        
        # Return response
        return jsonify({
            "data": paginated_customers,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Failed to retrieve customers",
            "message": str(e)
        }), 500

@app.route('/api/customers/<string:customer_id>', methods=['GET'])
def get_customer_by_id(customer_id):
    """Get a single customer by ID"""
    try:
        # Load customers from JSON
        customers = load_customers()
        
        # Find customer with matching ID
        customer = next((c for c in customers if c['customer_id'] == customer_id), None)
        
        if customer is None:
            return jsonify({
                "error": "Customer not found",
                "customer_id": customer_id
            }), 404
        
        return jsonify({
            "data": customer
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Failed to retrieve customer",
            "message": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": "Endpoint not found"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "error": "Internal server error"
    }), 500

if __name__ == '__main__':
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
