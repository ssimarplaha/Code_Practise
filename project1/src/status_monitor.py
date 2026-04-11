import json
import mysql.connector
import time
from typing import Dict, Any, Set
import threading
from concurrent.futures import ThreadPoolExecutor
import logging
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG, TABLE_NAME, ID_COLUMN, STATUS_COLUMN, BATCH_SIZE, MONITORING_INTERVAL, CONNECTION_POOL_SIZE, STATUS_HISTORY_FILE

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StatusMonitor:
    def __init__(self, db_config: Dict[str, Any] | None = None, json_file_path: str | None = None):
        """
        Initialize the status monitor with database configuration and JSON file path.
        
        Args:
            db_config: MySQL connection configuration (uses config.py if None)
            json_file_path: Path to JSON file storing previous status (uses config.py if None)
        """
        self.db_config = db_config or DB_CONFIG
        self.json_file_path = json_file_path or STATUS_HISTORY_FILE
        self.status_history = self._load_status_history()
        self.connection_pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="status_pool",
            pool_size=CONNECTION_POOL_SIZE,
            **self.db_config
        )
    
    def _load_status_history(self) -> Dict[str, int]:
        """Load previous status from JSON file."""
        try:
            with open(self.json_file_path, 'r') as f:
                data = json.load(f)
                return data.get('records', {})
        except (FileNotFoundError, json.JSONDecodeError):
            logger.warning(f"Could not load status history from {self.json_file_path}, starting fresh")
            return {}
    
    def _save_status_history(self):
        """Save current status to JSON file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.json_file_path), exist_ok=True)
            with open(self.json_file_path, 'w') as f:
                json.dump({'records': self.status_history}, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving status history: {e}")
    
    def _get_mysql_records(self, batch_size: int | None = None) -> Dict[str, int]:
        """
        Fetch records from MySQL in batches for high performance.
        
        Args:
            batch_size: Number of records to fetch per batch
            
        Returns:
            Dictionary mapping record_id to status
        """
        batch_size = batch_size or BATCH_SIZE
        current_records = {}
        
        try:
            connection = self.connection_pool.get_connection()
            cursor = connection.cursor()
            
            # Get total count for pagination
            count_query = f"SELECT COUNT(*) FROM {TABLE_NAME}"
            cursor.execute(count_query)
            total_count = cursor.fetchone()[0]
            
            # Process in batches for high performance
            for offset in range(0, total_count, batch_size):
                query = f"""
                SELECT {ID_COLUMN}, {STATUS_COLUMN} 
                FROM {TABLE_NAME} 
                LIMIT %s OFFSET %s
                """
                cursor.execute(query, (batch_size, offset))
                
                for record_id, status in cursor.fetchall():
                    current_records[str(record_id)] = int(status)
            
            cursor.close()
            connection.close()
            
        except Exception as e:
            logger.error(f"Error fetching from MySQL: {e}")
            return {}
        
        return current_records
    
    def _process_batch(self, batch_data: Dict[str, int]) -> Set[str]:
        """
        Process a batch of records and detect status changes.
        
        Args:
            batch_data: Dictionary of current record statuses
            
        Returns:
            Set of record IDs with status changes
        """
        changed_records = set()
        
        for record_id, current_status in batch_data.items():
            previous_status = self.status_history.get(record_id)
            
            # Check if status changed from 0 to 1 or 1 to 0
            if previous_status is not None and previous_status != current_status:
                if (previous_status == 0 and current_status == 1) or (previous_status == 1 and current_status == 0):
                    changed_records.add(record_id)
                    logger.info(f"Status change detected: Record {record_id} changed from {previous_status} to {current_status}")
            
            # Update history
            self.status_history[record_id] = current_status
        
        return changed_records
    
    def monitor_status_changes(self, batch_size: int | None = None) -> Set[str]:
        """
        Main method to monitor status changes with high performance.
        
        Args:
            batch_size: Number of records to process per batch
            
        Returns:
            Set of record IDs with status changes
        """
        batch_size = batch_size or BATCH_SIZE
        start_time = time.time()
        
        # Fetch current records from MySQL
        current_records = self._get_mysql_records(batch_size)
        
        if not current_records:
            logger.warning("No records found in MySQL")
            return set()
        
        # Process records and detect changes
        changed_records = self._process_batch(current_records)
        
        # Save updated history
        self._save_status_history()
        
        elapsed_time = time.time() - start_time
        records_processed = len(current_records)
        
        logger.info(f"Processed {records_processed} records in {elapsed_time:.3f} seconds "
                   f"({records_processed/elapsed_time:.0f} records/second)")
        
        if changed_records:
            logger.info(f"Found {len(changed_records)} records with status changes: {changed_records}")
        else:
            logger.info("No status changes detected")
        
        return changed_records
    
    def continuous_monitoring(self, interval_seconds: int | None = None, batch_size: int | None = None):
        """
        Run continuous monitoring with specified interval.
        
        Args:
            interval_seconds: Time between monitoring cycles
            batch_size: Number of records to process per batch
        """
        interval_seconds = interval_seconds or MONITORING_INTERVAL
        batch_size = batch_size or BATCH_SIZE
        
        logger.info(f"Starting continuous monitoring with {interval_seconds}s intervals")
        
        try:
            while True:
                self.monitor_status_changes(batch_size)
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in continuous monitoring: {e}")


def main():
    """Main function to run the status monitor."""
    
    # Create status monitor instance
    monitor = StatusMonitor()
    
    # Run single check
    print("Running status check...")
    changed_records = monitor.monitor_status_changes()
    
    if changed_records:
        print(f"Status changes detected for records: {changed_records}")
    else:
        print("No status changes detected")
    
    # Uncomment the line below to run continuous monitoring
    # monitor.continuous_monitoring()


if __name__ == "__main__":
    main() 