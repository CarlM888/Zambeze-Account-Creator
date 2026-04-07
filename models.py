from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Account(db.Model):
    __tablename__ = 'accounts'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='pending')  # pending, creating, successful, failed
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'), nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    
    batch = db.relationship('Batch', backref='accounts')
    activity_logs = db.relationship('ActivityLog', backref='account', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Account {self.email}>'
    
    def to_dict(self):
        """Convert account to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'batch_id': self.batch_id,
            'error_message': self.error_message
        }


class Batch(db.Model):
    __tablename__ = 'batch'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    total = db.Column(db.Integer, nullable=False, default=0)
    successful = db.Column(db.Integer, nullable=False, default=0)
    failed = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(50), nullable=False, default='pending')  # pending, processing, completed
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Batch {self.id}>'
    
    def to_dict(self):
        """Convert batch to dictionary"""
        return {
            'id': self.id,
            'total': self.total,
            'successful': self.successful,
            'failed': self.failed,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def update_stats(self):
        """Update batch statistics from accounts"""
        accounts = Account.query.filter_by(batch_id=self.id).all()
        self.total = len(accounts)
        self.successful = sum(1 for acc in accounts if acc.status == 'successful')
        self.failed = sum(1 for acc in accounts if acc.status == 'failed')
        
        # Update batch status
        if self.total > 0:
            if self.successful + self.failed == self.total:
                self.status = 'completed'
            elif self.failed > 0 or self.successful > 0:
                self.status = 'processing'
        
        self.updated_at = datetime.utcnow()
        db.session.commit()


class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<ActivityLog {self.id}>'
    
    def to_dict(self):
        """Convert log to dictionary"""
        return {
            'id': self.id,
            'account_id': self.account_id,
            'action': self.action,
            'status': self.status,
            'message': self.message,
            'timestamp': self.timestamp.isoformat()
        }
