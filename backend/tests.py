import unittest
import json
from app import create_app, db
from app.models import User, Event, Tag, Review, Reply
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

class HospitalEventsAPITestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.client = self.app.test_client()
        
        # Create test users
        user1 = User(
            username='testuser',
            email='test@example.com',
            password_hash=generate_password_hash('password123'),
            is_creator=False
        )
        
        creator1 = User(
            username='testcreator',
            email='creator@example.com',
            password_hash=generate_password_hash('password123'),
            is_creator=True
        )
        
        # Create test tags
        tag1 = Tag(name='eye')
        tag2 = Tag(name='cancer')
        
        db.session.add(user1)
        db.session.add(creator1)
        db.session.add(tag1)
        db.session.add(tag2)
        db.session.commit()
        
        # Create test event
        event1 = Event(
            title='Free Eye Checkup',
            description='Free eye checkup for all ages',
            location='City Hospital',
            event_date=datetime.utcnow() + timedelta(days=7),
            is_free=True,
            discount_percentage=0,
            creator_id=2  # Will be assigned to creator1
        )
        
        # Add tags to event
        event1.tags.append(tag1)
        db.session.add(event1)
        db.session.commit()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def get_auth_token(self, email, password):
        response = self.client.post(
            '/api/login',
            data=json.dumps({'email': email, 'password': password}),
            content_type='application/json'
        )
        return json.loads(response.data)['access_token']
    
    def test_register_user(self):
        response = self.client.post(
            '/api/register',
            data=json.dumps({
                'username': 'newuser',
                'email': 'new@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn('User registered successfully', response.data.decode())
    
    def test_login_user(self):
        response = self.client.post(
            '/api/login',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('access_token', response.data.decode())
    
    def test_get_events(self):
        response = self.client.get('/api/events')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('events', data)
        self.assertEqual(len(data['events']), 1)
    
    def test_create_event(self):
        token = self.get_auth_token('creator@example.com', 'password123')
        response = self.client.post(
            '/api/events',
            data=json.dumps({
                'title': 'Cancer Awareness Seminar',
                'description': 'Learn about cancer prevention',
                'location': 'Medical Center',
                'event_date': (datetime.utcnow() + timedelta(days=14)).isoformat(),
                'is_free': True,
                'tags': [2]  # cancer tag
            }),
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn('Event created successfully', response.data.decode())
    
    def test_add_to_wishlist(self):
        token = self.get_auth_token('test@example.com', 'password123')
        response = self.client.post(
            '/api/wishlist/1',
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('Event added to wishlist successfully', response.data.decode())
    
    def test_create_review(self):
        token = self.get_auth_token('test@example.com', 'password123')
        response = self.client.post(
            '/api/events/1/reviews',
            data=json.dumps({
                'content': 'Great event, very informative',
                'rating': 5
            }),
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn('Review created successfully', response.data.decode())
    
    def test_create_reply(self):
        # First create a review
        user_token = self.get_auth_token('test@example.com', 'password123')
        self.client.post(
            '/api/events/1/reviews',
            data=json.dumps({
                'content': 'Great event, very informative',
                'rating': 5
            }),
            headers={'Authorization': f'Bearer {user_token}'},
            content_type='application/json'
        )
        
        # Then test creator replying to the review
        creator_token = self.get_auth_token('creator@example.com', 'password123')
        response = self.client.post(
            '/api/reviews/1/replies',
            data=json.dumps({
                'content': 'Thank you for your feedback!'
            }),
            headers={'Authorization': f'Bearer {creator_token}'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn('Reply created successfully', response.data.decode())

if __name__ == '__main__':
    unittest.main()