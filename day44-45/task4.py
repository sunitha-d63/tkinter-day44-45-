import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SQLite Todo Application")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.init_db()

        self.current_task_id = None
        
        self.configure_styles()

        self.create_main_frame()
        
        self.load_tasks()
        
        self.task_entry.focus()

    def configure_styles(self):
        style = ttk.Style()
        style.configure("Title.TLabel", font=("Arial", 16, "bold"))
        style.configure("TButton", font=("Arial", 10))
        style.configure("Treeview", font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
        
    def create_main_frame(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(main_frame, text="Todo Application", style="Title.TLabel")
        title_label.pack(pady=(0, 20))

        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(input_frame, text="New Task:").pack(anchor=tk.W)
        self.task_var = tk.StringVar()
        self.task_entry = ttk.Entry(input_frame, textvariable=self.task_var, font=("Arial", 11))
        self.task_entry.pack(fill=tk.X, pady=5)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        priority_frame = ttk.Frame(input_frame)
        priority_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(priority_frame, text="Priority:").pack(side=tk.LEFT)
        self.priority_var = tk.StringVar(value="Medium")
        priority_combo = ttk.Combobox(priority_frame, textvariable=self.priority_var, 
                                     values=["Low", "Medium", "High"], state="readonly", width=15)
        priority_combo.pack(side=tk.LEFT, padx=(5, 0))

        due_date_frame = ttk.Frame(input_frame)
        due_date_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(due_date_frame, text="Due Date (YYYY-MM-DD):").pack(side=tk.LEFT)
        self.due_date_var = tk.StringVar()
        due_date_entry = ttk.Entry(due_date_frame, textvariable=self.due_date_var, width=15)
        due_date_entry.pack(side=tk.LEFT, padx=(5, 0))

        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.add_btn = ttk.Button(button_frame, text="Add Task", command=self.add_task)
        self.add_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.update_btn = ttk.Button(button_frame, text="Update Task", command=self.update_task, state=tk.DISABLED)
        self.update_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="Clear Form", command=self.clear_form)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=(5, 0))
        search_entry.bind("<KeyRelease>", self.search_tasks)

        filter_frame = ttk.Frame(main_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Filter by:").pack(side=tk.LEFT)
        
        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, 
                                   values=["All", "Pending", "Completed", "High Priority", "Overdue"], 
                                   state="readonly", width=15)
        filter_combo.pack(side=tk.LEFT, padx=(5, 0))
        filter_combo.bind("<<ComboboxSelected>>", self.filter_tasks)

        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "task", "priority", "status", "created", "due_date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)

        self.tree.heading("id", text="ID", anchor=tk.W)
        self.tree.heading("task", text="Task", anchor=tk.W)
        self.tree.heading("priority", text="Priority", anchor=tk.W)
        self.tree.heading("status", text="Status", anchor=tk.W)
        self.tree.heading("created", text="Created", anchor=tk.W)
        self.tree.heading("due_date", text="Due Date", anchor=tk.W)

        self.tree.column("id", width=40, minwidth=40)
        self.tree.column("task", width=250, minwidth=150)
        self.tree.column("priority", width=80, minwidth=80)
        self.tree.column("status", width=80, minwidth=80)
        self.tree.column("created", width=100, minwidth=100)
        self.tree.column("due_date", width=100, minwidth=100)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self.on_task_select)

        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.complete_btn = ttk.Button(action_frame, text="Mark Complete", command=self.mark_complete)
        self.complete_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_btn = ttk.Button(action_frame, text="Delete Task", command=self.delete_task)
        self.delete_btn.pack(side=tk.LEFT, padx=5)

        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def init_db(self):
        """Initialize the SQLite database"""
        self.conn = sqlite3.connect('todo_app.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                status TEXT DEFAULT 'Pending',
                created_date TEXT NOT NULL,
                due_date TEXT
            )
        ''')
        self.conn.commit()

    def add_task(self):
        """Add a new task to the database"""
        task = self.task_var.get().strip()
        priority = self.priority_var.get()
        due_date = self.due_date_var.get().strip()
        
        if not task:
            messagebox.showwarning("Input Error", "Please enter a task description")
            return

        if due_date:
            try:
                datetime.datetime.strptime(due_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showwarning("Input Error", "Due date must be in YYYY-MM-DD format")
                return
        
        created_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            self.cursor.execute(
                'INSERT INTO tasks (task, priority, created_date, due_date) VALUES (?, ?, ?, ?)',
                (task, priority, created_date, due_date if due_date else None)
            )
            self.conn.commit()
            
            self.clear_form()
            self.load_tasks()
            self.status_var.set("Task added successfully")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to add task: {e}")

    def update_task(self):
        if not self.current_task_id:
            return
            
        task = self.task_var.get().strip()
        priority = self.priority_var.get()
        due_date = self.due_date_var.get().strip()
        
        if not task:
            messagebox.showwarning("Input Error", "Please enter a task description")
            return

        if due_date:
            try:
                datetime.datetime.strptime(due_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showwarning("Input Error", "Due date must be in YYYY-MM-DD format")
                return
        
        try:
            self.cursor.execute(
                'UPDATE tasks SET task = ?, priority = ?, due_date = ? WHERE id = ?',
                (task, priority, due_date if due_date else None, self.current_task_id)
            )
            self.conn.commit()
            
            self.clear_form()
            self.load_tasks()
            self.status_var.set("Task updated successfully")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to update task: {e}")

    def delete_task(self):
        if not self.current_task_id:
            messagebox.showwarning("Selection Error", "Please select a task to delete")
            return
            
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            try:
                self.cursor.execute('DELETE FROM tasks WHERE id = ?', (self.current_task_id,))
                self.conn.commit()
                
                self.clear_form()
                self.load_tasks()
                self.status_var.set("Task deleted successfully")
                
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", f"Failed to delete task: {e}")

    def mark_complete(self):
        if not self.current_task_id:
            messagebox.showwarning("Selection Error", "Please select a task to mark as complete")
            return
            
        try:
            self.cursor.execute(
                'UPDATE tasks SET status = ? WHERE id = ?',
                ('Completed', self.current_task_id)
            )
            self.conn.commit()
            
            self.load_tasks()
            self.status_var.set("Task marked as complete")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to update task: {e}")

    def load_tasks(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            self.cursor.execute('SELECT * FROM tasks ORDER BY created_date DESC')
            tasks = self.cursor.fetchall()
            
            for task in tasks:
                task_id, task_text, priority, status, created, due_date = task

                created_formatted = created[:10]  
                due_display = due_date[:10] if due_date else "-"

                self.tree.insert("", "end", values=(
                    task_id, task_text, priority, status, created_formatted, due_display
                ))
                
            self.status_var.set(f"Loaded {len(tasks)} tasks")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to load tasks: {e}")

    def search_tasks(self, event=None):
        """Search tasks based on the search term"""
        search_term = self.search_var.get().strip()

        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            if search_term:
                self.cursor.execute(
                    'SELECT * FROM tasks WHERE task LIKE ? ORDER BY created_date DESC',
                    (f'%{search_term}%',)
                )
            else:
                self.cursor.execute('SELECT * FROM tasks ORDER BY created_date DESC')
                
            tasks = self.cursor.fetchall()
            
            for task in tasks:
                task_id, task_text, priority, status, created, due_date = task

                created_formatted = created[:10]
                due_display = due_date[:10] if due_date else "-"

                self.tree.insert("", "end", values=(
                    task_id, task_text, priority, status, created_formatted, due_display
                ))
                
            self.status_var.set(f"Found {len(tasks)} tasks")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to search tasks: {e}")

    def filter_tasks(self, event=None):
        filter_type = self.filter_var.get()

        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            if filter_type == "All":
                self.cursor.execute('SELECT * FROM tasks ORDER BY created_date DESC')
            elif filter_type == "Pending":
                self.cursor.execute('SELECT * FROM tasks WHERE status = ? ORDER BY created_date DESC', ('Pending',))
            elif filter_type == "Completed":
                self.cursor.execute('SELECT * FROM tasks WHERE status = ? ORDER BY created_date DESC', ('Completed',))
            elif filter_type == "High Priority":
                self.cursor.execute('SELECT * FROM tasks WHERE priority = ? ORDER BY created_date DESC', ('High',))
            elif filter_type == "Overdue":
                today = datetime.datetime.now().strftime('%Y-%m-%d')
                self.cursor.execute(
                    'SELECT * FROM tasks WHERE due_date < ? AND status = ? ORDER BY due_date ASC',
                    (today, 'Pending')
                )
                
            tasks = self.cursor.fetchall()
            
            for task in tasks:
                task_id, task_text, priority, status, created, due_date = task

                created_formatted = created[:10]
                due_display = due_date[:10] if due_date else "-"
                self.tree.insert("", "end", values=(
                    task_id, task_text, priority, status, created_formatted, due_display
                ))
                
            self.status_var.set(f"Showing {len(tasks)} {filter_type.lower()} tasks")
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to filter tasks: {e}")

    def on_task_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, 'values')
            if values:
                self.current_task_id = values[0]
                self.task_var.set(values[1])
                self.priority_var.set(values[2])
                self.due_date_var.set(values[5] if values[5] != "-" else "")
                
                self.update_btn.config(state=tk.NORMAL)
                self.status_var.set(f"Selected task: {values[1]}")

    def clear_form(self):
        self.current_task_id = None
        self.task_var.set("")
        self.priority_var.set("Medium")
        self.due_date_var.set("")
        
        self.update_btn.config(state=tk.DISABLED)
        self.tree.selection_remove(self.tree.selection())
        self.status_var.set("Form cleared")

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()