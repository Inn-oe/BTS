import mysql.connector
import pandas as pd
from tkinter import messagebox

# Database connection parameters
DB_NAME = "Business_Tendency_Survey"
DB_USER = "root"
DB_PASS = "#@Innoe.com1"
DB_HOST = "127.0.0.1"
DB_PORT = "3306"

def fetch_data(table_name):
    """
    Fetch data from MySQL database and handle connection errors
    
    Args:
        table_name (str): The name of the table to fetch data from
        
    Returns:
        pandas.DataFrame or None: The fetched data or None on error
    """
    conn = None
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME,
            port=DB_PORT
        )
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
        return df
    except mysql.connector.Error as e:
        if "Unknown database" in str(e):
            messagebox.showerror("Database Error", f"Database '{DB_NAME}' does not exist. Please create it first.")
        elif "Access denied" in str(e):
            messagebox.showerror("Database Error", "Access denied. Please check your username and password.")
        elif "Can't connect" in str(e):
            messagebox.showerror("Database Error", f"Cannot connect to database server at {DB_HOST}:{DB_PORT}. Please ensure the server is running.")
        elif "Unknown table" in str(e):
            messagebox.showerror("Database Error", f"Table '{table_name}' does not exist in the database.")
        else:
            messagebox.showerror("Database Error", f"An error occurred: {str(e)}")
        return None
    finally:
        if conn and conn.is_connected():
            conn.close()
