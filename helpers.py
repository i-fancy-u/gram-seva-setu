# utils/helpers.py
import json
import os
from datetime import datetime
import random
import string

def load_json_file(filepath):
    """Load and parse JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found - {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in - {filepath}")
        return None


def save_json_file(filepath, data):
    """Save data to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving file {filepath}: {str(e)}")
        return False


def generate_grievance_id():
    """Generate unique grievance ID"""
    timestamp = datetime.now().strftime('%Y%m%d')
    random_suffix = ''.join(random.choices(string.digits, k=6))
    return f"GRV-{timestamp}-{random_suffix}"


def format_currency(amount):
    """Format amount in Indian currency style"""
    if amount >= 10000000:  # 1 crore
        return f"₹{amount/10000000:.2f} Cr"
    elif amount >= 100000:  # 1 lakh
        return f"₹{amount/100000:.2f} L"
    elif amount >= 1000:  # 1 thousand
        return f"₹{amount/1000:.2f} K"
    else:
        return f"₹{amount:,.0f}"


def format_date(date_str):
    """Format date string to Indian format (DD-MM-YYYY)"""
    try:
        if isinstance(date_str, str):
            # Try parsing common formats
            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%Y/%m/%d', '%d/%m/%Y']:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime('%d-%b-%Y')
                except ValueError:
                    continue
        return date_str
    except Exception:
        return date_str


def truncate_text(text, max_length=160):
    """Truncate text to max length (for SMS)"""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."


def get_bandwidth_label(mode, language='en'):
    """Get human-readable bandwidth mode label"""
    labels = {
        'high': {
            'en': 'High-speed mode',
            'hi': 'हाई-स्पीड मोड',
            'mr': 'हाय-स्पीड मोड'
        },
        'medium': {
            'en': 'Medium-speed mode',
            'hi': 'मध्यम-स्पीड मोड',
            'mr': 'मध्यम-स्पीड मोड'
        },
        'low': {
            'en': 'Low-bandwidth mode',
            'hi': 'लो-बैंडविड्थ मोड',
            'mr': 'लो-बँडविड्थ मोड'
        }
    }
    
    return labels.get(mode, {}).get(language, mode)


def calculate_cost_savings(num_queries):
    """Calculate cost savings vs kiosk"""
    kiosk_cost_per_query = 50
    our_cost_per_query = 0.10
    
    kiosk_total = num_queries * kiosk_cost_per_query
    our_total = num_queries * our_cost_per_query
    savings = kiosk_total - our_total
    
    return {
        'kiosk_cost': kiosk_total,
        'our_cost': our_total,
        'savings': savings,
        'savings_formatted': format_currency(savings)
    }


def calculate_time_savings(num_queries):
    """Calculate time savings vs kiosk (in hours)"""
    # Average time to visit kiosk: 3 hours (travel + wait + service)
    # Average time with our system: 2 minutes = 0.033 hours
    kiosk_time_per_query = 3
    our_time_per_query = 0.033
    
    kiosk_total = num_queries * kiosk_time_per_query
    our_total = num_queries * our_time_per_query
    savings = kiosk_total - our_total
    
    return {
        'kiosk_time_hours': kiosk_total,
        'our_time_hours': our_total,
        'savings_hours': savings,
        'savings_days': savings / 24
    }


def get_service_display_name(service, language='en'):
    """Get display name for service in specified language"""
    names = {
        'pm_kisan': {
            'en': 'PM-KISAN',
            'hi': 'पीएम-किसान',
            'mr': 'पीएम-किसान'
        },
        'land_records': {
            'en': 'Land Records',
            'hi': 'भूमि अभिलेख',
            'mr': 'जमीन अभिलेख'
        },
        'ration_card': {
            'en': 'Ration Card',
            'hi': 'राशन कार्ड',
            'mr': 'रेशन कार्ड'
        },
        'pension': {
            'en': 'Pension',
            'hi': 'पेंशन',
            'mr': 'पेन्शन'
        },
        'mgnrega': {
            'en': 'MGNREGA',
            'hi': 'मनरेगा',
            'mr': 'मनरेगा'
        },
        'water_complaint': {
            'en': 'Water/Sanitation',
            'hi': 'जल/स्वच्छता',
            'mr': 'पाणी/स्वच्छता'
        }
    }
    
    return names.get(service, {}).get(language, service)


def mask_phone_number(phone):
    """Mask phone number for privacy (98765****0)"""
    if not phone or len(phone) < 10:
        return phone
    
    return phone[:5] + '****' + phone[-1:]


def mask_bank_account(account):
    """Mask bank account for privacy (SBI-***1234)"""
    if not account:
        return account
    
    # If already masked, return as is
    if '***' in account or '****' in account:
        return account
    
    # Simple masking
    if '-' in account:
        parts = account.split('-')
        if len(parts) == 2:
            return f"{parts[0]}-***{parts[1][-4:]}"
    
    return account


def get_current_timestamp():
    """Get current timestamp in standard format"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def seconds_to_human_readable(seconds):
    """Convert seconds to human readable format"""
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minutes"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours} hours {minutes} minutes"