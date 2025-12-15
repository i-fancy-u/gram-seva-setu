# services/response_generator.py
from services.govt_api_mock import GovtAPIMock
from services.translation import TranslationService
from utils.helpers import truncate_text

class ResponseGenerator:
    """Generate responses for different services"""
    
    def __init__(self):
        self.govt_api = GovtAPIMock()
        self.translator = TranslationService()
    
    def generate_response(self, user, service, language, bandwidth_mode='medium'):
        """
        Generate response for a service query
        
        Args:
            user: User object
            service: Service name (pm_kisan, land_records, etc.)
            language: Language code (en, hi, mr)
            bandwidth_mode: high/medium/low
        
        Returns:
            dict: {
                'success': True/False,
                'service': service name,
                'full_response': full text response,
                'sms_response': SMS version (<=160 chars),
                'data': raw data from govt API,
                'error': error message if any
            }
        """
        # Check if user is enrolled in service
        if service != 'water_complaint' and not user.is_enrolled_in(service):
            error_msg = self.translator.get_error_message('not_enrolled', language, 
                                                          service=self.translator.get_service_name(service, language))
            return {
                'success': False,
                'service': service,
                'full_response': error_msg,
                'sms_response': truncate_text(error_msg, 160),
                'data': None,
                'error': 'not_enrolled'
            }
        
        # Fetch data from government API
        data = self._fetch_service_data(service, user.phone)
        
        if not data:
            error_msg = self.translator.get_error_message('no_data', language)
            return {
                'success': False,
                'service': service,
                'full_response': error_msg,
                'sms_response': truncate_text(error_msg, 160),
                'data': None,
                'error': 'no_data'
            }
        
        # Generate response based on service type
        try:
            if service == 'pm_kisan':
                full_response = self.translator.translate_pm_kisan_response(data, language, 'full')
                sms_response = self.translator.translate_pm_kisan_response(data, language, 'sms')
            
            elif service == 'land_records':
                full_response = self.translator.translate_land_records_response(data, language, 'full')
                sms_response = self.translator.translate_land_records_response(data, language, 'sms')
            
            elif service == 'ration_card':
                full_response = self.translator.translate_ration_card_response(data, language, 'full')
                sms_response = self.translator.translate_ration_card_response(data, language, 'sms')
            
            elif service == 'pension':
                full_response = self.translator.translate_pension_response(data, language, 'full')
                sms_response = self.translator.translate_pension_response(data, language, 'sms')
            
            elif service == 'mgnrega':
                full_response = self.translator.translate_mgnrega_response(data, language, 'full')
                sms_response = self.translator.translate_mgnrega_response(data, language, 'sms')
            
            else:
                error_msg = self.translator.get_error_message('system_error', language)
                return {
                    'success': False,
                    'service': service,
                    'full_response': error_msg,
                    'sms_response': truncate_text(error_msg, 160),
                    'data': None,
                    'error': 'invalid_service'
                }
            
            # Ensure SMS response is within limit
            sms_response = truncate_text(sms_response, 160)
            
            return {
                'success': True,
                'service': service,
                'full_response': full_response,
                'sms_response': sms_response,
                'data': data,
                'error': None
            }
        
        except Exception as e:
            print(f"Error generating response: {e}")
            error_msg = self.translator.get_error_message('system_error', language)
            return {
                'success': False,
                'service': service,
                'full_response': error_msg,
                'sms_response': truncate_text(error_msg, 160),
                'data': None,
                'error': 'generation_error'
            }
    
    def generate_grievance_response(self, user, grievance_details, language):
        """
        Generate response for grievance filing
        
        Args:
            user: User object
            grievance_details: dict with issue_type and description
            language: Language code
        
        Returns:
            dict: Response with grievance ID and confirmation
        """
        try:
            # File grievance with govt API
            result = self.govt_api.file_grievance(
                phone=user.phone,
                user_name=user.name,
                village=user.village,
                issue_type=grievance_details['issue_type'],
                description=grievance_details['description']
            )
            
            # Generate confirmation message
            response = self.translator.translate_grievance_response(result, language)
            
            return {
                'success': True,
                'service': 'water_complaint',
                'full_response': response,
                'sms_response': truncate_text(response, 160),
                'data': result,
                'error': None
            }
        
        except Exception as e:
            print(f"Error filing grievance: {e}")
            error_msg = self.translator.get_error_message('system_error', language)
            return {
                'success': False,
                'service': 'water_complaint',
                'full_response': error_msg,
                'sms_response': truncate_text(error_msg, 160),
                'data': None,
                'error': 'filing_error'
            }
    
    def _fetch_service_data(self, service, phone):
        """Fetch data from appropriate government API"""
        if service == 'pm_kisan':
            return self.govt_api.get_pm_kisan_status(phone)
        elif service == 'land_records':
            return self.govt_api.get_land_records(phone)
        elif service == 'ration_card':
            return self.govt_api.get_ration_card_status(phone)
        elif service == 'pension':
            return self.govt_api.get_pension_status(phone)
        elif service == 'mgnrega':
            return self.govt_api.get_mgnrega_status(phone)
        else:
            return None
    
    def get_adaptive_response(self, response_dict, bandwidth_mode):
        """
        Return appropriate response based on bandwidth mode
        
        Args:
            response_dict: Response from generate_response()
            bandwidth_mode: high/medium/low
        
        Returns:
            str: Appropriate response text
        """
        if bandwidth_mode == 'low':
            # Return only SMS version for low bandwidth
            return response_dict['sms_response']
        elif bandwidth_mode == 'medium':
            # Return SMS version (optimized)
            return response_dict['sms_response']
        else:  # high
            # Return full response
            return response_dict['full_response']
    
    def format_for_audio(self, text, language):
        """
        Format text for text-to-speech
        Remove special characters that sound bad when spoken
        
        Args:
            text: Text to format
            language: Language code
        
        Returns:
            str: Cleaned text for audio
        """
        # Remove excessive formatting
        cleaned = text.replace('\n\n', '. ')
        cleaned = cleaned.replace('\n', '. ')
        cleaned = cleaned.replace('  ', ' ')
        
        # Remove special characters that don't read well
        cleaned = cleaned.replace('₹', 'rupees ')
        cleaned = cleaned.replace('Rs.', 'rupees ')
        cleaned = cleaned.replace('***', '')
        cleaned = cleaned.replace('****', '')
        
        # Replace numbers with words for better pronunciation (optional)
        # This can be enhanced based on language
        
        return cleaned.strip()
    
    def generate_welcome_message(self, user, language):
        """Generate personalized welcome message"""
        welcome_text = self.translator.get_text('authentication.auth_success', language, name=user.name)
        return welcome_text
    
    def generate_service_menu(self, user, language):
        """Generate list of available services for user"""
        available_services = []
        
        for service in user.services_enrolled:
            service_name = self.translator.get_service_name(service, language)
            available_services.append(service_name)
        
        # Always add grievance option
        grievance_name = self.translator.get_service_name('water_complaint', language)
        available_services.append(grievance_name)
        
        return available_services
