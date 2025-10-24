import os
import sqlite3
from werkzeug.security import generate_password_hash

# Get the directory of this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'hospital_events.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'schema.sql')

def init_db():
    """Initialize the database with schema and initial data"""
    # Create a new database if it doesn't exist
    conn = sqlite3.connect(DB_PATH)
    
    # Read schema file
    with open(SCHEMA_PATH, 'r') as f:
        schema = f.read()
    
    # Execute schema
    conn.executescript(schema)
    
    # Check if we need to create an admin user
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user WHERE is_creator = 1")
    admin_count = cursor.fetchone()[0]
    
    if admin_count == 0:
        # Create an admin user
        hashed_password = generate_password_hash('admin123')
        cursor.execute(
            "INSERT INTO user (username, email, password_hash, is_creator) VALUES (?, ?, ?, ?)",
            ('admin', 'admin@example.com', hashed_password, True)
        )
        print("Created admin user:")
        print("  Username: admin")
        print("  Email: admin@example.com")
        print("  Password: admin123")
    
    # Add initial tags if they don't exist
    initial_tags = [
        'eye', 'cancer', 'heart', 'dental', 'pediatric', 
        'mental health', 'diabetes', 'nutrition', 
        'physical therapy', 'vaccination'
    ]
    
    for tag in initial_tags:
        cursor.execute("INSERT OR IGNORE INTO tag (name) VALUES (?)", (tag,))
    
    conn.commit()
    conn.close()
    
    print(f"Database initialized at {DB_PATH}")
    print(f"Initial tags added: {', '.join(initial_tags)}")

if __name__ == '__main__':
    init_db()