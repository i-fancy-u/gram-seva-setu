# services/bandwidth_adapter.py
from services.response_generator import ResponseGenerator
from services.sms_formatter import SMSFormatter

class BandwidthAdapter:
    """Adapt content delivery based on network bandwidth"""
    
    def __init__(self):
        self.response_generator = ResponseGenerator()
        self.sms_formatter = SMSFormatter()
    
    def adapt_response(self, response_dict, bandwidth_mode):
        """
        Adapt response based on bandwidth mode
        
        Args:
            response_dict: Response from ResponseGenerator
            bandwidth_mode: 'high', 'medium', or 'low'
        
        Returns:
            dict: Adapted response with appropriate content
        """
        if bandwidth_mode == 'high':
            return self._prepare_high_bandwidth_response(response_dict)
        elif bandwidth_mode == 'medium':
            return self._prepare_medium_bandwidth_response(response_dict)
        else:  # low
            return self._prepare_low_bandwidth_response(response_dict)
    
    def _prepare_high_bandwidth_response(self, response_dict):
        """
        High bandwidth: Full response with all features
        - Full text response
        - Audio available
        - Rich formatting
        - Images/icons
        """
        return {
            'mode': 'high',
            'display_type': 'full',
            'content': {
                'text': response_dict['full_response'],
                'sms_backup': response_dict['sms_response'],
                'audio_enabled': True,
                'formatting': 'rich',
                'show_images': True,
                'show_icons': True,
                'animations': True
            },
            'data': response_dict.get('data'),
            'estimated_size_kb': self._estimate_response_size(response_dict, 'high')
        }
    
    def _prepare_medium_bandwidth_response(self, response_dict):
        """
        Medium bandwidth: Simplified response
        - SMS version text
        - Audio available
        - Basic formatting
        - No images
        """
        return {
            'mode': 'medium',
            'display_type': 'simplified',
            'content': {
                'text': response_dict['sms_response'],
                'sms_backup': response_dict['sms_response'],
                'audio_enabled': True,
                'formatting': 'basic',
                'show_images': False,
                'show_icons': False,
                'animations': False
            },
            'data': response_dict.get('data'),
            'estimated_size_kb': self._estimate_response_size(response_dict, 'medium')
        }
    
    def _prepare_low_bandwidth_response(self, response_dict):
        """
        Low bandwidth: SMS-only response
        - SMS version only
        - No audio
        - Plain text
        - No formatting
        """
        return {
            'mode': 'low',
            'display_type': 'sms_only',
            'content': {
                'text': response_dict['sms_response'],
                'sms_backup': response_dict['sms_response'],
                'audio_enabled': False,
                'formatting': 'none',
                'show_images': False,
                'show_icons': False,
                'animations': False
            },
            'data': None,  
            'estimated_size_kb': self._estimate_response_size(response_dict, 'low')
        }
    
    def _estimate_response_size(self, response_dict, mode):
        """
        Estimate response size in KB
        
        Returns:
            float: Estimated size in KB
        """
        if mode == 'high':
            
            text_size = len(response_dict['full_response'].encode('utf-8')) / 1024
            overhead = 50  
            return round(text_size + overhead, 2)
        
        elif mode == 'medium':
            
            text_size = len(response_dict['sms_response'].encode('utf-8')) / 1024
            overhead = 10  
            return round(text_size + overhead, 2)
        
        else:  # low
            # SMS text only
            text_size = len(response_dict['sms_response'].encode('utf-8')) / 1024
            return round(text_size, 2)
    
    def detect_bandwidth_from_request(self, request):
        """
        Detect bandwidth from browser request (if available)
        Uses Network Information API data sent from frontend
        
        Args:
            request: Flask request object
        
        Returns:
            str: 'high', 'medium', or 'low'
        """
        # Try to get from request parameter
        bandwidth_mode = request.args.get('bandwidth_mode') or request.form.get('bandwidth_mode')
        
        if bandwidth_mode in ['high', 'medium', 'low']:
            return bandwidth_mode
        
        # Try to get from connection type header (if available)
        effective_type = request.headers.get('X-Connection-Type', '').lower()
        
        if effective_type == '4g':
            return 'high'
        elif effective_type == '3g':
            return 'medium'
        elif effective_type in ['2g', 'slow-2g']:
            return 'low'
        
        # Default to medium if unknown
        return 'medium'
    
    def get_bandwidth_recommendations(self, bandwidth_mode, language='en'):
        """
        Get recommendations for user based on bandwidth
        
        Returns:
            dict: Recommendations
        """
        recommendations = {
            'high': {
                'en': 'You have good network speed. All features available.',
                'hi': 'आपका नेटवर्क अच्छा है। सभी सुविधाएं उपलब्ध हैं।',
                'mr': 'तुमचे नेटवर्क चांगले आहे. सर्व वैशिष्ट्ये उपलब्ध आहेत.'
            },
            'medium': {
                'en': 'Moderate network speed. Using optimized mode.',
                'hi': 'सामान्य नेटवर्क गति। अनुकूलित मोड का उपयोग कर रहे हैं।',
                'mr': 'मध्यम नेटवर्क गती. अनुकूलित मोड वापरत आहोत.'
            },
            'low': {
                'en': 'Slow network detected. Using SMS-only mode for best experience.',
                'hi': 'धीमा नेटवर्क। सर्वोत्तम अनुभव के लिए केवल SMS मोड का उपयोग कर रहे हैं।',
                'mr': 'मंद नेटवर्क आढळले. सर्वोत्तम अनुभवासाठी फक्त SMS मोड वापरत आहोत.'
            }
        }
        
        return recommendations.get(bandwidth_mode, {}).get(language, 'Network mode: ' + bandwidth_mode)
    
    def calculate_data_savings(self, service_count, bandwidth_mode):
        """
        Calculate data savings compared to traditional portal
        
        Args:
            service_count: Number of queries
            bandwidth_mode: Current mode
        
        Returns:
            dict: Data usage comparison
        """
        
        traditional_portal_mb = 2.5 
        
        our_usage = {
            'high': 0.05,    
            'medium': 0.01,  # 10 KB
            'low': 0.001     # 1 KB
        }
        
        our_mb = our_usage.get(bandwidth_mode, 0.01)
        
        traditional_total = service_count * traditional_portal_mb
        our_total = service_count * our_mb
        savings = traditional_total - our_total
        savings_percent = (savings / traditional_total * 100) if traditional_total > 0 else 0
        
        return {
            'traditional_usage_mb': round(traditional_total, 2),
            'our_usage_mb': round(our_total, 3),
            'savings_mb': round(savings, 2),
            'savings_percent': round(savings_percent, 1)
        }
    
    def get_mode_features(self, bandwidth_mode):
        """
        Get list of features available in each mode
        
        Returns:
            dict: Feature availability
        """
        features = {
            'high': {
                'full_text': True,
                'audio': True,
                'images': True,
                'animations': True,
                'charts': True,
                'rich_formatting': True,
                'sms_backup': True
            },
            'medium': {
                'full_text': False,
                'audio': True,
                'images': False,
                'animations': False,
                'charts': False,
                'rich_formatting': False,
                'sms_backup': True
            },
            'low': {
                'full_text': False,
                'audio': False,
                'images': False,
                'animations': False,
                'charts': False,
                'rich_formatting': False,
                'sms_backup': True
            }
        }
        
        return features.get(bandwidth_mode, features['medium'])
    
    def should_preload_audio(self, bandwidth_mode):
        """Check if audio should be preloaded"""
        return bandwidth_mode in ['high', 'medium']
    
    def should_show_images(self, bandwidth_mode):
        """Check if images should be loaded"""
        return bandwidth_mode == 'high'
    
    def get_timeout_seconds(self, bandwidth_mode):
        """Get recommended timeout for requests based on bandwidth"""
        timeouts = {
            'high': 5,
            'medium': 10,
            'low': 30
        }
        return timeouts.get(bandwidth_mode, 10)