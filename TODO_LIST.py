import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkinter import font as tkFont


class Task:
    """Represents a single task in the to-do list."""
    
    def __init__(self, task_id: int, title: str, description: str = "", 
                 priority: str = "Medium", due_date: str = "", status: str = "Pending"):
        self.task_id = task_id
        self.title = title
        self.description = description
        self.priority = priority  # High, Medium, Low
        self.due_date = due_date
        self.status = status  # Pending, In Progress, Completed
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        """Convert task to dictionary for JSON serialization."""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "due_date": self.due_date,
            "status": self.status,
            "created_at": self.created_at
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Task':
        """Create a task from dictionary."""
        task = Task(
            task_id=data["task_id"],
            title=data["title"],
            description=data.get("description", ""),
            priority=data.get("priority", "Medium"),
            due_date=data.get("due_date", ""),
            status=data.get("status", "Pending")
        )
        task.created_at = data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return task
    
    def __str__(self) -> str:
        """String representation of task."""
        status_symbol = "✓" if self.status == "Completed" else "○"
        priority_color = {
            "High": "🔴",
            "Medium": "🟡",
            "Low": "🟢"
        }
        color = priority_color.get(self.priority, "⚪")
        
        result = f"{status_symbol} [{self.task_id}] {self.title} {color}\n"
        result += f"   Status: {self.status} | Priority: {self.priority}"
        
        if self.due_date:
            result += f" | Due: {self.due_date}"
        if self.description:
            result += f"\n   Description: {self.description}"
        
        return result


class ToDoList:
    """Manages a collection of tasks with persistence."""
    
    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename
        self.tasks: List[Task] = []
        self.next_id = 1
        self.load_tasks()
    
    def load_tasks(self) -> None:
        """Load tasks from JSON file."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(task) for task in data["tasks"]]
                    self.next_id = data.get("next_id", len(self.tasks) + 1)
            except Exception as e:
                print(f"Error loading tasks: {e}")
                self.tasks = []
    
    def save_tasks(self) -> None:
        """Save tasks to JSON file."""
        try:
            with open(self.filename, 'w') as f:
                data = {
                    "tasks": [task.to_dict() for task in self.tasks],
                    "next_id": self.next_id
                }
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def add_task(self, title: str, description: str = "", 
                 priority: str = "Medium", due_date: str = "") -> Task:
        """Add a new task to the list."""
        if not title.strip():
            raise ValueError("Task title cannot be empty")
        
        task = Task(
            task_id=self.next_id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date
        )
        self.tasks.append(task)
        self.next_id += 1
        self.save_tasks()
        return task
    
    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """Update a task with new values."""
        task = self.get_task_by_id(task_id)
        if not task:
            return None
        
        if "title" in kwargs:
            task.title = kwargs["title"]
        if "description" in kwargs:
            task.description = kwargs["description"]
        if "priority" in kwargs:
            task.priority = kwargs["priority"]
        if "due_date" in kwargs:
            task.due_date = kwargs["due_date"]
        if "status" in kwargs:
            task.status = kwargs["status"]
        
        self.save_tasks()
        return task
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID."""
        task = self.get_task_by_id(task_id)
        if task:
            self.tasks.remove(task)
            self.save_tasks()
            return True
        return False
    
    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Get a task by its ID."""
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks."""
        return self.tasks
    
    def get_tasks_by_status(self, status: str) -> List[Task]:
        """Get tasks filtered by status."""
        return [task for task in self.tasks if task.status == status]
    
    def get_tasks_by_priority(self, priority: str) -> List[Task]:
        """Get tasks filtered by priority."""
        return [task for task in self.tasks if task.priority == priority]
    
    def mark_complete(self, task_id: int) -> Optional[Task]:
        """Mark a task as completed."""
        return self.update_task(task_id, status="Completed")
    
    def mark_in_progress(self, task_id: int) -> Optional[Task]:
        """Mark a task as in progress."""
        return self.update_task(task_id, status="In Progress")
    
    def get_statistics(self) -> Dict:
        """Get statistics about tasks."""
        total = len(self.tasks)
        completed = len(self.get_tasks_by_status("Completed"))
        pending = len(self.get_tasks_by_status("Pending"))
        in_progress = len(self.get_tasks_by_status("In Progress"))
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "in_progress": in_progress
        }


class ToDoGUI:
    """GUI interface for the To-Do List application using Tkinter."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do List Application")
        self.root.geometry("900x650")
        self.root.minsize(800, 600)
        
        self.todo_list = ToDoList()
        self.current_filter = "All"
        
        # Set style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        self.bg_color = "#f0f0f0"
        self.primary_color = "#2196F3"
        self.secondary_color = "#FF9800"
        self.danger_color = "#F44336"
        self.success_color = "#4CAF50"
        
        self.root.configure(bg=self.bg_color)
        
        self.setup_ui()
        self.refresh_task_list()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Header
        header_frame = tk.Frame(self.root, bg=self.primary_color, height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_font = tkFont.Font(family="Helvetica", size=24, weight="bold")
        title_label = tk.Label(header_frame, text="📋 To-Do List", 
                              font=title_font, bg=self.primary_color, fg="white")
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Filters and Statistics
        left_panel = tk.Frame(main_container, bg="white", width=200)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        self.setup_left_panel(left_panel)
        
        # Right panel - Tasks and Buttons
        right_panel = tk.Frame(main_container, bg=self.bg_color)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.setup_right_panel(right_panel)
    
    def setup_left_panel(self, parent):
        """Setup the left sidebar with filters and statistics."""
        # Filters section
        filter_label = tk.Label(parent, text="Filters", font=("Helvetica", 12, "bold"),
                               bg="white", fg=self.primary_color)
        filter_label.pack(pady=10)
        
        filters = ["All", "Pending", "In Progress", "Completed", "High Priority", "Medium Priority", "Low Priority"]
        
        for filter_name in filters:
            btn = tk.Button(parent, text=filter_name, width=20,
                           command=lambda f=filter_name: self.apply_filter(f),
                           bg=self.primary_color if filter_name == "All" else "white",
                           fg="white" if filter_name == "All" else self.primary_color,
                           relief=tk.FLAT, padx=10, pady=8)
            btn.pack(pady=5, padx=10)
            if filter_name == "All":
                self.all_filter_btn = btn
        
        # Statistics section
        tk.Frame(parent, height=2, bg="#ddd").pack(fill=tk.X, pady=20, padx=10)
        
        stats_label = tk.Label(parent, text="Statistics", font=("Helvetica", 12, "bold"),
                              bg="white", fg=self.primary_color)
        stats_label.pack(pady=10)
        
        self.stats_frame = tk.Frame(parent, bg="white")
        self.stats_frame.pack(fill=tk.X, padx=10)
    
    def setup_right_panel(self, parent):
        """Setup the right panel with task list and control buttons."""
        # Button frame
        button_frame = tk.Frame(parent, bg=self.bg_color)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        btn_font = ("Helvetica", 10)
        
        add_btn = tk.Button(button_frame, text="➕ Add Task", command=self.add_task_dialog,
                           bg=self.success_color, fg="white", font=btn_font,
                           relief=tk.FLAT, padx=15, pady=8)
        add_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = tk.Button(button_frame, text="🔄 Refresh", command=self.refresh_task_list,
                               bg=self.secondary_color, fg="white", font=btn_font,
                               relief=tk.FLAT, padx=15, pady=8)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        clear_filter_btn = tk.Button(button_frame, text="✕ Clear Filter", command=self.clear_filter,
                                    bg="#999", fg="white", font=btn_font,
                                    relief=tk.FLAT, padx=15, pady=8)
        clear_filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Task list frame
        list_frame = tk.Frame(parent, bg="white", relief=tk.SUNKEN, bd=1)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview for tasks
        self.task_tree = ttk.Treeview(list_frame, yscrollcommand=scrollbar.set, height=15)
        scrollbar.config(command=self.task_tree.yview)
        
        self.task_tree['columns'] = ('ID', 'Title', 'Priority', 'Status', 'Due Date')
        self.task_tree.column('#0', width=0, stretch=tk.NO)
        self.task_tree.column('ID', anchor=tk.W, width=40)
        self.task_tree.column('Title', anchor=tk.W, width=300)
        self.task_tree.column('Priority', anchor=tk.CENTER, width=80)
        self.task_tree.column('Status', anchor=tk.CENTER, width=100)
        self.task_tree.column('Due Date', anchor=tk.CENTER, width=120)
        
        self.task_tree.heading('#0', text='', anchor=tk.W)
        self.task_tree.heading('ID', text='ID', anchor=tk.W)
        self.task_tree.heading('Title', text='Title', anchor=tk.W)
        self.task_tree.heading('Priority', text='Priority', anchor=tk.CENTER)
        self.task_tree.heading('Status', text='Status', anchor=tk.CENTER)
        self.task_tree.heading('Due Date', text='Due Date', anchor=tk.CENTER)
        
        self.task_tree.pack(fill=tk.BOTH, expand=True)
        self.task_tree.bind('<Button-3>', self.show_context_menu)
        
        # Task details frame
        details_frame = tk.Frame(parent, bg=self.bg_color)
        details_frame.pack(fill=tk.X, pady=10)
        
        self.details_label = tk.Label(details_frame, text="Select a task to view details",
                                     bg=self.bg_color, fg="#666", font=("Helvetica", 9))
        self.details_label.pack(anchor=tk.W)
        
        self.task_tree.bind('<<TreeviewSelect>>', self.on_task_select)
    
    def on_task_select(self, event):
        """Handle task selection in treeview."""
        selection = self.task_tree.selection()
        if selection:
            item_id = selection[0]
            values = self.task_tree.item(item_id, 'values')
            if values:
                task_id = int(values[0])
                task = self.todo_list.get_task_by_id(task_id)
                if task:
                    details = f"Description: {task.description or 'N/A'} | Created: {task.created_at}"
                    self.details_label.config(text=details)
    
    def show_context_menu(self, event):
        """Show context menu for task operations."""
        item = self.task_tree.selection()
        if not item:
            return
        
        context_menu = tk.Menu(self.root, tearoff=False)
        values = self.task_tree.item(item[0], 'values')
        task_id = int(values[0])
        
        context_menu.add_command(label="Edit Task", command=lambda: self.edit_task(task_id))
        context_menu.add_command(label="Mark as Complete", command=lambda: self.mark_complete(task_id))
        context_menu.add_command(label="Mark as In Progress", command=lambda: self.mark_in_progress(task_id))
        context_menu.add_separator()
        context_menu.add_command(label="Delete Task", command=lambda: self.delete_task(task_id))
        
        context_menu.post(event.x_root, event.y_root)
    
    def add_task_dialog(self):
        """Open dialog to add a new task."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Task")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        
        # Title
        tk.Label(dialog, text="Task Title:", font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        title_entry = tk.Entry(dialog, width=35, font=("Helvetica", 10))
        title_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Description
        tk.Label(dialog, text="Description:", font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        description_text = tk.Text(dialog, width=35, height=4, font=("Helvetica", 9))
        description_text.grid(row=1, column=1, padx=10, pady=10)
        
        # Priority
        tk.Label(dialog, text="Priority:", font=("Helvetica", 10, "bold")).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.StringVar(value="Medium")
        priority_combo = ttk.Combobox(dialog, textvariable=priority_var, values=["High", "Medium", "Low"], width=32, state="readonly")
        priority_combo.grid(row=2, column=1, padx=10, pady=10)
        
        # Due Date
        tk.Label(dialog, text="Due Date (YYYY-MM-DD):", font=("Helvetica", 10, "bold")).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        due_date_entry = tk.Entry(dialog, width=35, font=("Helvetica", 10))
        due_date_entry.grid(row=3, column=1, padx=10, pady=10)
        
        def save_task():
            title = title_entry.get().strip()
            if not title:
                messagebox.showerror("Error", "Task title cannot be empty!")
                return
            
            description = description_text.get("1.0", tk.END).strip()
            priority = priority_var.get()
            due_date = due_date_entry.get().strip()
            
            try:
                self.todo_list.add_task(title, description, priority, due_date)
                messagebox.showinfo("Success", "Task added successfully!")
                self.refresh_task_list()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        # Buttons
        save_btn = tk.Button(dialog, text="Save Task", command=save_task, 
                            bg=self.success_color, fg="white", font=("Helvetica", 10),
                            padx=20, pady=8, relief=tk.FLAT)
        save_btn.grid(row=4, column=0, columnspan=2, pady=20)
    
    def edit_task(self, task_id):
        """Open dialog to edit a task."""
        task = self.todo_list.get_task_by_id(task_id)
        if not task:
            messagebox.showerror("Error", "Task not found!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Task")
        dialog.geometry("400x400")
        dialog.resizable(False, False)
        
        # Title
        tk.Label(dialog, text="Task Title:", font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        title_entry = tk.Entry(dialog, width=35, font=("Helvetica", 10))
        title_entry.insert(0, task.title)
        title_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Description
        tk.Label(dialog, text="Description:", font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        description_text = tk.Text(dialog, width=35, height=4, font=("Helvetica", 9))
        description_text.insert("1.0", task.description)
        description_text.grid(row=1, column=1, padx=10, pady=10)
        
        # Priority
        tk.Label(dialog, text="Priority:", font=("Helvetica", 10, "bold")).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.StringVar(value=task.priority)
        priority_combo = ttk.Combobox(dialog, textvariable=priority_var, values=["High", "Medium", "Low"], width=32, state="readonly")
        priority_combo.grid(row=2, column=1, padx=10, pady=10)
        
        # Due Date
        tk.Label(dialog, text="Due Date (YYYY-MM-DD):", font=("Helvetica", 10, "bold")).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        due_date_entry = tk.Entry(dialog, width=35, font=("Helvetica", 10))
        due_date_entry.insert(0, task.due_date)
        due_date_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Status
        tk.Label(dialog, text="Status:", font=("Helvetica", 10, "bold")).grid(row=4, column=0, sticky=tk.W, padx=10, pady=10)
        status_var = tk.StringVar(value=task.status)
        status_combo = ttk.Combobox(dialog, textvariable=status_var, values=["Pending", "In Progress", "Completed"], width=32, state="readonly")
        status_combo.grid(row=4, column=1, padx=10, pady=10)
        
        def update_task():
            title = title_entry.get().strip()
            if not title:
                messagebox.showerror("Error", "Task title cannot be empty!")
                return
            
            description = description_text.get("1.0", tk.END).strip()
            priority = priority_var.get()
            due_date = due_date_entry.get().strip()
            status = status_var.get()
            
            try:
                self.todo_list.update_task(task_id, title=title, description=description,
                                          priority=priority, due_date=due_date, status=status)
                messagebox.showinfo("Success", "Task updated successfully!")
                self.refresh_task_list()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        # Buttons
        update_btn = tk.Button(dialog, text="Update Task", command=update_task,
                              bg=self.secondary_color, fg="white", font=("Helvetica", 10),
                              padx=20, pady=8, relief=tk.FLAT)
        update_btn.grid(row=5, column=0, columnspan=2, pady=20)
    
    def delete_task(self, task_id):
        """Delete a task after confirmation."""
        task = self.todo_list.get_task_by_id(task_id)
        if not task:
            messagebox.showerror("Error", "Task not found!")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Delete task '{task.title}'?"):
            self.todo_list.delete_task(task_id)
            self.refresh_task_list()
            messagebox.showinfo("Success", "Task deleted successfully!")
    
    def mark_complete(self, task_id):
        """Mark a task as completed."""
        task = self.todo_list.mark_complete(task_id)
        if task:
            self.refresh_task_list()
            messagebox.showinfo("Success", f"Task '{task.title}' marked as completed!")
    
    def mark_in_progress(self, task_id):
        """Mark a task as in progress."""
        task = self.todo_list.mark_in_progress(task_id)
        if task:
            self.refresh_task_list()
            messagebox.showinfo("Success", f"Task '{task.title}' marked as in progress!")
    
    def apply_filter(self, filter_name):
        """Apply filter to task list."""
        self.current_filter = filter_name
        self.refresh_task_list()
    
    def clear_filter(self):
        """Clear filter and show all tasks."""
        self.current_filter = "All"
        self.refresh_task_list()
    
    def refresh_task_list(self):
        """Refresh the task list display."""
        # Clear existing items
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        # Get tasks based on filter
        if self.current_filter == "All":
            tasks = self.todo_list.get_all_tasks()
        elif self.current_filter == "Pending":
            tasks = self.todo_list.get_tasks_by_status("Pending")
        elif self.current_filter == "In Progress":
            tasks = self.todo_list.get_tasks_by_status("In Progress")
        elif self.current_filter == "Completed":
            tasks = self.todo_list.get_tasks_by_status("Completed")
        elif self.current_filter == "High Priority":
            tasks = self.todo_list.get_tasks_by_priority("High")
        elif self.current_filter == "Medium Priority":
            tasks = self.todo_list.get_tasks_by_priority("Medium")
        elif self.current_filter == "Low Priority":
            tasks = self.todo_list.get_tasks_by_priority("Low")
        else:
            tasks = self.todo_list.get_all_tasks()
        
        # Add tasks to treeview
        for task in tasks:
            status_icon = "✓" if task.status == "Completed" else "○"
            priority_icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(task.priority, "⚪")
            
            self.task_tree.insert('', 'end', values=(
                task.task_id,
                task.title,
                f"{priority_icon} {task.priority}",
                task.status,
                task.due_date or "N/A"
            ))
        
        # Update statistics
        self.update_statistics()
    
    def update_statistics(self):
        """Update and display statistics."""
        # Clear previous stats
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        
        stats = self.todo_list.get_statistics()
        
        stat_configs = [
            ("Total Tasks", stats['total'], self.primary_color),
            ("Completed", stats['completed'], self.success_color),
            ("In Progress", stats['in_progress'], self.secondary_color),
            ("Pending", stats['pending'], "#999"),
        ]
        
        for stat_name, stat_value, color in stat_configs:
            stat_box = tk.Frame(self.stats_frame, bg=color, relief=tk.RAISED, bd=1)
            stat_box.pack(fill=tk.X, pady=5)
            
            tk.Label(stat_box, text=stat_name, font=("Helvetica", 9),
                    bg=color, fg="white").pack(side=tk.LEFT, padx=10, pady=5)
            tk.Label(stat_box, text=str(stat_value), font=("Helvetica", 16, "bold"),
                    bg=color, fg="white").pack(side=tk.RIGHT, padx=10, pady=5)


def main():
    """Entry point of the application."""
    root = tk.Tk()
    app = ToDoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
