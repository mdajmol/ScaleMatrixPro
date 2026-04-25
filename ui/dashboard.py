# 🏠 PROFESSIONAL DASHBOARD - Complete Fixed Version (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import serial.tools.list_ports
import serial
import os
import time
import re
import csv
import threading
import random
from utils.date_utils import DateUtils
from ui.scale_configuration import ScaleConfigurationDialog
from ui.email_config import EmailConfigDialog
from ui.group_setup import GroupSetupDialog
from ui.operator_management import OperatorManagementDialog
from ui.database_backup import DatabaseBackupDialog
from ui.system_settings import SystemSettingsDialog
from utils.theme_manager import ThemeManager
import sys
DEBUG = True  # Set to False to disable debug prints

class DropdownMenu(tk.Menu):
    """Custom dropdown menu for admin functions"""
    
    def __init__(self, parent, app_controller, dashboard):
        super().__init__(parent, tearoff=0)
        self.app = app_controller
        self.dashboard = dashboard
        self.theme = ThemeManager()
        
        # Add menu items with theme colors
        self.add_command(label="⚙️ Scale Config", 
                        command=self.dashboard.show_scale_config)
        self.add_command(label="📧 Email Config", 
                        command=self.dashboard.show_email_config)
        self.add_separator()
        self.add_command(label="👥 Group Setup", 
                        command=self.dashboard.show_group_setup)
        self.add_command(label="👤 Manage Operators", 
                        command=self.dashboard.show_operator_management)

class Dashboard:
    """Main Dashboard with Theme Support"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.input_history = {}
        self.login_time = datetime.now()
        self.clock_running = True
        self.connection_status_real = "disconnected"
        self.scale_connected = False
        
        # Connection monitoring variables
        self.connection_check_running = True
        self.connection_check_interval = 2000  # Check every 2 seconds
        self.last_successful_read = time.time()
        self.read_timeout = 5  # Consider disconnected after 5 seconds of no data
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Configure root with theme background
        self.root.configure(bg=self.colors['bg_main'])
        
        # Set window title
        self.root.title("SCALE MATRIX pro - Dashboard")
        
        # Start with windowed mode (not fullscreen)
        self.fullscreen_mode = False
        
        # Set initial window size
        width = 1400
        height = 900
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # If screen is smaller than our desired size, adjust
        if screen_width < width:
            width = screen_width - 100
        if screen_height < height:
            height = screen_height - 100
        
        # Center the window
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
        # Make window resizable
        self.root.resizable(True, True)
        
        # Set minimum window size
        self.root.minsize(1100, 750)
        
        # Bind F11 key for fullscreen toggle
        self.root.bind('<F11>', self.toggle_fullscreen)
        self.root.bind('<Escape>', self.exit_fullscreen)
        
        # Initialize dashboard immediately
        self.initialize_modern_dashboard()
        
        # Start auto-reconnect monitoring
        self.start_auto_reconnect_monitoring()
    
    def apply_theme(self):
        """Apply current theme to all widgets"""
        # Refresh colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Update root background
        self.root.configure(bg=self.colors['bg_main'])
        
        # For complex dashboards, we'll just recreate the UI
        # This ensures all widgets get the new theme
        self.initialize_modern_dashboard()
    
    def start_auto_reconnect_monitoring(self):
        """Start auto-reconnect monitoring for Arduino"""
        def monitor_connection():
            while self.connection_check_running:
                try:
                    self.check_and_reconnect_arduino()
                except Exception as e:
                    print(f"⚠️ Auto-reconnect monitor error: {e}")
                time.sleep(self.connection_check_interval / 1000)
        
        monitor_thread = threading.Thread(target=monitor_connection, daemon=True)
        monitor_thread.start()
        print("✅ Auto-reconnect monitoring started (checking every 2 seconds)")
    
    def check_and_reconnect_arduino(self):
        """Check Arduino connection and reconnect if needed"""
        try:
            # Check if we've received data recently
            if hasattr(self.app, 'last_scale_update'):
                time_since_last_read = time.time() - self.app.last_scale_update
                
                # If no data for > timeout seconds and we think we're connected
                if time_since_last_read > self.read_timeout and self.scale_connected:
                    print(f"⚠️ No data from Arduino for {time_since_last_read:.1f} seconds")
                    self.attempt_reconnect()
            else:
                # Initialize last update time
                self.app.last_scale_update = time.time()
        
        except Exception as e:
            print(f"⚠️ Error in check_and_reconnect: {e}")
    
    def attempt_reconnect(self):
        """Attempt to reconnect to Arduino"""
        try:
            print("🔄 Attempting to reconnect to Arduino...")
            
            # Update status to show reconnection attempt
            self.connection_status_var.set("🔄 Reconnecting...")
            if hasattr(self, 'connection_status_btn'):
                self.connection_status_btn.configure(bg=self.colors['warning'])
            
            # Disconnect current connection
            if hasattr(self.app.scale_com, 'disconnect'):
                self.app.scale_com.disconnect()
            
            # Small delay before reconnecting
            time.sleep(1)
            
            # Try to reconnect
            if hasattr(self.app, 'start_scale_reading'):
                self.app.start_scale_reading()
            
            # Check if reconnection was successful
            time.sleep(1)
            
            if hasattr(self.app.scale_com, 'is_connected') and self.app.scale_com.is_connected:
                print("✅ Arduino reconnected successfully!")
                self.scale_connected = True
                if hasattr(self.app, 'last_scale_update'):
                    self.app.last_scale_update = time.time()
            else:
                print("❌ Arduino reconnection failed")
                self.scale_connected = False
            
        except Exception as e:
            print(f"❌ Reconnection error: {e}")
            self.scale_connected = False
    
    def initialize_modern_dashboard(self):
        """Initialize modern dashboard with all menus"""
        try:
            print("🚀 Initializing modern dashboard...")
            
            # Clear any existing widgets
            for widget in self.root.winfo_children():
                widget.destroy()
            
            # Load input history
            self.load_input_history()
            
            # Initialize statistics variables FIRST
            self.initialize_statistics_variables()
            
            # ===== CREATE TOP MENU BAR =====
            self.create_top_menu_bar()
            
            # Create modern dashboard layout
            self.create_modern_layout()
            
            print("✅ Modern dashboard UI created successfully!")
            
            # DEBUG: Check data loading
            self.debug_data_loading()
            
            # Load and display statistics IMMEDIATELY
            print("📊 Loading initial statistics...")
            self.update_all_statistics()
            
            # Start live clock
            self.start_live_clock()
            
            # Start connection monitoring
            self.start_connection_monitoring()
            
            # Start real-time stats updates (every 10 seconds)
            self.start_real_time_updates()
            
            # Force immediate UI update
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"❌ Dashboard initialization error: {e}")
            import traceback
            traceback.print_exc()
            self.show_error_screen(str(e))
    
    def debug_data_loading(self):
        """Debug function to check data loading"""
        print("\n🔍 DEBUG DATA LOADING:")
        print(f"Current user: {self.app.current_user}")
        print(f"Has app controller: {hasattr(self, 'app')}")
        
        # Check if file exists
        csv_file = "scale_data/weighments.csv"
        print(f"CSV file exists: {os.path.exists(csv_file)}")
        
        # Try to load data
        try:
            weighments = self.load_weighments_direct()
            print(f"Weighments loaded: {len(weighments)} records")
            if weighments:
                print(f"First record: {weighments[0]}")
        except Exception as e:
            print(f"Error loading: {e}")
    
    def create_top_menu_bar(self):
        """Create professional top menu bar with all functions"""
        # Main menu bar
        menubar = tk.Menu(self.root, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        self.root.config(menu=menubar)
        
        # ===== FILE MENU =====
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        menubar.add_cascade(label="📁 File", menu=file_menu)
        file_menu.add_command(label="🆕 New Scale", command=self.new_scale)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 Logout", command=self.app.logout)
        file_menu.add_command(label="❌ Exit", command=self.root.quit)
        
        # ===== REPORTS MENU =====
        reports_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        menubar.add_cascade(label="📊 Reports", menu=reports_menu)
        reports_menu.add_command(label="📊 Comprehensive Report", command=self.view_reports)
        
        # ===== MANAGEMENT MENU (Admin Only) =====
        if self.app.current_user['role'] == 'admin':
            management_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
            menubar.add_cascade(label="⚙️ Management", menu=management_menu)
            
            # Scale Management
            scale_menu = tk.Menu(management_menu, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
            management_menu.add_cascade(label="⚖️ Scale Management", menu=scale_menu)
            scale_menu.add_command(label="Scale Configuration", command=self.show_scale_config)

            
            # User Management
            user_menu = tk.Menu(management_menu, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
            management_menu.add_cascade(label="👤 User Management", menu=user_menu)
            user_menu.add_command(label="Manage Operators", command=self.show_operator_management)
            user_menu.add_command(label="Group/Role Setup", command=self.show_group_setup)
            
            # System Management
            system_menu = tk.Menu(management_menu, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
            management_menu.add_cascade(label="🔧 System Management", menu=system_menu)
            system_menu.add_command(label="Email Configuration", command=self.show_email_config)
            system_menu.add_command(label="Database Backup", command=self.show_backup)
            system_menu.add_command(label="System Settings", command=self.show_system_settings)
        
        # ===== TOOLS MENU =====
        tools_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        menubar.add_cascade(label="🛠️ Tools", menu=tools_menu)
        tools_menu.add_command(label="📊 Statistics", command=self.show_statistics)
        tools_menu.add_command(label="📈 Analytics", command=self.show_analytics)
        tools_menu.add_separator()
        tools_menu.add_command(label="🧮 Calculator", command=self.show_calculator)
        tools_menu.add_command(label="🗓️ Calendar", command=self.show_calendar)
        
        # ===== VIEW MENU =====
        view_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        menubar.add_cascade(label="👁️ View", menu=view_menu)
        view_menu.add_command(label="🔄 Refresh", command=self.refresh_dashboard)
        view_menu.add_separator()
        view_menu.add_command(label="⛶ Toggle Fullscreen", command=self.toggle_fullscreen)
        
        # ===== HELP MENU =====
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        menubar.add_cascade(label="🆘 Help", menu=help_menu)
        help_menu.add_command(label="📖 User Manual", command=self.show_user_manual)
        help_menu.add_separator()
        help_menu.add_command(label="ℹ️ About", command=self.show_about)
        help_menu.add_command(label="🐞 Report Bug", command=self.report_bug)
    
    def initialize_statistics_variables(self):
        """Initialize all statistics variables before UI creation"""
        print("📊 Initializing statistics variables...")
        
        # Main statistics variables
        self.stats_vars = {
            'todays_weighments': tk.StringVar(value="0"),
            'todays_details': tk.StringVar(value="Load: 0 kg\nUnload: 0 kg"),
            
            'pending_scales': tk.StringVar(value="0"),
            'pending_details': tk.StringVar(value="Pending scales"),
            
            'completed_today': tk.StringVar(value="0"),
            'completed_details': tk.StringVar(value="Load: 0 kg\nUnload: 0 kg"),
            
            'total_weight': tk.StringVar(value="0"),
            'total_details': tk.StringVar(value="Load: 0 kg\nUnload: 0 kg")
        }
        
        # User statistics variables
        self.user_stats_vars = {
            'total_scales': tk.StringVar(value="0"),
            'total_weight': tk.StringVar(value="Load: 0 kg\nUnload: 0 kg"),
            
            'today_scales': tk.StringVar(value="0"),
            'today_weight': tk.StringVar(value="Load: 0 kg\nUnload: 0 kg"),
            
            'completion_rate': tk.StringVar(value="0%"),
            'avg_weight': tk.StringVar(value="0 kg")
        }
        
        # Last activity variable
        self.last_activity_var = tk.StringVar(value="No recent activity")
        
        print("✅ Statistics variables initialized")
    
    def create_modern_layout(self):
        """Create modern dashboard layout with theme colors"""
        # ===== MAIN CONTAINER =====
        main_container = tk.Frame(self.root, bg=self.colors['bg_main'])
        main_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        # ===== HEADER SECTION =====
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 15))
        
        # Left side: Welcome and user info
        left_header = tk.Frame(header_frame, bg=self.colors['bg_main'])
        left_header.pack(side='left', fill='y')
        
        # Get time-based greeting
        greeting, time_icon = self.get_time_based_greeting()
        
        # Welcome message
        greeting_label = tk.Label(left_header,
                                text=f"{time_icon} {greeting}, {self.app.current_user['full_name']}!",
                                font=self.theme.get_font(6, bold=True),
                                bg=self.colors['bg_main'],
                                fg=self.colors['text_primary'])
        greeting_label.pack(anchor='w')
        
        # User role and status
        role_frame = tk.Frame(left_header, bg=self.colors['bg_main'])
        role_frame.pack(anchor='w', pady=(5, 0))
        
        role_label = tk.Label(role_frame,
                             text=f"👤 {self.app.current_user['role'].upper()}",
                             font=self.theme.get_font(2, bold=True),
                             bg=self.colors['bg_card'],
                             fg=self.colors['primary'],
                             padx=12,
                             pady=4)
        role_label.pack(side='left', padx=(0, 10))
        
        # Connection status button
        self.connection_status_var = tk.StringVar(value="🔴 Not Connected")
        self.connection_status_btn = tk.Button(role_frame,
                                             textvariable=self.connection_status_var,
                                             font=self.theme.get_font(1, bold=True),
                                             bg=self.colors['error'],
                                             fg='white',
                                             padx=12,
                                             pady=4,
                                             bd=0,
                                             cursor='hand2',
                                             command=self.check_connection_status)
        self.connection_status_btn.pack(side='left', padx=(0, 10))
        
        # New Scale Button
        self.new_scale_btn = tk.Button(role_frame,
                                      text="🆕 New Scale",
                                      font=self.theme.get_font(1, bold=True),
                                      bg=self.colors['primary'],
                                      fg='white',
                                      padx=12,
                                      pady=4,
                                      bd=0,
                                      cursor='hand2',
                                      command=self.new_scale)
        self.new_scale_btn.pack(side='left', padx=(0, 10))
        
        # Right side: Live Clock with Date
        right_header = tk.Frame(header_frame, bg=self.colors['bg_main'])
        right_header.pack(side='right', fill='y')
        
        # Live Clock Frame
        clock_frame = tk.Frame(right_header, bg=self.colors['bg_card'], padx=15, pady=8)
        clock_frame.pack(anchor='e')
        
        self.live_date_var = tk.StringVar(value=datetime.now().strftime("%A, %B %d, %Y"))
        date_label = tk.Label(clock_frame,
                             textvariable=self.live_date_var,
                             font=self.theme.get_font(1),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_secondary'])
        date_label.pack(anchor='e')
        
        self.live_clock_var = tk.StringVar(value=datetime.now().strftime("%I:%M %p"))
        time_label = tk.Label(clock_frame,
                             textvariable=self.live_clock_var,
                             font=self.theme.get_font(2, bold=True),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_primary'])
        time_label.pack(anchor='e', pady=(5, 0))
        
        # ===== KEY METRICS SECTION =====
        self.create_key_metrics_section(main_container)
        
        # ===== MAIN CONTENT AREA =====
        content_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        content_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        # Left Column: Scale Operations
        left_column = tk.Frame(content_frame, bg=self.colors['bg_main'])
        left_column.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Right Column: User Overview
        right_column = tk.Frame(content_frame, bg=self.colors['bg_main'])
        right_column.pack(side='right', fill='both', expand=True)
        
        # ===== LEFT COLUMN: SCALE OPERATIONS =====
        self.create_scale_operations_section(left_column)
        
        # ===== RIGHT COLUMN: USER OVERVIEW =====
        self.create_user_overview_section(right_column)
        
        # ===== BOTTOM STATUS BAR =====
        self.create_status_bar()
        
        # Initialize UI state
        self.update_ui_state()
    
    def start_live_clock(self):
        """Start live clock update with date"""
        def update_clock():
            while self.clock_running:
                try:
                    current_time = datetime.now().strftime("%I:%M %p")
                    current_date = datetime.now().strftime("%A, %B %d, %Y")
                    if hasattr(self, 'live_clock_var'):
                        self.live_clock_var.set(current_time)
                    if hasattr(self, 'live_date_var'):
                        self.live_date_var.set(current_date)
                except:
                    pass
                time.sleep(1)
        
        # Start clock in a separate thread
        clock_thread = threading.Thread(target=update_clock, daemon=True)
        clock_thread.start()
    
    def start_connection_monitoring(self):
        """Start monitoring connection status"""
        def monitor_connection():
            while True:
                try:
                    self.update_connection_status_real()
                except:
                    pass
                time.sleep(2)
        
        connection_thread = threading.Thread(target=monitor_connection, daemon=True)
        connection_thread.start()
    
    def start_real_time_updates(self):
        """Start real-time statistics updates"""
        # First update immediately
        self.update_all_statistics()
        
        # Then schedule regular updates every 10 seconds
        def periodic_update():
            try:
                self.update_all_statistics()
            except:
                pass
            self.root.after(10000, periodic_update)
        
        self.root.after(10000, periodic_update)
    
    def create_key_metrics_section(self, parent):
        """Create key metrics cards with theme colors"""
        metrics_label = tk.Label(parent,
                               text="SYSTEM OVERVIEW",
                               font=self.theme.get_font(3, bold=True),
                               bg=self.colors['bg_main'],
                               fg=self.colors['text_primary'])
        metrics_label.pack(anchor='w', pady=(0, 10))
        
        # Metrics container
        metrics_container = tk.Frame(parent, bg=self.colors['bg_main'], height=180)
        metrics_container.pack(fill='x', pady=(0, 15))
        metrics_container.pack_propagate(False)
        
        # Create 4 modern metric cards
        metrics_data = [
            {
                "title": "Today's Weighments",
                "value_var": self.stats_vars['todays_weighments'],
                "detail_var": self.stats_vars['todays_details'],
                "icon": "📅",
                "color": self.colors['primary'],
            },
            {
                "title": "Pending Scales",
                "value_var": self.stats_vars['pending_scales'],
                "detail_var": self.stats_vars['pending_details'],
                "icon": "⏳",
                "color": self.colors['warning'],
            },
            {
                "title": "Completed Today",
                "value_var": self.stats_vars['completed_today'],
                "detail_var": self.stats_vars['completed_details'],
                "icon": "✅",
                "color": self.colors['success'],
            },
            {
                "title": "Total Weight",
                "value_var": self.stats_vars['total_weight'],
                "detail_var": self.stats_vars['total_details'],
                "icon": "⚖️",
                "color": self.colors['info'],
            }
        ]
        
        for i, metric in enumerate(metrics_data):
            card = self.create_modern_metric_card(metrics_container, metric)
            padx = (0, 15) if i < 3 else (0, 0)
            card.pack(side='left', fill='both', expand=True, padx=padx)
    
    def create_modern_metric_card(self, parent, data):
        """Create a single modern metric card with theme colors"""
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=0,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1,
                       height=130)
        
        card.pack_propagate(False)
        
        # Card content
        content = tk.Frame(card, bg=self.colors['bg_card'], padx=15, pady=15)
        content.pack(fill='both', expand=True)
        
        # Top row: Icon and title
        top_row = tk.Frame(content, bg=self.colors['bg_card'])
        top_row.pack(fill='x')
        
        icon_label = tk.Label(top_row,
                             text=data['icon'],
                             font=self.theme.get_font(4, bold=True),
                             bg=self.colors['bg_card'],
                             fg=data['color'])
        icon_label.pack(side='left')
        
        title_label = tk.Label(top_row,
                              text=data['title'],
                              font=self.theme.get_font(),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_secondary'])
        title_label.pack(side='left', padx=(8, 0))
        
        # Main value
        value_label = tk.Label(content,
                              textvariable=data['value_var'],
                              font=self.theme.get_font(6, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        value_label.pack(anchor='w', pady=(8, 3))
        
        # Detail line
        detail_label = tk.Label(content,
                               textvariable=data['detail_var'],
                               font=self.theme.get_font(-1),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_muted'],
                               justify='left')
        detail_label.pack(anchor='w')
        
        return card
    
    def create_scale_operations_section(self, parent):
        """Create scale operations section with theme colors"""
        # Scale Controls Card
        controls_card = self.create_modern_card(parent, "⚖️ LIVE SCALE CONTROLS", height=280)
        controls_card.pack(fill='both', expand=True)
        
        # Live Weight Display
        weight_display_frame = tk.Frame(controls_card, bg=self.colors['bg_card'])
        weight_display_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Weight value
        self.weight_var = tk.StringVar(value="0.00")
        self.weight_value_label = tk.Label(weight_display_frame,
                                     textvariable=self.weight_var,
                                     font=self.theme.get_font(10, bold=True),
                                     bg=self.colors['bg_card'],
                                     fg=self.colors['primary'])
        self.weight_value_label.pack(expand=True)
        
        # Weight label
        weight_label = tk.Label(weight_display_frame,
                               text="CURRENT WEIGHT (kg)",
                               font=self.theme.get_font(2),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_secondary'])
        weight_label.pack(pady=(5, 15))
        
        # Weight Capture Buttons Frame
        weight_buttons_frame = tk.Frame(controls_card, bg=self.colors['bg_card'], pady=10)
        weight_buttons_frame.pack(fill='x', padx=10)

    
    def create_user_overview_section(self, parent):
        """Create user overview section with theme colors"""
        # User Overview Card
        user_card = self.create_modern_card(parent, f"👤 USER OVERVIEW", height=480)
        user_card.pack(fill='both', expand=True)
        
        # User info frame
        user_info_frame = tk.Frame(user_card, bg=self.colors['bg_card'], padx=15, pady=15)
        user_info_frame.pack(fill='both', expand=True)
        
        # User avatar/icon
        avatar_frame = tk.Frame(user_info_frame, bg=self.colors['bg_card'])
        avatar_frame.pack(pady=(0, 10))
        
        avatar_label = tk.Label(avatar_frame,
                               text="👤",
                               font=self.theme.get_font(6, bold=True),
                               bg=self.colors['bg_card'],
                               fg=self.colors['primary'])
        avatar_label.pack()
        
        # User name and role
        user_name_label = tk.Label(user_info_frame,
                                  text=self.app.current_user['full_name'],
                                  font=self.theme.get_font(2, bold=True),
                                  bg=self.colors['bg_card'],
                                  fg=self.colors['text_primary'])
        user_name_label.pack()
        
        user_role_label = tk.Label(user_info_frame,
                                  text=f"Role: {self.app.current_user['role'].upper()}",
                                  font=self.theme.get_font(),
                                  bg=self.colors['bg_card'],
                                  fg=self.colors['text_secondary'])
        user_role_label.pack(pady=(5, 15))
        
        # Separator
        separator = tk.Frame(user_info_frame, height=2, bg=self.colors['border_dark'])
        separator.pack(fill='x', pady=(0, 25))
        
        # User Statistics Title
        stats_title = tk.Label(user_info_frame,
                              text="📊 YOUR PERFORMANCE STATISTICS",
                              font=self.theme.get_font(3, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['primary'])
        stats_title.pack(pady=(0, 20))
        
        # User statistics grid
        stats_grid = tk.Frame(user_info_frame, bg=self.colors['bg_card'])
        stats_grid.pack(fill='both', expand=True)
        
        # Define user statistics for CURRENT USER
        user_stats = [
            ("📊 Total Scales", self.user_stats_vars['total_scales'], "Total scales created by you", True),
            ("📅 Today's Scales", self.user_stats_vars['today_scales'], "Scales created by you today", True),
            ("⚖️ Total Weight", self.user_stats_vars['total_weight'], "Total weight handled by you", False),
            ("🌞 Today's Weight", self.user_stats_vars['today_weight'], "Today's weight handled by you", False),
            ("✅ Completion Rate", self.user_stats_vars['completion_rate'], "Your completion percentage", False),
            ("📈 Avg. Weight/Scale", self.user_stats_vars['avg_weight'], "Average weight per scale", False)
        ]
        
        # Create user stats cards in 2x3 grid
        for i, (label, value_var, tooltip, is_main) in enumerate(user_stats):
            row = i // 3
            col = i % 3
            
            # Create stat frame
            stat_frame = tk.Frame(stats_grid, bg=self.colors['bg_light'], relief='flat', bd=1)
            stat_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            stat_frame.grid_rowconfigure(1, weight=1)
            
            # Stat label
            label_widget = tk.Label(stat_frame,
                                   text=label,
                                   font=self.theme.get_font(),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text_secondary'],
                                   padx=10,
                                   pady=(12, 5))
            label_widget.grid(row=0, column=0, sticky='w')
            
            # Stat value
            font_size = 4 if is_main else 2
            value_widget = tk.Label(stat_frame,
                                   textvariable=value_var,
                                   font=self.theme.get_font(font_size, bold=is_main),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text_primary'],
                                   padx=10,
                                   pady=(0, 12),
                                   justify='left')
            value_widget.grid(row=1, column=0, sticky='w')
            
            # Configure grid weights
            stats_grid.columnconfigure(col, weight=1)
            stats_grid.rowconfigure(row, weight=1)
        
        # Last Activity
        last_activity_frame = tk.Frame(user_info_frame, bg=self.colors['bg_card'], pady=25)
        last_activity_frame.pack(fill='x', pady=(20, 0))
        
        last_activity_label = tk.Label(last_activity_frame,
                                      text="📝 Last Activity:",
                                      font=self.theme.get_font(1, bold=True),
                                      bg=self.colors['bg_card'],
                                      fg=self.colors['text_secondary'])
        last_activity_label.pack(anchor='w')
        
        self.last_activity_var = tk.StringVar(value="No recent activity")
        last_activity_value = tk.Label(last_activity_frame,
                                      textvariable=self.last_activity_var,
                                      font=self.theme.get_font(1),
                                      bg=self.colors['bg_card'],
                                      fg=self.colors['text_primary'])
        last_activity_value.pack(anchor='w', pady=(5, 0))
    
    def create_status_bar(self):
        """Create bottom status bar with theme colors"""
        status_frame = tk.Frame(self.root, bg=self.colors['bg_dark'], height=30)
        status_frame.pack(side='bottom', fill='x')
        status_frame.pack_propagate(False)
        
        # Left side: Status message
        self.status_message = tk.StringVar(value="✅ System Ready | Statistics auto-refresh every 10 seconds")
        status_label = tk.Label(status_frame,
                               textvariable=self.status_message,
                               font=self.theme.get_font(-1),
                               bg=self.colors['bg_dark'],
                               fg=self.colors['text_secondary'])
        status_label.pack(side='left', padx=20)
        
        # Right side: Connection status and version
        right_status = tk.Frame(status_frame, bg=self.colors['bg_dark'])
        right_status.pack(side='right', padx=20)
        
        self.connection_var = tk.StringVar(value="⚪ Checking connection...")
        connection_label = tk.Label(right_status,
                                   textvariable=self.connection_var,
                                   font=self.theme.get_font(-1),
                                   bg=self.colors['bg_dark'],
                                   fg=self.colors['text_secondary'])
        connection_label.pack(side='right', padx=(20, 0))
        
        version_label = tk.Label(right_status,
                                text="v2.2.0",
                                font=self.theme.get_font(-1),
                                bg=self.colors['bg_dark'],
                                fg=self.colors['text_muted'])
        version_label.pack(side='right')
    
    def create_modern_card(self, parent, title, height=None):
        """Create a modern card component with theme colors"""
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=0,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1)
        
        if height:
            card.configure(height=height)
        
        # Card header
        header = tk.Frame(card, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=20, pady=15)
        
        title_label = tk.Label(header,
                              text=title,
                              font=self.theme.get_font(2, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card
    
    def create_modern_button(self, parent, text, bg_color, command=None, width=None, height=None):
        """Create a modern styled button"""
        btn = tk.Button(parent,
                       text=text,
                       font=self.theme.get_font(0, bold=True),
                       bg=bg_color,
                       fg='white',
                       padx=12 if not width else 8,
                       pady=8,
                       bd=0,
                       cursor='hand2',
                       width=width,
                       height=height,
                       command=command)
        
        # Hover effect
        def on_enter(e):
            btn.configure(bg=self.theme.lighten_color(bg_color, 10))
        
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    # ===== REAL-TIME UPDATES =====
    
    def update_connection_status_real(self):
        """Update connection status in real-time"""
        try:
            # Check if scale is connected
            if hasattr(self.app.scale_com, 'is_connected'):
                if self.app.scale_com.is_connected:
                    # Check if we're actually receiving data
                    if hasattr(self.app, 'last_scale_update'):
                        time_since_last = time.time() - self.app.last_scale_update
                        if time_since_last > 5:  # No data for 5 seconds
                            status = "⚠️ No Data"
                            color = self.colors['warning']
                            self.scale_connected = True
                        else:
                            status = "🟢 Connected"
                            color = self.colors['success']
                            self.scale_connected = True
                    else:
                        status = "🟢 Connected"
                        color = self.colors['success']
                        self.scale_connected = True
                else:
                    status = "🔴 Not Connected"
                    color = self.colors['error']
                    self.scale_connected = False
            else:
                status = "⚪ Checking..."
                color = self.colors['info']
                self.scale_connected = False
            
            # Update UI
            if hasattr(self, 'connection_status_var'):
                self.connection_status_var.set(status)
            if hasattr(self, 'connection_status_btn'):
                self.connection_status_btn.configure(bg=color)
            
            # Update status bar
            if hasattr(self, 'connection_var'):
                if self.scale_connected:
                    if hasattr(self.app, 'last_scale_update'):
                        time_since_last = time.time() - self.app.last_scale_update
                        if time_since_last > 5:
                            self.connection_var.set("⚠️ Connected (No Data)")
                        else:
                            self.connection_var.set("🟢 Arduino Connected")
                    else:
                        self.connection_var.set("🟢 Arduino Connected")
                else:
                    self.connection_var.set("🔴 Scale Not Connected")
            
        except Exception as e:
            print(f"⚠️ Error updating connection status: {e}")
    
    def update_all_statistics(self):
        """Update all statistics in real-time"""
        try:
            print("📊 Updating all statistics...")
        
            # Force immediate data load
            self.update_stats_display()
            self.update_user_statistics()
            self.update_last_activity()
        
            # Update status
            current_time = datetime.now().strftime("%I:%M %p")
            self.status_message.set(f"✅ Last updated at {current_time} | Auto-refresh active")
        
            # Force UI update
            self.root.update()
        
        except Exception as e:
            print(f"❌ Error updating statistics: {e}")
            import traceback
            traceback.print_exc()

    def update_last_activity(self):
        """Update last activity for current user"""
        try:
            weighments = self.load_weighments_direct()
            if weighments and hasattr(self.app, 'current_user'):
                user_name = self.app.current_user.get('full_name', '')
                
                # Find last activity for this user
                user_weighments = []
                for w in weighments:
                    load_operator = w.get('load_operator', '')
                    unload_operator = w.get('unload_operator', '')
                    if load_operator == user_name or unload_operator == user_name:
                        user_weighments.append(w)
                
                if user_weighments:
                    # Sort by date
                    user_weighments.sort(key=lambda x: x.get('load_time', ''), reverse=True)
                    last_weighment = user_weighments[0]
                    
                    material = last_weighment.get('material_name', 'Unknown')
                    gross = self.safe_float(last_weighment.get('gross_weight', 0))
                    tare = self.safe_float(last_weighment.get('tare_weight', 0))
                    net = gross - tare
                    time_str = last_weighment.get('load_time', '')
                    
                    if time_str:
                        try:
                            dt = DateUtils.parse_date(time_str)
                            if dt:
                                time_formatted = dt.strftime("%I:%M %p")
                                self.last_activity_var.set(f"Weighed {material}: {net:,.0f} kg at {time_formatted}")
                                return
                        except:
                            pass
                    
                    self.last_activity_var.set(f"Weighed {material}: {net:,.0f} kg")
                else:
                    self.last_activity_var.set("No weighments recorded yet")
            else:
                self.last_activity_var.set("No activity data available")
                
        except Exception as e:
            print(f"⚠️ Error updating last activity: {e}")
            self.last_activity_var.set("Activity data unavailable")
    
    def refresh_dashboard(self):
        """Refresh dashboard - update all statistics"""
        print("🔄 Manual refresh triggered...")
        self.update_all_statistics()
        messagebox.showinfo("Refresh", "Dashboard refreshed successfully!")
    
    def check_connection_status(self):
        """Check and display connection status"""
        if self.scale_connected:
            if hasattr(self.app, 'last_scale_update'):
                time_since_last = time.time() - self.app.last_scale_update
                if time_since_last > 5:
                    messagebox.showwarning("Connection Status", "⚠️ Arduino is CONNECTED but no data received\nCheck Arduino connection")
                else:
                    messagebox.showinfo("Connection Status", "🟢 Arduino is CONNECTED\nReady for weight capture")
            else:
                messagebox.showinfo("Connection Status", "🟢 Arduino is CONNECTED\nReady for weight capture")
        else:
            messagebox.showwarning("Connection Status", "🔴 Arduino is NOT CONNECTED\nPlease check USB connection")
    
    # ===== ORIGINAL FUNCTIONALITY METHODS =====
    
    def load_input_history(self):
        """Load input history from file"""
        try:
            self.input_history = self.app.data_manager.load_input_history()
        except Exception as e:
            print(f"Error loading input history: {e}")
            self.input_history = {}
    
    def load_weighments_direct(self):
        """Load weighments directly from CSV file"""
        try:
            csv_file = "scale_data/weighments.csv"
            if not os.path.exists(csv_file):
                print(f"❌ CSV file not found: {csv_file}")
                return []
            
            weighments = []
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    weighments.append(row)
            
            print(f"✅ Direct CSV Load: Loaded {len(weighments)} records")
            return weighments
        except Exception as e:
            print(f"❌ Error loading CSV directly: {e}")
            return []
    
    def safe_float(self, value, default=0.0):
        """Safely convert to float"""
        try:
            return float(value) if value else default
        except (ValueError, TypeError):
            return default
    
    def update_stats_display(self):
        """Update statistics display - Load = bigger weight, Unload = smaller weight"""
        try:
            print("🔄 Loading weighments for statistics...")
            weighments = self.load_weighments_direct()
    
            if weighments:
                print(f"✅ Loaded {len(weighments)} weighments")
                today = datetime.now().date()
            
                # Initialize counters
                todays_count = 0
                todays_load_kg = 0
                todays_unload_kg = 0
            
                completed_today_count = 0
                completed_today_load_kg = 0
                completed_today_unload_kg = 0
            
                total_pending = 0
                total_scales = len(weighments)
                total_load_kg = 0
                total_unload_kg = 0
        
                # Process weighments
                for w in weighments:
                    gross = self.safe_float(w.get('gross_weight', 0))
                    tare = self.safe_float(w.get('tare_weight', 0))
                
                    # Determine Load (bigger) and Unload (smaller)
                    if gross >= tare:
                        load_weight = gross
                        unload_weight = tare
                    else:
                        load_weight = tare
                        unload_weight = gross
                
                    total_load_kg += load_weight
                    total_unload_kg += unload_weight
            
                    load_date_str = w.get('load_time', '')
                    if load_date_str and load_date_str.strip():
                        try:
                            report_dt = DateUtils.parse_date(load_date_str)
                            if report_dt:
                                if report_dt.date() == today:
                                    todays_count += 1
                                    todays_load_kg += load_weight
                                    todays_unload_kg += unload_weight
                                
                                    if load_weight > 0 and unload_weight > 0:
                                        completed_today_count += 1
                                        completed_today_load_kg += load_weight
                                        completed_today_unload_kg += unload_weight
                        except Exception as e:
                            print(f"⚠️ Error parsing date: {e}")
                            continue
            
                    if load_weight > 0 and unload_weight == 0:
                        total_pending += 1
    
                # Update statistics
                self.stats_vars['todays_weighments'].set(f"{todays_count}")
                self.stats_vars['todays_details'].set(f"Load: {todays_load_kg:,.0f} kg\nUnload: {todays_unload_kg:,.0f} kg")
        
                self.stats_vars['pending_scales'].set(f"{total_pending}")
        
                self.stats_vars['completed_today'].set(f"{completed_today_count}")
                self.stats_vars['completed_details'].set(f"Load: {completed_today_load_kg:,.0f} kg\nUnload: {completed_today_unload_kg:,.0f} kg")
        
                self.stats_vars['total_weight'].set(f"{total_scales}")
                self.stats_vars['total_details'].set(f"Load: {total_load_kg:,.0f} kg\nUnload: {total_unload_kg:,.0f} kg")
        
                print(f"📊 Stats updated: Today={todays_count}, Pending={total_pending}, Total={total_scales}")
            
                # Force UI update
                self.root.update_idletasks()
    
            else:
                print("⚠️ No weighments found")
                self.set_default_stats()
    
        except Exception as e:
            print(f"❌ Error updating stats: {e}")
            import traceback
            traceback.print_exc()
            self.set_default_stats()
     
    def update_user_statistics(self):
        """Update user-specific statistics - Load = bigger weight, Unload = smaller weight"""
        try:
            if not hasattr(self.app, 'current_user') or not self.app.current_user:
                self.set_default_user_stats()
                return
    
            weighments = self.load_weighments_direct()
    
            if weighments:
                user_name = self.app.current_user.get('full_name', '')
        
                today = datetime.now().date()
        
                # Initialize counters
                user_total_scales = 0
                user_total_load_kg = 0
                user_total_unload_kg = 0
                user_completed_scales = 0
                user_today_scales = 0
                user_today_load_kg = 0
                user_today_unload_kg = 0
        
                # Process weighments for CURRENT USER ONLY
                for w in weighments:
                    load_operator = w.get('load_operator', '')
                    unload_operator = w.get('unload_operator', '')
            
                    # Check if this weighment belongs to current user
                    if load_operator == user_name or unload_operator == user_name:
                        gross = self.safe_float(w.get('gross_weight', 0))
                        tare = self.safe_float(w.get('tare_weight', 0))
                    
                        # Determine Load (bigger) and Unload (smaller)
                        if gross >= tare:
                            load_weight = gross
                            unload_weight = tare
                        else:
                            load_weight = tare
                            unload_weight = gross
                
                        user_total_scales += 1
                        user_total_load_kg += load_weight
                        user_total_unload_kg += unload_weight
                
                        if load_weight > 0 and unload_weight > 0:
                            user_completed_scales += 1
                
                        load_date_str = w.get('load_time', '')
                        if load_date_str and load_date_str.strip():
                            try:
                                dt = DateUtils.parse_date(load_date_str)
                                if dt and dt.date() == today:
                                    user_today_scales += 1
                                    user_today_load_kg += load_weight
                                    user_today_unload_kg += unload_weight
                            except Exception:
                                pass
        
                # Update user stats
                self.user_stats_vars['total_scales'].set(f"{user_total_scales}")
                self.user_stats_vars['today_scales'].set(f"{user_today_scales}")
                self.user_stats_vars['total_weight'].set(f"Load: {user_total_load_kg:,.0f} kg\nUnload: {user_total_unload_kg:,.0f} kg")
                self.user_stats_vars['today_weight'].set(f"Load: {user_today_load_kg:,.0f} kg\nUnload: {user_today_unload_kg:,.0f} kg")
        
                if user_total_scales > 0:
                    completion_rate = (user_completed_scales / user_total_scales) * 100
                    self.user_stats_vars['completion_rate'].set(f"{completion_rate:.1f}%")
            
                    total_weight_handled = user_total_load_kg + user_total_unload_kg
                    avg_weight = total_weight_handled / user_total_scales if user_total_scales > 0 else 0
                    self.user_stats_vars['avg_weight'].set(f"{avg_weight:,.0f} kg")
                else:
                    self.user_stats_vars['completion_rate'].set("0%")
                    self.user_stats_vars['avg_weight'].set("0 kg")
        
                self.root.update_idletasks()
        
            else:
                self.set_default_user_stats()
        
        except Exception as e:
            print(f"❌ Error updating user statistics: {e}")
            self.set_default_user_stats()
 
    def set_default_stats(self):
        """Set default values for statistics"""
        self.stats_vars['todays_weighments'].set("0")
        self.stats_vars['todays_details'].set("Load: 0 kg\nUnload: 0 kg")
        
        self.stats_vars['pending_scales'].set("0")
        self.stats_vars['pending_details'].set("Pending scales")
        
        self.stats_vars['completed_today'].set("0")
        self.stats_vars['completed_details'].set("Load: 0 kg\nUnload: 0 kg")
        
        self.stats_vars['total_weight'].set("0")
        self.stats_vars['total_details'].set("Load: 0 kg\nUnload: 0 kg")
    
    def set_default_user_stats(self):
        """Set default values for user statistics"""
        self.user_stats_vars['total_scales'].set("0")
        self.user_stats_vars['today_scales'].set("0")
        self.user_stats_vars['total_weight'].set("Load: 0 kg\nUnload: 0 kg")
        self.user_stats_vars['today_weight'].set("Load: 0 kg\nUnload: 0 kg")
        self.user_stats_vars['completion_rate'].set("0%")
        self.user_stats_vars['avg_weight'].set("0 kg")
    
    def get_time_based_greeting(self):
        """Get greeting based on current time"""
        current_hour = datetime.now().hour
        
        if 5 <= current_hour < 12:
            return "Good Morning", "🌅"
        elif 12 <= current_hour < 17:
            return "Good Afternoon", "☀️"
        elif 17 <= current_hour < 21:
            return "Good Evening", "🌇"
        else:
            return "Good Night", "🌙"
    
    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode"""
        self.fullscreen_mode = not self.fullscreen_mode
        self.root.attributes('-fullscreen', self.fullscreen_mode)
        
        if self.fullscreen_mode:
            self.root.title("Bridge Scale System - [FULLSCREEN - Press ESC to exit]")
        else:
            self.root.title("Bridge Scale System - Professional Dashboard")
        
        self.root.update_idletasks()
        return "break"
    
    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode"""
        if self.fullscreen_mode:
            self.fullscreen_mode = False
            self.root.attributes('-fullscreen', False)
            self.root.title("Bridge Scale System - Professional Dashboard")
        return "break"
    
    def update_weight_display(self, weight):
        """Update weight display"""
        try:
            if DEBUG:
                print(f"Dashboard received weight: {weight} kg")
        
            # Format to show 3 decimal places
            self.weight_var.set(f"{weight:.3f}")
        
            # Optional: Add color coding based on weight
            if weight < 0.1:  # Less than 100g
                self.weight_value_label.configure(fg=self.colors['success'])
            elif weight < 1.0:  # Less than 1kg
                self.weight_value_label.configure(fg=self.colors['warning'])
            else:
                self.weight_value_label.configure(fg=self.colors['primary'])
        
        except Exception as e:
            print(f"Error updating weight display: {e}")

    def update_connection_status(self, status_text):
        """Update connection status - called from app controller"""
        try:
            if hasattr(self, 'connection_status_var'):
                self.connection_status_var.set(status_text)
            
            # Also update status bar
            if hasattr(self, 'connection_var'):
                if "CONNECTED" in status_text:
                    self.connection_var.set("🟢 Arduino Connected")
                else:
                    self.connection_var.set("🔴 Scale Not Connected")
        except Exception as e:
            print(f"Error updating connection status: {e}")
    
    def update_ui_state(self):
        """Update UI state based on app mode"""
        if hasattr(self.app, 'first_weight_value') and self.app.first_weight_value:
            if hasattr(self, 'first_weight_btn'):
                self.first_weight_btn.configure(state='disabled')
            if hasattr(self, 'second_weight_btn'):
                self.second_weight_btn.configure(state='normal')
        else:
            if hasattr(self, 'first_weight_btn'):
                self.first_weight_btn.configure(state='normal')
            if hasattr(self, 'second_weight_btn'):
                self.second_weight_btn.configure(state='disabled')
    
    def show_error_screen(self, error_message):
        """Show error screen"""
        error_frame = tk.Frame(self.root, bg=self.colors['bg_main'])
        error_frame.pack(fill='both', expand=True)
        
        error_label = tk.Label(error_frame,
                              text=f"❌ Error: {error_message}",
                              font=self.theme.get_font(2),
                              bg=self.colors['bg_main'],
                              fg=self.colors['error'])
        error_label.pack(pady=20)
        
        retry_btn = tk.Button(error_frame,
                             text="🔄 Retry",
                             font=self.theme.get_font(1, bold=True),
                             bg=self.colors['primary'],
                             fg='white',
                             padx=20,
                             pady=10,
                             command=lambda: self.app.create_dashboard())
        retry_btn.pack()
    
    # ===== MENU ACTION METHODS =====
    
    def new_scale(self):
        """Start new scale"""
        try:
            from ui.new_scale_professional import NewScaleProfessional
            self.new_scale_window = NewScaleProfessional(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open new scale: {str(e)}")
    
    def capture_first_weight(self):
        """Capture first weight"""
        try:
            if hasattr(self.app, 'capture_first_weight'):
                if self.app.capture_first_weight():
                    self.weight_var.set(f"{self.app.first_weight_value:.2f}")
                    messagebox.showinfo("Success", "First weight captured!")
                    self.update_ui_state()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture weight: {str(e)}")
    
    def capture_second_weight(self):
        """Capture second weight"""
        try:
            if hasattr(self.app, 'capture_second_weight'):
                if self.app.capture_second_weight():
                    self.weight_var.set(f"{self.app.second_weight_value:.2f}")
                    messagebox.showinfo("Success", "Second weight captured!")
                    self.update_ui_state()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture weight: {str(e)}")
    
    def view_reports(self):
        """View reports"""
        try:
            from ui.reports import ReportsManager
            reports_manager = ReportsManager(self.app)
            reports_manager.show_reports_window()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open reports: {str(e)}")
    
    def show_scale_config(self):
        """Show scale configuration dialog"""
        try:
            ScaleConfigurationDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open scale configuration: {str(e)}")    
    
    def show_operator_management(self):
        """Show operator management dialog"""
        try:
            OperatorManagementDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open operator management: {str(e)}")    

    def show_group_setup(self):
        """Show group setup dialog"""
        try:
            GroupSetupDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open group setup: {str(e)}")

    def show_email_config(self):
        """Show email configuration dialog"""
        try:
            EmailConfigDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open email configuration: {str(e)}")
    
    def show_backup(self):
        """Show database backup dialog"""
        try:
            DatabaseBackupDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open database backup: {str(e)}")

    def show_system_settings(self):
        """Show system settings dialog"""
        try:
            SystemSettingsDialog(self.root, self.app)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open system settings: {str(e)}")

    def show_statistics(self):
        from ui.statistics_tool import StatisticsTool
        StatisticsTool(self.root, self.app)

    def show_analytics(self):
        from ui.analytics_tool import AnalyticsTool
        AnalyticsTool(self.root, self.app)        

    def show_calculator(self):
        from ui.calculator_tool import CalculatorTool
        CalculatorTool(self.root, self.app)        

    def show_calendar(self):
        from ui.calendar_tool import CalendarTool
        CalendarTool(self.root, self.app)   

    def show_user_manual(self):
        from ui.user_manual import UserManual
        UserManual(self.root, self.app)    
    
    def show_about(self):
        from ui.about import About
        About(self.root, self.app)    

    def report_bug(self):
        from ui.report_bug import ReportBug
        ReportBug(self.root, self.app)    
    
    def destroy(self):
        """Cleanup and unregister from theme manager"""
        self.clock_running = False
        self.connection_check_running = False
        self.theme.unregister_window(self)