"""Main entry point for TE-O11y-synch service."""
import signal
import sys
import time
import threading
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config import Config
from sync_service import SyncService
from api import run_api_server


class SyncScheduler:
    """Manages scheduled synchronization operations."""

    def __init__(self):
        self.config = Config()
        self.sync_service = SyncService(self.config)
        self.scheduler = BackgroundScheduler()
        self.running = True

        # Setup graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print(f"\nReceived signal {signum}, initiating graceful shutdown...")
        self.running = False
        self.scheduler.shutdown(wait=True)
        sys.exit(0)

    def start(self):
        """Start the scheduled sync service and API server."""
        sync_interval = self.config.sync_interval_minutes
        timeout = self.config.sync_timeout_minutes

        print(f"\n{'='*60}")
        print(f"TE-O11y-synch Service Starting")
        print(f"{'='*60}")
        print(f"Sync interval: {sync_interval} minutes")
        print(f"Sync timeout: {timeout} minutes")
        print(f"TE Admins file: {self.config.te_admins_file}")
        print(f"API port: {self.config.api_port}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        # Start API server in background thread
        api_thread = threading.Thread(
            target=run_api_server,
            args=(self.sync_service, self.config),
            daemon=True,
            name='api-server'
        )
        api_thread.start()

        # Give API server a moment to start
        time.sleep(2)

        # Add the sync job to the scheduler
        self.scheduler.add_job(
            func=self.sync_service.sync_users,
            trigger=IntervalTrigger(minutes=sync_interval),
            id='user_sync_job',
            name='User synchronization job',
            replace_existing=True,
            max_instances=1,  # Prevent overlapping runs
            misfire_grace_time=timeout * 60  # Allow sync to finish even if delayed
        )

        # Start the scheduler
        self.scheduler.start()
        print("Scheduler started. Waiting for next sync interval...\n")

        # Run initial sync immediately
        print("Running initial sync...")
        self.sync_service.sync_users()

        # Keep the main thread alive
        try:
            while self.running:
                time.sleep(1)
        except (KeyboardInterrupt, SystemExit):
            print("\nShutting down scheduler...")
            self.scheduler.shutdown(wait=True)


def main():
    """Main entry point."""
    try:
        scheduler = SyncScheduler()
        scheduler.start()
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
