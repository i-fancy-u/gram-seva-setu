# config.py
import os

class Config:
    """Configuration settings for Gram Seva Setu"""
    
    # Flask settings
    SECRET_KEY = 'gram-seva-setu-secret-key-2024'
    DEBUG = True
    
    # Project paths
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    AUDIO_DIR = os.path.join(STATIC_DIR, 'audio')
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    # Supported languages
    LANGUAGES = {
        'en': 'English',
        'hi': 'हिंदी (Hindi)',
        'mr': 'मराठी (Marathi)'
    }
    
    # Supported services
    SERVICES = {
        'pm_kisan': 'PM-KISAN (Farmer Subsidy)',
        'land_records': 'Land Records (Bhulekh)',
        'ration_card': 'Ration Card (PDS)',
        'pension': 'Pension Status',
        'mgnrega': 'MGNREGA (Employment)',
        'water_complaint': 'Water/Sanitation Complaint'
    }
    
    # Bandwidth modes
    BANDWIDTH_MODES = ['high', 'medium', 'low']
    
    # SMS character limit
    SMS_CHAR_LIMIT = 160
    
    # Demo user credentials
    DEMO_PHONE = '9876543210'
    DEMO_PIN = '1234'