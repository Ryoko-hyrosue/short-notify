"""Scheduler module"""

import time
import signal
import sys
from datetime import datetime, timedelta
from typing import Callable, Optional
from croniter import croniter


class Scheduler:
    """Notification scheduler supporting delay, schedule, and cron recurring"""

    def __init__(self):
        self._running = True
        self._setup_signal_handlers()

    def _setup_signal_handlers(self):
        """Set up signal handlers for graceful exit"""
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Signal handler"""
        print("\nStopping scheduler...")
        self._running = False
        sys.exit(0)

    def parse_time(self, time_str: str) -> Optional[datetime]:
        """
        Parse time string

        Supported formats:
        - Delay: 5s, 10m, 1h
        - Schedule: 14:30, 09:00

        Args:
            time_str: Time string

        Returns:
            Target time, or None if parsing fails
        """
        time_str = time_str.strip().lower()

        # Delay format: number + unit
        if time_str.endswith('s'):
            try:
                seconds = int(time_str[:-1])
                return datetime.now() + timedelta(seconds=seconds)
            except ValueError:
                pass

        if time_str.endswith('m'):
            try:
                minutes = int(time_str[:-1])
                return datetime.now() + timedelta(minutes=minutes)
            except ValueError:
                pass

        if time_str.endswith('h'):
            try:
                hours = int(time_str[:-1])
                return datetime.now() + timedelta(hours=hours)
            except ValueError:
                pass

        # Schedule format: HH:MM
        if ':' in time_str:
            try:
                parts = time_str.split(':')
                hour = int(parts[0])
                minute = int(parts[1]) if len(parts) > 1 else 0

                now = datetime.now()
                target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

                # If target time has passed, set to tomorrow
                if target <= now:
                    target += timedelta(days=1)

                return target
            except ValueError:
                pass

        return None

    def run_once(
        self,
        callback: Callable,
        delay: Optional[datetime] = None
    ):
        """
        Execute one-time notification

        Args:
            callback: Notification callback function
            delay: Delay execution time
        """
        if delay:
            wait_seconds = (delay - datetime.now()).total_seconds()
            if wait_seconds > 0:
                print(f"Notification scheduled for {delay.strftime('%Y-%m-%d %H:%M:%S')}")
                time.sleep(wait_seconds)

        callback()

    def run_cron(
        self,
        callback: Callable,
        cron_expr: str,
        start_time: Optional[datetime] = None
    ):
        """
        Execute recurring notification via Cron expression

        Args:
            callback: Notification callback function
            cron_expr: Cron expression
            start_time: Specific first execution time
        """
        try:
            cron = croniter(cron_expr, datetime.now())
        except ValueError as e:
            print(f"Invalid Cron expression: {e}")
            return

        # If start time specified, wait until then
        if start_time:
            wait_seconds = (start_time - datetime.now()).total_seconds()
            if wait_seconds > 0:
                print(f"Recurring notification starts at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
                time.sleep(wait_seconds)

        print(f"Recurring notification started (Cron: {cron_expr})")
        print("Press Ctrl+C to stop")

        while self._running:
            try:
                next_run = cron.get_next(datetime)
                wait_seconds = (next_run - datetime.now()).total_seconds()

                if wait_seconds > 0:
                    print(f"Next notification: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
                    time.sleep(wait_seconds)

                if self._running:
                    callback()

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Execution error: {e}")
                time.sleep(1)