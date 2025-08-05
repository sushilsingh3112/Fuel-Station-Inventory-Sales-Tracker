from flask import Blueprint, request, jsonify
from db import db
from models.models import FuelType
from decimal import Decimal, InvalidOperation

fuel_bp = Blueprint('fuel', __name__)

@fuel_bp.route('/fuel_types', methods=['POST'])
def add_fuel_type():
    data = request.get_json()
    if not data:
        return jsonify({"message": "Request body must be JSON"}), 400
    if not all(k in data for k in ('name', 'price', 'initial_inventory')):
        return jsonify({"message": "Missing 'name', 'price', or 'initial_inventory' in request"}), 400
    try:
        price = Decimal(str(data['price']))
        initial_inventory = Decimal(str(data['initial_inventory']))
    except InvalidOperation:
        return jsonify({"message": "Invalid format for 'price' or 'initial_inventory'. Must be numeric."}), 400
    if price < 0:
        return jsonify({"message": "Fuel price cannot be negative."}), 400
    if initial_inventory < 0:
        return jsonify({"message": "Initial inventory cannot be negative."}), 400

    new_fuel = FuelType(name=data['name'], price=price, current_inventory=initial_inventory)
    try:
        db.session.add(new_fuel)
        db.session.commit() # Inventory updates must reflect immediately.
        return jsonify(new_fuel.to_dict()), 201 # Return 201 Created on success
    except Exception as e:
        db.session.rollback() # Rollback in case of error
        # Handle unique constraint violation for fuel name
        if "duplicate key value violates unique constraint" in str(e):
            return jsonify({"message": f"Fuel type '{data['name']}' already exists."}), 409 # Conflict
        return jsonify({"message": f"Error adding fuel type: {str(e)}"}), 500 # Internal Server Error
    
@fuel_bp.route('/fuel_types', methods=['GET'])
def get_fuel_types():
    """
    Retrieves a list of all fuel types with their current prices and inventory.
    Returns 200 on success.
    """
    fuel_types = FuelType.query.all()
    return jsonify([ft.to_dict() for ft in fuel_types]), 200 # Return 200 OK

@fuel_bp.route('/fuel_types/<int:id>', methods=['GET'])
def get_fuel_type(id):
    """
    Retrieves a specific fuel type by its ID.
    Returns 200 on success, 404 if not found.
    """
    fuel_type = db.session.get(FuelType, id) # Use db.session.get for primary key lookup
    if not fuel_type:
        return jsonify({"message": "Fuel type not found"}), 404 # Return 404 Not Found
    return jsonify(fuel_type.to_dict()), 200 # Return 200 OK

@fuel_bp.route('/fuel_types/<int:id>', methods=['PUT'])
def update_fuel_type(id):
    fuel_id = request.view_args['id']
    fuel_type = db.session.get(FuelType, fuel_id)
    if not fuel_type:
        return jsonify({"message": "Fuel type not found"}), 404 # Return 404 Not Found

    data = request.get_json()
    if not data:
        return jsonify({"message": "No data provided for update"}), 400
    try:
        if 'price' in data:
            new_price = Decimal(str(data['price']))
            # Constraint: Fuel price must always be greater than or equal to 0.
            if new_price < 0:
                return jsonify({"message": "Price cannot be negative."}), 400
            fuel_type.price = new_price

        if 'add_inventory' in data:
            add_inventory = Decimal(str(data['add_inventory']))
            if add_inventory < 0:
                return jsonify({"message": "Inventory to add cannot be negative."}), 400
            fuel_type.current_inventory += add_inventory # Refill stock

        db.session.commit() # Inventory updates must reflect immediately.
        return jsonify(fuel_type.to_dict()), 200 # Return 200 OK
    except InvalidOperation:
        return jsonify({"message": "Invalid format for 'price' or 'add_inventory'. Must be numeric."}), 400
    except Exception as e:
        db.session.rollback() # Rollback in case of error
        return jsonify({"message": f"Error updating fuel type: {str(e)}"}), 500 # Internal Server Error

@fuel_bp.route('/fuel_types/<int:id>', methods=['DELETE'])
def delete_fuel_type(id):
    """
    Deletes a fuel type by its ID.
    Returns 200 on success, 404 if not found, 500 on internal error.
    Note: Consider adding logic to prevent deletion if there are associated transactions.
    """
    fuel_type = db.session.get(FuelType, id)
    if not fuel_type:
        return jsonify({"message": "Fuel type not found"}), 404 # Return 404 Not Found

    try:
        db.session.delete(fuel_type)
        db.session.commit() # Inventory updates must reflect immediately.
        return jsonify({"message": "Fuel type deleted successfully"}), 200 # Return 200 OK
    except Exception as e:
        db.session.rollback() # Rollback in case of error
        # Handle potential foreign key constraint if transactions exist for this fuel type
        if "violates foreign key constraint" in str(e):
            return jsonify({"message": "Cannot delete fuel type as it has associated transactions."}), 409 # Conflict
        return jsonify({"message": f"Error deleting fuel type: {str(e)}"}), 500 # Internal Server Error







    