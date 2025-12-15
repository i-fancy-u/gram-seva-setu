# services/voice_guide.py
import os
import hashlib
from gtts import gTTS
from config import Config

class VoiceGuide:
    """Generate voice responses for IVR system"""
    
    def __init__(self):
        self.audio_dir = os.path.join(Config.AUDIO_DIR, 'responses')
        self._ensure_audio_dir_exists()
    
    def _ensure_audio_dir_exists(self):
        """Create audio directory if it doesn't exist"""
        os.makedirs(self.audio_dir, exist_ok=True)
    
    def _get_audio_filename(self, text, language):
        """Generate unique filename based on text and language"""
        # Create hash of text to avoid regenerating same audio
        text_hash = hashlib.md5(f"{text}_{language}".encode()).hexdigest()
        return os.path.join(self.audio_dir, f"{language}_{text_hash}.mp3")
    
    def generate_audio(self, text, language='hi', slow=False):
        """
        Generate audio file from text
        
        Args:
            text: Text to convert to speech
            language: Language code (hi, en, mr)
            slow: Speak slowly (useful for elderly users)
        
        Returns:
            str: Path to generated audio file
        """
        audio_file = self._get_audio_filename(text, language)
        
        # Check if audio already exists (cache)
        if os.path.exists(audio_file):
            return audio_file
        
        try:
            # Map language codes to gTTS language codes
            lang_map = {
                'en': 'en',
                'hi': 'hi',
                'mr': 'mr'
            }
            
            gtts_lang = lang_map.get(language, 'hi')
            
            # Generate speech
            tts = gTTS(text=text, lang=gtts_lang, slow=slow)
            tts.save(audio_file)
            
            return audio_file
        
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
    
    def generate_response_audio(self, response_text, language='hi'):
        """
        Generate audio for response text
        Automatically cleans text for better speech
        
        Args:
            response_text: Response text from ResponseGenerator
            language: Language code
        
        Returns:
            str: Path to audio file
        """
        # Clean text for audio
        cleaned_text = self._clean_for_speech(response_text)
        
        return self.generate_audio(cleaned_text, language)
    
    def _clean_for_speech(self, text):
        """Clean text to sound better when spoken"""
        # Remove excessive line breaks
        cleaned = text.replace('\n\n', '. ')
        cleaned = cleaned.replace('\n', '. ')
        
        # Remove multiple spaces
        cleaned = ' '.join(cleaned.split())
        
        # Replace symbols with words
        cleaned = cleaned.replace('₹', 'rupees ')
        cleaned = cleaned.replace('Rs.', 'rupees ')
        cleaned = cleaned.replace('***', '')
        cleaned = cleaned.replace('****', '')
        cleaned = cleaned.replace('#', 'number ')
        
        # Remove special formatting characters
        cleaned = cleaned.replace('*', '')
        cleaned = cleaned.replace('_', '')
        cleaned = cleaned.replace('|', '')
        
        return cleaned.strip()
    
    def generate_welcome_audio(self, language='hi'):
        """Generate welcome message audio"""
        welcome_texts = {
            'hi': 'नमस्ते। ग्राम सेवा सेतु में आपका स्वागत है। सरकारी सेवाओं का आपका माध्यम।',
            'en': 'Welcome to Gram Seva Setu. Your gateway to government services.',
            'mr': 'नमस्कार। ग्राम सेवा सेतू मध्ये तुमचे स्वागत आहे। सरकारी सेवांचे आपले माध्यम।'
        }
        
        text = welcome_texts.get(language, welcome_texts['hi'])
        return self.generate_audio(text, language)
    
    def generate_service_menu_audio(self, language='hi'):
        """Generate service selection menu audio"""
        menu_texts = {
            'hi': 'कृपया एक सेवा चुनें। पीएम-किसान के लिए 1 दबाएं। भूमि अभिलेख के लिए 2 दबाएं। राशन कार्ड के लिए 3 दबाएं। पेंशन के लिए 4 दबाएं। मनरेगा के लिए 5 दबाएं। शिकायत दर्ज करने के लिए 6 दबाएं।',
            'en': 'Please select a service. Press 1 for PM-KISAN. Press 2 for Land Records. Press 3 for Ration Card. Press 4 for Pension. Press 5 for MGNREGA. Press 6 to file a complaint.',
            'mr': 'कृपया एक सेवा निवडा। पीएम-किसान साठी 1 दाबा। जमीन अभिलेख साठी 2 दाबा। रेशन कार्ड साठी 3 दाबा। पेन्शन साठी 4 दाबा। मनरेगा साठी 5 दाबा। तक्रार नोंदवण्यासाठी 6 दाबा।'
        }
        
        text = menu_texts.get(language, menu_texts['hi'])
        return self.generate_audio(text, language)
    
    def generate_auth_prompt_audio(self, language='hi'):
        """Generate authentication prompt audio"""
        auth_texts = {
            'hi': 'कृपया अपना 4 अंकों का पिन दर्ज करें।',
            'en': 'Please enter your 4-digit PIN.',
            'mr': 'कृपया आपला 4 अंकी पिन प्रविष्ट करा।'
        }
        
        text = auth_texts.get(language, auth_texts['hi'])
        return self.generate_audio(text, language)
    
    def generate_processing_audio(self, language='hi'):
        """Generate processing message audio"""
        processing_texts = {
            'hi': 'कृपया प्रतीक्षा करें। आपका जवाब तैयार हो रहा है।',
            'en': 'Please wait. Your response is being prepared.',
            'mr': 'कृपया प्रतीक्षा करा। तुमचा प्रतिसाद तयार केला जात आहे।'
        }
        
        text = processing_texts.get(language, processing_texts['hi'])
        return self.generate_audio(text, language)
    
    def generate_error_audio(self, error_type, language='hi'):
        """Generate error message audio"""
        error_texts = {
            'auth_failed': {
                'hi': 'गलत पिन। कृपया पुनः प्रयास करें।',
                'en': 'Invalid PIN. Please try again.',
                'mr': 'चुकीचा पिन. कृपया पुन्हा प्रयत्न करा।'
            },
            'not_enrolled': {
                'hi': 'आप इस सेवा में पंजीकृत नहीं हैं। कृपया अपने निकटतम सीएससी पर जाएं।',
                'en': 'You are not enrolled in this service. Please visit your nearest CSC.',
                'mr': 'तुम्ही या सेवेत नोंदणीकृत नाही. कृपया जवळच्या सीएससीला भेट द्या।'
            },
            'system_error': {
                'hi': 'सिस्टम त्रुटि। कृपया बाद में पुनः प्रयास करें।',
                'en': 'System error. Please try again later.',
                'mr': 'सिस्टम त्रुटी. कृपया नंतर पुन्हा प्रयत्न करा।'
            }
        }
        
        if error_type in error_texts:
            text = error_texts[error_type].get(language, error_texts[error_type]['hi'])
        else:
            text = error_texts['system_error'].get(language, error_texts['system_error']['hi'])
        
        return self.generate_audio(text, language)
    
    def generate_goodbye_audio(self, language='hi'):
        """Generate goodbye message audio"""
        goodbye_texts = {
            'hi': 'धन्यवाद। ग्राम सेवा सेतु का उपयोग करने के लिए धन्यवाद।',
            'en': 'Thank you for using Gram Seva Setu.',
            'mr': 'धन्यवाद। ग्राम सेवा सेतू वापरल्याबद्दल धन्यवाद।'
        }
        
        text = goodbye_texts.get(language, goodbye_texts['hi'])
        return self.generate_audio(text, language)
    
    def get_audio_url(self, audio_file):
        """
        Convert file path to URL for web access
        
        Args:
            audio_file: Full path to audio file
        
        Returns:
            str: URL path (e.g., /static/audio/responses/hi_abc123.mp3)
        """
        if not audio_file:
            return None
        
        # Convert absolute path to relative URL
        if audio_file.startswith(Config.STATIC_DIR):
            relative_path = audio_file.replace(Config.STATIC_DIR, '/static')
            return relative_path.replace('\\', '/')  # Windows compatibility
        
        return None
    
    def clear_audio_cache(self):
        """Clear all generated audio files (for testing/demo reset)"""
        try:
            for filename in os.listdir(self.audio_dir):
                file_path = os.path.join(self.audio_dir, filename)
                if os.path.isfile(file_path) and filename.endswith('.mp3'):
                    os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error clearing audio cache: {e}")
            return False
    
    def pregenerate_common_audio(self):
        """Pre-generate commonly used audio files for faster response"""
        languages = ['hi', 'en', 'mr']
        
        for lang in languages:
            self.generate_welcome_audio(lang)
            self.generate_service_menu_audio(lang)
            self.generate_auth_prompt_audio(lang)
            self.generate_processing_audio(lang)
            self.generate_goodbye_audio(lang)
            
            # Pre-generate common errors
            for error_type in ['auth_failed', 'not_enrolled', 'system_error']:
                self.generate_error_audio(error_type, lang)
        
        print("Pre-generated common audio files")