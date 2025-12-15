# services/query_handler.py
import json
import os
from config import Config

class QueryHandler:
    """Parse user queries and identify service type"""
    
    def __init__(self):
        self.templates_file = os.path.join(Config.DATA_DIR, 'query_templates.json')
        self.templates = self._load_templates()
    
    def _load_templates(self):
        """Load query templates from JSON"""
        try:
            with open(self.templates_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading query templates: {e}")
            return {}
    
    def identify_service(self, query_text):
        """
        Identify which service the user is asking about
        
        Args:
            query_text: User's query in any language
        
        Returns:
            tuple: (service_name, confidence_score)
        """
        query_lower = query_text.lower()
        
        # Count keyword matches for each service
        match_scores = {}
        
        for service, template_data in self.templates.items():
            keywords = template_data.get('keywords', [])
            
            # Count how many keywords appear in query
            matches = sum(1 for keyword in keywords if keyword.lower() in query_lower)
            
            if matches > 0:
                match_scores[service] = matches
        
        # Return service with highest match score
        if match_scores:
            best_service = max(match_scores, key=match_scores.get)
            confidence = match_scores[best_service]
            return best_service, confidence
        
        return None, 0
    
    def parse_query(self, query_text, user_language='en'):
        """
        Parse query and extract intent
        
        Args:
            query_text: User's query
            user_language: User's preferred language
        
        Returns:
            dict: {
                'service': service name,
                'confidence': confidence score,
                'query_type': 'status_check' or 'grievance',
                'keywords_found': list of matched keywords
            }
        """
        service, confidence = self.identify_service(query_text)
        
        if not service:
            return {
                'service': None,
                'confidence': 0,
                'query_type': 'unknown',
                'keywords_found': []
            }
        
        # Determine query type
        query_type = 'grievance' if service == 'water_complaint' else 'status_check'
        
        # Find which keywords matched
        keywords_found = []
        query_lower = query_text.lower()
        
        if service in self.templates:
            keywords = self.templates[service].get('keywords', [])
            keywords_found = [kw for kw in keywords if kw.lower() in query_lower]
        
        return {
            'service': service,
            'confidence': confidence,
            'query_type': query_type,
            'keywords_found': keywords_found
        }
    
    def is_grievance(self, service):
        """Check if service is a grievance type"""
        grievance_services = ['water_complaint']
        return service in grievance_services
    
    def extract_grievance_details(self, query_text):
        """
        Extract details from grievance query
        
        Returns:
            dict: {
                'issue_type': type of issue,
                'description': user's description
            }
        """
        query_lower = query_text.lower()
        
        # Determine issue type based on keywords
        issue_keywords = {
            'water': ['water', 'paani', 'pani', 'supply', 'tap', 'पानी', 'जल', 'पाणी'],
            'sanitation': ['toilet', 'sanitation', 'clean', 'शौचालय', 'स्वच्छता'],
            'drainage': ['drain', 'drainage', 'sewage', 'nali', 'नाली', 'गटार'],
            'road': ['road', 'sadak', 'सड़क', 'रस्ता'],
            'electricity': ['light', 'bijli', 'electric', 'बिजली', 'वीज']
        }
        
        issue_type = 'other'
        for issue, keywords in issue_keywords.items():
            if any(kw in query_lower for kw in keywords):
                issue_type = issue
                break
        
        return {
            'issue_type': issue_type,
            'description': query_text
        }
    
    def validate_query(self, query_text):
        """
        Validate if query is processable
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not query_text or len(query_text.strip()) < 3:
            return False, "Query too short"
        
        if len(query_text) > 500:
            return False, "Query too long"
        
        # Check if we can identify a service
        service, confidence = self.identify_service(query_text)
        
        if not service:
            return False, "Could not understand query. Please mention the service you need."
        
        return True, None
    
    def get_sample_queries(self, service=None, language='en'):
        """
        Get sample queries for a service or all services
        
        Args:
            service: Specific service or None for all
            language: Filter by language if possible
        
        Returns:
            list: Sample queries
        """
        if service and service in self.templates:
            return self.templates[service].get('sample_queries', [])
        
        # Return samples from all services
        all_samples = []
        for service_data in self.templates.values():
            samples = service_data.get('sample_queries', [])
            all_samples.extend(samples[:2])  # Take 2 from each
        
        return all_samples
    
    def suggest_service(self, partial_query):
        """
        Suggest service based on partial query
        Useful for autocomplete/suggestions
        
        Returns:
            list: Suggested services
        """
        if len(partial_query) < 2:
            return []
        
        query_lower = partial_query.lower()
        suggestions = []
        
        for service, template_data in self.templates.items():
            keywords = template_data.get('keywords', [])
            
            # Check if any keyword starts with partial query
            if any(kw.lower().startswith(query_lower) or query_lower in kw.lower() 
                   for kw in keywords):
                suggestions.append(service)
        
        return suggestions
    
    def get_all_services(self):
        """Get list of all available services"""
        return list(self.templates.keys())
    
    def get_service_keywords(self, service):
        """Get keywords for a specific service"""
        if service in self.templates:
            return self.templates[service].get('keywords', [])
        return []