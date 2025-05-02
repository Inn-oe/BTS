# Business Tendency Survey Visualizer

A modern, visually enhanced Business Tendency Survey visualization tool with an improved UI and chart aesthetics using CustomTkinter.

## Requirements

- Python 3.8+
- MySQL Database
- Required Python packages (see requirements.txt)

## Database Setup

The application requires a MySQL database named "Business_Tendency_Survey" with the following tables:
- c_BusinessSituationAnalysis (Construction Sector)
- t_BusinessSituationAnalysis (Transport Sector)
- f_BusinessSituationAnalysis (Financial Sector)
- a_BusinessSituationAnalysis (Accommodation Sector)
- w_BusinessSituationAnalysis (Wholesale and Retail Sector)

## Database Configuration

You may need to modify the database connection parameters in `utils/db_helper.py`:

```python
DB_NAME = "Business_Tendency_Survey"
DB_USER = "root"
DB_PASS = "#@Innoe.com1"
DB_HOST = "127.0.0.1"
DB_PORT = "3306"
```

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

Run the main Python script:
```
python main.py
```

## Features

- Modern UI with CustomTkinter
- Multiple chart types: bar, line, pie, stacked bar
- Data display options: counts, percentages, means
- Filter by sector and question
- Interactive tooltips
- Responsive design
- Threading for non-blocking UI during data processing