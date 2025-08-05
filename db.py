from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance without an app.
# The app will be passed later using init_app().
db = SQLAlchemy()