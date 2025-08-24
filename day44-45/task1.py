import tkinter as tk
from tkinter import ttk, messagebox
import re

class DynamicForm:
    def __init__(self, root):
        self.root = root
        self.root.title("Dynamic Form")
        self.root.geometry("400x250")
        self.root.resizable(False, False)

        style = ttk.Style()
        style.configure("TLabel", font=("Arial", 10))
        style.configure("TEntry", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"))

        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        title_label = ttk.Label(main_frame, text="Please fill out the form:", font=("Arial", 12, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 15))

        name_label = ttk.Label(main_frame, text="Name:")
        name_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=30)
        self.name_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.name_entry.bind("<KeyRelease>", self.validate_form)

        email_label = ttk.Label(main_frame, text="Email:")
        email_label.grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.email_var = tk.StringVar()
        self.email_entry = ttk.Entry(main_frame, textvariable=self.email_var, width=30)
        self.email_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.email_entry.bind("<KeyRelease>", self.validate_form)

        self.status_var = tk.StringVar()
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var, foreground="red")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=10)
 
        self.submit_button = ttk.Button(main_frame, text="Submit", state="disabled", command=self.submit_form)
        self.submit_button.grid(row=4, column=0, columnspan=2, pady=15)

        main_frame.columnconfigure(1, weight=1)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
   
        self.name_entry.focus()
    
    def validate_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_form(self, event=None):
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()

        if not name:
            self.status_var.set("Name is required")
            self.submit_button.config(state="disabled")
            return

        if not email:
            self.status_var.set("Email is required")
            self.submit_button.config(state="disabled")
            return
        
        if not self.validate_email(email):
            self.status_var.set("Please enter a valid email address")
            self.submit_button.config(state="disabled")
            return

        self.status_var.set("")
        self.submit_button.config(state="normal")
    
    def submit_form(self):
        """Handle form submission"""
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        
        messagebox.showinfo("Form Submitted", 
                           f"Thank you for submitting the form!\n\nName: {name}\nEmail: {email}")

        self.name_var.set("")
        self.email_var.set("")
        self.submit_button.config(state="disabled")
        self.name_entry.focus()

if __name__ == "__main__":
    root = tk.Tk()
    app = DynamicForm(root)
    root.mainloop()