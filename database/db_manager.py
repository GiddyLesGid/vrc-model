"""
Database manager for desktop application
"""
import mariadb
from typing import List, Optional
from models.user import User
from models.patient import Patient
class DatabaseManager:
    def __init__(self):
        self.config = {
            'user': 'vrc_user',
            'password': 'secure_password',
            'host': 'localhost',
            'database': 'vrc_management'
        }
        self.connection = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mariadb.connect(**self.config)
            return True
        except mariadb.Error as e:
            print(f"Database connection error: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user login"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            cursor.execute("""
                SELECT user_id, username, email, password_hash, salt, first_name,
                       last_name, role, permissions, is_active, is_admin
                FROM users 
                WHERE username = ? AND is_active = TRUE
            """, (username,))
            
            result = cursor.fetchone()
            
            if result:
                user = User(
                    user_id=result[0],
                    username=result[1],
                    email=result[2],
                    password_hash=result[3],
                    salt=result[4],
                    first_name=result[5],
                    last_name=result[6],
                    role=result[7],
                    permissions=json.loads(result[8]) if result[8] else [],
                    is_active=result[9],
                    is_admin=result[10]
                )
                
                if user.verify_password(password):
                    # Update login info
                    cursor.execute("""
                        UPDATE users 
                        SET last_login = NOW(), login_count = login_count + 1
                        WHERE user_id = ?
                    """, (user.user_id,))
                    self.connection.commit()
                    
                    return user
            
            return None
            
        except mariadb.Error as e:
            print(f"Authentication error: {e}")
            return None
        finally:
            cursor.close()
    
    def get_all_patients(self) -> List[Patient]:
        """Get all patients from database"""
        # Implementation here
        pass
