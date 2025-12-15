# services/govt_api_mock.py
import json
import os
from config import Config

class GovtAPIMock:
    """Mock government API responses"""
    
    def __init__(self):
        self.records_file = os.path.join(Config.DATA_DIR, 'mock_records.json')
        self.records = self._load_records()
    
    def _load_records(self):
        """Load mock government records from JSON"""
        try:
            with open(self.records_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading mock records: {e}")
            return {}
    
    def get_pm_kisan_status(self, phone):
        """
        Mock PM-KISAN API
        Simulates: https://pmkisan.gov.in/BeneficiaryStatus.aspx
        """
        pm_kisan_data = self.records.get('pm_kisan', {})
        return pm_kisan_data.get(phone, None)
    
    def get_land_records(self, phone):
        """
        Mock Mahabhulekh/Bhulekh API
        Simulates: https://mahabhulekh.maharashtra.gov.in/
        """
        land_data = self.records.get('land_records', {})
        return land_data.get(phone, None)
    
    def get_ration_card_status(self, phone):
        """
        Mock PDS (Public Distribution System) API
        Simulates: https://nfsa.gov.in/
        """
        ration_data = self.records.get('ration_card', {})
        return ration_data.get(phone, None)
    
    def get_pension_status(self, phone):
        """
        Mock Pension API
        Simulates: State pension portals
        """
        pension_data = self.records.get('pension', {})
        return pension_data.get(phone, None)
    
    def get_mgnrega_status(self, phone):
        """
        Mock MGNREGA API
        Simulates: https://nrega.nic.in/
        """
        mgnrega_data = self.records.get('mgnrega', {})
        return mgnrega_data.get(phone, None)
    
    def file_grievance(self, phone, user_name, village, issue_type, description):
        """
        Mock Grievance Filing API
        Simulates: Local government complaint systems
        """
        from utils.helpers import generate_grievance_id, get_current_timestamp
        
        grievance_id = generate_grievance_id()
        
        # Determine department based on issue type
        dept_mapping = {
            'water': 'Public Works Department (PWD)',
            'sanitation': 'Municipal Corporation',
            'drainage': 'Municipal Corporation',
            'toilet': 'Swachh Bharat Mission',
            'road': 'Public Works Department (PWD)',
            'electricity': 'State Electricity Board',
            'other': 'District Administration'
        }
        
        department = dept_mapping.get(issue_type, 'District Administration')
        
        # Expected resolution time (in days)
        resolution_days = {
            'water': 3,
            'sanitation': 5,
            'drainage': 5,
            'toilet': 7,
            'road': 10,
            'electricity': 2,
            'other': 7
        }
        
        days = resolution_days.get(issue_type, 7)
        
        return {
            'grievance_id': grievance_id,
            'status': 'REGISTERED',
            'issue_type': issue_type,
            'description': description,
            'location': village,
            'filed_by': user_name,
            'phone': phone,
            'filed_date': get_current_timestamp(),
            'assigned_to': department,
            'expected_resolution_days': days,
            'current_status': 'Complaint registered and assigned to department',
            'tracking_info': f"Track status by replying: STATUS {grievance_id}"
        }
    
    def get_grievance_status(self, grievance_id):
        """
        Mock Grievance Status Check
        """
        # For demo purposes, return mock status
        # In production, this would query a grievance database
        return {
            'grievance_id': grievance_id,
            'status': 'IN_PROGRESS',
            'current_status': 'Field inspection completed. Repair work scheduled.',
            'last_updated': '2024-12-13 14:30:00',
            'estimated_completion': '2024-12-17'
        }
    
    def check_service_availability(self, service, phone):
        """
        Check if data is available for a service
        """
        service_map = {
            'pm_kisan': 'pm_kisan',
            'land_records': 'land_records',
            'ration_card': 'ration_card',
            'pension': 'pension',
            'mgnrega': 'mgnrega'
        }
        
        record_type = service_map.get(service)
        if not record_type:
            return False
        
        records = self.records.get(record_type, {})
        return phone in records
    
    def get_all_services_for_user(self, phone):
        """
        Get all available service data for a user
        """
        available_services = {}
        
        services = ['pm_kisan', 'land_records', 'ration_card', 'pension', 'mgnrega']
        
        for service in services:
            if self.check_service_availability(service, phone):
                available_services[service] = True
        
        return available_services