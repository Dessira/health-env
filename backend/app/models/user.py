from app import db
from datetime import datetime
from app.models.associations import user_wishlists

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    events = db.relationship('Event', backref='creator', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    replies = db.relationship('Reply', backref='user', lazy=True)
    wishlisted_events = db.relationship('Event', secondary=user_wishlists, 
                                       backref=db.backref('wishlisted_by', lazy='dynamic'))
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self, include_email=False):
        """Convert user to dictionary for API responses"""
        data = {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.isoformat()
        }
        if include_email:
            data['email'] = self.email
        return data