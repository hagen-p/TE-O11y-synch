"""Flask API for manual sync trigger and health checks."""
import threading
from datetime import datetime
from functools import wraps
from flask import Flask, request, jsonify


def create_app(sync_service, config):
    """
    Create and configure the Flask application.

    Args:
        sync_service: The SyncService instance to trigger syncs
        config: The Config instance for API settings

    Returns:
        Flask app instance
    """
    app = Flask(__name__)

    # Store references for endpoint handlers
    app.sync_service = sync_service
    app.config['API_TOKEN'] = config.api_token

    def require_token(f):
        """Decorator to require API token authentication."""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = request.headers.get('Authorization')

            # If no token configured, allow unauthenticated access
            if not app.config['API_TOKEN']:
                return f(*args, **kwargs)

            # Check Bearer token format
            if not token:
                return jsonify({'error': 'Missing Authorization header'}), 401

            # Support both "Bearer <token>" and just "<token>"
            if token.startswith('Bearer '):
                token = token[7:]

            if token != app.config['API_TOKEN']:
                return jsonify({'error': 'Invalid token'}), 401

            return f(*args, **kwargs)
        return decorated_function

    @app.route('/health', methods=['GET'])
    def health():
        """
        Health check endpoint.

        Returns:
            JSON response with service status and last sync time
        """
        last_sync = app.sync_service.last_sync_time
        sync_in_progress = app.sync_service.sync_in_progress

        return jsonify({
            'status': 'healthy',
            'service': 'TE-O11y-synch',
            'timestamp': datetime.now().isoformat(),
            'lastSync': last_sync.isoformat() if last_sync else None,
            'syncInProgress': sync_in_progress
        }), 200

    @app.route('/sync', methods=['POST'])
    @require_token
    def trigger_sync():
        """
        Trigger a manual synchronization.

        Requires Authorization header with API token (if configured).

        Returns:
            JSON response with sync status
        """
        if app.sync_service.sync_in_progress:
            return jsonify({
                'status': 'conflict',
                'message': 'Sync already in progress'
            }), 409

        # Run sync in background thread to avoid blocking the API
        def run_sync():
            try:
                app.sync_service.sync_users()
            except Exception as e:
                print(f"Error in manual sync: {e}")

        sync_thread = threading.Thread(target=run_sync, daemon=True)
        sync_thread.start()

        return jsonify({
            'status': 'accepted',
            'message': 'Sync started',
            'timestamp': datetime.now().isoformat()
        }), 202

    @app.route('/status', methods=['GET'])
    def status():
        """
        Get detailed service status.

        Returns:
            JSON response with detailed status information
        """
        last_sync = app.sync_service.last_sync_time
        sync_in_progress = app.sync_service.sync_in_progress

        orgs = config.o11y_orgs

        return jsonify({
            'service': 'TE-O11y-synch',
            'timestamp': datetime.now().isoformat(),
            'lastSync': last_sync.isoformat() if last_sync else None,
            'syncInProgress': sync_in_progress,
            'configuration': {
                'syncIntervalMinutes': config.sync_interval_minutes,
                'syncTimeoutMinutes': config.sync_timeout_minutes,
                'o11yOrgs': len(orgs),
                'emailFilterEnabled': len(config.o11y_email_filter) > 0
            }
        }), 200

    return app


def run_api_server(sync_service, config):
    """
    Run the Flask API server.

    Args:
        sync_service: The SyncService instance
        config: The Config instance
    """
    app = create_app(sync_service, config)
    port = config.api_port

    print(f"Starting API server on port {port}...")
    print(f"  Health check: http://localhost:{port}/health")
    print(f"  Status:       http://localhost:{port}/status")
    print(f"  Manual sync:  POST http://localhost:{port}/sync")
    if config.api_token:
        print(f"  Auth:         Bearer token required for /sync")
    else:
        print(f"  Auth:         No API token configured (unauthenticated access)")
    print()

    # Run Flask in production mode with Werkzeug
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
