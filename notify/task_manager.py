"""Task management module"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class Task:
    """Notification task"""
    id: str
    title: str
    message: str
    cron: Optional[str] = None
    time: Optional[str] = None
    sound: bool = False
    duration: float = 5.0
    enabled: bool = True
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class TaskManager:
    """Task manager for storing and loading tasks"""

    def __init__(self, config_dir: Optional[str] = None):
        if config_dir:
            self.config_dir = config_dir
        else:
            # Default storage in user directory
            self.config_dir = os.path.join(
                os.environ.get('APPDATA', os.path.expanduser('~')),
                'ShortNotify'
            )

        self.tasks_file = os.path.join(self.config_dir, 'tasks.json')
        self._ensure_config_dir()

    def _ensure_config_dir(self):
        """Ensure config directory exists"""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)

    def load_tasks(self) -> List[Task]:
        """Load all tasks"""
        if not os.path.exists(self.tasks_file):
            return []

        try:
            with open(self.tasks_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Task(**item) for item in data]
        except (json.JSONDecodeError, KeyError):
            return []

    def save_tasks(self, tasks: List[Task]):
        """Save all tasks"""
        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(t) for t in tasks], f, ensure_ascii=False, indent=2)

    def add_task(self, task: Task) -> Task:
        """Add task"""
        tasks = self.load_tasks()
        tasks.append(task)
        self.save_tasks(tasks)
        return task

    def remove_task(self, task_id: str):
        """Remove task"""
        tasks = self.load_tasks()
        tasks = [t for t in tasks if t.id != task_id]
        self.save_tasks(tasks)

    def update_task(self, task: Task):
        """Update task"""
        tasks = self.load_tasks()
        for i, t in enumerate(tasks):
            if t.id == task.id:
                tasks[i] = task
                break
        self.save_tasks(tasks)

    def get_task(self, task_id: str) -> Optional[Task]:
        """Get single task"""
        tasks = self.load_tasks()
        for t in tasks:
            if t.id == task_id:
                return t
        return None

    def toggle_task(self, task_id: str) -> Optional[Task]:
        """Toggle task enabled status"""
        task = self.get_task(task_id)
        if task:
            task.enabled = not task.enabled
            self.update_task(task)
        return task