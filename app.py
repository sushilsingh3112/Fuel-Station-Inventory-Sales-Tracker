    # fuel_station/app.py
from flask import Flask
import os
from config import Config
from db import db
from models.models import FuelType, Transaction # Import models so db.create_all() knows about them
from routes.fuel import fuel_bp
from routes.sales import sales_bp
    # from routes.inventory import inventory_bp # Uncomment if inventory_bp has routes

    # Import Flask-Migrate
from flask_migrate import Migrate

    # Initialize Flask application
app = Flask(__name__)

    # Load configuration from config.py
app.config.from_object(Config)

    # Initialize SQLAlchemy with the Flask app
db.init_app(app)

    # Initialize Flask-Migrate
migrate = Migrate(app, db) # Pass app and db instances

    # Register blueprints for different API routes
app.register_blueprint(fuel_bp, url_prefix='/api')
app.register_blueprint(sales_bp, url_prefix='/api')
    # app.register_blueprint(inventory_bp, url_prefix='/api') # Uncomment if inventory_bp has routes

    # --- Application Startup ---
if __name__ == '__main__':
        # For development, db.create_all() is fine.
        # In production, you'd rely on Flask-Migrate commands (flask db upgrade)
        # to apply migrations.
        with app.app_context():
            db.create_all() # Creates tables if they don't exist
        app.run(debug=True)

    