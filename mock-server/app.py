import os
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load data on startup
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

CUSTOMERS = load_data()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    start = (page - 1) * limit
    end = start + limit

    paginated = CUSTOMERS[start:end]

    return jsonify({
        "data": paginated,
        "total": len(CUSTOMERS),
        "page": page,
        "limit": limit
    })

@app.route('/api/customers/<string:customer_id>', methods=['GET'])
def get_customer(customer_id):
    customer = next((c for c in CUSTOMERS if c['customer_id'] == customer_id), None)
    if customer is None:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
