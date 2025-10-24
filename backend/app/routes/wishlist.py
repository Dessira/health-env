from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app import db
from app.models import User, Event

wishlist_bp = Blueprint('wishlist', __name__)

@wishlist_bp.route('/wishlist', methods=['GET'])
@jwt_required()
def get_wishlist():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    wishlist = []
    for event in user.wishlisted_events:
        event_data = {
            "id": event.id,
            "title": event.title,
            "description": event.description,
            "location": event.location,
            "event_date": event.event_date.isoformat(),
            "is_free": event.is_free,
            "discount_percentage": event.discount_percentage,
            "tags": [{"id": tag.id, "name": tag.name} for tag in event.tags]
        }
        wishlist.append(event_data)
    
    return jsonify({"wishlist": wishlist}), 200

@wishlist_bp.route('/wishlist/<int:event_id>', methods=['POST'])
@jwt_required()
def add_to_wishlist(event_id):
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    event = Event.query.get_or_404(event_id)
    
    if event in user.wishlisted_events:
        return jsonify({"error": "Event already in wishlist"}), 400
    
    user.wishlisted_events.append(event)
    db.session.commit()
    
    return jsonify({"message": "Event added to wishlist successfully"}), 200

@wishlist_bp.route('/wishlist/<int:event_id>', methods=['DELETE'])
@jwt_required()
def remove_from_wishlist(event_id):
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    event = Event.query.get_or_404(event_id)
    
    if event not in user.wishlisted_events:
        return jsonify({"error": "Event not in wishlist"}), 400
    
    user.wishlisted_events.remove(event)
    db.session.commit()
    
    return jsonify({"message": "Event removed from wishlist successfully"}), 200