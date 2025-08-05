from db import db
from decimal import Decimal 

class FuelType(db.Model):
    __tablename__ = 'fuel_types'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False) # Price per unit (e.g., per liter)
    current_inventory = db.Column(db.Numeric(10, 2), nullable=False, default=Decimal('0.00')) # Current stock level

    def to_dict(self):
        """Converts a FuelType object to a dictionary for JSON serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'price': float(self.price), # Convert Decimal to float for JSON
            'current_inventory': float(self.current_inventory) # Convert Decimal to float for JSON
        }
    
class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.Integer, primary_key=True)
    fuel_type_id = db.Column(db.Integer, db.ForeignKey('fuel_types.id'), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False) # Quantity sold
    total_price = db.Column(db.Numeric(10, 2), nullable=False) # Total revenue for this transaction
    timestamp = db.Column(db.TIMESTAMP(timezone=True), default=db.func.current_timestamp()) # Timestamp of the sale

    # Establish a relationship with FuelType for easy lookup
    fuel_type = db.relationship('FuelType', backref=db.backref('transactions', lazy=True))

    def to_dict(self):
        """Converts a Transaction object to a dictionary for JSON serialization."""
        return {
            'id': self.id,
            'fuel_type_id': self.fuel_type_id,
            'quantity': float(self.quantity), # Convert Decimal to float for JSON
            'total_price': float(self.total_price), # Convert Decimal to float for JSON
            'timestamp': self.timestamp.isoformat() # Format timestamp as ISO 8601 string
        }
        