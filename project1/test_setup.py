#!/usr/bin/env python3
"""
Test script to verify MySQL connection and configuration.
Run this before using the main status monitor.
"""

import sys
import os
import mysql.connector
from config import DB_CONFIG, TABLE_NAME, ID_COLUMN, STATUS_COLUMN

def test_mysql_connection():
    """Test MySQL connection and table access."""
    print("Testing MySQL connection...")
    
    try:
        # Test connection
        connection = mysql.connector.connect(**DB_CONFIG)
        print("✅ MySQL connection successful!")
        
        cursor = connection.cursor()
        
        # Test if table exists
        cursor.execute(f"SHOW TABLES LIKE '{TABLE_NAME}'")
        if cursor.fetchone():
            print(f"✅ Table '{TABLE_NAME}' exists!")
        else:
            print(f"❌ Table '{TABLE_NAME}' not found!")
            return False
        
        # Test if columns exist
        cursor.execute(f"DESCRIBE {TABLE_NAME}")
        columns = [row[0] for row in cursor.fetchall()]
        
        if ID_COLUMN in columns:
            print(f"✅ Column '{ID_COLUMN}' exists!")
        else:
            print(f"❌ Column '{ID_COLUMN}' not found!")
            return False
            
        if STATUS_COLUMN in columns:
            print(f"✅ Column '{STATUS_COLUMN}' exists!")
        else:
            print(f"❌ Column '{STATUS_COLUMN}' not found!")
            return False
        
        # Test data access
        cursor.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
        count = cursor.fetchone()[0]
        print(f"✅ Table contains {count} records")
        
        # Test sample data
        cursor.execute(f"SELECT {ID_COLUMN}, {STATUS_COLUMN} FROM {TABLE_NAME} LIMIT 5")
        sample_data = cursor.fetchall()
        print(f"✅ Sample data: {sample_data}")
        
        cursor.close()
        connection.close()
        
        return True
        
    except mysql.connector.Error as e:
        print(f"❌ MySQL connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_config():
    """Test configuration file."""
    print("\nTesting configuration...")
    
    try:
        print(f"Database: {DB_CONFIG['database']}")
        print(f"Host: {DB_CONFIG['host']}")
        print(f"User: {DB_CONFIG['user']}")
        print(f"Table: {TABLE_NAME}")
        print(f"ID Column: {ID_COLUMN}")
        print(f"Status Column: {STATUS_COLUMN}")
        print("✅ Configuration loaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def main():
    """Main test function."""
    print("MySQL Status Monitor - Setup Test")
    print("=" * 40)
    
    # Test configuration
    if not test_config():
        print("\n❌ Configuration test failed!")
        return
    
    # Test MySQL connection
    if not test_mysql_connection():
        print("\n❌ MySQL connection test failed!")
        print("\nPlease check:")
        print("1. MySQL server is running")
        print("2. Database credentials in config.py")
        print("3. Table and column names in config.py")
        print("4. User permissions")
        return
    
    print("\n✅ All tests passed! You can now run the status monitor.")
    print("\nNext steps:")
    print("1. Run: python src/status_monitor.py")
    print("2. For continuous monitoring, edit src/status_monitor.py and uncomment the last line")

if __name__ == "__main__":
    main() 