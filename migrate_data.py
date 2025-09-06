#!/usr/bin/env python3
"""
Data migration script from JSON files to MariaDB
"""
import json
import mariadb
import sys
from datetime import datetime
from pathlib import Path
class DataMigrator:
    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None
    
    def connect(self):
        try:
            self.connection = mariadb.connect(**self.db_config)
            print("Connected to MariaDB successfully")
        except mariadb.Error as e:
            print(f"Error connecting to MariaDB: {e}")
            sys.exit(1)
    
    def migrate_json_to_db(self):
        """Migrate all JSON data to database"""
        data_dir = Path("data")
        
        # Migrate users
        self.migrate_users(data_dir / "users.json")
        
        # Migrate patients
        self.migrate_patients(data_dir / "patients.json")
        
        # Migrate staff
        self.migrate_staff(data_dir / "staff.json")
        
        # Continue with other tables...
    
    def migrate_users(self, file_path):
        if not file_path.exists():
            print(f"File {file_path} not found")
            return
        
        with open(file_path, 'r') as f:
            users = json.load(f)
        
        cursor = self.connection.cursor()
        
        for user in users:
            try:
                cursor.execute("""
                    INSERT INTO users (user_id, username, email, password_hash, salt,
                                     first_name, last_name, role, permissions, is_active,
                                     is_admin, last_login, login_count, created_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user.get('user_id'),
                    user.get('username'),
                    user.get('email'),
                    user.get('password_hash'),
                    user.get('salt'),
                    user.get('first_name'),
                    user.get('last_name'),
                    user.get('role'),
                    json.dumps(user.get('permissions', [])),
                    user.get('is_active', True),
                    user.get('is_admin', False),
                    user.get('last_login'),
                    user.get('login_count', 0),
                    user.get('created_date')
                ))
                
                print(f"Migrated user: {user.get('username')}")
                
            except mariadb.Error as e:
                print(f"Error migrating user {user.get('username')}: {e}")
        
        self.connection.commit()
        cursor.close()
# Usage
if __name__ == "__main__":
    db_config = {
        'user': 'bob',
        'password': 'victory',
        'host': 'localhost',
        'database': 'vrc_management'
    }
    
    migrator = DataMigrator(db_config)
    migrator.connect()
    migrator.migrate_json_to_db()
