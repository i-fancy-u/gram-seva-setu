# models/query_log.py
import json
import os
from datetime import datetime
from config import Config

class QueryLog:
    """Query logging and analytics"""
    
    def __init__(self):
        self.log_file = os.path.join(Config.DATA_DIR, 'query_log.json')
        self._ensure_log_file_exists()
    
    def _ensure_log_file_exists(self):
        """Create log file if it doesn't exist"""
        if not os.path.exists(self.log_file):
            initial_data = {
                "queries": [],
                "statistics": {
                    "total_queries": 0,
                    "successful_queries": 0,
                    "failed_queries": 0,
                    "avg_response_time_ms": 0,
                    "queries_by_service": {
                        "pm_kisan": 0,
                        "land_records": 0,
                        "ration_card": 0,
                        "pension": 0,
                        "mgnrega": 0,
                        "water_complaint": 0
                    },
                    "queries_by_language": {
                        "en": 0,
                        "hi": 0,
                        "mr": 0
                    },
                    "queries_by_bandwidth": {
                        "high": 0,
                        "medium": 0,
                        "low": 0
                    }
                }
            }
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
    
    def _load_log(self):
        """Load log data from file"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self._ensure_log_file_exists()
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    def _save_log(self, data):
        """Save log data to file"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add_query(self, phone, name, service, query_text, language, 
                  bandwidth_mode, response_time_ms, status='success'):
        """Add a new query to the log"""
        log_data = self._load_log()
        
        # Generate query ID
        query_id = f"Q-{datetime.now().strftime('%Y%m%d')}-{len(log_data['queries']) + 1:04d}"
        
        # Create query entry
        query_entry = {
            "id": query_id,
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "phone": phone,
            "name": name,
            "service": service,
            "query_text": query_text,
            "language": language,
            "bandwidth_mode": bandwidth_mode,
            "response_time_ms": response_time_ms,
            "status": status
        }
        
        # Add to queries list
        log_data['queries'].append(query_entry)
        
        # Update statistics
        stats = log_data['statistics']
        stats['total_queries'] += 1
        
        if status == 'success':
            stats['successful_queries'] += 1
        else:
            stats['failed_queries'] += 1
        
        # Update service count
        if service in stats['queries_by_service']:
            stats['queries_by_service'][service] += 1
        
        # Update language count
        if language in stats['queries_by_language']:
            stats['queries_by_language'][language] += 1
        
        # Update bandwidth count
        if bandwidth_mode in stats['queries_by_bandwidth']:
            stats['queries_by_bandwidth'][bandwidth_mode] += 1
        
        # Update average response time
        total = stats['total_queries']
        current_avg = stats['avg_response_time_ms']
        stats['avg_response_time_ms'] = ((current_avg * (total - 1)) + response_time_ms) / total
        
        # Save updated log
        self._save_log(log_data)
        
        return query_id
    
    def get_recent_queries(self, limit=20):
        """Get most recent queries"""
        log_data = self._load_log()
        queries = log_data['queries']
        
        # Return last 'limit' queries (most recent first)
        return list(reversed(queries[-limit:]))
    
    def get_statistics(self):
        """Get current statistics"""
        log_data = self._load_log()
        return log_data['statistics']
    
    def get_all_queries(self):
        """Get all queries"""
        log_data = self._load_log()
        return log_data['queries']
    
    def get_queries_by_phone(self, phone):
        """Get all queries by a specific phone number"""
        log_data = self._load_log()
        return [q for q in log_data['queries'] if q['phone'] == phone]
    
    def get_queries_by_service(self, service):
        """Get all queries for a specific service"""
        log_data = self._load_log()
        return [q for q in log_data['queries'] if q['service'] == service]
    
    def clear_logs(self):
        """Clear all logs (for testing/demo reset)"""
        self._ensure_log_file_exists()
        return True