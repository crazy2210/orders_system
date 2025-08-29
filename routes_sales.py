
from flask import Blueprint, request, jsonify, session
from datetime import datetime, timedelta
from app import db
from models import Sale, User
from functools import wraps

sales_bp = Blueprint('sales', __name__)

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin():
            return jsonify({'error': 'Admin privileges required'}), 403
        return f(*args, **kwargs)
    return wrapper

def calculate_expiry_date(subscription: str):
    mapping = {
        '1m': 30,
        '3m': 90,
        '6m': 180,
        '12m': 365,
        '1 month': 30,
        '3 months': 90,
        '6 months': 180,
        '12 months': 365
    }
    days = mapping.get(subscription.lower(), 30)
    return datetime.utcnow() + timedelta(days=days)

@sales_bp.route('/', methods=['GET'])
@login_required
def list_sales():
    user = User.query.get(session['user_id'])
    include_sensitive = user.is_admin()
    q = Sale.query.order_by(Sale.created_at.desc())
    sales = [s.to_dict(include_sensitive=include_sensitive) for s in q.all()]
    return jsonify(sales)

@sales_bp.route('/', methods=['POST'])
@login_required
def create_sale():
    user = User.query.get(session['user_id'])
    data = request.get_json() or {}
    required = ['contact_info', 'contact_method', 'product_name', 'subscription', 'type', 'selling_price', 'cost_price']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing fields'}), 400
    sale = Sale(
        contact_info=data['contact_info'],
        contact_method=data['contact_method'],
        product_name=data['product_name'],
        subscription=data['subscription'],
        type=data['type'],
        selling_price=float(data['selling_price']),
        cost_price=float(data['cost_price']),
        customer_email=data.get('customer_email'),
        expiry_date=calculate_expiry_date(data['subscription']),
        created_by=user.id
    )
    db.session.add(sale)
    db.session.commit()
    return jsonify(sale.to_dict(include_sensitive=user.is_admin())), 201

@sales_bp.route('/<int:sale_id>', methods=['PUT', 'PATCH'])
@login_required
def update_sale(sale_id):
    user = User.query.get(session['user_id'])
    sale = Sale.query.get_or_404(sale_id)
    data = request.get_json() or {}

    # Always safe fields
    for field in ['contact_info', 'contact_method', 'product_name', 'subscription', 'type', 'customer_email']:
        if field in data:
            setattr(sale, field, data[field])
            if field == 'subscription':
                sale.expiry_date = calculate_expiry_date(data['subscription'])

    # Sensitive fields only for admin
    if user.is_admin():
        if 'selling_price' in data:
            sale.selling_price = float(data['selling_price'])
        if 'cost_price' in data:
            sale.cost_price = float(data['cost_price'])

    db.session.commit()
    return jsonify(sale.to_dict(include_sensitive=user.is_admin()))

@sales_bp.route('/<int:sale_id>', methods=['DELETE'])
@admin_required
def delete_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    db.session.delete(sale)
    db.session.commit()
    return jsonify({'message': 'Sale deleted'})
