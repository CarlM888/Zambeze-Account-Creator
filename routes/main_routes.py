from flask import Blueprint, render_template, request
from models import db, Account, Batch, ActivityLog
from sqlalchemy import desc

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    total = Account.query.count()
    success = Account.query.filter_by(status='success').count()
    pending = Account.query.filter_by(status='pending').count()
    failed = Account.query.filter_by(status='failed').count()
    
    recent_logs = ActivityLog.query.order_by(desc(ActivityLog.timestamp)).limit(10).all()
    
    return render_template('index.html',
                         total=total,
                         success=success,
                         pending=pending,
                         failed=failed,
                         recent_logs=recent_logs)

@main_bp.route('/accounts')
def accounts():
    page = request.args.get('page', 1, type=int)
    accounts_paginated = Account.query.paginate(page=page, per_page=20)
    return render_template('accounts.html', accounts=accounts_paginated)

@main_bp.route('/batches')
def batches():
    page = request.args.get('page', 1, type=int)
    batches_paginated = Batch.query.paginate(page=page, per_page=20)
    return render_template('batches.html', batches=batches_paginated)

@main_bp.route('/logs')
def logs():
    page = request.args.get('page', 1, type=int)
    logs_paginated = ActivityLog.query.order_by(desc(ActivityLog.timestamp)).paginate(page=page, per_page=50)
    return render_template('logs.html', logs=logs_paginated)

@main_bp.route('/account/<int:account_id>')
def account_detail(account_id):
    account = Account.query.get_or_404(account_id)
    logs = ActivityLog.query.filter_by(account_id=account_id).all()
    return render_template('account_detail.html', account=account, logs=logs)

@main_bp.route('/batch/<int:batch_id>')
def batch_detail(batch_id):
    batch = Batch.query.get_or_404(batch_id)
    accounts = Account.query.filter_by(batch_id=batch_id).all()
    return render_template('batch_detail.html', batch=batch, accounts=accounts)
