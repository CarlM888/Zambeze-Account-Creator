"""
Database initialization script
Safely creates all tables with correct schema
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def init_database():
    """Initialize database with fresh schema"""
    from app import create_app
    from models import db, User, Account, Batch, ActivityLog
    
    # Create Flask app instance
    app = create_app()
    
    with app.app_context():
        # Create instance directory if it doesn't exist
        instance_path = Path(app.instance_path)
        instance_path.mkdir(parents=True, exist_ok=True)
        
        # Drop all tables (fresh start)
        print("Dropping existing tables...")
        db.drop_all()
        
        # Create all tables from models
        print("Creating new tables...")
        db.create_all()
        
        # Verify tables were created
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        print("\n✓ Database initialized successfully!")
        print(f"✓ Created tables: {', '.join(tables)}")
        
        # Show schema for activity_logs
        print("\nActivityLog table schema:")
        columns = inspector.get_columns('activity_logs')
        for col in columns:
            nullable = "NULL" if col['nullable'] else "NOT NULL"
            print(f"  - {col['name']}: {col['type']} ({nullable})")
        
        return True

if __name__ == '__main__':
    try:
        init_database()
        print("\n✓ Ready to use! Start Flask with: python app.py")
    except Exception as e:
        print(f"\n✗ Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
