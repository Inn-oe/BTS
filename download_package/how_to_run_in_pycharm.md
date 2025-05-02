# How to Run This Project in PyCharm

## Step 1: Extract the Files
Extract the contents of the `business_survey_visualizer.tar.gz` file to a location of your choice.

## Step 2: Open the Project in PyCharm
1. Open PyCharm
2. Go to File > Open
3. Navigate to the extracted folder and select it
4. Click "Open"

## Step 3: Set Up a Virtual Environment
1. In PyCharm, go to File > Settings (or PyCharm > Preferences on macOS)
2. Navigate to Project: [project name] > Python Interpreter
3. Click the gear icon and select "Add..."
4. Select "Virtualenv Environment"
5. Choose "New environment" and select the location and base interpreter
6. Click "OK" to create the virtual environment

## Step 4: Install Dependencies
1. Open the terminal in PyCharm (View > Tool Windows > Terminal)
2. Make sure your virtual environment is activated
3. Run the following command:
   ```
   pip install -r requirements.txt
   ```

## Step 5: Database Configuration
1. Open the `utils/db_helper.py` file
2. Edit the database connection parameters as needed:
   ```python
   DB_NAME = "Business_Tendency_Survey"
   DB_USER = "root"
   DB_PASS = "#@Innoe.com1"
   DB_HOST = "127.0.0.1"
   DB_PORT = "3306"
   ```

## Step 6: Run the Application
1. Right-click on `main.py` in the project explorer
2. Select "Run 'main'" to start the application

## Troubleshooting
- If you encounter an error about missing modules, ensure all dependencies are installed correctly
- For database connection issues, verify your MySQL server is running and the connection parameters are correct
- If the application window doesn't appear, check for error messages in the PyCharm console