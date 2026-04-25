# 📅 DATE UTILITY - Standardized date handling for Scale Matrix Pro
from datetime import datetime
import re

class DateUtils:
    """Standardized date handling with DD:MM:YY format"""
    
    # Standard format for ALL parts of the application
    DISPLAY_FORMAT = "%d:%m:%y"  # DD:MM:YY format
    STORAGE_FORMAT = "%d:%m:%y %H:%M"  # DD:MM:YY HH:MM format
    FILE_FORMAT = "%d:%m:%y %H:%M"  # For CSV files
    STANDARD_FORMAT = "%d:%m:%y %H:%M:%S"  # Full format with seconds
    
    @staticmethod
    def parse_date(date_str):
        """
        Parse any date string to datetime object
        Always returns datetime in DD:MM:YY format
        """
        if not date_str or date_str.strip() == '':
            return None
            
        date_str = str(date_str).strip()
        
        # Clean up the date string
        # Replace dots, dashes, or slashes with colons
        date_str = date_str.replace('.', ':').replace('-', ':').replace('/', ':')
        
        # Try multiple formats in order of likelihood
        formats_to_try = [
            # DD:MM:YY HH:MM:SS
            ('%d:%m:%y %H:%M:%S', r'\d{1,2}:\d{1,2}:\d{2} \d{1,2}:\d{1,2}:\d{1,2}'),
            
            # DD:MM:YY HH:MM
            ('%d:%m:%y %H:%M', r'\d{1,2}:\d{1,2}:\d{2} \d{1,2}:\d{1,2}'),
            
            # DD:MM:YY
            ('%d:%m:%y', r'\d{1,2}:\d{1,2}:\d{2}'),
            
            # Legacy formats for backward compatibility
            ('%d-%m-%y %H:%M', r'\d{1,2}-\d{1,2}-\d{2} \d{1,2}:\d{1,2}'),
            ('%d/%m/%y %H:%M', r'\d{1,2}/\d{1,2}/\d{2} \d{1,2}:\d{1,2}'),
            ('%d.%m.%y %H:%M', r'\d{1,2}\.\d{1,2}\.\d{2} \d{1,2}:\d{1,2}'),
        ]
        
        for fmt, pattern in formats_to_try:
            if re.match(pattern, date_str, re.IGNORECASE):
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue  # Try next format
        
        # Last resort: try to extract any date-like pattern
        try:
            # Look for DD/MM/YY or DD-MM-YY or DD.MM.YY pattern
            match = re.search(r'(\d{1,2})[:/\-\.](\d{1,2})[:/\-\.](\d{2})', date_str)
            if match:
                day, month, year = match.groups()
                year = int(year) + 2000 if int(year) < 100 else int(year)
                return datetime(year, int(month), int(day))
                
        except Exception as e:
            print(f"⚠️ Could not parse date '{date_str}': {e}")
        
        return None
    
    @staticmethod
    def format_date_display(dt):
        """Format datetime to DD:MM:YY for display"""
        if not dt:
            return ""
        return dt.strftime(DateUtils.DISPLAY_FORMAT)
    
    @staticmethod
    def format_date_storage(dt):
        """Format datetime to DD:MM:YY HH:MM for storage"""
        if not dt:
            return ""
        return dt.strftime(DateUtils.STORAGE_FORMAT)
    
    @staticmethod
    def format_date_full(dt):
        """Format datetime to DD:MM:YY HH:MM:SS"""
        if not dt:
            return ""
        return dt.strftime(DateUtils.STANDARD_FORMAT)
    
    @staticmethod
    def format_date_file(dt):
        """Format datetime for CSV files"""
        if not dt:
            return ""
        return dt.strftime(DateUtils.FILE_FORMAT)
    
    @staticmethod
    def get_current_date():
        """Get current date in DD:MM:YY format"""
        return datetime.now().strftime(DateUtils.DISPLAY_FORMAT)
    
    @staticmethod
    def get_current_datetime():
        """Get current datetime in DD:MM:YY HH:MM format"""
        return datetime.now().strftime(DateUtils.STORAGE_FORMAT)
    
    @staticmethod
    def get_current_datetime_full():
        """Get current datetime in DD:MM:YY HH:MM:SS format"""
        return datetime.now().strftime(DateUtils.STANDARD_FORMAT)
    
    @staticmethod
    def parse_and_format(date_str, output_format="display"):
        """
        Parse a date string and format it to specified format
        
        Args:
            date_str: Input date string
            output_format: "display", "storage", "full", or "file"
        
        Returns:
            Formatted date string
        """
        dt = DateUtils.parse_date(date_str)
        if not dt:
            return ""
            
        if output_format == "display":
            return DateUtils.format_date_display(dt)
        elif output_format == "storage":
            return DateUtils.format_date_storage(dt)
        elif output_format == "full":
            return DateUtils.format_date_full(dt)
        elif output_format == "file":
            return DateUtils.format_date_file(dt)
        else:
            return DateUtils.format_date_display(dt)
    
    @staticmethod
    def is_valid_date(date_str):
        """Check if a date string is valid"""
        return DateUtils.parse_date(date_str) is not None