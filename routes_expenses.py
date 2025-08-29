
from flask import Blueprint, request, jsonify, session
from datetime import datetime
from app import db
from models import Expense, User
from functools import wraps

expenses_bp = Blueprint('expenses', __name__)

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

@expenses_bp.route('/', methods=['GET'])
@admin_required
def list_expenses():
    q = Expense.query.order_by(Expense.date.desc())
    return jsonify([e.to_dict(include_sensitive=True) for e in q.all()])

@expenses_bp.route('/', methods=['POST'])
@admin_required
def create_expense():
    data = request.get_json() or {}
    required = ['type', 'amount']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing fields'}), 400
    exp = Expense(
        type=data['type'],
        amount=float(data['amount']),
        description=data.get('description'),
        date=datetime.fromisoformat(data['date']) if data.get('date') else datetime.utcnow(),
        created_by=session.get('user_id')
    )
    db.session.add(exp)
    db.session.commit()
    return jsonify(exp.to_dict(include_sensitive=True)), 201

@expenses_bp.route('/summary', methods=['GET'])
@admin_required
def summary():
    expenses = Expense.query.all()
    total = sum(e.amount for e in expenses)
    by_type = {}
    for e in expenses:
        by_type[e.type] = by_type.get(e.type, 0) + e.amount
    return jsonify({'total_expenses': total, 'expenses_by_type': by_type, 'count': len(expenses)})
