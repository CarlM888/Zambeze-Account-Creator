"""
Zambeze Account Creation Tool
Main Flask application
"""
from flask import Flask, jsonify
from flask_login import LoginManager
from models import db, User
from routes.api_routes import api_bp, set_processor
from routes.web_routes import web_bp
from workers.account_processor import create_processor
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'sqlite:///zambeze.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    
    # Flask-Login setup
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create database tables
    with app.app_context():
        db.create_all()
        logger.info("✓ Database initialized")
    
    # ⭐ CRITICAL: Initialize processor with both app and db
    processor = create_processor(app, db)
    set_processor(processor)
    logger.info("✓ Account processor initialized")
    
    # Register blueprints
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    logger.info("✓ Registered Web blueprint")
    logger.info("✓ Registered API blueprint with /api prefix")
    
    # Log registered routes
    with app.app_context():
        logger.info("Registered routes:")
        for rule in sorted(app.url_map.iter_rules(), key=lambda x: x.rule):
            if rule.endpoint != 'static':
                methods = ', '.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
                logger.info(f"  {rule.rule} -> {rule.endpoint} [{methods}]")
    
    return app

# Create app instance
app = create_app()

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    logger.error(f"Server error: {str(e)}")
    return jsonify({'success': False, 'error': 'Server error'}), 500

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("🚀 Starting Zambeze Account Creation Tool...")
    logger.info(f"📍 Server running at http://127.0.0.1:5000")
    logger.info(f"📊 Dashboard at http://127.0.0.1:5000/dashboard")
    logger.info(f"📋 API at http://127.0.0.1:5000/api")
    logger.info("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=True)
