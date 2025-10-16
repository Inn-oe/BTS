# Business Tendency Survey Analysis Application

A desktop application for analyzing and visualizing business tendency survey data across Economic sectors in Zimbabwe.

## Features

- User authentication system
- Interactive data visualization dashboard
- Multiple sector analysis (Construction, Transport, Financial, Accommodation, Wholesale and Retail)
- Various plot types (bar, line, pie, stacked bar)
- Data entry interface
- Export capabilities

## Setup Instructions

1. Install Python 3.8 or higher
2. Install required packages:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python login.py
   ```

## Default Login Credentials

- Username: admin
- Password: admin123

## Application Structure

- `login.py` - Login interface
- `main.py` - Main dashboard and visualization
- `data_entry.py` - Data entry interface
- `utils/` - Utility functions and helpers
- `users.json` - User management

## Usage

1. Launch the application using `login.py`
2. Log in with your credentials
3. Use the dashboard to:
   - Select sectors and questions
   - Choose visualization types
   - Analyze data
   - Export results 