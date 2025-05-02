import tkinter as tk
import customtkinter as ctk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
import threading
import logging
import os
import json

# Configure CustomTkinter appearance
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Database connection parameters
DB_CONFIG = {
    'host': '127.0.0.1',
    'database': 'Business_Tendency_Survey',
    'user': 'root',
    'password': '#@Innoe.com1'  # In a real application, use environment variables or a config file
}

# Define constants
SECTORS = {
    "Accommodation": {
        "table_prefix": "a_",
        "form_file": "attached_assets/accommodation.ipynb"
    },
    "Construction": {
        "table_prefix": "c_",
        "form_file": "attached_assets/construction.ipynb"
    },
    "Financial": {
        "table_prefix": "f_",
        "form_file": "attached_assets/financial.ipynb"
    },
    "Transportation": {
        "table_prefix": "t_",
        "form_file": "attached_assets/transportation.ipynb"
    },
    "Wholesale and Retail": {
        "table_prefix": "w_",
        "form_file": "attached_assets/wholesale.ipynb"
    }
}

class DataEntryApp(ctk.CTk):
    def __init__(self, username, user_name):
        super().__init__()
        
        # Store user info
        self.username = username
        self.user_name = user_name
        
        # Configure window
        self.title("Business Tendency Survey - Data Entry")
        self.geometry("1024x768")
        self.minsize(800, 600)
        
        # Set up UI components
        self.setup_ui()
        
        # Check database connection
        self.check_database_connection()
    
    def setup_ui(self):
        # Create main container
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header with welcome message and user info
        self.header_frame = ctk.CTkFrame(self.main_frame)
        self.header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.welcome_label = ctk.CTkLabel(
            self.header_frame,
            text=f"Welcome, {self.user_name}",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.welcome_label.pack(side=tk.LEFT, padx=10)
        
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
        
        # Title section
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Business Tendency Survey - Data Entry Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(pady=(0, 20))
        
        # Create main content area with two frames side by side
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left frame for sector selection
        self.left_frame = ctk.CTkFrame(self.content_frame)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5), pady=0)
        
        # Label for sector selection
        self.sector_label = ctk.CTkLabel(
            self.left_frame,
            text="Select a Sector to Enter Data:",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.sector_label.pack(anchor="w", padx=15, pady=(15, 20))
        
        # Create buttons for each sector
        self.sector_buttons = {}
        for i, sector in enumerate(SECTORS.keys()):
            btn = ctk.CTkButton(
                self.left_frame,
                text=sector,
                command=lambda s=sector: self.open_sector_form(s),
                height=50,
                font=ctk.CTkFont(size=14)
            )
            btn.pack(fill=tk.X, padx=15, pady=8)
            self.sector_buttons[sector] = btn
        
        # Database status indicator
        self.db_status_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.db_status_frame.pack(fill=tk.X, padx=15, pady=(30, 15), side=tk.BOTTOM)
        
        self.db_status_label = ctk.CTkLabel(
            self.db_status_frame,
            text="Database Status:",
            font=ctk.CTkFont(size=14)
        )
        self.db_status_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.db_status_indicator = ctk.CTkLabel(
            self.db_status_frame,
            text="Checking...",
            text_color="orange",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.db_status_indicator.pack(side=tk.LEFT)
        
        # Right frame for sector info
        self.right_frame = ctk.CTkFrame(self.content_frame)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=0)
        
        # Show welcome message initially
        self.show_welcome_message()
        
        # Status bar at the bottom
        self.status_bar = ctk.CTkFrame(self.main_frame, height=30)
        self.status_bar.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
    
    def show_welcome_message(self):
        """Display welcome message when no sector is selected"""
        # Clear the right frame
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        
        # Add welcome message
        welcome_img_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        welcome_img_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        welcome_title = ctk.CTkLabel(
            welcome_img_frame,
            text="Data Entry Dashboard",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        welcome_title.pack(pady=(50, 20))
        
        welcome_desc = ctk.CTkLabel(
            welcome_img_frame,
            text="Select a sector from the left panel to begin entering data.",
            font=ctk.CTkFont(size=16),
            wraplength=350
        )
        welcome_desc.pack(pady=(0, 20))
        
        # Feature list
        features_frame = ctk.CTkFrame(welcome_img_frame, fg_color="transparent")
        features_frame.pack(fill=tk.X, padx=40, pady=20)
        
        features = [
            "Enter data for all business sectors",
            "Data is stored in a structured database",
            "Form validation ensures data accuracy",
            "Changes are logged for audit purposes",
            "Links with visualization dashboard"
        ]
        
        for feature in features:
            feature_item = ctk.CTkLabel(
                features_frame,
                text=f"• {feature}",
                font=ctk.CTkFont(size=14),
                anchor="w",
                justify="left"
            )
            feature_item.pack(anchor="w", pady=5)
    
    def open_sector_form(self, sector):
        """Open the data entry form for the selected sector"""
        logging.info(f"Opening form for sector: {sector}")
        
        # Clear the right frame
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        
        # Create scroll container
        scroll_container = ctk.CTkScrollableFrame(self.right_frame)
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Display sector information header
        sector_header = ctk.CTkFrame(scroll_container, fg_color="transparent")
        sector_header.pack(fill=tk.X, padx=10, pady=(10, 20))
        
        sector_title = ctk.CTkLabel(
            sector_header,
            text=f"{sector} Sector",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        sector_title.pack(anchor="w")
        
        sector_desc = ctk.CTkLabel(
            sector_header,
            text=f"Enter business tendency survey data for the {sector} sector",
            font=ctk.CTkFont(size=14)
        )
        sector_desc.pack(anchor="w", pady=(5, 0))
        
        # Create data entry form based on the sector
        self.create_data_entry_form(sector, scroll_container)
        
        # Update status
        self.status_label.configure(text=f"Editing: {sector} Sector data")
    
    def create_data_entry_form(self, sector, parent):
        """Create a data entry form based on the selected sector"""
        # Main form container
        form_container = ctk.CTkFrame(parent)
        form_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabbed interface
        notebook = ttk.Notebook(form_container)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab for Establishment Info
        establishment_frame = ttk.Frame(notebook)
        notebook.add(establishment_frame, text="Establishment Info")
        
        # Tab for Business Situation Analysis
        business_frame = ttk.Frame(notebook)
        notebook.add(business_frame, text="Business Situation Analysis")
        
        # Create form fields based on sector
        self.create_establishment_info_form(sector, establishment_frame)
        self.create_business_situation_form(sector, business_frame)
        
        # Save button
        save_frame = ctk.CTkFrame(parent)
        save_frame.pack(fill=tk.X, padx=10, pady=(5, 10))
        
        save_button = ctk.CTkButton(
            save_frame,
            text="Save Data",
            command=lambda: self.save_data(sector),
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            width=200
        )
        save_button.pack(side=tk.RIGHT, padx=5)
        
        clear_button = ctk.CTkButton(
            save_frame,
            text="Clear Form",
            command=self.clear_form,
            font=ctk.CTkFont(size=14),
            height=40,
            width=150,
            fg_color="#FF9500",
            hover_color="#D97C00"
        )
        clear_button.pack(side=tk.RIGHT, padx=5)
    
    def create_establishment_info_form(self, sector, parent):
        """Create establishment info form fields"""
        # Store form fields in a dictionary
        self.establishment_fields = {}
        
        # Main container
        main_frame = ctk.CTkFrame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Establishment Identification section
        id_frame = ctk.CTkFrame(main_frame)
        id_frame.pack(fill=tk.X, padx=10, pady=(10, 20))
        
        id_label = ctk.CTkLabel(
            id_frame,
            text="Establishment Identification",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        id_label.pack(anchor="w", padx=10, pady=(10, 15))
        
        # Create a grid for ID fields
        id_fields_frame = ctk.CTkFrame(id_frame, fg_color="transparent")
        id_fields_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # ID fields (Province, Industrial code, Est Number, Year)
        id_fields = [
            ("Province", "province"),
            ("Industrial code", "industrial_code"),
            ("Est Number", "est_number"),
            ("Year", "year")
        ]
        
        for i, (label_text, field_name) in enumerate(id_fields):
            row = i // 2
            col = i % 2 * 2
            
            label = ctk.CTkLabel(
                id_fields_frame,
                text=label_text,
                font=ctk.CTkFont(size=14)
            )
            label.grid(row=row, column=col, sticky="w", padx=5, pady=5)
            
            entry = ctk.CTkEntry(
                id_fields_frame,
                width=150,
                height=30
            )
            entry.grid(row=row, column=col+1, sticky="w", padx=5, pady=5)
            
            self.establishment_fields[field_name] = entry
        
        # Configure grid
        id_fields_frame.columnconfigure(1, weight=1)
        id_fields_frame.columnconfigure(3, weight=1)
        
        # Main establishment fields
        est_fields_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        est_fields_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Establishment fields
        est_fields = [
            ("1.1 Name of establishment", "name"),
            ("1.2 Trading name", "trading_name"),
            ("1.3 Physical Address", "address"),
            ("1.4 Telephone Number", "phone"),
            ("1.5 Email Address", "email"),
            ("1.6 Website Address", "website"),
            ("Name of person completing", "contact_person"),
            ("Contact number", "contact_number"),
            ("1.7 Main economic activity", "activity")
        ]
        
        for i, (label_text, field_name) in enumerate(est_fields):
            label = ctk.CTkLabel(
                est_fields_frame,
                text=label_text,
                font=ctk.CTkFont(size=14)
            )
            label.grid(row=i, column=0, sticky="w", padx=5, pady=5)
            
            # Use text box for address field
            if field_name == "address":
                entry = ctk.CTkTextbox(
                    est_fields_frame,
                    height=60,
                    width=300
                )
                entry.grid(row=i, column=1, sticky="ew", padx=5, pady=5)
            else:
                entry = ctk.CTkEntry(
                    est_fields_frame,
                    width=300,
                    height=30
                )
                entry.grid(row=i, column=1, sticky="ew", padx=5, pady=5)
            
            self.establishment_fields[field_name] = entry
        
        # Configure grid
        est_fields_frame.columnconfigure(1, weight=1)
        
        # If it's the wholesale sector, add financial data section
        if sector == "Wholesale and Retail":
            self.create_financial_data_form(main_frame)
    
    def create_financial_data_form(self, parent):
        """Create financial data form section for wholesale sector"""
        # Financial data frame
        fin_frame = ctk.CTkFrame(parent)
        fin_frame.pack(fill=tk.X, padx=10, pady=(20, 10))
        
        fin_label = ctk.CTkLabel(
            fin_frame,
            text="1.8 Financial Data (October-December)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        fin_label.pack(anchor="w", padx=10, pady=(10, 15))
        
        # Create financial data table
        table_frame = ctk.CTkFrame(fin_frame)
        table_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Header row
        months = ["October", "November", "December"]
        currencies = ["USD", "ZWL", "RAND"]
        
        # Empty label for top-left corner
        ctk.CTkLabel(
            table_frame,
            text="Month",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, padx=10, pady=5)
        
        # Currency headers
        for j, currency in enumerate(currencies, 1):
            ctk.CTkLabel(
                table_frame,
                text=currency,
                font=ctk.CTkFont(size=14, weight="bold")
            ).grid(row=0, column=j, padx=10, pady=5)
        
        # Store financial entries
        self.financial_entries = {}
        
        # Create month rows and entry fields
        for i, month in enumerate(months, 1):
            ctk.CTkLabel(
                table_frame,
                text=month,
                font=ctk.CTkFont(size=14)
            ).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            
            self.financial_entries[month] = {}
            
            for j, currency in enumerate(currencies, 1):
                entry = ctk.CTkEntry(
                    table_frame,
                    width=100,
                    height=30
                )
                entry.grid(row=i, column=j, padx=10, pady=5)
                self.financial_entries[month][currency] = entry
        
        # Add profit margin field
        profit_frame = ctk.CTkFrame(parent)
        profit_frame.pack(fill=tk.X, padx=10, pady=(10, 20))
        
        profit_label = ctk.CTkLabel(
            profit_frame,
            text="1.9 Average % profit margin Q4 2024:",
            font=ctk.CTkFont(size=14)
        )
        profit_label.pack(side=tk.LEFT, padx=10, pady=10)
        
        profit_entry = ctk.CTkEntry(
            profit_frame,
            width=100,
            height=30
        )
        profit_entry.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.establishment_fields["profit_margin"] = profit_entry
    
    def create_business_situation_form(self, sector, parent):
        """Create business situation analysis form fields"""
        # Store business fields
        self.business_entries = []
        self.response_labels = []
        self.limiting_factors = []
        
        # Main container
        main_frame = ctk.CTkFrame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Business Situation Analysis",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(anchor="w", padx=10, pady=(10, 20))
        
        # Questions frame
        questions_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        questions_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Define business questions based on sector
        if sector == "Accommodation":
            business_questions = [
                "2.1 EstablishmentExperienceQ4vsQ3: (1. Up 2. Unchanged 3. Down)",
                "2.2 SeasonalChangesQ1: (1. Up 2. Unchanged 3. Down)",
                "2.3 EstablishmentExperienceQ4withemployment: (1. Up 2. Unchanged 3. Down)",
                "2.4 SeasonalChangesQ1withemployment: (1. Up 2. Unchanged 3. Down)",
                "2.5 BusinessSituationQ4: (1. Good 2. Satisfactory 3. Bad)",
                "2.6 BusinessSituationQ1: (1. Better 2. Same 3. Worse)",
                "2.7 Financial situation Q4: (1. Good 2. Satisfactory 3. Bad)",
                "2.8 Access to credit Q4: (1. Easy 2. Normal 3. Difficult)"
            ]
        elif sector == "Construction":
            business_questions = [
                "2.1 EstablishmentExperienceQ4vsQ3: (1. Up 2. Unchanged 3. Down)",
                "2.2 ProductionScheduleQ4: (1. Above normal 2. Normal 3. Below normal)",
                "2.3 VolumeofOrdersQ1: (1. Up 2. Unchanged 3. Down)",
                "2.4 TechnicalCapacityQ4: (1. More than Sufficient 2. sufficient 3. Not sufficient)",
                "2.5 SellingPricesQ1: (1. Increase 2. Remain stable 3. Decrease)",
                "2.6 EstablishmentExperienceQ4vsQ3withEmployment: (1. Up 2. Unchanged 3. Down)",
                "2.7 EmploymentQ1: (1. Up 2. Unchanged 3. Down)",
                "2.8 BusinessSituationQ4: (1. Good 2. Satisfactory 3. Bad)",
                "2.9 BusinessSituationQ1: (1. Good 2. Satisfactory 3. Bad)",
                "2.10 Financial situation Q4: (1. Good 2. Satisfactory 3. Bad)",
                "2.11 Access to credit Q4: (1. Easy 2. Normal 3. Difficult)"
            ]
        elif sector == "Financial":
            business_questions = [
                "2.1 EstablishmentExperienceQ4vsQ3: (1. Up 2. Unchanged 3. Down)",
                "2.2 Q1ChangeswithVolumeofDemand: (1. Up 2. Unchanged 3. Down)",
                "2.3 EstablishmentExperienceQ4vsQ3withEmployment: (1. Up 2. Unchanged 3. Down)",
                "2.4 ChangesQ1withEmployment: (1. Up 2. Unchanged 3. Down)",
                "2.5 BusinessSituationQ4: (1. Good 2. Satisfactory 3. Bad)",
                "2.6 BusinessSituationQ1: (1. Better 2. Same 3. Worse)",
                "2.7 Financial situation Q4: (1. Good 2. Satisfactory 3. Bad)",
                "2.8 Access to credit Q4: (1. Easy 2. Normal 3. Difficult)"
            ]
        elif sector == "Transportation":
            business_questions = [
                "2.1 VolumeofDemandQ4vsQ3: (1. Up 2. Unchanged 3. Down)",
                "2.2 Q1ChangeswithVolumeofDemand: (1. Up 2. Unchanged 3. Down)",
                "2.3 EstablishmentExperienceQ4vsQ3: (1. Up 2. Unchanged 3. Down)",
                "2.4 ChangesQ1withEmployment: (1. Up 2. Unchanged 3. Down)",
                "2.5 BusinessSituationQ4: (1. Good 2. Satisfactory 3. Bad)",
                "2.6 BusinessSituationQ1: (1. Better 2. Same 3. Worse)",
                "2.7 Financial situation Q4: (1. Good 2. Satisfactory 3. Bad)",
                "2.8 Access to credit Q4: (1. Easy 2. Normal 3. Difficult)"
            ]
        elif sector == "Wholesale and Retail":
            business_questions = [
                "2.1 Business situation in Q4 2024: (1. Good 2. Satisfactory 3. Bad)",
                "2.2 Expected business situation Q1 2025: (1. Good 2. Better 3. Worse)",
                "2.3 Competition in Q4 vs Q3: (1. Up 2. Unchanged 3. Down)",
                "2.4 Expected volume of orders Q1 2025: (1. Up 2. Unchanged 3. Down)",
                "2.5 Stock level in Q4: (1. Above normal 2. Adequate 3. Below normal)",
                "2.6 Selling prices Q4 vs Q3: (1. Increase 2. Remain stable 3. Decrease)",
                "2.7 Expected selling prices Change Q1 2025: (1. Increase 2. Remain stable 3. Decrease)",
                "2.8 Employment Q4 vs Q3: (1. Up 2. Unchanged 3. Down)",
                "2.9 Expected employment Q1 2025: (1. Up 2. Unchanged 3. Down)",
                "2.10 Financial situation Q4: (1. Good 2. Satisfactory 3. Bad)",
                "2.11 Access to credit Q4: (1. Easy 2. Normal 3. Difficult)"
            ]
        
        # Common response mapping for feedback
        response_map = {
            "1": "Good/Up/Increase/Above Normal/Easy",
            "2": "Satisfactory/Unchanged/Stable/Normal",
            "3": "Bad/Down/Decrease/Below Normal/Difficult"
        }
        
        # Create the business questions form
        for i, question in enumerate(business_questions):
            q_frame = ctk.CTkFrame(questions_frame, fg_color="transparent")
            q_frame.pack(fill=tk.X, pady=5)
            
            q_label = ctk.CTkLabel(
                q_frame,
                text=question,
                font=ctk.CTkFont(size=14),
                anchor="w",
                justify="left",
                wraplength=500
            )
            q_label.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
            
            entry = ctk.CTkEntry(
                q_frame,
                width=50,
                height=30
            )
            entry.pack(side=tk.LEFT, padx=5)
            self.business_entries.append(entry)
            
            response = ctk.CTkLabel(
                q_frame,
                text="",
                font=ctk.CTkFont(size=12),
                text_color="#007BFF"
            )
            response.pack(side=tk.LEFT, padx=10)
            self.response_labels.append(response)
            
            # Bind the entry field to update response label
            entry.bind("<KeyRelease>", lambda e, idx=i: self.update_response_label(e, idx, response_map))
        
        # Get the appropriate limiting factors based on sector
        if sector == "Accommodation" or sector == "Financial" or sector == "Transportation":
            factors = ["None", "Insufficient demand", "Supply",
                      "Cost of finance", "Access to bank credit", 
                      "Financial problems", "Cost of labour", "Competition", "Other"]
        elif sector == "Construction":
            factors = ["None", "Demand", "Weather condition",
                      "Cost of material", "Cost of labour", "Cost of finance",
                      "Access to bank credit", "Shortage of skilled labour", 
                      "Lack of equipment", "Shortage of materials", "Competition", "Other"]
        else:  # Wholesale
            factors = ["None", "Insufficient demand", "Supply",
                      "Cost of finance", "Access to bank credit", 
                      "Financial problems", "Cost of labour", "Competition", 
                      "Storage constraints", "Transport problems", "Other"]
        
        # Limiting factors section
        limit_factor_section = next_question_num(business_questions[-1])
        
        limiting_frame = ctk.CTkFrame(main_frame)
        limiting_frame.pack(fill=tk.X, padx=10, pady=(20, 10))
        
        limiting_label = ctk.CTkLabel(
            limiting_frame,
            text=f"{limit_factor_section} Main limiting factors (select 3):",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        limiting_label.pack(anchor="w", padx=10, pady=10)
        
        # Create dropdowns for limiting factors
        dropdown_frame = ctk.CTkFrame(limiting_frame, fg_color="transparent")
        dropdown_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        for i in range(3):
            dropdown = ctk.CTkOptionMenu(
                dropdown_frame,
                values=factors,
                width=200,
                height=30
            )
            dropdown.grid(row=0, column=i, padx=10, pady=10)
            self.limiting_factors.append(dropdown)
        
        # Additional Comments section
        comments_section = next_question_num(limit_factor_section)
        
        comments_frame = ctk.CTkFrame(main_frame)
        comments_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 20))
        
        comments_label = ctk.CTkLabel(
            comments_frame,
            text=f"{comments_section} Additional Comments:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        comments_label.pack(anchor="w", padx=10, pady=10)
        
        self.comments_entry = ctk.CTkTextbox(
            comments_frame,
            height=100
        )
        self.comments_entry.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
    
    def update_response_label(self, event, idx, response_map):
        """Update the response label based on entry value"""
        value = event.widget.get().strip()
        if value in response_map:
            self.response_labels[idx].configure(text=response_map[value])
        else:
            self.response_labels[idx].configure(text="Invalid")
    
    def save_data(self, sector):
        """Save the form data to the database"""
        # Validate form data
        if not self.validate_form_data():
            return
        
        # Show loading indicator
        self.status_label.configure(text="Saving data...")
        
        # Use threading to avoid freezing the UI
        threading.Thread(target=self._save_data_thread, args=(sector,), daemon=True).start()
    
    def _save_data_thread(self, sector):
        """Background thread for saving data"""
        try:
            # Connect to the database
            conn = mysql.connector.connect(**DB_CONFIG)
            
            if conn.is_connected():
                cursor = conn.cursor()
                
                # Get the table prefix for the selected sector
                table_prefix = SECTORS[sector]["table_prefix"]
                
                # Collect establishment data
                establishment_info = self.collect_establishment_data()
                
                # Build and execute the SQL query for establishment info
                est_fields = ", ".join([
                    "Province", "IndustrialCode", "EstNumber", "Year", 
                    "NameOfEstablishment", "TradingName", "PhysicalAddress", 
                    "TelephoneNumber", "EmailAddress", "WebsiteAddress", 
                    "NameOfPersonCompleting", "ContactNumber", "activity"
                ])
                est_placeholders = ", ".join(["%s"] * 13)
                
                est_query = f"INSERT INTO {table_prefix}EstablishmentInfo ({est_fields}) VALUES ({est_placeholders})"
                
                # Execute the query
                cursor.execute(est_query, establishment_info)
                
                # If it's the wholesale sector, save financial data
                if sector == "Wholesale and Retail":
                    self.save_financial_data(cursor, table_prefix)
                
                # Collect business situation data
                business_data = self.collect_business_data(sector)
                
                # Build business situation query based on sector
                if sector == "Accommodation":
                    self.save_accommodation_data(cursor, table_prefix, business_data)
                elif sector == "Construction":
                    self.save_construction_data(cursor, table_prefix, business_data)
                elif sector == "Financial":
                    self.save_financial_sector_data(cursor, table_prefix, business_data)
                elif sector == "Transportation":
                    self.save_transportation_data(cursor, table_prefix, business_data)
                elif sector == "Wholesale and Retail":
                    self.save_wholesale_data(cursor, table_prefix, business_data)
                
                # Commit the transaction
                conn.commit()
                
                # Update UI from main thread
                self.after(0, lambda: messagebox.showinfo("Success", f"Data for {sector} sector saved successfully!"))
                self.after(0, lambda: self.status_label.configure(text=f"Data for {sector} sector saved successfully"))
                
                # Log the action
                logging.info(f"Data saved for {sector} sector by {self.username}")
                
                # Clear the form only if successful
                self.after(0, self.clear_form)
                
            else:
                self.after(0, lambda: messagebox.showerror("Error", "Could not connect to the database"))
                self.after(0, lambda: self.status_label.configure(text="Database connection error"))
        
        except mysql.connector.Error as e:
            logging.error(f"Database Error: {e}")
            self.after(0, lambda: messagebox.showerror("Database Error", str(e)))
            self.after(0, lambda: self.status_label.configure(text="Error saving data"))
            
        except Exception as e:
            logging.error(f"Error: {e}")
            self.after(0, lambda: messagebox.showerror("Error", f"An error occurred: {e}"))
            self.after(0, lambda: self.status_label.configure(text="Error saving data"))
            
        finally:
            if 'cursor' in locals() and cursor:
                cursor.close()
            if 'conn' in locals() and conn.is_connected():
                conn.close()
    
    def save_accommodation_data(self, cursor, table_prefix, business_data):
        """Save accommodation sector specific data"""
        biz_fields = (
            "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, "
            "EstablishmentYear, EstablishmentExperienceQ4vsQ3, SeasonalChangesQ1, "
            "EstablishmentExperienceQ4vsQ3withEmployment, ChangesQ1withemployment, BusinessSituationQ4, BusinessSituationQ1, "
            "FinancialSituationQ4, AccessToCreditQ4, MainLimitingFactor1, "
            "MainLimitingFactor2, MainLimitingFactor3, AdditionalComments"
        )
        biz_placeholders = ", ".join(["%s"] * 16)
        biz_query = f"INSERT INTO {table_prefix}BusinessSituationAnalysis ({biz_fields}) VALUES ({biz_placeholders})"
        cursor.execute(biz_query, business_data)
    
    def save_construction_data(self, cursor, table_prefix, business_data):
        """Save construction sector specific data"""
        biz_fields = (
            "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, "
            "EstablishmentYear, EstablishmentExperienceQ4vsQ3, ProductionScheduleQ4, "
            "VolumeofOrdersQ1, TechnicalCapacityQ4, SellingPricesQ1, EstablishmentExperienceQ4vsQ3withEmployment, EmploymentQ1, "
            "BusinessSituationQ4, BusinessSituationQ1, "
            "FinancialSituationQ4, AccessToCreditQ4, MainLimitingFactor1, "
            "MainLimitingFactor2, MainLimitingFactor3, AdditionalComments"
        )
        biz_placeholders = ", ".join(["%s"] * 19)
        biz_query = f"INSERT INTO {table_prefix}BusinessSituationAnalysis ({biz_fields}) VALUES ({biz_placeholders})"
        cursor.execute(biz_query, business_data)
    
    def save_financial_sector_data(self, cursor, table_prefix, business_data):
        """Save financial sector specific data"""
        biz_fields = (
            "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, "
            "EstablishmentYear, EstablishmentExperienceQ4vsQ3, Q1ChangeswithVolumeofDemand, "
            "EstablishmentExperienceQ4vsQ3withEmployment, ChangesQ1withemployment, BusinessSituationQ4, BusinessSituationQ1, "
            "FinancialSituationQ4, AccessToCreditQ4, MainLimitingFactor1, "
            "MainLimitingFactor2, MainLimitingFactor3, AdditionalComments"
        )
        biz_placeholders = ", ".join(["%s"] * 16)
        biz_query = f"INSERT INTO {table_prefix}BusinessSituationAnalysis ({biz_fields}) VALUES ({biz_placeholders})"
        cursor.execute(biz_query, business_data)
    
    def save_transportation_data(self, cursor, table_prefix, business_data):
        """Save transportation sector specific data"""
        biz_fields = (
            "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, "
            "EstablishmentYear, VolumeofDemandQ4vsQ3, Q1ChangeswithVolumeofDemand, "
            "EstablishmentExperienceQ4vsQ3, ChangesQ1withemployment, BusinessSituationQ4, BusinessSituationQ1, "
            "FinancialSituationQ4, AccessToCreditQ4, MainLimitingFactor1, "
            "MainLimitingFactor2, MainLimitingFactor3, AdditionalComments"
        )
        biz_placeholders = ", ".join(["%s"] * 16)
        biz_query = f"INSERT INTO {table_prefix}BusinessSituationAnalysis ({biz_fields}) VALUES ({biz_placeholders})"
        cursor.execute(biz_query, business_data)
    
    def save_wholesale_data(self, cursor, table_prefix, business_data):
        """Save wholesale sector specific data"""
        biz_fields = (
            "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, "
            "EstablishmentYear, BusinessSituationQ4, ExpectedBusinessSituation2025, "
            "Competition, ExpectedOrderVolume, StockLevelQ4, SellingPriceComparison, ExpectedSellingPrice, "
            "EmploymentQ4, ExpectedEmployment2025, "
            "FinancialSituationQ4, AccessToCreditQ4, MainLimitingFactor1, "
            "MainLimitingFactor2, MainLimitingFactor3, AdditionalComments"
        )
        biz_placeholders = ", ".join(["%s"] * 19)
        biz_query = f"INSERT INTO {table_prefix}BusinessSituationAnalysis ({biz_fields}) VALUES ({biz_placeholders})"
        cursor.execute(biz_query, business_data)
    
    def save_financial_data(self, cursor, table_prefix, financial_data=None):
        """Save financial data for wholesale sector"""
        months = ["October", "November", "December"]
        
        for month in months:
            try:
                # Collect financial data
                fin_data = (
                    self.establishment_fields["province"].get(),
                    self.establishment_fields["industrial_code"].get(),
                    self.establishment_fields["est_number"].get(),
                    self.establishment_fields["year"].get(),
                    month,
                    float(self.financial_entries[month]["USD"].get() or 0),
                    float(self.financial_entries[month]["ZWL"].get() or 0),
                    float(self.financial_entries[month]["RAND"].get() or 0)
                )
                
                fin_fields = "EstablishmentProvince, EstablishmentIndustrialCode, EstablishmentNumber, EstablishmentYear, Month, USD, ZWL, RAND"
                fin_placeholders = ", ".join(["%s"] * 8)
                fin_query = f"INSERT INTO {table_prefix}FinancialData ({fin_fields}) VALUES ({fin_placeholders})"
                
                cursor.execute(fin_query, fin_data)
                
            except Exception as e:
                logging.error(f"Error saving financial data for {month}: {e}")
                raise
    
    def collect_establishment_data(self):
        """Collect establishment info from form fields"""
        # For address field which is a text box
        if isinstance(self.establishment_fields["address"], ctk.CTkTextbox):
            address = self.establishment_fields["address"].get("1.0", tk.END).strip()
        else:
            address = self.establishment_fields["address"].get()
        
        return (
            self.establishment_fields["province"].get(),
            self.establishment_fields["industrial_code"].get(),
            self.establishment_fields["est_number"].get(),
            self.establishment_fields["year"].get(),
            self.establishment_fields["name"].get(),
            self.establishment_fields["trading_name"].get(),
            address,
            self.establishment_fields["phone"].get(),
            self.establishment_fields["email"].get(),
            self.establishment_fields["website"].get(),
            self.establishment_fields["contact_person"].get(),
            self.establishment_fields["contact_number"].get(),
            self.establishment_fields["activity"].get()
        )
    
    def collect_business_data(self, sector):
        """Collect business situation data from form fields"""
        # Get the province, industrial code, est number, and year
        province = self.establishment_fields["province"].get()
        industrial_code = self.establishment_fields["industrial_code"].get()
        est_number = self.establishment_fields["est_number"].get()
        year = self.establishment_fields["year"].get()
        
        # Get all business entries
        business_responses = [entry.get() for entry in self.business_entries]
        
        # Get limiting factors
        limiting_factors = [factor.get() for factor in self.limiting_factors]
        
        # Get additional comments
        comments = self.comments_entry.get("1.0", tk.END).strip()
        
        # Combine all data
        business_data = (
            province,
            industrial_code,
            est_number,
            year,
            *business_responses,
            *limiting_factors,
            comments
        )
        
        return business_data
    
    def validate_form_data(self):
        """Validate form data before saving"""
        # Check required establishment fields
        required_fields = ["province", "industrial_code", "est_number", "year", "name"]
        
        for field in required_fields:
            if not self.establishment_fields[field].get().strip():
                messagebox.showerror("Validation Error", f"Please fill in the {field.replace('_', ' ')} field")
                return False
        
        # Check year format
        year = self.establishment_fields["year"].get().strip()
        if len(year) != 4 or not year.isdigit():
            messagebox.showerror("Validation Error", "Year must be exactly 4 digits")
            return False
        
        # Check business entries
        for i, entry in enumerate(self.business_entries):
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Validation Error", f"Please fill in all business situation questions")
                return False
            if value not in ["1", "2", "3"]:
                messagebox.showerror("Validation Error", f"Business question #{i+1} must have a value of 1, 2, or 3")
                return False
        
        # Check limiting factors
        factor_values = [factor.get() for factor in self.limiting_factors]
        if len(set(factor_values)) < 3 and "None" not in factor_values:
            messagebox.showerror("Validation Error", "Please select 3 different limiting factors or choose 'None'")
            return False
        
        return True
    
    def clear_form(self):
        """Clear all form fields"""
        # Clear establishment fields
        for field in self.establishment_fields.values():
            if isinstance(field, ctk.CTkTextbox):
                field.delete("1.0", tk.END)
            else:
                field.delete(0, tk.END)
        
        # Clear business entries
        for entry in self.business_entries:
            entry.delete(0, tk.END)
        
        # Clear response labels
        for label in self.response_labels:
            label.configure(text="")
        
        # Reset limiting factors
        for factor in self.limiting_factors:
            factor.set(factor._values[0])
        
        # Clear comments
        self.comments_entry.delete("1.0", tk.END)
        
        # Clear financial entries if they exist
        if hasattr(self, 'financial_entries'):
            for month in self.financial_entries:
                for currency in self.financial_entries[month]:
                    self.financial_entries[month][currency].delete(0, tk.END)
        
        # Update status
        self.status_label.configure(text="Form cleared")
    
    def check_database_connection(self):
        """Check if the database connection is available"""
        # Update status to checking
        self.db_status_indicator.configure(
            text="Checking...",
            text_color="orange"
        )
        
        # Use threading to avoid freezing the UI
        threading.Thread(target=self._check_db_thread, daemon=True).start()
    
    def _check_db_thread(self):
        """Background thread for checking database connection"""
        try:
            # Try to connect to the database
            conn = mysql.connector.connect(**DB_CONFIG)
            
            if conn.is_connected():
                # Update status to connected
                self.after(0, lambda: self.db_status_indicator.configure(
                    text="Connected",
                    text_color="#00AA00"
                ))
                conn.close()
            else:
                # Update status to not connected
                self.after(0, lambda: self.db_status_indicator.configure(
                    text="Not Connected",
                    text_color="#CC0000"
                ))
                
        except mysql.connector.Error as e:
            logging.error(f"Database Error: {e}")
            # Update status to error
            self.after(0, lambda: self.db_status_indicator.configure(
                text=f"Error: {str(e)[:30]}..." if len(str(e)) > 30 else f"Error: {str(e)}",
                text_color="#CC0000"
            ))
    
    def logout(self):
        """Log out and return to login screen"""
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.destroy()
            from login import LoginApp
            app = LoginApp()
            app.mainloop()

def next_question_num(last_question):
    """Calculate the next question number based on the last one"""
    # Extract the number part from "2.x Question..."
    prefix = last_question.split(':')[0].strip()
    parts = prefix.split('.')
    section = parts[0]
    
    if len(parts) > 1:
        try:
            num = int(parts[1]) + 1
            return f"{section}.{num}"
        except:
            return f"{section}.{len(parts) + 1}"
    else:
        return f"{section}.1"

# Run the application if executed directly
if __name__ == "__main__":
    app = DataEntryApp("test_user", "Test User")
    app.mainloop()