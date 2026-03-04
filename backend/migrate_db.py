"""
Database Migration Script
Add latitude/longitude columns to social_posts table
"""

import sqlite3
import os

DB_PATH = "north_thai_monitor.db"

def migrate():
    if not os.path.exists(DB_PATH):
        print("Database file not found. It will be created automatically.")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if columns exist
    cursor.execute("PRAGMA table_info(social_posts)")
    columns = [col[1] for col in cursor.fetchall()]
    
    # Add latitude column if not exists
    if 'latitude' not in columns:
        print("Adding latitude column...")
        cursor.execute("ALTER TABLE social_posts ADD COLUMN latitude REAL")
    
    # Add longitude column if not exists
    if 'longitude' not in columns:
        print("Adding longitude column...")
        cursor.execute("ALTER TABLE social_posts ADD COLUMN longitude REAL")
    
    conn.commit()
    conn.close()
    print("Migration completed!")

if __name__ == "__main__":
    migrate()
