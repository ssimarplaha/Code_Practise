# MySQL Status Monitor

A high-performance Python application that monitors MySQL database records for status changes and compares them with a JSON history file. The program is optimized to process 1000+ records per second.

## Features

- **High Performance**: Processes 1000+ records per second using batch processing
- **Status Change Detection**: Detects changes from 0→1 or 1→0 only
- **Connection Pooling**: Uses MySQL connection pooling for optimal performance
- **JSON History**: Maintains status history in JSON format
- **Continuous Monitoring**: Supports both single checks and continuous monitoring
- **Configurable**: Easy configuration through `config.py`

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Database**:
   Edit `config.py` with your MySQL database settings:
   ```python
   DB_CONFIG = {
       'host': 'your_mysql_host',
       'user': 'your_username',
       'password': 'your_password',
       'database': 'your_database',
       'charset': 'utf8mb4',
       'autocommit': True,
       'pool_reset_session': True
   }
   ```

3. **Configure Table Settings**:
   Update the table configuration in `config.py`:
   ```python
   TABLE_NAME = 'your_table_name'    # Your table name
   ID_COLUMN = 'id'                  # Your ID column name
   STATUS_COLUMN = 'status'          # Your status column name
   ```

## Usage

### Single Status Check
```bash
python src/status_monitor.py
```

### Continuous Monitoring
Uncomment the last line in `main()` function in `src/status_monitor.py`:
```python
monitor.continuous_monitoring()
```

### Programmatic Usage
```python
from src.status_monitor import StatusMonitor

# Create monitor instance
monitor = StatusMonitor()

# Run single check
changed_records = monitor.monitor_status_changes()
print(f"Changed records: {changed_records}")

# Run continuous monitoring
monitor.continuous_monitoring(interval_seconds=30)
```

## Configuration Options

### Performance Settings
- `BATCH_SIZE`: Number of records to process per batch (default: 1000)
- `CONNECTION_POOL_SIZE`: Number of database connections in pool (default: 10)
- `MONITORING_INTERVAL`: Seconds between monitoring cycles (default: 60)

### File Paths
- `STATUS_HISTORY_FILE`: Path to JSON file storing status history

## How It Works

1. **Load History**: Reads previous status from `data/status_history.json`
2. **Fetch Current Data**: Retrieves current status from MySQL in batches
3. **Compare Status**: Compares current status with previous status
4. **Detect Changes**: Identifies records where status changed from 0→1 or 1→0
5. **Update History**: Saves current status to JSON file
6. **Log Results**: Outputs performance metrics and detected changes

## Performance Optimization

- **Batch Processing**: Processes records in configurable batches
- **Connection Pooling**: Reuses database connections
- **Efficient Queries**: Uses LIMIT/OFFSET for pagination
- **Memory Management**: Processes data in chunks to avoid memory issues

## Example Output

```
2024-01-15 10:30:15,123 - INFO - Running status check...
2024-01-15 10:30:15,456 - INFO - Processed 5000 records in 0.234 seconds (21367 records/second)
2024-01-15 10:30:15,457 - INFO - Status change detected: Record 123 changed from 0 to 1
2024-01-15 10:30:15,458 - INFO - Status change detected: Record 456 changed from 1 to 0
2024-01-15 10:30:15,459 - INFO - Found 2 records with status changes: {'123', '456'}
Status changes detected for records: {'123', '456'}
```

## Database Schema Requirements

Your MySQL table should have at least these columns:
- `id` (or your configured ID column): Unique identifier for each record
- `status` (or your configured status column): Integer field with values 0 or 1

Example table structure:
```sql
CREATE TABLE your_table_name (
    id INT PRIMARY KEY,
    status TINYINT DEFAULT 0,
    -- other columns...
);
```

## Troubleshooting

### Common Issues

1. **MySQL Connection Error**: Check your database configuration in `config.py`
2. **Table Not Found**: Verify `TABLE_NAME` in `config.py` matches your actual table
3. **Column Not Found**: Ensure `ID_COLUMN` and `STATUS_COLUMN` are correct
4. **Permission Denied**: Make sure your MySQL user has SELECT permissions

### Performance Tips

- Increase `BATCH_SIZE` for larger datasets (up to 5000-10000)
- Adjust `CONNECTION_POOL_SIZE` based on your database capacity
- Use appropriate indexes on your ID and status columns
- Monitor memory usage for very large datasets

## License

This project is open source and available under the MIT License. 