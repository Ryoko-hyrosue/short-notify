"""CLI entry module"""

import sys
import argparse
import uuid
import threading
from .notification import send_notification
from .scheduler import Scheduler
from .task_manager import Task, TaskManager
from .tray import TrayIcon
from .gui import TaskManagerGUI


HELP_TEXT = '''
================================================================================
                        ShortNotify - Windows Notification Tool
================================================================================

[Overview]
  Windows desktop notifications with support for scheduling, delays, and recurring alerts.

[Running Modes]
  notify                    Tray resident mode (default, recommended for exe)
  notify --gui              Open GUI only (exits when closed)
  notify -m "message"       Send single notification and exit

[Parameters]
  -m, --message TEXT        Notification body text
  -t, --time TIME           Time (delay like 5s/10m/1h, or schedule like 14:30)
  --title TITLE             Notification title (default: Notification)
  --sound                   Enable notification sound
  --speak                   TTS announcement: "title + has result" (twice)
  --duration SEC            Duration in seconds (default: 5, ignored with --stay)
  --stay                    Keep displayed until user dismisses, saved to notification center
  --cron EXPR               Cron expression for recurring notifications

[Important]
  For important notifications, use --stay to ensure the user sees it!
  Regular notifications may disappear after a few seconds, while --stay
  keeps them in the notification center for later viewing.

[Time Format]
  Delay format: number + unit
    5s                       5 seconds later
    10m                      10 minutes later
    1h                       1 hour later

  Schedule format: HH:MM
    09:30                    Today at 9:30 (tomorrow if already passed)
    17:00                    Today at 17:00

[Cron Expression]
  Format: minute hour day month weekday

  Examples:
    */5 * * * *             Every 5 minutes
    */30 * * * *            Every 30 minutes
    0 * * * *               Every hour on the hour
    0 9 * * *               Every day at 9:00
    0 9 * * 1-5             Weekdays at 9:00
    0 */2 * * *             Every 2 hours
    30 12 * * *             Every day at 12:30

[Examples]
  # Instant notification
  notify -m "Meeting started"

  # Reminder in 5 minutes
  notify -m "Take a break" -t 5m

  # Schedule for 17:30
  notify -m "Time to leave" -t 17:30

  # With sound and custom title
  notify -m "Important meeting" --title "Work Reminder" --sound

  # Important notification (stays until dismissed)
  notify -m "Urgent: Please handle now!" --title "Important" --stay --sound

  # Recurring every 30 minutes
  notify -m "Drink water" --cron "*/30 * * * *"

  # Weekdays at 9:00 (with sound)
  notify -m "Daily standup time" -t 09:00 --cron "0 9 * * 1-5" --sound

  # Combined: start in 10 seconds, then every minute
  notify -m "Counting..." -t 10s --cron "* * * * *"

[Tray Features]
  Double-click tray icon    Open task management GUI
  Right-click tray icon     Toggle auto-start, exit program

[GUI Features]
  - View all scheduled tasks
  - Add/Edit/Delete tasks
  - Enable/Disable tasks
  - Execute tasks immediately
  - Configure auto-start on boot

[Help]
  -h, --help               Show this help
  /?                       Windows-style help

================================================================================
'''


def print_help():
    """Print complete help information"""
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    print(HELP_TEXT)


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser"""
    parser = argparse.ArgumentParser(
        prog='notify',
        description='ShortNotify - Windows Notification Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        add_help=False
    )

    # Help parameter
    parser.add_argument('-h', '--help', action='store_true', help='Show help')

    # Required parameters
    parser.add_argument('-m', '--message', metavar='TEXT', help='Notification body text')
    parser.add_argument('-t', '--time', metavar='TIME', help='Notification time')

    # Optional parameters
    parser.add_argument('--title', metavar='TITLE', default='Notification', help='Notification title')
    parser.add_argument('--sound', action='store_true', help='Enable sound')
    parser.add_argument('--speak', action='store_true', help='TTS announcement')
    parser.add_argument('--duration', type=float, default=5.0, metavar='SEC', help='Duration in seconds')
    parser.add_argument('--stay', action='store_true', help='Keep displayed until dismissed')
    parser.add_argument('--cron', metavar='EXPR', help='Cron expression')

    # Mode parameters
    parser.add_argument('--gui', action='store_true', help='Open GUI only')

    return parser


def main():
    """Main entry point"""
    # Handle help parameters
    if '-h' in sys.argv or '--help' in sys.argv or '/?' in sys.argv:
        print_help()
        sys.exit(0)

    parser = create_parser()
    args = parser.parse_args()

    # Open GUI (standalone mode)
    if args.gui:
        task_manager = TaskManager()
        gui = TaskManagerGUI(task_manager)
        gui.show()
        return

    # Single notification mode
    if args.message:
        run_single_notification(args)
        return

    # Default: tray resident mode
    run_daemon()


def run_daemon():
    """Background daemon mode"""
    task_manager = TaskManager()
    scheduler = Scheduler()

    def show_gui():
        gui = TaskManagerGUI(task_manager, on_refresh=lambda: reload_tasks())
        gui.show()

    def reload_tasks():
        """Reload tasks"""
        pass

    def exit_handler():
        scheduler._running = False
        sys.exit(0)

    # Create tray icon
    tray = TrayIcon(
        on_exit=exit_handler,
        on_show_gui=show_gui
    )

    # Start tray
    tray.run_detached()

    # Load and run tasks
    tasks = task_manager.load_tasks()
    threads = []

    for task in tasks:
        if task.enabled and task.cron:
            def make_callback(t):
                return lambda: send_notification(
                    title=t.title,
                    message=t.message,
                    duration=t.duration,
                    sound=t.sound,
                    stay=t.stay if hasattr(t, 'stay') else False,
                    speak=t.speak if hasattr(t, 'speak') else False
                )

            start_time = scheduler.parse_time(task.time) if task.time else None

            thread = threading.Thread(
                target=scheduler.run_cron,
                args=(make_callback(task), task.cron, start_time),
                daemon=True
            )
            thread.start()
            threads.append(thread)

    # Keep running
    while True:
        try:
            import time
            time.sleep(1)
        except KeyboardInterrupt:
            break


def run_single_notification(args):
    """Execute single notification"""
    scheduler = Scheduler()

    def callback():
        send_notification(
            title=args.title,
            message=args.message,
            duration=args.duration,
            sound=args.sound,
            stay=args.stay,
            speak=args.speak
        )

    if args.cron:
        # Recurring mode
        start_time = scheduler.parse_time(args.time) if args.time else None
        scheduler.run_cron(callback, args.cron, start_time)
    elif args.time:
        # Delayed/scheduled mode
        target_time = scheduler.parse_time(args.time)
        if target_time:
            scheduler.run_once(callback, target_time)
        else:
            print(f"Invalid time format: {args.time}")
            sys.exit(1)
    else:
        # Instant
        callback()


if __name__ == '__main__':
    main()