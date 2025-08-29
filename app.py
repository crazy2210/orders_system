
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///orders.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    CORS(app, supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models to register with SQLAlchemy
    from models import User, Sale, Expense  # noqa: F401

    # Register blueprints
    from routes_auth import auth_bp
    from routes_sales import sales_bp
    from routes_expenses import expenses_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(sales_bp, url_prefix='/api/sales')
    app.register_blueprint(expenses_bp, url_prefix='/api/expenses')

    @app.route('/')
    def root():
        return send_from_directory(app.static_folder, 'index.html')

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
