import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import pandas as pd
import threading
import os
from utils.db_helper import fetch_data
from utils.plotting import question_mappings, create_plot

# Set appearance mode and default color theme
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# Sector mapping for database tables
sector_mapping = {
    "c_BusinessSituationAnalysis": "Construction Sector",
    "t_BusinessSituationAnalysis": "Transport Sector",
    "f_BusinessSituationAnalysis": "Financial Sector",
    "a_BusinessSituationAnalysis": "Accommodation Sector",
    "w_BusinessSituationAnalysis": "Wholesale and Retail Sector",
}

class BusinessTendencySurveyApp(ctk.CTk):
    def __init__(self, username=None, user_name=None):
        super().__init__()
        
        # Store user info if provided
        self.username = username
        self.user_name = user_name if user_name else "Guest User"
        
        # Configure window
        self.title("Business Tendency Survey Analyzer")
        self.geometry("1280x720")
        self.minsize(1024, 640)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Set app icon if available
        try:
            self.iconbitmap("generated-icon.png")
        except:
            pass
        
        # Create variables for UI elements
        self.sector_var = tk.StringVar(value="All")
        self.question_var = tk.StringVar(value="All")
        self.plot_type_var = tk.StringVar(value="bar")
        self.numbering_var = tk.StringVar(value="Counts")
        
        # Set up the UI layout
        self.setup_ui()
        
        # Initialize plot data
        self.all_data = pd.DataFrame()
        self.load_initial_data()

    def setup_ui(self):
        # Create a main frame that fills the window
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header with user info and logout button
        self.header_frame = ctk.CTkFrame(self.main_frame)
        self.header_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # User info
        if self.username:
            self.user_info_label = ctk.CTkLabel(
                self.header_frame,
                text=f"Logged in as: {self.user_name}",
                font=ctk.CTkFont(size=12)
            )
            self.user_info_label.pack(side=tk.LEFT, padx=10)
            
            # Logout button
            self.logout_button = ctk.CTkButton(
                self.header_frame,
                text="Logout",
                command=self.logout,
                width=100,
                height=30,
                fg_color="#DD4444",
                hover_color="#BB2222"
            )
            self.logout_button.pack(side=tk.RIGHT, padx=10)
        
        # Create the title label
        self.title_label = ctk.CTkLabel(
            self.main_frame, 
            text="Business Tendency Survey Analysis Dashboard",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_label.pack(pady=(15, 20))
        
        # Create a control panel frame
        self.control_frame = ctk.CTkFrame(self.main_frame)
        self.control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Create two rows for controls
        self.controls_row1 = ctk.CTkFrame(self.control_frame)
        self.controls_row1.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        self.controls_row2 = ctk.CTkFrame(self.control_frame)
        self.controls_row2.pack(fill=tk.X, padx=10, pady=(5, 10))
        
        # Row 1: Sector and Question selection
        # Sector selection
        self.sector_label = ctk.CTkLabel(
            self.controls_row1, 
            text="Select Sector:",
            font=ctk.CTkFont(size=14)
        )
        self.sector_label.pack(side=tk.LEFT, padx=(10, 5), pady=10)
        
        self.sector_dropdown = ctk.CTkOptionMenu(
            self.controls_row1,
            values=['All', 'Construction Sector', 'Transport Sector',
                    'Financial Sector', 'Accommodation Sector', 'Wholesale and Retail Sector'],
            variable=self.sector_var,
            width=250,
            dynamic_resizing=False
        )
        self.sector_dropdown.pack(side=tk.LEFT, padx=(0, 20), pady=10)
        
        # Create and add tooltip to sector dropdown
        self.create_tooltip(self.sector_dropdown, "Select a specific sector or 'All' to view data across sectors")
        
        # Question selection
        self.question_label = ctk.CTkLabel(
            self.controls_row1, 
            text="Select Question:",
            font=ctk.CTkFont(size=14)
        )
        self.question_label.pack(side=tk.LEFT, padx=(10, 5), pady=10)
        
        self.question_dropdown = ctk.CTkOptionMenu(
            self.controls_row1,
            values=['All'] + [q['label'] for q in question_mappings.values()],
            variable=self.question_var,
            width=300,
            dynamic_resizing=False
        )
        self.question_dropdown.pack(side=tk.LEFT, padx=(0, 10), pady=10)
        
        # Create and add tooltip to question dropdown
        self.create_tooltip(self.question_dropdown, "Select a specific question to analyze or 'All' to view all questions")
        
        # Row 2: Plot type and numbering selection
        # Plot type selection
        self.plot_type_label = ctk.CTkLabel(
            self.controls_row2, 
            text="Plot Type:",
            font=ctk.CTkFont(size=14)
        )
        self.plot_type_label.pack(side=tk.LEFT, padx=(10, 5), pady=10)
        
        self.plot_type_dropdown = ctk.CTkOptionMenu(
            self.controls_row2,
            values=['bar', 'line', 'pie', 'stacked_bar'],
            variable=self.plot_type_var,
            width=150,
            dynamic_resizing=False
        )
        self.plot_type_dropdown.pack(side=tk.LEFT, padx=(0, 20), pady=10)
        
        # Create and add tooltip to plot type dropdown
        self.create_tooltip(self.plot_type_dropdown, "Select the type of chart to display the data")
        
        # Numbering selection
        self.numbering_label = ctk.CTkLabel(
            self.controls_row2, 
            text="Display Values As:",
            font=ctk.CTkFont(size=14)
        )
        self.numbering_label.pack(side=tk.LEFT, padx=(10, 5), pady=10)
        
        self.numbering_dropdown = ctk.CTkOptionMenu(
            self.controls_row2,
            values=['Counts', 'Percentages', 'Means'],
            variable=self.numbering_var,
            width=150,
            dynamic_resizing=False
        )
        self.numbering_dropdown.pack(side=tk.LEFT, padx=(0, 20), pady=10)
        
        # Create and add tooltip to numbering dropdown
        self.create_tooltip(self.numbering_dropdown, "Choose how to display values: raw counts, percentages, or means")
        
        # Analyze button
        self.analyze_button = ctk.CTkButton(
            self.controls_row2,
            text="Analyze and Plot",
            command=self.on_analyze_click,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=200,
            height=35
        )
        self.analyze_button.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Loading indicator
        self.loading_label = ctk.CTkLabel(
            self.controls_row2,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#FF9500"
        )
        self.loading_label.pack(side=tk.RIGHT, padx=5, pady=10)
        
        # Create a status bar
        self.status_frame = ctk.CTkFrame(self.main_frame, height=30)
        self.status_frame.pack(fill=tk.X, padx=10, pady=(0, 10), side=tk.BOTTOM)
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ready",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Create a frame for visualization
        self.viz_frame = ctk.CTkFrame(self.main_frame)
        self.viz_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add a welcome message and description to the visualization frame
        self.welcome_frame = ctk.CTkFrame(self.viz_frame, fg_color="transparent")
        self.welcome_frame.pack(fill=tk.BOTH, expand=True)
        
        self.welcome_label = ctk.CTkLabel(
            self.welcome_frame,
            text="Welcome to Business Tendency Survey Analyzer",
            font=ctk.CTkFont(size=24, weight="bold"),
            justify=tk.CENTER
        )
        self.welcome_label.pack(fill=tk.X, pady=(30, 10))
        
        description_text = """
        This tool allows you to visualize and analyze Business Tendency Survey data across different sectors.
        
        Survey responses are categorized as follows:
        • Business Situation: Good (1), Satisfactory (2), Bad (3)
        • Access to Credit: Easy (1), Normal (2), Difficult (3)
        • Volume Changes: Up (1), Unchanged (2), Down (3)
        • Order Status: Above Normal (1), Adequate (2), Below Normal (3)
        
        Select your desired filters above and click 'Analyze and Plot' to begin exploring the data.
        """
        
        self.description_label = ctk.CTkLabel(
            self.welcome_frame,
            text=description_text,
            font=ctk.CTkFont(size=14),
            justify=tk.LEFT,
            wraplength=800
        )
        self.description_label.pack(fill=tk.BOTH, padx=40, pady=20)

    def create_tooltip(self, widget, text):
        """Create a tooltip for a given widget with the provided text"""
        
        def on_enter(event):
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            # Create a toplevel window
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x}+{y}")
            
            # Create label in the tooltip
            label = tk.Label(self.tooltip, text=text, justify=tk.LEFT,
                           background="#ffffe0", relief="solid", borderwidth=1,
                           font=("Arial", "10", "normal"))
            label.pack(padx=2, pady=2)
            
        def on_leave(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
                
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def load_initial_data(self):
        """Load data from all tables for initial analysis"""
        self.loading_label.configure(text="Loading initial data...")
        self.update_idletasks()
        
        # Use threading to avoid freezing the UI
        thread = threading.Thread(target=self._load_data_thread)
        thread.daemon = True
        thread.start()

    def _load_data_thread(self):
        """Background thread for loading data"""
        table_names = list(sector_mapping.keys())
        all_data = pd.DataFrame()
        
        for table in table_names:
            df = fetch_data(table)
            if df is not None:
                df['Sector'] = sector_mapping[table]
                all_data = pd.concat([all_data, df], ignore_index=True)
        
        self.all_data = all_data
        
        # Update UI from the main thread
        self.after(0, self._after_data_load)
    
    def _after_data_load(self):
        """Update UI after data load completes"""
        if not self.all_data.empty:
            self.status_label.configure(text=f"Data loaded: {len(self.all_data)} records across {len(sector_mapping)} sectors")
        else:
            self.status_label.configure(text="No data available. Please check database connection.")
        
        self.loading_label.configure(text="")
    
    def on_analyze_click(self):
        """Handle the analyze button click"""
        # Clear welcome message if it exists
        for widget in self.viz_frame.winfo_children():
            widget.destroy()
        
        selected_sector = self.sector_var.get()
        selected_question = self.question_var.get()
        selected_plot_type = self.plot_type_var.get()
        selected_numbering = self.numbering_var.get()
        
        # Show loading indicator
        self.loading_label.configure(text="Processing data...")
        self.update_idletasks()
        
        # Use threading to avoid freezing the UI
        thread = threading.Thread(
            target=self._analyze_thread,
            args=(selected_sector, selected_question, selected_plot_type, selected_numbering)
        )
        thread.daemon = True
        thread.start()
    
    def _analyze_thread(self, selected_sector, selected_question, selected_plot_type, selected_numbering):
        """Background thread for data analysis"""
        # If data is empty, try to load it
        if self.all_data.empty:
            table_names = list(sector_mapping.keys())
            for table in table_names:
                df = fetch_data(table)
                if df is not None:
                    df['Sector'] = sector_mapping[table]
                    self.all_data = pd.concat([self.all_data, df], ignore_index=True)
        
        # Update UI from main thread
        if not self.all_data.empty:
            self.after(0, lambda: create_plot(
                self.viz_frame, 
                self.all_data, 
                selected_sector, 
                selected_question, 
                selected_plot_type, 
                selected_numbering
            ))
            self.after(0, lambda: self.status_label.configure(
                text=f"Analyzed: {selected_question} for {selected_sector} as {selected_plot_type} chart with {selected_numbering.lower()}"
            ))
        else:
            self.after(0, self._show_no_data_error)
        
        # Clear loading indicator
        self.after(0, lambda: self.loading_label.configure(text=""))
    
    def _show_no_data_error(self):
        """Show error message when no data is available"""
        messagebox.showerror("Data Error", "No data available for analysis. Please check the database connection.")
        for widget in self.viz_frame.winfo_children():
            widget.destroy()
        
        error_label = ctk.CTkLabel(
            self.viz_frame,
            text="No data available for analysis.\nPlease check the database connection.",
            font=ctk.CTkFont(size=16),
            text_color="red",
            justify=tk.CENTER
        )
        error_label.pack(fill=tk.BOTH, expand=True)
    
    def logout(self):
        """Log out and return to login screen"""
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.destroy()
            from login import LoginApp
            app = LoginApp()
            app.mainloop()
    
    def on_closing(self):
        """Handle window closing event"""
        self.destroy()

if __name__ == "__main__":
    # If running standalone, check if there's a login system in place
    if os.path.exists("login.py"):
        from login import LoginApp
        app = LoginApp()
    else:
        # Fallback to direct launch without login
        app = BusinessTendencySurveyApp()
    
    app.mainloop()
