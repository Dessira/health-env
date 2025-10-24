from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app import db
from app.models import Event, User, Tag
from app.models.associations import event_tags
from app.schemas import event_schema

events_bp = Blueprint('events', __name__)

@events_bp.route('/events', methods=['GET'])
def get_events():
    # Get query parameters for filtering
    tag_id = request.args.get('tag_id', type=int)
    is_free = request.args.get('is_free', type=bool)
    
    query = Event.query
    
    # Apply filters if provided
    if tag_id:
        query = query.join(event_tags).filter(event_tags.c.tag_id == tag_id)
    
    if is_free is not None:
        query = query.filter(Event.is_free == is_free)
    
    events = query.all()
    
    result = []
    for event in events:
        event_data = {
            "id": event.id,
            "title": event.title,
            "description": event.description,
            "location": event.location,
            "event_date": event.event_date.isoformat(),
            "is_free": event.is_free,
            "discount_percentage": event.discount_percentage,
            "created_at": event.created_at.isoformat(),
            "creator": {
                "id": event.creator.id,
                "username": event.creator.username
            },
            "tags": [{"id": tag.id, "name": tag.name} for tag in event.tags],
            "review_count": len(event.reviews)
        }
        result.append(event_data)
    
    return jsonify({"events": result}), 200

@events_bp.route('/events/<int:event_id>', methods=['GET'])
def get_event(event_id):
    event = Event.query.get_or_404(event_id)
    
    reviews = []
    for review in event.reviews:
        review_data = {
            "id": review.id,
            "content": review.content,
            "rating": review.rating,
            "created_at": review.created_at.isoformat(),
            "user": {
                "id": review.user.id,
                "username": review.user.username
            },
            "replies": [{
                "id": reply.id,
                "content": reply.content,
                "created_at": reply.created_at.isoformat(),
                "user": {
                    "id": reply.user.id,
                    "username": reply.user.username
                }
            } for reply in review.replies]
        }
        reviews.append(review_data)
    
    event_data = {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "location": event.location,
        "event_date": event.event_date.isoformat(),
        "is_free": event.is_free,
        "discount_percentage": event.discount_percentage,
        "created_at": event.created_at.isoformat(),
        "creator": {
            "id": event.creator.id,
            "username": event.creator.username
        },
        "tags": [{"id": tag.id, "name": tag.name} for tag in event.tags],
        "reviews": reviews
    }
    
    return jsonify({"event": event_data}), 200

@events_bp.route('/events', methods=['POST'])
@jwt_required()
def create_event():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or not user.is_creator:
        return jsonify({"error": "Only creators can create events"}), 403
    
    try:
        data = event_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    new_event = Event(
        title=data['title'],
        description=data['description'],
        location=data['location'],
        event_date=data['event_date'],
        is_free=data.get('is_free', False),
        discount_percentage=data.get('discount_percentage', 0),
        creator_id=user_id
    )
    
    # Add tags if provided
    if 'tags' in data:
        for tag_id in data['tags']:
            tag = Tag.query.get(tag_id)
            if tag:
                new_event.tags.append(tag)
    
    db.session.add(new_event)
    db.session.commit()
    
    return jsonify({
        "message": "Event created successfully",
        "event": {
            "id": new_event.id,
            "title": new_event.title,
            "description": new_event.description,
            "location": new_event.location,
            "event_date": new_event.event_date.isoformat(),
            "is_free": new_event.is_free,
            "discount_percentage": new_event.discount_percentage,
            "tags": [{"id": tag.id, "name": tag.name} for tag in new_event.tags]
        }
    }), 201

@events_bp.route('/events/<int:event_id>', methods=['PUT'])
@jwt_required()
def update_event(event_id):
    user_id = get_jwt_identity()
    event = Event.query.get_or_404(event_id)
    
    if event.creator_id != user_id:
        return jsonify({"error": "You can only update your own events"}), 403
    
    try:
        data = event_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    event.title = data['title']
    event.description = data['description']
    event.location = data['location']
    event.event_date = data['event_date']
    event.is_free = data.get('is_free', event.is_free)
    event.discount_percentage = data.get('discount_percentage', event.discount_percentage)
    
    # Update tags if provided
    if 'tags' in data:
        event.tags = []
        for tag_id in data['tags']:
            tag = Tag.query.get(tag_id)
            if tag:
                event.tags.append(tag)
    
    db.session.commit()
    
    return jsonify({
        "message": "Event updated successfully",
        "event": {
            "id": event.id,
            "title": event.title,
            "description": event.description,
            "location": event.location,
            "event_date": event.event_date.isoformat(),
            "is_free": event.is_free,
            "discount_percentage": event.discount_percentage,
            "tags": [{"id": tag.id, "name": tag.name} for tag in event.tags]
        }
    }), 200

@events_bp.route('/events/<int:event_id>', methods=['DELETE'])
@jwt_required()
def delete_event(event_id):
    user_id = get_jwt_identity()
    event = Event.query.get_or_404(event_id)
    
    if event.creator_id != user_id:
        return jsonify({"error": "You can only delete your own events"}), 403
    
    db.session.delete(event)
    db.session.commit()
    
    return jsonify({"message": "Event deleted successfully"}), 200