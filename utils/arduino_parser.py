# 📟 ARDUINO PARSER - For Arduino Uno + Load Cell
import re

class ArduinoParser:
    """Simple parser for Arduino Uno serial output"""
    
    @staticmethod
    def parse_weight(line):
        """
        Parse Arduino output - expects just a number (grams)
        Returns integer weight in grams
        """
        if not line:
            return 0
            
        # Remove whitespace
        line = line.strip()
        
        # Check if it's just a number
        if line.isdigit():
            return int(line)
        
        # Try to extract number from any format
        numbers = re.findall(r"\d+", line)
        if numbers:
            return int(numbers[0])
        
        return 0
    
    @staticmethod
    def is_valid_arduino_data(line):
        """Check if this looks like Arduino data"""
        if not line:
            return False
            
        line = line.strip()
        
        # Check if it contains a number
        numbers = re.findall(r"\d+", line)
        return len(numbers) > 0