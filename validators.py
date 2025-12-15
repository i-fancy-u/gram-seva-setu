# utils/validators.py
import re

def validate_phone(phone):
    """
    Validate Indian phone number
    Returns: (is_valid, cleaned_phone, error_message)
    """
    if not phone:
        return False, None, "Phone number is required"
    
    # Remove spaces, dashes, parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', str(phone))
    
    # Remove country code if present
    if cleaned.startswith('+91'):
        cleaned = cleaned[3:]
    elif cleaned.startswith('91') and len(cleaned) == 12:
        cleaned = cleaned[2:]
    elif cleaned.startswith('0') and len(cleaned) == 11:
        cleaned = cleaned[1:]
    
    # Check if it's 10 digits
    if not re.match(r'^[6-9]\d{9}$', cleaned):
        return False, None, "Invalid phone number. Must be 10 digits starting with 6-9"
    
    return True, cleaned, None


def validate_pin(pin):
    """
    Validate 4-digit PIN
    Returns: (is_valid, error_message)
    """
    if not pin:
        return False, "PIN is required"
    
    # Convert to string and remove spaces
    pin_str = str(pin).strip()
    
    # Check if exactly 4 digits
    if not re.match(r'^\d{4}$', pin_str):
        return False, "PIN must be exactly 4 digits"
    
    return True, None


def validate_language(language):
    """
    Validate language code
    Returns: (is_valid, error_message)
    """
    valid_languages = ['en', 'hi', 'mr']
    
    if not language:
        return False, "Language is required"
    
    if language not in valid_languages:
        return False, f"Invalid language. Must be one of: {', '.join(valid_languages)}"
    
    return True, None


def validate_service(service):
    """
    Validate service name
    Returns: (is_valid, error_message)
    """
    valid_services = [
        'pm_kisan', 
        'land_records', 
        'ration_card', 
        'pension', 
        'mgnrega', 
        'water_complaint'
    ]
    
    if not service:
        return False, "Service is required"
    
    if service not in valid_services:
        return False, f"Invalid service. Must be one of: {', '.join(valid_services)}"
    
    return True, None


def validate_bandwidth_mode(mode):
    """
    Validate bandwidth mode
    Returns: (is_valid, error_message)
    """
    valid_modes = ['high', 'medium', 'low']
    
    if not mode:
        return True, None  # Mode is optional, defaults to 'medium'
    
    if mode not in valid_modes:
        return False, f"Invalid bandwidth mode. Must be one of: {', '.join(valid_modes)}"
    
    return True, None


def validate_query_text(query_text):
    """
    Validate query text
    Returns: (is_valid, cleaned_text, error_message)
    """
    if not query_text:
        return False, None, "Query text is required"
    
    # Clean the text
    cleaned = query_text.strip()
    
    # Check minimum length
    if len(cleaned) < 3:
        return False, None, "Query must be at least 3 characters long"
    
    # Check maximum length
    if len(cleaned) > 500:
        return False, None, "Query must be less than 500 characters"
    
    return True, cleaned, None


def sanitize_input(text):
    """
    Sanitize user input to prevent injection attacks
    Returns: sanitized text
    """
    if not text:
        return ""
    
    # Remove potentially harmful characters
    # Keep alphanumeric, spaces, and common punctuation
    sanitized = re.sub(r'[^\w\s\.,\?!-]', '', str(text))
    
    return sanitized.strip()


def validate_aadhaar_last4(aadhaar_last4):
    """
    Validate last 4 digits of Aadhaar
    Returns: (is_valid, error_message)
    """
    if not aadhaar_last4:
        return False, "Aadhaar last 4 digits required"
    
    # Must be exactly 4 digits
    if not re.match(r'^\d{4}$', str(aadhaar_last4)):
        return False, "Aadhaar last 4 digits must be exactly 4 digits"
    
    return True, None