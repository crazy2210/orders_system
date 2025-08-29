
from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

from app import db

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='employee')  # 'admin' or 'employee'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self) -> bool:
        return self.role == 'admin'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }

class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    contact_info = db.Column(db.String(255), nullable=False)
    contact_method = db.Column(db.String(50), nullable=False)  # WhatsApp, Facebook, Instagram
    product_name = db.Column(db.String(100), nullable=False)
    subscription = db.Column(db.String(50), nullable=False)  # 1 Month, 3 Months, etc.
    type = db.Column(db.String(20), nullable=False)  # Private, Member
    selling_price = db.Column(db.Float, nullable=False)
    cost_price = db.Column(db.Float, nullable=False)  # Sensitive data
    customer_email = db.Column(db.String(255), nullable=True)
    expiry_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    def to_dict(self, include_sensitive=False):
        data = {
            'id': self.id,
            'contact_info': self.contact_info,
            'contact_method': self.contact_method,
            'product_name': self.product_name,
            'subscription': self.subscription,
            'type': self.type,
            'customer_email': self.customer_email,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_by': self.created_by,
        }
        if include_sensitive:
            data.update({
                'selling_price': self.selling_price,
                'cost_price': self.cost_price,
                'profit': self.selling_price - self.cost_price
            })
        else:
            data['selling_price'] = self.selling_price
        return data

class Expense(db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(100), nullable=False)  # إعلان, اشتراكات تطبيقات, مصاريف أخرى
    description = db.Column(db.String(255), nullable=True)
    amount = db.Column(db.Float, nullable=False)  # Sensitive data
    date = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    def to_dict(self, include_sensitive=True):
        return {
            'id': self.id,
            'type': self.type,
            'description': self.description,
            'amount': self.amount if include_sensitive else None,
            'date': self.date.isoformat() if self.date else None,
            'created_by': self.created_by
        }
