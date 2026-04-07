# ShortNotify - Windows Notification CLI Tool

A Windows CLI tool for desktop notifications with support for scheduling, delays, recurring alerts, and text-to-speech.

## Features

- Instant / Delayed / Scheduled notifications
- Recurring notifications via Cron expressions
- Text-to-speech (TTS) announcements
- System tray resident mode
- Task management GUI
- Auto-start on boot

## Installation

### Option 1: Use the executable directly

Download `dist/notify.exe` and double-click to run.

### Option 2: Run with Python

```bash
pip install -r requirements.txt
python main.py [options]
```

### Option 3: Build from source

```bash
pip install pyinstaller
pyinstaller build.spec
# The executable will be in dist/
```

## Usage

### Show help

```bash
notify --help
notify /?
```

### Instant notification

```bash
notify -m "Meeting reminder"
```

### Delayed notification

```bash
notify -m "Take a break" -t 5m    # 5 minutes later
notify -m "In one hour" -t 1h     # 1 hour later
```

### Scheduled notification

```bash
notify -m "Time to leave" -t 17:30
```

### Recurring notification

```bash
notify -m "Drink water" --cron "*/30 * * * *"  # Every 30 minutes
notify -m "Daily standup" --cron "0 9 * * 1-5" # Weekdays at 9:00
```

### Important notification (stays in notification center)

```bash
notify -m "Urgent task" --title "Important" --stay
```

### Text-to-speech

```bash
notify -m "Task completed" --title "Important Task" --speak
# Announces: "Important Task, has result" twice
```

### System tray mode

```bash
notify              # Default: start tray resident mode
notify --gui        # Open GUI only (exits when closed)
```

## Parameters

| Parameter | Description |
|-----------|-------------|
| `-m, --message` | Notification body text |
| `-t, --time` | Time (delay like 5m, or schedule like 14:30) |
| `--title` | Notification title (default: Notification) |
| `--sound` | Enable notification sound |
| `--speak` | TTS announcement: "title + has result" twice |
| `--duration` | Duration in seconds (default: 5) |
| `--stay` | Keep displayed until user dismisses |
| `--cron` | Cron expression for recurring notifications |
| `--gui` | Open GUI only |

## System Tray

- **Double-click tray icon**: Open task management GUI
- **Right-click tray icon**: Toggle auto-start, exit

## Cron Expressions

Format: `minute hour day month weekday`

Examples:
- `*/5 * * * *` - Every 5 minutes
- `*/30 * * * *` - Every 30 minutes
- `0 9 * * *` - Every day at 9:00
- `0 9 * * 1-5` - Weekdays at 9:00
- `0 */2 * * *` - Every 2 hours

## Project Structure

```
short-notify/
├── main.py             # Entry point
├── build.spec          # PyInstaller config
├── requirements.txt    # Dependencies
├── notify.ico          # Application icon
├── notify.png          # Tray icon
├── notify_megaphone.png # Notification icon
└── notify/
    ├── cli.py          # CLI entry
    ├── notification.py # Notification core
    ├── scheduler.py    # Scheduler
    ├── task_manager.py # Task management
    ├── tray.py         # System tray
    ├── gui.py          # GUI interface
    └── startup.py      # Auto-start on boot
```

## Dependencies

- winotify - Windows Toast notifications
- croniter - Cron expression parsing
- pystray - System tray
- Pillow - Image processing