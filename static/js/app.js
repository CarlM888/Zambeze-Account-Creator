// static/js/app.js
document.addEventListener('DOMContentLoaded', function() {
    // Auto-refresh dashboard
    const dashboard = document.querySelector('h1');
    if (dashboard && dashboard.textContent.includes('Dashboard')) {
        setInterval(refreshStats, 30000); // Refresh every 30 seconds
    }

    // Copy to clipboard
    document.querySelectorAll('code').forEach(el => {
        el.style.cursor = 'pointer';
        el.title = 'Click to copy';
        el.addEventListener('click', function() {
            const text = this.textContent;
            navigator.clipboard.writeText(text).then(() => {
                alert('Copied: ' + text);
            });
        });
    });
});

function refreshStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            // Update cards on dashboard
            console.log('Stats updated:', data);
        })
        .catch(error => console.error('Error refreshing stats:', error));
}

function retryAccount(accountId) {
    if (confirm('Retry account creation?')) {
        fetch(`/api/account/${accountId}/retry`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            alert('Account queued for retry!');
            location.reload();
        })
        .catch(error => console.error('Error:', error));
    }
}

function retryBatch(batchId) {
    if (confirm('Retry all failed accounts in this batch?')) {
        fetch(`/api/batch/${batchId}/retry`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            alert(`Retried ${data.retried_count} accounts!`);
            location.reload();
        })
        .catch(error => console.error('Error:', error));
    }
}
