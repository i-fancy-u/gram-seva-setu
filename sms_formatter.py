# services/sms_formatter.py
from config import Config

class SMSFormatter:
    """Format responses for SMS delivery"""
    
    def __init__(self):
        self.char_limit = Config.SMS_CHAR_LIMIT
    
    def format_sms(self, text, max_length=None):
        """
        Format text to fit SMS character limit
        
        Args:
            text: Text to format
            max_length: Maximum characters (default: 160)
        
        Returns:
            str: Formatted SMS text
        """
        if max_length is None:
            max_length = self.char_limit
        
        # Clean text
        cleaned = self._clean_text(text)
        
        # If within limit, return as is
        if len(cleaned) <= max_length:
            return cleaned
        
        # Truncate intelligently
        return self._truncate_smart(cleaned, max_length)
    
    def _clean_text(self, text):
        """Clean text for SMS"""
        # Remove excessive whitespace
        cleaned = ' '.join(text.split())
        
        # Remove special formatting
        cleaned = cleaned.replace('**', '')
        cleaned = cleaned.replace('__', '')
        cleaned = cleaned.replace('##', '')
        
        # Simplify currency
        cleaned = cleaned.replace('rupees', 'Rs.')
        cleaned = cleaned.replace('Rupees', 'Rs.')
        
        return cleaned.strip()
    
    def _truncate_smart(self, text, max_length):
        """
        Truncate text intelligently at sentence/word boundaries
        """
        if len(text) <= max_length:
            return text
        
        # Try to truncate at sentence boundary
        truncated = text[:max_length-3]
        
        # Find last sentence ending
        for punct in ['. ', '। ', '? ', '! ']:
            last_punct = truncated.rfind(punct)
            if last_punct > max_length * 0.6:  # At least 60% of text
                return text[:last_punct+1].strip()
        
        # Find last word boundary
        last_space = truncated.rfind(' ')
        if last_space > 0:
            return text[:last_space] + "..."
        
        # Hard truncate
        return text[:max_length-3] + "..."
    
    def format_pm_kisan_sms(self, data, language='en'):
        """Format PM-KISAN data as SMS"""
        templates = {
            'en': "PM-KISAN: Last Rs.{amount} on {date}. Next Rs.{next_amount} on {next_date}. Total: Rs.{total}",
            'hi': "PM-KISAN: अंतिम रु.{amount} दिनांक {date}। अगला रु.{next_amount} दिनांक {next_date}। कुल: रु.{total}",
            'mr': "PM-KISAN: शेवटचे रु.{amount} तारीख {date}. पुढील रु.{next_amount} तारीख {next_date}. एकूण: रु.{total}"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            amount=data['last_payment']['amount'],
            date=self._format_date_short(data['last_payment']['date']),
            next_amount=data['next_payment']['amount'],
            next_date=self._format_date_short(data['next_payment']['expected_date']),
            total=data['total_received']
        )
        
        return self.format_sms(sms_text)
    
    def format_land_records_sms(self, data, language='en'):
        """Format land records as SMS"""
        templates = {
            'en': "Land: Survey {survey}, {area} acres, {village}. Status: {status}",
            'hi': "भूमि: सर्वे {survey}, {area} एकड़, {village}। स्थिति: {status}",
            'mr': "जमीन: सर्वे {survey}, {area} एकर, {village}. स्थिती: {status}"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            survey=data['survey_number'],
            area=data['area_acres'],
            village=data['village'],
            status=data['title_status']
        )
        
        return self.format_sms(sms_text)
    
    def format_ration_card_sms(self, data, language='en'):
        """Format ration card status as SMS"""
        templates = {
            'en': "Ration Card: Last collect {date}. Next after {next_date}. Rice: {rice_stock}",
            'hi': "राशन कार्ड: अंतिम {date}। अगला {next_date} के बाद। चावल: {rice_stock}",
            'mr': "रेशन कार्ड: शेवटचे {date}. पुढील {next_date} नंतर. तांदूळ: {rice_stock}"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            date=self._format_date_short(data['last_collection']['date']),
            next_date=self._format_date_short(data['next_collection_after']),
            rice_stock=data['current_stock_status']['rice']
        )
        
        return self.format_sms(sms_text)
    
    def format_pension_sms(self, data, language='en'):
        """Format pension status as SMS"""
        templates = {
            'en': "Pension: Last Rs.{amount} on {date}. Next on {next_date}. Bank: {bank}",
            'hi': "पेंशन: अंतिम रु.{amount} दिनांक {date}। अगला {next_date}। बैंक: {bank}",
            'mr': "पेन्शन: शेवटचे रु.{amount} तारीख {date}. पुढील {next_date}. बँक: {bank}"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            amount=data['monthly_amount'],
            date=self._format_date_short(data['last_payment']['date']),
            next_date=self._format_date_short(data['next_payment']['expected_date']),
            bank=data['bank_account']
        )
        
        return self.format_sms(sms_text)
    
    def format_mgnrega_sms(self, data, language='en'):
        """Format MGNREGA status as SMS"""
        templates = {
            'en': "MGNREGA: Worked {days} days. Last: {project}. Payment: {status}. Next work: {next_date}",
            'hi': "मनरेगा: {days} दिन काम किया। अंतिम: {project}। भुगतान: {status}। अगला कार्य: {next_date}",
            'mr': "मनरेगा: {days} दिवस काम केले. शेवटचे: {project}. पेमेंट: {status}. पुढील काम: {next_date}"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            days=data['days_worked_this_year'],
            project=self._shorten_text(data['last_work']['project'], 20),
            status=data['last_work']['payment_status'],
            next_date=self._format_date_short(data['upcoming_work']['start_date'])
        )
        
        return self.format_sms(sms_text)
    
    def format_grievance_sms(self, data, language='en'):
        """Format grievance confirmation as SMS"""
        templates = {
            'en': "Complaint ID: {id}. Assigned to {dept}. Resolution: {days} days. Track: Reply STATUS {id}",
            'hi': "शिकायत ID: {id}। {dept} को सौंपा। समाधान: {days} दिन। ट्रैक: STATUS {id} भेजें",
            'mr': "तक्रार ID: {id}. {dept} ला सोपवले. निराकरण: {days} दिवस. ट्रॅक: STATUS {id} पाठवा"
        }
        
        template = templates.get(language, templates['en'])
        
        sms_text = template.format(
            id=data['grievance_id'],
            dept=self._shorten_text(data['assigned_to'], 15),
            days=data['expected_resolution_days']
        )
        
        return self.format_sms(sms_text)
    
    def _format_date_short(self, date_str):
        """
        Format date to short version
        2024-11-15 → 15-Nov
        """
        from datetime import datetime
        
        try:
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            return dt.strftime('%d-%b')
        except:
            return date_str
    
    def _shorten_text(self, text, max_length):
        """Shorten text to max length"""
        if len(text) <= max_length:
            return text
        return text[:max_length-2] + ".."
    
    def split_long_sms(self, text, max_length=None):
        """
        Split long text into multiple SMS parts
        
        Returns:
            list: List of SMS parts
        """
        if max_length is None:
            max_length = self.char_limit
        
        if len(text) <= max_length:
            return [text]
        
        parts = []
        current_part = ""
        
        # Split by sentences
        sentences = text.replace('. ', '.|').replace('। ', '।|').split('|')
        
        for sentence in sentences:
            if len(current_part) + len(sentence) + 1 <= max_length:
                current_part += sentence + " "
            else:
                if current_part:
                    parts.append(current_part.strip())
                current_part = sentence + " "
        
        if current_part:
            parts.append(current_part.strip())
        
        return parts
    
    def count_sms_parts(self, text):
        """
        Count how many SMS parts needed
        
        Returns:
            int: Number of SMS parts
        """
        if len(text) <= self.char_limit:
            return 1
        
        # Standard SMS concatenation uses 153 chars per part (7 chars for header)
        return (len(text) + 152) // 153
    
    def estimate_sms_cost(self, text, cost_per_sms=0.10):
        """
        Estimate cost of sending SMS
        
        Args:
            text: SMS text
            cost_per_sms: Cost per SMS part in rupees
        
        Returns:
            float: Total cost
        """
        parts = self.count_sms_parts(text)
        return parts * cost_per_sms