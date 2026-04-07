"""
API routes for account management
"""
from flask import Blueprint, request, jsonify
from models import db, Account, Batch, ActivityLog
from datetime import datetime
from workers.account_processor import create_processor
import logging

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

# Get processor instance (will be created in app.py)
processor = None

def set_processor(proc):
    """Set the processor instance"""
    global processor
    processor = proc

# ==================== ACCOUNTS ====================

@api_bp.route('/accounts', methods=['GET'])
def get_accounts():
    """Get all accounts with pagination"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '', type=str)
    email = request.args.get('email', '', type=str)
    per_page = 50
    
    query = Account.query
    
    if status:
        query = query.filter_by(status=status)
    
    if email:
        query = query.filter(Account.email.ilike(f'%{email}%'))
    
    pagination = query.paginate(page=page, per_page=per_page)
    
    accounts = [
        {
            'id': acc.id,
            'email': acc.email,
            'status': acc.status,
            'created_at': acc.created_at.isoformat(),
            'updated_at': acc.updated_at.isoformat(),
            'error_message': acc.error_message
        }
        for acc in pagination.items
    ]
    
    return jsonify({
        'success': True,
        'accounts': accounts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@api_bp.route('/accounts', methods=['POST'])
def create_account():
    """Create a single account"""
    data = request.get_json()
    
    if not data or not data.get('email'):
        return jsonify({
            'success': False,
            'error': 'Email is required'
        }), 400
    
    email = data.get('email').lower()
    password = data.get('password', 'TempPass123!')
    
    # Check if email already exists
    existing = Account.query.filter_by(email=email).first()
    if existing:
        return jsonify({
            'success': False,
            'error': 'Email already exists'
        }), 400
    
    try:
        account = Account(
            email=email,
            password=password,
            status='pending',
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.session.add(account)
        db.session.commit()
        
        # Log activity
        log = ActivityLog(
            account_id=account.id,
            action='account_created',
            status='pending',
            message=f'Account created: {email}',
            timestamp=datetime.utcnow()
        )
        db.session.add(log)
        db.session.commit()
        
        logger.info(f"✓ Account created: {email}")
        
        return jsonify({
            'success': True,
            'id': account.id,
            'email': account.email,
            'status': account.status
        }), 201
    
    except Exception as e:
        logger.error(f"Error creating account: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/accounts/<int:account_id>', methods=['GET'])
def get_account(account_id):
    """Get specific account"""
    account = Account.query.get(account_id)
    
    if not account:
        return jsonify({
            'success': False,
            'error': 'Account not found'
        }), 404
    
    return jsonify({
        'success': True,
        'account': {
            'id': account.id,
            'email': account.email,
            'status': account.status,
            'created_at': account.created_at.isoformat(),
            'updated_at': account.updated_at.isoformat(),
            'error_message': account.error_message
        }
    })


# ==================== BATCHES ====================

@api_bp.route('/batch', methods=['POST'])
def create_batch():
    """Create batch of accounts"""
    data = request.get_json()
    
    if not data or not data.get('emails'):
        return jsonify({
            'success': False,
            'error': 'Emails list is required'
        }), 400
    
    emails = data.get('emails')
    password = data.get('password', 'TempPass123!')
    
    if not isinstance(emails, list) or len(emails) == 0:
        return jsonify({
            'success': False,
            'error': 'Emails must be a non-empty list'
        }), 400
    
    if len(emails) > 50:
        return jsonify({
            'success': False,
            'error': 'Maximum 50 emails per batch'
        }), 400
    
    try:
        # Create batch
        batch = Batch(
            total=len(emails),
            successful=0,
            failed=0,
            status='pending',
            created_at=datetime.utcnow()
        )
        db.session.add(batch)
        db.session.flush()  # Get batch ID
        
        # Create accounts
        created_count = 0
        for email in emails:
            email = email.strip().lower()
            
            # Skip duplicates
            if Account.query.filter_by(email=email).first():
                continue
            
            account = Account(
                email=email,
                password=password,
                batch_id=batch.id,
                status='pending',
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.session.add(account)
            created_count += 1
        
        db.session.commit()
        
        logger.info(f"✓ Batch created with {created_count} accounts")
        
        return jsonify({
            'success': True,
            'id': batch.id,
            'total_accounts': created_count,
            'status': batch.status
        }), 201
    
    except Exception as e:
        logger.error(f"Error creating batch: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/batch/<int:batch_id>', methods=['GET'])
def get_batch(batch_id):
    """Get specific batch"""
    batch = Batch.query.get(batch_id)
    
    if not batch:
        return jsonify({
            'success': False,
            'error': 'Batch not found'
        }), 404
    
    accounts = Account.query.filter_by(batch_id=batch_id).all()
    
    return jsonify({
        'success': True,
        'batch': {
            'id': batch.id,
            'total': batch.total,
            'successful': batch.successful,
            'failed': batch.failed,
            'status': batch.status,
            'created_at': batch.created_at.isoformat(),
            'accounts': [
                {
                    'id': acc.id,
                    'email': acc.email,
                    'status': acc.status
                }
                for acc in accounts
            ]
        }
    })


@api_bp.route('/batch', methods=['GET'])
def list_batches():
    """List all batches"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = Batch.query.paginate(page=page, per_page=per_page)
    
    batches = [
        {
            'id': b.id,
            'total': b.total,
            'successful': b.successful,
            'failed': b.failed,
            'status': b.status,
            'created_at': b.created_at.isoformat()
        }
        for b in pagination.items
    ]
    
    return jsonify({
        'success': True,
        'batches': batches,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


# ==================== STATS ====================

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""
    total = Account.query.count()
    successful = Account.query.filter_by(status='successful').count()
    pending = Account.query.filter_by(status='pending').count()
    failed = Account.query.filter_by(status='failed').count()
    creating = Account.query.filter_by(status='creating').count()
    
    success_rate = (successful / total * 100) if total > 0 else 0
    
    return jsonify({
        'success': True,
        'accounts': {
            'total': total,
            'successful': successful,
            'pending': pending,
            'failed': failed,
            'creating': creating
        },
        'metrics': {
            'success_rate': round(success_rate, 2)
        }
    })


# ==================== PROCESSING ====================

@api_bp.route('/process', methods=['POST'])
def process_pending_accounts():
    """Trigger processing of pending accounts"""
    if not processor:
        return jsonify({
            'success': False,
            'error': 'Processor not initialized'
        }), 500
    
    batch_size = request.args.get('batch_size', 5, type=int)
    
    try:
        stats = processor.process_pending_accounts(batch_size=batch_size)
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/process/status', methods=['GET'])
def process_status():
    """Get processing queue status"""
    pending = Account.query.filter_by(status='pending').count()
    creating = Account.query.filter_by(status='creating').count()
    
    return jsonify({
        'success': True,
        'queue': {
            'pending': pending,
            'processing': creating
        }
    })


@api_bp.route('/process/logs', methods=['GET'])
def process_logs():
    """Get activity logs"""
    limit = request.args.get('limit', 50, type=int)
    action = request.args.get('action', '', type=str)
    status = request.args.get('status', '', type=str)
    
    query = ActivityLog.query
    
    if action:
        query = query.filter_by(action=action)
    
    if status:
        query = query.filter_by(status=status)
    
    logs = query.order_by(ActivityLog.timestamp.desc()).limit(limit).all()
    
    return jsonify({
        'success': True,
        'logs': [
            {
                'id': log.id,
                'account_id': log.account_id,
                'action': log.action,
                'status': log.status,
                'message': log.message,
                'timestamp': log.timestamp.isoformat()
            }
            for log in logs
        ]
    })


@api_bp.route('/process/retry-failed', methods=['POST'])
def retry_failed_accounts():
    """Retry failed accounts"""
    if not processor:
        return jsonify({
            'success': False,
            'error': 'Processor not initialized'
        }), 500
    
    batch_size = request.args.get('batch_size', 10, type=int)
    
    try:
        count = processor.retry_failed_accounts(batch_size=batch_size)
        return jsonify({
            'success': True,
            'count': count,
            'message': f'Reset {count} failed accounts to pending'
        })
    except Exception as e:
        logger.error(f"Retry error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
