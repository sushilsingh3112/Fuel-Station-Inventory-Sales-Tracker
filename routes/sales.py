from flask import Blueprint, request, jsonify
from db import db
from models.models import FuelType, Transaction # Import FuelType and Transaction models
from decimal import Decimal, InvalidOperation
import datetime

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/transactions', methods=['POST'])
def record_transaction():
    data = request.get_json()
    if not data:
        return jsonify({"message": "Request body must be JSON"}), 400
    if not all(k in data for k in ('fuel_type_id', 'quantity')):
        return jsonify({"message": "Missing 'fuel_type_id' or 'quantity' in request"}), 400

    fuel_type = db.session.get(FuelType, data['fuel_type_id'])
    if not fuel_type:
        return jsonify({"message": "Fuel type not found"}), 404 # Return 404 Not Found

    try:
        quantity = Decimal(str(data['quantity']))
    except InvalidOperation:
        return jsonify({"message": "Invalid format for 'quantity'. Must be numeric."}), 400

    if quantity <= 0:
        return jsonify({"message": "Quantity sold must be positive."}), 400

    # Constraint: Sales cannot proceed if available stock is insufficient.
    if fuel_type.current_inventory < quantity:
        return jsonify({"message": "Insufficient inventory for this fuel type."}), 400 # Return 400 Bad Request

    # Constraint: Sale amount = litres sold × price at the time of sale.
    total_price = quantity * fuel_type.price
    fuel_type.current_inventory -= quantity

    new_transaction = Transaction(
        fuel_type_id=fuel_type.id,
        quantity=quantity,
        total_price=total_price
    )

    try:
        db.session.add(new_transaction)
        db.session.commit() # Inventory updates must reflect immediately.
        return jsonify(new_transaction.to_dict()), 201 # Return 201 Created
    except Exception as e:
        db.session.rollback() # Rollback in case of error
        return jsonify({"message": f"Error recording transaction: {str(e)}"}), 500 # Internal Server Error

@sales_bp.route('/transactions', methods=['GET'])
def get_transactions():
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    query = Transaction.query.order_by(Transaction.timestamp.desc())

    if start_date_str:
        try:
            # Parse start_date as a date object (beginning of the day)
            start_date = datetime.datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.timestamp >= start_date)
        except ValueError:
            return jsonify({"message": "Invalid 'start_date' format. Use YYYY-MM-DD."}), 400

    if end_date_str:
        try:
            # Parse end_date as a date object and add one day to include the entire end day
            end_date = datetime.datetime.strptime(end_date_str, '%Y-%m-%d').date() + datetime.timedelta(days=1)
            query = query.filter(Transaction.timestamp < end_date)
        except ValueError:
            return jsonify({"message": "Invalid 'end_date' format. Use YYYY-MM-DD."}), 400

    transactions = query.all()
    return jsonify([t.to_dict() for t in transactions]), 200 # Return 200 OK

@sales_bp.route('/transactions/<int:id>', methods=['GET'])
def get_transaction(id):
    transaction = db.session.get(Transaction, id)
    if not transaction:
        return jsonify({"message": "Transaction not found"}), 404 # Return 404 Not Found
    return jsonify(transaction.to_dict()), 200 # Return 200 OK

@sales_bp.route('/transactions/revenue', methods=['GET'])
def get_total_revenue():
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    query = db.session.query(db.func.sum(Transaction.total_price))

    if start_date_str:
        try:
            start_date = datetime.datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.timestamp >= start_date)
        except ValueError:
            return jsonify({"message": "Invalid 'start_date' format. Use YYYY-MM-DD"}), 400

    if end_date_str:
        try:
            end_date = datetime.datetime.strptime(end_date_str, '%Y-%m-%d').date() + datetime.timedelta(days=1)
            query = query.filter(Transaction.timestamp < end_date)
        except ValueError:
            return jsonify({"message": "Invalid 'end_date' format. Use YYYY-MM-DD"}), 400

    total_revenue = query.scalar()
    if total_revenue is None:
        total_revenue = Decimal('0.00') # Ensure it's a Decimal, even if no sales

    return jsonify({"total_revenue": float(total_revenue)}), 200 # Return 200 OK