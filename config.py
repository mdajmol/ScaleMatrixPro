# ⚙️ SETTINGS - Enhanced application configuration with centralized paths
import os

class AppConfig:
    """Application configuration settings with scale integration"""
    
    # Base directories
    DATA_FOLDER = "scale_data"
    BACKUP_FOLDER = "scale_backups"  # NEW: Centralized backup folder
    
    # Ensure folders exist
    @staticmethod
    def ensure_folders():
        """Create necessary folders if they don't exist"""
        for folder in [AppConfig.DATA_FOLDER, AppConfig.BACKUP_FOLDER]:
            if not os.path.exists(folder):
                os.makedirs(folder)
                print(f"✅ Created folder: {folder}")
    
    # File paths (all now in appropriate folders)
    USERS_FILE = os.path.join(DATA_FOLDER, "users.json")
    WEIGHMENTS_FILE = os.path.join(DATA_FOLDER, "weighments.csv")
    INPUT_HISTORY_FILE = os.path.join(DATA_FOLDER, "input_history.json")
    EMAIL_CONFIG_FILE = os.path.join(DATA_FOLDER, "email_config.json")
    GROUPS_FILE = os.path.join(DATA_FOLDER, "groups.json")
    
    # Configuration files - NOW IN BACKUP FOLDER (CHANGED)
    SCALE_CONFIG_FILE = os.path.join(BACKUP_FOLDER, "scale_config.json")
    NETWORK_CONFIG_FILE = os.path.join(BACKUP_FOLDER, "network_backup_config.json")
    SYSTEM_SETTINGS_FILE = os.path.join(BACKUP_FOLDER, "system_settings.json")
    CALIBRATION_FILE = os.path.join(BACKUP_FOLDER, "scale_calibration.json")
    SCHEDULE_FILE = os.path.join(BACKUP_FOLDER, "schedule.json")
    
    # Scale configuration defaults
    SCALE_CONFIG = {
        'port': 'COM1',
        'baudrate': 9600,
        'bytesize': 7,
        'parity': 'NONE',
        'stopbits': 1,
        'timeout': 1,
        'refresh_time': 0.2
    }
    
    # UI Settings
    THEME_COLORS = {
        'primary_bg': '#2c3e50',
        'header_bg': '#34495e',
        'weight_bg': '#e74c3c',
        'success': '#27ae60',
        'warning': '#e67e22',
        'danger': '#e74c3c'
    }
    
    # Default values
    DEFAULT_SCALE_CHARGE = "100.00"
    DEFAULT_PRICE = "0.00"
    DEFAULT_NOTE = "N/A"
    
    # Auto-suggestion settings
    AUTO_SUGGESTION_SETTINGS = {
        'max_history_size': 20,
        'enable_double_click': True,
        'enable_tab_complete': True,
    }
    
    # Quantity unit options
    QUANTITY_UNITS = ["kg", "Pcs", "Bag", "Ltr"]
    DEFAULT_QUANTITY_UNIT = "kg"
    
    # Scale API Settings
    SCALE_API_ENABLED = True
    AUTO_CONNECT_SCALE = True
    SCALE_READ_INTERVAL = 0.2
    
    # Email Settings
    EMAIL_SETTINGS = {
        'enabled': False,
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'sender_email': '',
        'sender_password': '',
        'receiver_email': '',
        'subject_prefix': 'Scale Report: ',
        'email_body': 'Please find attached the scale weighment report.',
        'use_tls': True,
        'send_on_save': True
    }
    
    # Database settings (for future SQL integration)
    DATABASE_SETTINGS = {
        'dialect': 'sqlite',
        'database': 'scale_system.db',
        'echo': False
    }