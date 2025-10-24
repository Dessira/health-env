from app import db
from datetime import datetime
from app.models.associations import event_tags

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    event_date = db.Column(db.DateTime, nullable=False)
    is_free = db.Column(db.Boolean, default=False)
    discount_percentage = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    tags = db.relationship('Tag', secondary=event_tags, 
                          backref=db.backref('events', lazy='dynamic'))
    reviews = db.relationship('Review', backref='event', lazy=True, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Event {self.title}>'
    
    def to_dict(self, include_reviews=False):
        """Convert event to dictionary for API responses"""
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'location': self.location,
            'event_date': self.event_date.isoformat(),
            'is_free': self.is_free,
            'discount_percentage': self.discount_percentage,
            'created_at': self.created_at.isoformat(),
            'creator_id': self.creator_id,
            'tags': [tag.to_dict() for tag in self.tags]
        }
        
        if include_reviews:
            data['reviews'] = [review.to_dict() for review in self.reviews]
            
        return data