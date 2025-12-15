# models/user.py
import hashlib
import json
import os
from config import Config

class User:
    """User model for authentication and profile management"""
    
    def __init__(self, phone, name, pin_hash, language, village, aadhaar_last4, 
                 services_enrolled, can_file_grievances=True, registered_date=None):
        self.phone = phone
        self.name = name
        self.pin_hash = pin_hash
        self.language = language
        self.village = village
        self.aadhaar_last4 = aadhaar_last4
        self.services_enrolled = services_enrolled
        self.can_file_grievances = can_file_grievances
        self.registered_date = registered_date
    
    @staticmethod
    def hash_pin(pin):
        """Hash PIN using SHA-256"""
        return hashlib.sha256(pin.encode()).hexdigest()
    
    def verify_pin(self, pin):
        """Verify if provided PIN matches stored hash"""
        return self.pin_hash == User.hash_pin(pin)
    
    def is_enrolled_in(self, service):
        """Check if user is enrolled in a specific service"""
        return service in self.services_enrolled
    
    @staticmethod
    def load_users():
        """Load all users from JSON file"""
        users_file = os.path.join(Config.DATA_DIR, 'users.json')
        
        try:
            with open(users_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                users = {}
                
                for phone, user_data in data.get('users', {}).items():
                    users[phone] = User(
                        phone=phone,
                        name=user_data['name'],
                        pin_hash=user_data['pin_hash'],
                        language=user_data.get('language', 'hi'),
                        village=user_data.get('village', ''),
                        aadhaar_last4=user_data.get('aadhaar_last4', ''),
                        services_enrolled=user_data.get('services_enrolled', []),
                        can_file_grievances=user_data.get('can_file_grievances', True),
                        registered_date=user_data.get('registered_date', '')
                    )
                
                return users
        except FileNotFoundError:
            print(f"Error: {users_file} not found")
            return {}
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON in {users_file}")
            return {}
    
    @staticmethod
    def authenticate(phone, pin):
        """Authenticate user with phone number and PIN"""
        users = User.load_users()
        user = users.get(phone)
        
        if user and user.verify_pin(pin):
            return user
        return None
    
    @staticmethod
    def get_user_by_phone(phone):
        """Get user by phone number"""
        users = User.load_users()
        return users.get(phone)
    
    def to_dict(self):
        """Convert user object to dictionary"""
        return {
            'phone': self.phone,
            'name': self.name,
            'language': self.language,
            'village': self.village,
            'aadhaar_last4': self.aadhaar_last4,
            'services_enrolled': self.services_enrolled,
            'can_file_grievances': self.can_file_grievances,
            'registered_date': self.registered_date
        }
    
    def __repr__(self):
        return f"<User {self.name} ({self.phone})>"