"""
Background worker to process pending accounts
Monitors database and creates Zambeze accounts
"""
import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class AccountProcessor:
    """Process pending accounts and create Zambeze logins"""
    
    def __init__(self, app, db):
        """
        Initialize processor
        
        Args:
            app: Flask application instance
            db: SQLAlchemy database instance
        """
        self.app = app
        self.db = db
    
    def process_pending_accounts(self, batch_size=5):
        """
        Process pending accounts from database
        
        Args:
            batch_size: Number of accounts to process per run
            
        Returns:
            dict: Processing statistics
        """
        stats = {
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        with self.app.app_context():
            try:
                # Import here to avoid circular imports
                from models import Account, Batch, ActivityLog, db
                from integrations.zambeze_handler import create_zambeze_account
                
                # Get pending accounts
                pending = Account.query.filter_by(status='pending').limit(batch_size).all()
                
                if not pending:
                    logger.info("✓ No pending accounts to process")
                    return stats
                
                logger.info(f"📋 Processing {len(pending)} pending accounts...")
                
                for account in pending:
                    try:
                        # Update status to 'creating'
                        account.status = 'creating'
                        db.session.commit()
                        
                        # Create activity log entry
                        log = ActivityLog(
                            account_id=account.id,
                            action='account_creation_started',
                            status='in_progress',
                            message=f'Starting account creation for {account.email}',
                            timestamp=datetime.utcnow()
                        )
                        db.session.add(log)
                        db.session.commit()
                        
                        # Attempt to create Zambeze account
                        logger.info(f"🔄 Creating account: {account.email}")
                        result = create_zambeze_account(account.email, account.password)
                        
                        # Update account status
                        if result.get('success'):
                            account.status = 'successful'
                            account.error_message = None
                            stats['successful'] += 1
                            log_status = 'success'
                            log_msg = 'Account created successfully'
                            logger.info(f"✅ Account created: {account.email}")
                        else:
                            account.status = 'failed'
                            account.error_message = result.get('error', 'Unknown error')
                            stats['failed'] += 1
                            log_status = 'failed'
                            log_msg = f"Account creation failed: {account.error_message}"
                            logger.warning(f"❌ Account failed: {account.email} - {account.error_message}")
                        
                        # Log result
                        log = ActivityLog(
                            account_id=account.id,
                            action='account_creation_completed',
                            status=log_status,
                            message=log_msg,
                            timestamp=datetime.utcnow()
                        )
                        db.session.add(log)
                        account.updated_at = datetime.utcnow()
                        db.session.commit()
                        
                        # Update batch stats if in a batch
                        if account.batch_id:
                            batch = Batch.query.get(account.batch_id)
                            if batch:
                                batch.update_stats()
                        
                        stats['processed'] += 1
                        
                    except Exception as e:
                        logger.error(f"💥 Error processing {account.email}: {str(e)}")
                        
                        # Log error
                        account.status = 'failed'
                        account.error_message = str(e)
                        account.updated_at = datetime.utcnow()
                        
                        log = ActivityLog(
                            account_id=account.id,
                            action='account_creation_error',
                            status='failed',
                            message=f"Exception: {str(e)}",
                            timestamp=datetime.utcnow()
                        )
                        db.session.add(log)
                        db.session.commit()
                        
                        # Update batch stats if in a batch
                        if account.batch_id:
                            batch = Batch.query.get(account.batch_id)
                            if batch:
                                batch.update_stats()
                        
                        stats['processed'] += 1
                        stats['failed'] += 1
                        stats['errors'].append({
                            'email': account.email,
                            'error': str(e)
                        })
                
                logger.info(f"✓ Processing complete: {stats['successful']} successful, {stats['failed']} failed")
                return stats
            
            except Exception as e:
                logger.error(f"💥 Fatal error in account processor: {str(e)}")
                stats['errors'].append({'error': str(e)})
                return stats


def create_processor(app, db):
    """Factory function to create processor"""
    return AccountProcessor(app, db)
