"""
Web routes for dashboard and page rendering
"""
from flask import Blueprint, render_template, request
from models import Account, Batch, ActivityLog

web_bp = Blueprint('web', __name__)

@web_bp.route('/')
def dashboard():
    """Dashboard home page"""
    return render_template('dashboard.html')

@web_bp.route('/accounts')
def accounts_page():
    """Accounts page with pagination"""
    page = request.args.get('page', 1, type=int)
    accounts = Account.query.paginate(page=page, per_page=10)
    return render_template('accounts.html', accounts=accounts)

@web_bp.route('/batches')
def batches_page():
    """Batches page with pagination"""
    page = request.args.get('page', 1, type=int)
    batches = Batch.query.paginate(page=page, per_page=10)
    return render_template('batches.html', batches=batches)

@web_bp.route('/logs')
def logs_page():
    """Activity logs page with pagination"""
    page = request.args.get('page', 1, type=int)
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).paginate(page=page, per_page=20)
    return render_template('logs.html', logs=logs)
