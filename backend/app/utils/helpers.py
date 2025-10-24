from flask import jsonify
from werkzeug.security import generate_password_hash
from app import db
from app.models import User, Tag

def create_admin_user(username, email, password):
    """
    Create an admin user with creator privileges
    """
    if User.query.filter_by(username=username).first():
        return False, "Username already exists"
    
    if User.query.filter_by(email=email).first():
        return False, "Email already exists"
    
    hashed_password = generate_password_hash(password)
    admin_user = User(
        username=username,
        email=email,
        password_hash=hashed_password,
        is_creator=True
    )
    
    db.session.add(admin_user)
    db.session.commit()
    
    return True, "Admin user created successfully"

def initialize_tags(tag_names):
    """
    Initialize the database with a set of predefined tags
    """
    created_tags = []
    for name in tag_names:
        if not Tag.query.filter_by(name=name).first():
            tag = Tag(name=name)
            db.session.add(tag)
            created_tags.append(name)
    
    if created_tags:
        db.session.commit()
        return True, f"Created tags: {', '.join(created_tags)}"
    else:
        return False, "No new tags created"