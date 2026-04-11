# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'your_database',
    'charset': 'utf8mb4',
    'autocommit': True,
    'pool_reset_session': True
}

# Table Configuration
TABLE_NAME = 'your_table_name'  # Replace with your actual table name
ID_COLUMN = 'id'                # Replace with your ID column name
STATUS_COLUMN = 'status'        # Replace with your status column name

# Performance Settings
BATCH_SIZE = 1000               # Number of records to process per batch
MONITORING_INTERVAL = 60        # Seconds between monitoring cycles
CONNECTION_POOL_SIZE = 10       # Number of database connections in pool

# File Paths
STATUS_HISTORY_FILE = 'data/status_history.json' 