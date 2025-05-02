import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
import os
import json
import hashlib

# Configure appearance
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# User data file
USER_FILE = "users.json"

class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("Business Tendency Survey - Login")
        self.geometry("500x400")
        self.minsize(500, 400)
        
        # Create variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        
        # Set up the UI
        self.setup_ui()
        
        # Load users if file exists
        self.load_users()
    
    def setup_ui(self):
        # Create main frame
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Business Tendency Survey",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(pady=(20, 5))
        
        self.subtitle_label = ctk.CTkLabel(
            self.main_frame,
            text="Login to your account",
            font=ctk.CTkFont(size=16)
        )
        self.subtitle_label.pack(pady=(0, 30))
        
        # Username
        self.username_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.username_frame.pack(fill=tk.X, padx=30, pady=(0, 15))
        
        self.username_label = ctk.CTkLabel(
            self.username_frame,
            text="Username:",
            font=ctk.CTkFont(size=14)
        )
        self.username_label.pack(anchor="w", padx=5, pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(
            self.username_frame,
            textvariable=self.username_var,
            placeholder_text="Enter your username",
            width=300,
            height=40,
            border_width=1
        )
        self.username_entry.pack(fill=tk.X)
        
        # Password
        self.password_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.password_frame.pack(fill=tk.X, padx=30, pady=(0, 25))
        
        self.password_label = ctk.CTkLabel(
            self.password_frame,
            text="Password:",
            font=ctk.CTkFont(size=14)
        )
        self.password_label.pack(anchor="w", padx=5, pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            self.password_frame,
            textvariable=self.password_var,
            placeholder_text="Enter your password",
            width=300,
            height=40,
            border_width=1,
            show="•"
        )
        self.password_entry.pack(fill=tk.X)
        
        # Login Button
        self.login_button = ctk.CTkButton(
            self.main_frame,
            text="Login",
            command=self.on_login,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=200,
            height=40
        )
        self.login_button.pack(pady=(0, 15))
        
        # Register link
        self.register_label = ctk.CTkLabel(
            self.main_frame,
            text="Don't have an account? Register here",
            font=ctk.CTkFont(size=12, underline=True),
            text_color=["#0000EE", "#4DA8DA"]
        )
        self.register_label.pack()
        self.register_label.bind("<Button-1>", self.show_register_dialog)
    
    def load_users(self):
        """Load users from JSON file"""
        self.users = {}
        if os.path.exists(USER_FILE):
            try:
                with open(USER_FILE, "r") as f:
                    self.users = json.load(f)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load user data: {e}")
        else:
            # Create default admin account if no user file exists
            admin_pass = self.hash_password("admin")
            self.users = {
                "admin": {
                    "password": admin_pass,
                    "role": "admin",
                    "name": "Administrator"
                },
                "data_entry": {
                    "password": self.hash_password("data_entry"),
                    "role": "data_entry",
                    "name": "Data Entry User"
                },
                "visualizer": {
                    "password": self.hash_password("visualizer"),
                    "role": "visualizer",
                    "name": "Data Visualization User"
                }
            }
            self.save_users()
    
    def save_users(self):
        """Save users to JSON file"""
        try:
            with open(USER_FILE, "w") as f:
                json.dump(self.users, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save user data: {e}")
    
    def hash_password(self, password):
        """Hash a password for storing"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def on_login(self):
        """Handle login button click"""
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        if username not in self.users:
            messagebox.showerror("Error", "Invalid username or password")
            return
        
        stored_password = self.users[username]["password"]
        entered_password_hash = self.hash_password(password)
        
        if entered_password_hash != stored_password:
            messagebox.showerror("Error", "Invalid username or password")
            return
        
        # Login successful
        user_role = self.users[username]["role"]
        user_name = self.users[username]["name"]
        
        messagebox.showinfo("Success", f"Welcome, {user_name}!")
        
        # Close login window and start the appropriate module
        self.destroy()
        self.launch_appropriate_module(user_role, username, user_name)
    
    def launch_appropriate_module(self, role, username, user_name):
        """Launch the appropriate module based on user role"""
        if role == "admin":
            # Admin can access both data entry and visualization
            self.show_role_selection_dialog(username, user_name)
        elif role == "data_entry":
            # Launch data entry module
            self.launch_data_entry_module(username, user_name)
        elif role == "visualizer":
            # Launch visualization module
            self.launch_visualization_module(username, user_name)
    
    def show_role_selection_dialog(self, username, user_name):
        """Show dialog for admins to choose their role"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Select Role")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.grab_set()  # Make the dialog modal
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_width()) // 2
        y = (dialog.winfo_screenheight() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Title
        title_label = ctk.CTkLabel(
            dialog,
            text=f"Welcome, {user_name}",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 10))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            dialog,
            text="Select the module you want to access:",
            font=ctk.CTkFont(size=14)
        )
        subtitle_label.pack(pady=(0, 20))
        
        # Button frame
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(fill=tk.X, padx=20)
        
        # Data Entry button
        data_entry_button = ctk.CTkButton(
            button_frame,
            text="Data Entry",
            command=lambda: self.on_role_selected(dialog, "data_entry", username, user_name)
        )
        data_entry_button.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        # Visualization button
        visualization_button = ctk.CTkButton(
            button_frame,
            text="Visualization",
            command=lambda: self.on_role_selected(dialog, "visualizer", username, user_name)
        )
        visualization_button.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # Configure grid weights
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
    
    def on_role_selected(self, dialog, role, username, user_name):
        """Handle role selection"""
        dialog.destroy()
        if role == "data_entry":
            self.launch_data_entry_module(username, user_name)
        else:
            self.launch_visualization_module(username, user_name)
    
    def launch_data_entry_module(self, username, user_name):
        """Launch the data entry module"""
        from data_entry import DataEntryApp
        app = DataEntryApp(username, user_name)
        app.mainloop()
    
    def launch_visualization_module(self, username, user_name):
        """Launch the visualization module"""
        import main
        app = main.BusinessTendencySurveyApp(username, user_name)
        app.mainloop()
    
    def show_register_dialog(self, event=None):
        """Show registration dialog"""
        register_dialog = ctk.CTkToplevel(self)
        register_dialog.title("Register New User")
        register_dialog.geometry("450x500")
        register_dialog.resizable(False, False)
        register_dialog.grab_set()  # Make the dialog modal
        
        # Center the dialog
        register_dialog.update_idletasks()
        x = (register_dialog.winfo_screenwidth() - register_dialog.winfo_width()) // 2
        y = (register_dialog.winfo_screenheight() - register_dialog.winfo_height()) // 2
        register_dialog.geometry(f"+{x}+{y}")
        
        # Variables
        fullname_var = tk.StringVar()
        username_var = tk.StringVar()
        password_var = tk.StringVar()
        confirm_password_var = tk.StringVar()
        role_var = tk.StringVar(value="visualizer")
        
        # Title
        title_label = ctk.CTkLabel(
            register_dialog,
            text="Register New User",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(20, 25))
        
        # Form Frame
        form_frame = ctk.CTkFrame(register_dialog, fg_color="transparent")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=0)
        
        # Full Name
        fullname_label = ctk.CTkLabel(
            form_frame,
            text="Full Name:",
            font=ctk.CTkFont(size=14)
        )
        fullname_label.pack(anchor="w", pady=(0, 5))
        
        fullname_entry = ctk.CTkEntry(
            form_frame,
            textvariable=fullname_var,
            placeholder_text="Enter your full name",
            width=350,
            height=35
        )
        fullname_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Username
        username_label = ctk.CTkLabel(
            form_frame,
            text="Username:",
            font=ctk.CTkFont(size=14)
        )
        username_label.pack(anchor="w", pady=(0, 5))
        
        username_entry = ctk.CTkEntry(
            form_frame,
            textvariable=username_var,
            placeholder_text="Choose a username",
            width=350,
            height=35
        )
        username_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Password
        password_label = ctk.CTkLabel(
            form_frame,
            text="Password:",
            font=ctk.CTkFont(size=14)
        )
        password_label.pack(anchor="w", pady=(0, 5))
        
        password_entry = ctk.CTkEntry(
            form_frame,
            textvariable=password_var,
            placeholder_text="Create a password",
            width=350,
            height=35,
            show="•"
        )
        password_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Confirm Password
        confirm_password_label = ctk.CTkLabel(
            form_frame,
            text="Confirm Password:",
            font=ctk.CTkFont(size=14)
        )
        confirm_password_label.pack(anchor="w", pady=(0, 5))
        
        confirm_password_entry = ctk.CTkEntry(
            form_frame,
            textvariable=confirm_password_var,
            placeholder_text="Confirm your password",
            width=350,
            height=35,
            show="•"
        )
        confirm_password_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Role Selection
        role_label = ctk.CTkLabel(
            form_frame,
            text="Account Type:",
            font=ctk.CTkFont(size=14)
        )
        role_label.pack(anchor="w", pady=(0, 5))
        
        role_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        role_frame.pack(fill=tk.X, pady=(0, 20))
        
        role_data_entry = ctk.CTkRadioButton(
            role_frame,
            text="Data Entry",
            variable=role_var,
            value="data_entry"
        )
        role_data_entry.grid(row=0, column=0, padx=(0, 20))
        
        role_visualizer = ctk.CTkRadioButton(
            role_frame,
            text="Data Visualization",
            variable=role_var,
            value="visualizer"
        )
        role_visualizer.grid(row=0, column=1)
        
        # Buttons
        button_frame = ctk.CTkFrame(register_dialog, fg_color="transparent")
        button_frame.pack(fill=tk.X, padx=30, pady=20)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=register_dialog.destroy,
            fg_color="gray",
            hover_color="#555555",
            width=120
        )
        cancel_button.grid(row=0, column=0, padx=(0, 10))
        
        register_button = ctk.CTkButton(
            button_frame,
            text="Register",
            command=lambda: self.register_user(
                register_dialog,
                fullname_var.get(),
                username_var.get(),
                password_var.get(),
                confirm_password_var.get(),
                role_var.get()
            ),
            width=200
        )
        register_button.grid(row=0, column=1)
        
        # Configure grid
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=2)
    
    def register_user(self, dialog, fullname, username, password, confirm_password, role):
        """Register a new user"""
        # Validate input
        if not fullname or not username or not password or not confirm_password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if username in self.users:
            messagebox.showerror("Error", "Username already exists")
            return
        
        # Add user
        password_hash = self.hash_password(password)
        self.users[username] = {
            "password": password_hash,
            "role": role,
            "name": fullname
        }
        
        # Save users
        self.save_users()
        
        messagebox.showinfo("Success", "User registered successfully")
        dialog.destroy()

# Run the application if executed directly
if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()