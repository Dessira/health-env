from app import db
from datetime import datetime

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    
    # Relationships
    replies = db.relationship('Reply', backref='review', lazy=True, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Review {self.id}: {self.rating}/5>'
    
    def to_dict(self):
        """Convert review to dictionary for API responses"""
        return {
            'id': self.id,
            'content': self.content,
            'rating': self.rating,
            'created_at': self.created_at.isoformat(),
            'user_id': self.user_id,
            'event_id': self.event_id,
            'replies': [reply.to_dict() for reply in self.replies]
        }
    