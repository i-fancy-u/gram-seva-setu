# services/translation.py
import json
import os
from config import Config

class TranslationService:
    """Handle translations for multiple languages"""
    
    def __init__(self):
        self.translations_file = os.path.join(Config.DATA_DIR, 'translations.json')
        self.translations = self._load_translations()
    
    def _load_translations(self):
        """Load translations from JSON file"""
        try:
            with open(self.translations_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading translations: {e}")
            return {}
    
    def get_text(self, key, language='en', **kwargs):
        """
        Get translated text for a key
        
        Args:
            key: Translation key (e.g., 'welcome', 'authentication.enter_phone')
            language: Language code ('en', 'hi', 'mr')
            **kwargs: Variables to substitute in text (e.g., name="Ramesh")
        
        Returns:
            Translated text with variables substituted
        """
        # Handle nested keys (e.g., 'authentication.enter_phone')
        keys = key.split('.')
        data = self.translations
        
        for k in keys:
            if isinstance(data, dict) and k in data:
                data = data[k]
            else:
                return key  # Return key itself if translation not found
        
        # Get text in specified language
        if isinstance(data, dict) and language in data:
            text = data[language]
        else:
            # Fallback to English
            text = data.get('en', key) if isinstance(data, dict) else str(data)
        
        # Substitute variables
        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError:
                pass  # If variable not provided, leave placeholder
        
        return text
    
    def get_service_name(self, service, language='en'):
        """Get service name in specified language"""
        return self.get_text(f'services.{service}', language)
    
    def get_error_message(self, error_type, language='en', **kwargs):
        """Get error message in specified language"""
        return self.get_text(f'errors.{error_type}', language, **kwargs)
    
    def get_bandwidth_message(self, mode, language='en'):
        """Get bandwidth mode message"""
        return self.get_text(f'bandwidth_messages.{mode}_mode', language)
    
    def format_response(self, response_type, service, language, mode='full', **data):
        """
        Format a complete response in specified language
        
        Args:
            response_type: Type of response (e.g., 'pm_kisan_response')
            service: Service name
            language: Language code
            mode: 'full' or 'sms'
            **data: Data to fill in the template
        
        Returns:
            Formatted response text
        """
        key = f'{response_type}.{mode}'
        template = self.get_text(key, language)
        
        try:
            return template.format(**data)
        except KeyError as e:
            print(f"Missing data key: {e}")
            return template
    
    def translate_pm_kisan_response(self, data, language, mode='full'):
        """Generate PM-KISAN response in specified language"""
        template_data = {
            'name': data.get('beneficiary_name', ''),
            'amount': data['last_payment']['amount'],
            'date': data['last_payment']['date'],
            'installment': data['last_payment']['installment'],
            'status': data['last_payment']['status'],
            'utr': data['last_payment']['utr_number'],
            'next_installment': data['next_payment']['installment'],
            'next_amount': data['next_payment']['amount'],
            'next_date': data['next_payment']['expected_date'],
            'total': data['total_received'],
            'bank': data['bank_account']
        }
        
        return self.format_response('pm_kisan_response', 'pm_kisan', language, mode, **template_data)
    
    def translate_land_records_response(self, data, language, mode='full'):
        """Generate land records response in specified language"""
        template_data = {
            'name': data.get('owner_name', ''),
            'survey': data['survey_number'],
            'area': data['area_acres'],
            'hectares': data['area_hectares'],
            'village': data['village'],
            'tehsil': data['tehsil'],
            'district': data['district'],
            'state': data['state'],
            'land_type': data['land_type'],
            'irrigation': data['irrigation'],
            'status': data['title_status'],
            'updated': data['last_updated']
        }
        
        return self.format_response('land_records_response', 'land_records', language, mode, **template_data)
    
    def translate_ration_card_response(self, data, language, mode='full'):
        """Generate ration card response in specified language"""
        template_data = {
            'name': data.get('cardholder_name', ''),
            'card_no': data['card_number'],
            'card_type': data['card_type'],
            'members': data['family_members'],
            'fps_name': data['fps_name'],
            'fps_address': data['fps_address'],
            'rice_quota': data['monthly_quota']['rice_kg'],
            'wheat_quota': data['monthly_quota']['wheat_kg'],
            'sugar_quota': data['monthly_quota']['sugar_kg'],
            'last_date': data['last_collection']['date'],
            'next_date': data['next_collection_after'],
            'rice_stock': data['current_stock_status']['rice'],
            'wheat_stock': data['current_stock_status']['wheat'],
            'sugar_stock': data['current_stock_status']['sugar'],
            'rice_status': data['current_stock_status']['rice']
        }
        
        return self.format_response('ration_card_response', 'ration_card', language, mode, **template_data)
    
    def translate_pension_response(self, data, language, mode='full'):
        """Generate pension response in specified language"""
        template_data = {
            'name': data.get('beneficiary_name', ''),
            'type': data['pension_type'],
            'pension_id': data['pension_id'],
            'amount': data['monthly_amount'],
            'last_month': data['last_payment']['month'],
            'last_amount': data['last_payment']['amount'],
            'last_date': data['last_payment']['date'],
            'status': data['last_payment']['status'],
            'utr': data['last_payment']['utr_number'],
            'next_month': data['next_payment']['month'],
            'next_date': data['next_payment']['expected_date'],
            'yearly_total': data['total_received_this_year'],
            'bank': data['bank_account'],
            'date': data['last_payment']['date']
        }
        
        return self.format_response('pension_response', 'pension', language, mode, **template_data)
    
    def translate_mgnrega_response(self, data, language, mode='full'):
        """Generate MGNREGA response in specified language"""
        template_data = {
            'name': data.get('worker_name', ''),
            'job_card': data['job_card_number'],
            'days_worked': data['days_worked_this_year'],
            'days_remaining': data['days_remaining'],
            'wage_rate': data['wage_rate_per_day'],
            'project': data['last_work']['project'],
            'dates': data['last_work']['dates'],
            'work_days': data['last_work']['days_worked'],
            'earned': data['last_work']['amount_earned'],
            'payment_status': data['last_work']['payment_status'],
            'next_project': data['upcoming_work']['project'],
            'next_date': data['upcoming_work']['start_date'],
            'location': data['upcoming_work']['location'],
            'time': data['upcoming_work']['report_time'],
            'yearly_total': data['total_earned_this_year'],
            'bank': data['bank_account'],
            'days': data['days_worked_this_year']
        }
        
        return self.format_response('mgnrega_response', 'mgnrega', language, mode, **template_data)
    
    def translate_grievance_response(self, data, language):
        """Generate grievance filing confirmation in specified language"""
        template_data = {
            'grievance_id': data['grievance_id'],
            'issue': data['issue_type'],
            'location': data['location'],
            'dept': data['assigned_to'],
            'days': data['expected_resolution_days']
        }
        
        return self.format_response('grievance_response', 'water_complaint', language, 'filed', **template_data)
    
    def get_supported_languages(self):
        """Get list of supported languages"""
        return list(Config.LANGUAGES.keys())
    
    def get_language_name(self, language_code):
        """Get full language name from code"""
        return Config.LANGUAGES.get(language_code, language_code)
