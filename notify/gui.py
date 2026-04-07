"""GUI interface module"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
import uuid
import os
import sys
from .task_manager import Task, TaskManager
from .startup import is_startup_enabled, enable_startup, disable_startup


def get_icon_path() -> str:
    """Get icon file path"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, 'notify.ico')


def center_window(window, parent=None):
    """Center window on screen or parent"""
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()

    if parent:
        # Center relative to parent
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
    else:
        # Center relative to screen
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

    window.geometry(f"{width}x{height}+{x}+{y}")


class TaskManagerGUI:
    """Task management GUI window"""

    def __init__(self, task_manager: TaskManager, on_refresh: Optional[Callable] = None):
        self.task_manager = task_manager
        self.on_refresh = on_refresh
        self.root = None
        self.selected_task = None
        self.icon_path = get_icon_path()

    def show(self):
        """Show GUI window"""
        if self.root:
            self.root.lift()
            return

        self.root = tk.Tk()
        self.root.title("ShortNotify - Task Manager")
        self.root.geometry("700x450")
        self.root.resizable(True, True)

        # Set window icon
        if os.path.exists(self.icon_path):
            self.root.iconbitmap(self.icon_path)

        # Center window
        center_window(self.root)

        self._create_widgets()
        self._load_tasks()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        """Close window"""
        self.root.destroy()
        self.root = None

    def _create_widgets(self):
        """Create UI components"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Task list
        list_frame = ttk.LabelFrame(main_frame, text="Scheduled Tasks", padding="5")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Create Treeview
        columns = ("Title", "Message", "Type", "Time", "Sound", "Duration", "Status")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=12)

        # Set columns
        for col, width in [("Title", 100), ("Message", 180), ("Type", 70), ("Time", 100), ("Sound", 50), ("Duration", 50), ("Status", 50)]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Selection event
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        # Double-click to edit
        self.tree.bind("<Double-1>", lambda e: self._edit_task())

        # Button frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)

        ttk.Button(btn_frame, text="Add Task", command=self._add_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Edit Task", command=self._edit_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Task", command=self._delete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Enable/Disable", command=self._toggle_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Execute Now", command=self._execute_now).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self._load_tasks).pack(side=tk.LEFT, padx=5)

        # Format hints
        hint_frame = ttk.LabelFrame(main_frame, text="Format Guide", padding="5")
        hint_frame.pack(fill=tk.X, pady=5)

        hint_text = """Time format: Delay (e.g. 5s/10m/1h) or Schedule (e.g. 14:30)
Cron format: min hour day month weekday (e.g. */5 * * * * every 5 min, 0 9 * * 1-5 weekdays at 9)"""
        ttk.Label(hint_frame, text=hint_text, justify=tk.LEFT).pack(anchor=tk.W)

        # Bottom info
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X)

        startup_status = "Enabled" if is_startup_enabled() else "Disabled"
        self.startup_label = ttk.Label(info_frame, text=f"Auto-start on boot: {startup_status}")
        self.startup_label.pack(side=tk.LEFT)

        ttk.Button(info_frame, text="Toggle Auto-start", command=self._toggle_startup).pack(side=tk.RIGHT, padx=5)

    def _load_tasks(self):
        """Load task list"""
        # Clear list
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load tasks
        tasks = self.task_manager.load_tasks()
        for task in tasks:
            # Determine type
            task_type = "Recurring" if task.cron else ("Scheduled" if task.time else "Instant")

            # Time display
            time_str = task.cron if task.cron else (task.time if task.time else "-")

            # Status
            status = "Enabled" if task.enabled else "Disabled"
            sound = "Yes" if task.sound else "No"
            duration = f"{task.duration}s"

            self.tree.insert("", tk.END, iid=task.id, values=(
                task.title,
                task.message[:25] + "..." if len(task.message) > 25 else task.message,
                task_type,
                time_str,
                sound,
                duration,
                status
            ))

        if self.on_refresh:
            self.on_refresh()

    def _on_select(self, event):
        """Select task"""
        selection = self.tree.selection()
        if selection:
            self.selected_task = self.task_manager.get_task(selection[0])

    def _add_task(self):
        """Add task"""
        dialog = TaskDialog(self.root, "Add Task", icon_path=self.icon_path)
        if dialog.result:
            task = Task(
                id=str(uuid.uuid4())[:8],
                title=dialog.result.get("title", "Notification"),
                message=dialog.result.get("message", ""),
                cron=dialog.result.get("cron"),
                time=dialog.result.get("time"),
                sound=dialog.result.get("sound", False),
                duration=dialog.result.get("duration", 5.0)
            )
            self.task_manager.add_task(task)
            self._load_tasks()
            messagebox.showinfo("Success", f"Task '{task.title}' added")

    def _edit_task(self):
        """Edit task"""
        if not self.selected_task:
            messagebox.showwarning("Warning", "Please select a task first\n(Double-click to edit directly)")
            return

        dialog = TaskDialog(self.root, "Edit Task", task=self.selected_task, icon_path=self.icon_path)
        if dialog.result:
            self.selected_task.title = dialog.result.get("title", self.selected_task.title)
            self.selected_task.message = dialog.result.get("message", self.selected_task.message)
            self.selected_task.cron = dialog.result.get("cron")
            self.selected_task.time = dialog.result.get("time")
            self.selected_task.sound = dialog.result.get("sound", False)
            self.selected_task.duration = dialog.result.get("duration", 5.0)
            self.task_manager.update_task(self.selected_task)
            self._load_tasks()
            messagebox.showinfo("Success", f"Task '{self.selected_task.title}' updated")

    def _delete_task(self):
        """Delete task"""
        if not self.selected_task:
            messagebox.showwarning("Warning", "Please select a task first")
            return

        if messagebox.askyesno("Confirm", f"Delete task '{self.selected_task.title}'?"):
            self.task_manager.remove_task(self.selected_task.id)
            self.selected_task = None
            self._load_tasks()

    def _toggle_task(self):
        """Toggle task status"""
        if not self.selected_task:
            messagebox.showwarning("Warning", "Please select a task first")
            return

        self.task_manager.toggle_task(self.selected_task.id)
        self._load_tasks()

    def _execute_now(self):
        """Execute selected task immediately"""
        if not self.selected_task:
            messagebox.showwarning("Warning", "Please select a task first")
            return

        from .notification import send_notification
        send_notification(
            title=self.selected_task.title,
            message=self.selected_task.message,
            duration=self.selected_task.duration,
            sound=self.selected_task.sound
        )
        messagebox.showinfo("Sent", f"Task '{self.selected_task.title}' executed")

    def _toggle_startup(self):
        """Toggle auto-start on boot"""
        if is_startup_enabled():
            if disable_startup():
                self.startup_label.config(text="Auto-start on boot: Disabled")
                messagebox.showinfo("Success", "Auto-start disabled")
        else:
            if enable_startup():
                self.startup_label.config(text="Auto-start on boot: Enabled")
                messagebox.showinfo("Success", "Auto-start enabled")


class TaskDialog:
    """Task edit dialog"""

    def __init__(self, parent, title: str, task: Optional[Task] = None, icon_path: str = None):
        self.result = None
        self.task = task

        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("450x350")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Set icon
        if icon_path and os.path.exists(icon_path):
            self.dialog.iconbitmap(icon_path)

        # Center on parent
        center_window(self.dialog, parent)

        self._create_widgets()

        self.dialog.wait_window()

    def _create_widgets(self):
        """Create dialog components"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        row = 0

        # Title
        ttk.Label(frame, text="Title:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(frame, width=35)
        self.title_entry.grid(row=row, column=1, pady=5, sticky=tk.W)
        self.title_entry.insert(0, self.task.title if self.task else "Notification")
        row += 1

        # Message
        ttk.Label(frame, text="Message:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.message_entry = ttk.Entry(frame, width=35)
        self.message_entry.grid(row=row, column=1, pady=5, sticky=tk.W)
        if self.task:
            self.message_entry.insert(0, self.task.message)
        row += 1

        # Time (delay/schedule)
        ttk.Label(frame, text="Time:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.time_entry = ttk.Entry(frame, width=35)
        self.time_entry.grid(row=row, column=1, pady=5, sticky=tk.W)
        if self.task and self.task.time:
            self.time_entry.insert(0, self.task.time)
        ttk.Label(frame, text="(e.g. 5m, 14:30)", foreground="gray").grid(row=row, column=1, sticky=tk.W, padx=5)
        row += 1

        # Cron expression
        ttk.Label(frame, text="Cron:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.cron_entry = ttk.Entry(frame, width=35)
        self.cron_entry.grid(row=row, column=1, pady=5, sticky=tk.W)
        if self.task and self.task.cron:
            self.cron_entry.insert(0, self.task.cron)
        ttk.Label(frame, text="(e.g. */5 * * * *)", foreground="gray").grid(row=row, column=1, sticky=tk.W, padx=5)
        row += 1

        # Duration
        ttk.Label(frame, text="Duration:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.duration_entry = ttk.Entry(frame, width=10)
        self.duration_entry.grid(row=row, column=1, pady=5, sticky=tk.W)
        self.duration_entry.insert(0, str(self.task.duration if self.task else 5))
        ttk.Label(frame, text="seconds", foreground="gray").grid(row=row, column=1, sticky=tk.W, padx=80)
        row += 1

        # Sound
        ttk.Label(frame, text="Sound:", width=12).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.sound_var = tk.BooleanVar(value=self.task.sound if self.task else False)
        ttk.Checkbutton(frame, text="Enable sound", variable=self.sound_var).grid(row=row, column=1, pady=5, sticky=tk.W)
        row += 1

        # Hint
        hint_label = ttk.Label(frame, text="Tip: Time and Cron can be combined. Cron for recurring, Time for first run.", foreground="blue")
        hint_label.grid(row=row, column=0, columnspan=2, pady=10)
        row += 1

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(btn_frame, text="OK", command=self._ok, width=10).pack(side=tk.LEFT, padx=15)
        ttk.Button(btn_frame, text="Cancel", command=self._cancel, width=10).pack(side=tk.LEFT, padx=15)

    def _ok(self):
        """OK button"""
        # Validate duration
        try:
            duration = float(self.duration_entry.get())
        except ValueError:
            messagebox.showwarning("Warning", "Duration must be a number")
            return

        self.result = {
            "title": self.title_entry.get(),
            "message": self.message_entry.get(),
            "time": self.time_entry.get() or None,
            "cron": self.cron_entry.get() or None,
            "sound": self.sound_var.get(),
            "duration": duration
        }
        self.dialog.destroy()

    def _cancel(self):
        """Cancel button"""
        self.dialog.destroy()