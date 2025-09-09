#!/usr/bin/env python3
"""
Sample Python project for testing CodeBase Assistant

This module demonstrates various Python patterns and structures
that the CodeBase Assistant can analyze and understand.
"""

import os
import json
import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Union, Any
from datetime import datetime
import logging


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class User:
    """User data model"""
    id: str
    email: str
    first_name: str
    last_name: str
    created_at: datetime
    is_active: bool = True
    
    def full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }


class DatabaseConnection:
    """Database connection manager"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = None
        self.is_connected = False
    
    def connect(self) -> bool:
        """Connect to database"""
        try:
            # Simulate database connection
            self.connection = {"connected": True}
            self.is_connected = True
            logger.info("Connected to database")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            return False
    
    def disconnect(self) -> None:
        """Disconnect from database"""
        if self.connection:
            self.connection = None
            self.is_connected = False
            logger.info("Disconnected from database")
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """Execute a database query"""
        if not self.is_connected:
            raise ConnectionError("Database not connected")
        
        # Simulate query execution
        logger.info(f"Executing query: {query}")
        return [{"id": 1, "result": "success"}]


class UserRepository(ABC):
    """Abstract base class for user repositories"""
    
    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Find user by ID"""
        pass
    
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        pass
    
    @abstractmethod
    def save(self, user: User) -> bool:
        """Save user to repository"""
        pass
    
    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Delete user from repository"""
        pass


class DatabaseUserRepository(UserRepository):
    """Database implementation of user repository"""
    
    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection
    
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Find user by ID from database"""
        query = "SELECT * FROM users WHERE id = %s"
        results = self.db.execute_query(query, {"id": user_id})
        
        if results:
            user_data = results[0]
            return User(
                id=user_data["id"],
                email=user_data["email"],
                first_name=user_data["first_name"],
                last_name=user_data["last_name"],
                created_at=datetime.fromisoformat(user_data["created_at"]),
                is_active=user_data["is_active"]
            )
        return None
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email from database"""
        query = "SELECT * FROM users WHERE email = %s"
        results = self.db.execute_query(query, {"email": email})
        
        if results:
            user_data = results[0]
            return User(
                id=user_data["id"],
                email=user_data["email"],
                first_name=user_data["first_name"],
                last_name=user_data["last_name"],
                created_at=datetime.fromisoformat(user_data["created_at"]),
                is_active=user_data["is_active"]
            )
        return None
    
    def save(self, user: User) -> bool:
        """Save user to database"""
        query = """
            INSERT INTO users (id, email, first_name, last_name, created_at, is_active)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            email = VALUES(email),
            first_name = VALUES(first_name),
            last_name = VALUES(last_name),
            is_active = VALUES(is_active)
        """
        params = {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "created_at": user.created_at.isoformat(),
            "is_active": user.is_active
        }
        
        try:
            self.db.execute_query(query, params)
            logger.info(f"User {user.id} saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save user {user.id}: {e}")
            return False
    
    def delete(self, user_id: str) -> bool:
        """Delete user from database"""
        query = "DELETE FROM users WHERE id = %s"
        try:
            self.db.execute_query(query, {"id": user_id})
            logger.info(f"User {user_id} deleted successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to delete user {user_id}: {e}")
            return False


class PasswordHasher:
    """Utility class for password hashing"""
    
    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> str:
        """Hash a password with optional salt"""
        if salt is None:
            salt = os.urandom(32).hex()
        
        password_bytes = password.encode('utf-8')
        salt_bytes = salt.encode('utf-8')
        
        hashed = hashlib.pbkdf2_hmac('sha256', password_bytes, salt_bytes, 100000)
        return f"{salt}:{hashed.hex()}"
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        try:
            salt, stored_hash = hashed_password.split(':')
            new_hash = PasswordHasher.hash_password(password, salt)
            _, new_stored_hash = new_hash.split(':')
            return stored_hash == new_stored_hash
        except (ValueError, IndexError):
            return False


class UserService:
    """Service class for user operations"""
    
    def __init__(self, user_repository: UserRepository, password_hasher: PasswordHasher):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
    
    def create_user(self, email: str, password: str, first_name: str, last_name: str) -> Optional[User]:
        """Create a new user"""
        # Validate input
        if not self._is_valid_email(email):
            raise ValueError("Invalid email format")
        
        if not self._is_valid_password(password):
            raise ValueError("Password must be at least 8 characters long")
        
        # Check if user already exists
        existing_user = self.user_repository.find_by_email(email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Create new user
        user_id = self._generate_user_id()
        hashed_password = self.password_hasher.hash_password(password)
        
        user = User(
            id=user_id,
            email=email,
            first_name=first_name,
            last_name=last_name,
            created_at=datetime.now()
        )
        
        # Save to repository
        if self.user_repository.save(user):
            logger.info(f"User {user_id} created successfully")
            return user
        else:
            raise RuntimeError("Failed to save user")
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user"""
        user = self.user_repository.find_by_email(email)
        if not user:
            logger.warning(f"Authentication failed: User not found for email {email}")
            return None
        
        # In a real implementation, you'd verify the password hash
        # For this example, we'll just check if the user exists
        if user.is_active:
            logger.info(f"User {user.id} authenticated successfully")
            return user
        else:
            logger.warning(f"Authentication failed: User {user.id} is inactive")
            return None
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.user_repository.find_by_id(user_id)
    
    def update_user(self, user_id: str, **updates) -> bool:
        """Update user information"""
        user = self.user_repository.find_by_id(user_id)
        if not user:
            return False
        
        # Update allowed fields
        allowed_fields = ['first_name', 'last_name', 'email', 'is_active']
        for field, value in updates.items():
            if field in allowed_fields:
                setattr(user, field, value)
        
        return self.user_repository.save(user)
    
    def delete_user(self, user_id: str) -> bool:
        """Delete a user"""
        return self.user_repository.delete(user_id)
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _is_valid_password(self, password: str) -> bool:
        """Validate password strength"""
        return len(password) >= 8
    
    def _generate_user_id(self) -> str:
        """Generate a unique user ID"""
        import uuid
        return str(uuid.uuid4())


class AuthenticationManager:
    """Manages user authentication and sessions"""
    
    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.active_sessions: Dict[str, str] = {}  # session_id -> user_id
    
    def login(self, email: str, password: str) -> Optional[str]:
        """Login user and return session ID"""
        user = self.user_service.authenticate_user(email, password)
        if user:
            session_id = self._generate_session_id()
            self.active_sessions[session_id] = user.id
            logger.info(f"User {user.id} logged in with session {session_id}")
            return session_id
        return None
    
    def logout(self, session_id: str) -> bool:
        """Logout user by session ID"""
        if session_id in self.active_sessions:
            user_id = self.active_sessions.pop(session_id)
            logger.info(f"User {user_id} logged out from session {session_id}")
            return True
        return False
    
    def get_current_user(self, session_id: str) -> Optional[User]:
        """Get current user from session ID"""
        user_id = self.active_sessions.get(session_id)
        if user_id:
            return self.user_service.get_user_by_id(user_id)
        return None
    
    def is_authenticated(self, session_id: str) -> bool:
        """Check if session is authenticated"""
        return session_id in self.active_sessions
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID"""
        import uuid
        return str(uuid.uuid4())


class Application:
    """Main application class"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.db_connection = None
        self.user_repository = None
        self.password_hasher = None
        self.user_service = None
        self.auth_manager = None
    
    def initialize(self) -> bool:
        """Initialize the application"""
        try:
            # Initialize database connection
            db_config = self.config.get('database', {})
            self.db_connection = DatabaseConnection(db_config.get('connection_string', ''))
            
            if not self.db_connection.connect():
                return False
            
            # Initialize components
            self.user_repository = DatabaseUserRepository(self.db_connection)
            self.password_hasher = PasswordHasher()
            self.user_service = UserService(self.user_repository, self.password_hasher)
            self.auth_manager = AuthenticationManager(self.user_service)
            
            logger.info("Application initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize application: {e}")
            return False
    
    def shutdown(self) -> None:
        """Shutdown the application"""
        try:
            if self.db_connection:
                self.db_connection.disconnect()
            logger.info("Application shutdown complete")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    def create_user(self, email: str, password: str, first_name: str, last_name: str) -> Optional[User]:
        """Create a new user"""
        return self.user_service.create_user(email, password, first_name, last_name)
    
    def login_user(self, email: str, password: str) -> Optional[str]:
        """Login a user"""
        return self.auth_manager.login(email, password)
    
    def logout_user(self, session_id: str) -> bool:
        """Logout a user"""
        return self.auth_manager.logout(session_id)
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.user_service.get_user_by_id(user_id)


def main():
    """Main entry point"""
    # Configuration
    config = {
        'database': {
            'connection_string': 'sqlite:///app.db'
        }
    }
    
    # Initialize application
    app = Application(config)
    if not app.initialize():
        logger.error("Failed to initialize application")
        return 1
    
    try:
        # Example usage
        logger.info("Creating a test user...")
        user = app.create_user(
            email="test@example.com",
            password="securepassword123",
            first_name="John",
            last_name="Doe"
        )
        
        if user:
            logger.info(f"User created: {user.full_name()}")
            
            # Login
            session_id = app.login_user("test@example.com", "securepassword123")
            if session_id:
                logger.info(f"User logged in with session: {session_id}")
                
                # Logout
                app.logout_user(session_id)
                logger.info("User logged out")
        
        return 0
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        return 1
    
    finally:
        app.shutdown()


if __name__ == "__main__":
    exit(main())
