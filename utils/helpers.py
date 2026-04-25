# 🛠️ HELPER FUNCTIONS - Utility functions for the application
import re
from datetime import datetime

class Helpers:
    """Utility helper functions"""
    
    @staticmethod
    def safe_float_convert(value, default=0.0):
        """
        Safely convert a value to float, returning default if conversion fails
        """
        try:
            if value is None or value == '':
                return default
            if isinstance(value, (int, float)):
                return float(value)
            # Remove any non-numeric characters except decimal point and minus
            clean_value = re.sub(r'[^\d.-]', '', str(value))
            return float(clean_value) if clean_value else default
        except (ValueError, TypeError):
            return default
    
    @staticmethod
    def safe_int_convert(value, default=0):
        """
        Safely convert a value to integer, returning default if conversion fails
        """
        try:
            if value is None or value == '':
                return default
            return int(float(value))
        except (ValueError, TypeError):
            return default
    
    @staticmethod
    def format_weight(weight):
        """
        Format weight for display (remove decimal if whole number)
        """
        try:
            weight_float = float(weight)
            if weight_float.is_integer():
                return str(int(weight_float))
            return f"{weight_float:.2f}"
        except (ValueError, TypeError):
            return "0"
    
    @staticmethod
    def generate_voucher_number(scale_id):
        """
        Generate a voucher number from scale ID
        """
        return f"VCR-{scale_id}"
    
    @staticmethod
    def get_current_datetime():
        """
        Get current date and time in formatted strings
        """
        now = datetime.now()
        return {
            'date': now.strftime('%Y-%m-%d'),
            'time': now.strftime('%H:%M:%S'),
            'datetime': now.strftime('%Y-%m-%d %H:%M:%S')
        }

# Create global instance
helpers = Helpers()