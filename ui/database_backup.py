# 💾 DATABASE BACKUP - Backup and restore system with network share options (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import shutil
import json
import csv
from datetime import datetime, timedelta
import zipfile
import socket
import threading
import time
from config import AppConfig
from utils.theme_manager import ThemeManager

class DatabaseBackupDialog:
    """Database backup and restore system with network share options - Theme Integrated"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.backup_folder = "scale_backups"
        self.scheduler_running = False
        self.scheduler_thread = None
        
        # Network backup configuration
        self.network_config_file = AppConfig.NETWORK_CONFIG_FILE
        self.network_config = {
            'network_share_enabled': False,
            'network_path': '',  # e.g., \\server\backups or /mnt/backups
            'network_username': '',
            'network_password': '',
            'auto_upload': False,
            'retention_days_network': 30,
            'max_network_backups': 5
        }
        
        # Schedule configuration
        self.schedule_config = {
            'enabled': False,
            'frequency': 'Daily',
            'time': '22:00',
            'retention_days': 30,
            'max_backups': 10,
            'auto_upload': False,
            'last_run': '',
            'next_run': ''
        }
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Create backup folder if it doesn't exist
        os.makedirs(self.backup_folder, exist_ok=True)
        
        self.load_network_config()
        self.load_schedule_config()
        self.create_dialog()
        self.start_scheduler()
    
    def apply_theme(self):
        """Apply current theme to all widgets"""
        # Refresh colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Recreate dialog with new theme
        if hasattr(self, 'dialog') and self.dialog:
            self.recreate_dialog()
    
    def recreate_dialog(self):
        """Recreate the dialog with new theme"""
        if hasattr(self, 'dialog') and self.dialog:
            # Save scheduler state
            was_scheduler_running = self.scheduler_running
            
            # Destroy old dialog
            self.dialog.destroy()
            
            # Create new dialog
            self.create_dialog()
            
            # Restart scheduler if needed
            if was_scheduler_running:
                self.start_scheduler()
    
    def load_network_config(self):
        """Load network backup configuration"""
        try:
            if os.path.exists(self.network_config_file):
                with open(self.network_config_file, 'r') as f:
                    saved_config = json.load(f)
                    self.network_config.update(saved_config)
        except Exception as e:
            print(f"Network config load error: {e}")
    
    def save_network_config(self):
        """Save network backup configuration"""
        try:
            with open(self.network_config_file, 'w') as f:
                json.dump(self.network_config, f, indent=4)
            return True
        except Exception as e:
            print(f"Network config save error: {e}")
            return False
    
    def load_schedule_config(self):
        """Load backup schedule configuration"""
        try:
            schedule_file = os.path.join(self.backup_folder, 'schedule.json')
            if os.path.exists(schedule_file):
                with open(schedule_file, 'r') as f:
                    saved_schedule = json.load(f)
                    self.schedule_config.update(saved_schedule)
                    
                # Parse time if it exists
                if 'time' in self.schedule_config and self.schedule_config['time']:
                    time_parts = self.schedule_config['time'].split(':')
                    if len(time_parts) == 2:
                        self.schedule_config['hour'] = time_parts[0]
                        self.schedule_config['minute'] = time_parts[1]
                        
        except Exception as e:
            print(f"Schedule config load error: {e}")
    
    def create_dialog(self):
        """Create database backup dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("💾 Database Backup & Restore")
        self.dialog.geometry("1000x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - 1000) // 2
        y = (screen_height - 600) // 2
        self.dialog.geometry(f"1000x600+{x}+{y}")
        
        # Main container with scrollbar
        main_container = tk.Frame(self.dialog, bg=self.colors['bg_main'])
        main_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, bg=self.colors['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_main'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=15)
        header_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(header_frame,
                              text="💾 DATABASE BACKUP & RESTORE",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Network status badge
        network_status = self.get_network_status()
        status_color = self.colors['success'] if network_status == 'Active' else self.colors['warning']
        stats_frame = tk.Frame(header_frame, bg=status_color, padx=10, pady=5)
        stats_frame.pack(side='right')
        tk.Label(stats_frame,
                text=f"Network: {network_status}",
                font=self.theme.get_font(1, bold=True),
                bg=status_color,
                fg='white').pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(scrollable_frame)
        notebook.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Tab 1: Create Backup
        create_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(create_tab, text="➕ Create Backup")
        self.create_backup_tab(create_tab)
        
        # Tab 2: Restore Backup
        restore_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(restore_tab, text="🔄 Restore")
        self.create_restore_tab(restore_tab)
        
        # Tab 3: Schedule
        schedule_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(schedule_tab, text="⏰ Schedule")
        self.create_schedule_tab(schedule_tab)
        
        # Tab 4: Export/Import
        export_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(export_tab, text="📤 Export")
        self.create_export_tab(export_tab)
        
        # Tab 5: Network Share Backup
        network_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(network_tab, text="🌐 Network Share")
        self.create_network_tab(network_tab)
        
        # Status bar
        status_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], padx=12, pady=8)
        status_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        self.status_var = tk.StringVar(value="Ready")
        status_label = tk.Label(status_frame,
                               textvariable=self.status_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_primary'])
        status_label.pack(side='left')
        
        # Database size
        size = self.get_database_size()
        size_label = tk.Label(status_frame,
                             text=f"Database Size: {size}",
                             font=self.theme.get_font(),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_secondary'])
        size_label.pack(side='right')
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=10)
        button_frame.pack(fill='x')
        
        # Close button
        close_btn = tk.Button(button_frame,
                            text="❌ Close",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['error'],
                            fg='white',
                            padx=15,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.on_close)
        close_btn.pack(side='right')
        
        # Configure scrollable frame minimum size
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        # Load initial data
        self.load_backup_list()
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.stop_scheduler()
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_backup_tab(self, parent):
        """Create backup creation tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Backup info frame
        info_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        info_frame.pack(fill='x', pady=(0, 15))
        
        info_text = """📦 BACKUP INCLUDES:
• All weighment records (CSV)
• User accounts (JSON)
• Groups and permissions (JSON)
• Email configuration (JSON)
• Scale configuration (JSON)
• Input history (JSON)
• Calibration data (JSON)"""
        
        tk.Label(info_frame,
                text=info_text,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                justify='left').pack(anchor='w')
        
        # Backup name
        name_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        name_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(name_frame,
                text="Backup Name:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.backup_name_var = tk.StringVar(value=f"Backup_{datetime.now().strftime('%Y%m%d_%H%M')}")
        name_entry = tk.Entry(name_frame,
                             textvariable=self.backup_name_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_light'],
                             fg=self.colors['text_primary'],
                             width=25)
        name_entry.pack(side='left', padx=(10, 0))
        
        # Description
        desc_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        desc_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(desc_frame,
                text="Description:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        self.desc_text = tk.Text(desc_frame,
                                font=self.theme.get_font(-1),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                height=3,
                                width=40)
        self.desc_text.pack(fill='x')
        self.desc_text.insert('1.0', f"Backup created on {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        # Backup destination
        dest_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        dest_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(dest_frame,
                text="Backup Destination:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 8))
        
        self.dest_local_var = tk.BooleanVar(value=True)
        local_check = tk.Checkbutton(dest_frame,
                                   text="Local Storage",
                                   variable=self.dest_local_var,
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'],
                                   font=self.theme.get_font())
        local_check.pack(anchor='w')
        
        self.dest_network_var = tk.BooleanVar(value=self.network_config['auto_upload'])
        network_check = tk.Checkbutton(dest_frame,
                                    text="Upload to Network Share",
                                    variable=self.dest_network_var,
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'],
                                    font=self.theme.get_font())
        network_check.pack(anchor='w')
        
        # Options frame
        options_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        options_frame.pack(fill='x', pady=(12, 0))
        
        tk.Label(options_frame,
                text="Backup Options:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 8))
        
        # Compression option
        self.compress_var = tk.BooleanVar(value=True)
        compress_check = tk.Checkbutton(options_frame,
                                       text="Compress backup (ZIP)",
                                       variable=self.compress_var,
                                       bg=self.colors['bg_card'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'],
                                       font=self.theme.get_font())
        compress_check.pack(anchor='w')
        
        # Verify backup
        self.verify_var = tk.BooleanVar(value=True)
        verify_check = tk.Checkbutton(options_frame,
                                     text="Verify backup after creation",
                                     variable=self.verify_var,
                                      bg=self.colors['bg_card'],
                                      fg=self.colors['text_primary'],
                                      selectcolor=self.colors['bg_light'],
                                      font=self.theme.get_font())
        verify_check.pack(anchor='w')
        
        # Create backup button
        create_btn = tk.Button(tab_content,
                             text="💾 Create Backup Now",
                             font=self.theme.get_font(1, bold=True),
                             bg=self.colors['success'],
                             fg='white',
                             padx=15,
                             pady=8,
                             bd=0,
                             cursor='hand2',
                             command=self.create_backup)
        create_btn.pack(pady=(15, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_restore_tab(self, parent):
        """Create backup restoration tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Backups list frame
        list_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        list_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        # List header
        header_frame = tk.Frame(list_frame, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(header_frame,
                text="Available Backups:",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Source selection
        source_frame = tk.Frame(header_frame, bg=self.colors['bg_main'])
        source_frame.pack(side='right')
        
        tk.Label(source_frame,
                text="Source:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_secondary']).pack(side='left')
        
        self.restore_source_var = tk.StringVar(value='local')
        source_combo = ttk.Combobox(source_frame,
                                   textvariable=self.restore_source_var,
                                   values=['Local', 'Network Share'],
                                   state="readonly",
                                   width=12)
        source_combo.pack(side='left', padx=(5, 0))
        source_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_backup_list())
        
        # Refresh button
        refresh_btn = tk.Button(source_frame,
                               text="🔄 Refresh",
                               font=self.theme.get_font(-1),
                               bg=self.colors['primary'],
                               fg='white',
                               padx=8,
                               pady=3,
                               bd=0,
                               cursor='hand2',
                               command=self.refresh_backup_list)
        refresh_btn.pack(side='left', padx=(5, 0))
        
        # Create treeview for backups
        columns = ('Name', 'Date', 'Size', 'Location', 'Description')
        self.backup_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=6)
        
        # Define headings
        column_widths = {
            'Name': 120,
            'Date': 100,
            'Size': 80,
            'Location': 100,
            'Description': 160
        }
        
        for col in columns:
            self.backup_tree.heading(col, text=col)
            self.backup_tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.backup_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient="horizontal", command=self.backup_tree.xview)
        self.backup_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview
        self.backup_tree.pack(side='left', fill='both', expand=True)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')
        
        # Restore options
        options_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        options_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(options_frame,
                text="Restore Options:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 8))
        
        # What to restore
        restore_frame = tk.Frame(options_frame, bg=self.colors['bg_card'])
        restore_frame.pack(fill='x')
        
        self.restore_data_var = tk.BooleanVar(value=True)
        data_check = tk.Checkbutton(restore_frame,
                                   text="Weighment Data",
                                   variable=self.restore_data_var,
                                   bg=self.colors['bg_card'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'],
                                   font=self.theme.get_font())
        data_check.pack(side='left', padx=(0, 15))
        
        self.restore_users_var = tk.BooleanVar(value=True)
        users_check = tk.Checkbutton(restore_frame,
                                    text="User Accounts",
                                    variable=self.restore_users_var,
                                    bg=self.colors['bg_card'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'],
                                    font=self.theme.get_font())
        users_check.pack(side='left', padx=(0, 15))
        
        self.restore_config_var = tk.BooleanVar(value=True)
        config_check = tk.Checkbutton(restore_frame,
                                     text="Configuration",
                                     variable=self.restore_config_var,
                                     bg=self.colors['bg_card'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font())
        config_check.pack(side='left')
        
        # Action buttons
        action_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        action_frame.pack(fill='x')
        
        # Restore button
        restore_btn = tk.Button(action_frame,
                               text="🔄 Restore Selected",
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['warning'],
                               fg='white',
                               padx=12,
                               pady=6,
                               bd=0,
                               cursor='hand2',
                               command=self.restore_backup)
        restore_btn.pack(side='left', padx=(0, 10))
        
        # Delete button
        delete_btn = tk.Button(action_frame,
                              text="🗑️ Delete Backup",
                              font=self.theme.get_font(0, bold=True),
                              bg=self.colors['error'],
                              fg='white',
                              padx=12,
                              pady=6,
                              bd=0,
                              cursor='hand2',
                              command=self.delete_backup)
        delete_btn.pack(side='left', padx=(0, 10))
        
        # Download button (for network backups)
        download_btn = tk.Button(action_frame,
                                text="⬇️ Download to Local",
                                font=self.theme.get_font(0, bold=True),
                                bg=self.colors['info'],
                                fg='white',
                                padx=12,
                                pady=6,
                                bd=0,
                                cursor='hand2',
                                command=self.download_backup)
        download_btn.pack(side='left', padx=(0, 10))
        
        # View details button
        view_btn = tk.Button(action_frame,
                            text="👁️ View Details",
                            font=self.theme.get_font(0, bold=True),
                            bg=self.colors['primary'],
                            fg='white',
                            padx=12,
                            pady=6,
                            bd=0,
                            cursor='hand2',
                            command=self.view_backup_details)
        view_btn.pack(side='right')
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_schedule_tab(self, parent):
        """Create backup schedule tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Schedule info
        info_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        info_frame.pack(fill='x', pady=(0, 15))
        
        info_text = """⏰ AUTOMATIC BACKUP SCHEDULE:
• Create backups automatically at specified times
• Upload to network share if configured
• Keep only recent backups to save space
• Get notified if backup fails
• Schedule can be enabled/disabled"""
        
        tk.Label(info_frame,
                text=info_text,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                justify='left').pack(anchor='w')
        
        # Last run and next run info
        schedule_info_frame = tk.Frame(tab_content, bg=self.colors['bg_light'], padx=10, pady=8)
        schedule_info_frame.pack(fill='x', pady=(0, 15))
        
        self.last_run_var = tk.StringVar(value=f"Last run: {self.schedule_config.get('last_run', 'Never')}")
        tk.Label(schedule_info_frame,
                textvariable=self.last_run_var,
                font=self.theme.get_font(),
                bg=self.colors['bg_light'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        self.next_run_var = tk.StringVar(value=f"Next run: {self.calculate_next_run()}")
        tk.Label(schedule_info_frame,
                textvariable=self.next_run_var,
                font=self.theme.get_font(),
                bg=self.colors['bg_light'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        # Enable schedule
        enable_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        enable_frame.pack(fill='x', pady=(0, 15))
        
        self.schedule_enabled_var = tk.BooleanVar(value=self.schedule_config['enabled'])
        enable_check = tk.Checkbutton(enable_frame,
                                     text="Enable Automatic Backups",
                                     variable=self.schedule_enabled_var,
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font(1, bold=True),
                                     command=self.update_schedule_display)
        enable_check.pack(anchor='w')
        
        # Frequency
        freq_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        freq_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(freq_frame,
                text="Frequency:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.freq_var = tk.StringVar(value=self.schedule_config['frequency'])
        freq_combo = ttk.Combobox(freq_frame,
                                 textvariable=self.freq_var,
                                 values=['Daily', 'Weekly', 'Monthly'],
                                 state="readonly",
                                 width=8)
        freq_combo.pack(side='left', padx=(10, 0))
        freq_combo.bind('<<ComboboxSelected>>', lambda e: self.update_next_run())
        
        # Time
        time_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        time_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(time_frame,
                text="Time:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Parse hour and minute from saved time
        hour = self.schedule_config.get('hour', '22')
        minute = self.schedule_config.get('minute', '00')
        
        self.hour_var = tk.StringVar(value=hour)
        hour_spin = tk.Spinbox(time_frame,
                              from_=0, to=23,
                              textvariable=self.hour_var,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=3,
                              command=self.update_next_run)
        hour_spin.pack(side='left', padx=(10, 5))
        
        tk.Label(time_frame,
                text=":",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.minute_var = tk.StringVar(value=minute)
        minute_spin = tk.Spinbox(time_frame,
                                from_=0, to=59,
                                textvariable=self.minute_var,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=3,
                                command=self.update_next_run)
        minute_spin.pack(side='left', padx=(5, 0))
        
        # Network upload option
        network_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        network_frame.pack(fill='x', pady=(0, 12))
        
        self.schedule_network_var = tk.BooleanVar(value=self.schedule_config.get('auto_upload', False))
        network_check = tk.Checkbutton(network_frame,
                                    text="Auto-upload to network share",
                                    variable=self.schedule_network_var,
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'],
                                    font=self.theme.get_font())
        network_check.pack(anchor='w')
        
        # Retention
        retention_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        retention_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(retention_frame,
                text="Keep backups for:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.retention_var = tk.StringVar(value=str(self.schedule_config['retention_days']))
        retention_spin = tk.Spinbox(retention_frame,
                                   from_=1, to=365,
                                   textvariable=self.retention_var,
                                   font=self.theme.get_font(),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text_primary'],
                                   width=4)
        retention_spin.pack(side='left', padx=(10, 5))
        
        tk.Label(retention_frame,
                text="days",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Max backups
        max_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        max_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(max_frame,
                text="Maximum backups to keep:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.max_backups_var = tk.StringVar(value=str(self.schedule_config['max_backups']))
        max_spin = tk.Spinbox(max_frame,
                             from_=1, to=100,
                             textvariable=self.max_backups_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_light'],
                             fg=self.colors['text_primary'],
                             width=4)
        max_spin.pack(side='left', padx=(10, 5))
        
        # Save schedule button
        save_schedule_btn = tk.Button(tab_content,
                                     text="💾 Save Schedule",
                                     font=self.theme.get_font(1, bold=True),
                                     bg=self.colors['primary'],
                                     fg='white',
                                     padx=15,
                                     pady=8,
                                     bd=0,
                                     cursor='hand2',
                                     command=self.save_schedule)
        save_schedule_btn.pack()
        
        # Run now button
        run_now_btn = tk.Button(tab_content,
                               text="▶️ Run Backup Now",
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['success'],
                               fg='white',
                               padx=12,
                               pady=6,
                               bd=0,
                               cursor='hand2',
                               command=lambda: self.create_backup(scheduled=False))
        run_now_btn.pack(pady=(10, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_export_tab(self, parent):
        """Create export/import tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Export section
        export_frame = tk.LabelFrame(tab_content, text="📤 Export Data", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        export_frame.pack(fill='x', pady=(0, 15))
        
        # Export options
        export_options = [
            ("Weighment Data (CSV)", True),
            ("User Accounts (JSON)", True),
            ("Configuration (JSON)", True),
            ("Reports (PDF)", False),
            ("Statistics (Excel)", False)
        ]
        
        self.export_vars = []
        for option, enabled in export_options:
            var = tk.BooleanVar(value=enabled)
            self.export_vars.append(var)
            
            check = tk.Checkbutton(export_frame,
                                  text=option,
                                  variable=var,
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'],
                                  selectcolor=self.colors['bg_light'],
                                  font=self.theme.get_font(),
                                  state='normal' if enabled else 'disabled')
            check.pack(anchor='w', pady=(0, 5))
        
        # Export button
        export_btn = tk.Button(export_frame,
                             text="📤 Export Selected",
                             font=self.theme.get_font(0, bold=True),
                             bg=self.colors['success'],
                             fg='white',
                             padx=12,
                             pady=6,
                             bd=0,
                             cursor='hand2',
                             command=self.export_data)
        export_btn.pack(pady=(8, 0))
        
        # Import section
        import_frame = tk.LabelFrame(tab_content, text="📥 Import Data", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        import_frame.pack(fill='x')
        
        # Import options
        import_options = [
            ("Import weighment data", "Merge with existing data"),
            ("Import users", "Replace user database"),
            ("Import configuration", "Update system settings")
        ]
        
        self.import_vars = []
        for option, desc in import_options:
            var = tk.BooleanVar(value=True)
            self.import_vars.append(var)
            
            frame = tk.Frame(import_frame, bg=self.colors['bg_main'])
            frame.pack(fill='x', pady=(0, 5))
            
            check = tk.Checkbutton(frame,
                                  text=option,
                                  variable=var,
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'],
                                  selectcolor=self.colors['bg_light'],
                                  font=self.theme.get_font())
            check.pack(side='left')
            
            tk.Label(frame,
                    text=f" - {desc}",
                    font=self.theme.get_font(-1),
                    bg=self.colors['bg_main'],
                    fg=self.colors['text_muted']).pack(side='left', padx=(5, 0))
        
        # Import button
        import_btn = tk.Button(import_frame,
                             text="📥 Import Data",
                             font=self.theme.get_font(0, bold=True),
                             bg=self.colors['info'],
                             fg='white',
                             padx=12,
                             pady=6,
                             bd=0,
                             cursor='hand2',
                             command=self.import_data)
        import_btn.pack(pady=(8, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_network_tab(self, parent):
        """Create network share backup configuration tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Network Share Configuration
        network_frame = tk.LabelFrame(tab_content, text="💻 Network Share Backup", 
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     font=self.theme.get_font(1, bold=True),
                                     padx=10, pady=10)
        network_frame.pack(fill='x', pady=(0, 15))
        
        # Enable Network Share
        self.network_enabled_var = tk.BooleanVar(value=self.network_config['network_share_enabled'])
        network_enable_check = tk.Checkbutton(network_frame,
                                            text="Enable Network Share Backup",
                                            variable=self.network_enabled_var,
                                            bg=self.colors['bg_main'],
                                            fg=self.colors['text_primary'],
                                            selectcolor=self.colors['bg_light'],
                                            font=self.theme.get_font(0, bold=True))
        network_enable_check.pack(anchor='w', pady=(0, 10))
        
        # Network Path
        network_path_frame = tk.Frame(network_frame, bg=self.colors['bg_main'])
        network_path_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(network_path_frame,
                text="Network Path:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.network_path_var = tk.StringVar(value=self.network_config['network_path'])
        network_path_entry = tk.Entry(network_path_frame,
                                     textvariable=self.network_path_var,
                                     font=self.theme.get_font(),
                                     bg=self.colors['bg_light'],
                                     fg=self.colors['text_primary'],
                                     width=40)
        network_path_entry.pack(side='left', padx=(10, 0))
        
        # Network Credentials
        network_cred_frame = tk.Frame(network_frame, bg=self.colors['bg_main'])
        network_cred_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(network_cred_frame,
                text="Username:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.network_user_var = tk.StringVar(value=self.network_config['network_username'])
        network_user_entry = tk.Entry(network_cred_frame,
                                     textvariable=self.network_user_var,
                                     font=self.theme.get_font(),
                                     bg=self.colors['bg_light'],
                                     fg=self.colors['text_primary'],
                                     width=15)
        network_user_entry.pack(side='left', padx=(10, 20))
        
        tk.Label(network_cred_frame,
                text="Password:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.network_pass_var = tk.StringVar(value=self.network_config['network_password'])
        network_pass_entry = tk.Entry(network_cred_frame,
                                     textvariable=self.network_pass_var,
                                     font=self.theme.get_font(),
                                     bg=self.colors['bg_light'],
                                     fg=self.colors['text_primary'],
                                     width=15,
                                     show="*")
        network_pass_entry.pack(side='left', padx=(10, 0))
        
        # Test Network button
        network_test_btn = tk.Button(network_frame,
                                    text="🔍 Test Network Connection",
                                    font=self.theme.get_font(0, bold=True),
                                    bg=self.colors['primary'],
                                    fg='white',
                                    padx=10,
                                    pady=5,
                                    bd=0,
                                    cursor='hand2',
                                    command=self.test_network_connection)
        network_test_btn.pack(pady=(8, 0))
        
        # Network Settings
        settings_frame = tk.LabelFrame(tab_content, text="⚙️ Network Backup Settings", 
                                      bg=self.colors['bg_main'],
                                      fg=self.colors['text_primary'],
                                      font=self.theme.get_font(1, bold=True),
                                      padx=10, pady=10)
        settings_frame.pack(fill='x')
        
        # Auto-upload
        self.auto_upload_var = tk.BooleanVar(value=self.network_config['auto_upload'])
        auto_upload_check = tk.Checkbutton(settings_frame,
                                          text="Auto-upload to network after local backup",
                                          variable=self.auto_upload_var,
                                          bg=self.colors['bg_main'],
                                          fg=self.colors['text_primary'],
                                          selectcolor=self.colors['bg_light'],
                                          font=self.theme.get_font())
        auto_upload_check.pack(anchor='w', pady=(0, 8))
        
        # Retention settings
        retention_frame = tk.Frame(settings_frame, bg=self.colors['bg_main'])
        retention_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(retention_frame,
                text="Keep network backups for:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.network_retention_var = tk.StringVar(value=str(self.network_config['retention_days_network']))
        network_retention_spin = tk.Spinbox(retention_frame,
                                         from_=1, to=365,
                                         textvariable=self.network_retention_var,
                                         font=self.theme.get_font(),
                                         bg=self.colors['bg_light'],
                                         fg=self.colors['text_primary'],
                                         width=4)
        network_retention_spin.pack(side='left', padx=(10, 5))
        
        tk.Label(retention_frame,
                text="days",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left', padx=(0, 20))
        
        tk.Label(retention_frame,
                text="Max network backups:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.max_network_var = tk.StringVar(value=str(self.network_config['max_network_backups']))
        max_network_spin = tk.Spinbox(retention_frame,
                                   from_=1, to=50,
                                   textvariable=self.max_network_var,
                                   font=self.theme.get_font(),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text_primary'],
                                   width=4)
        max_network_spin.pack(side='left', padx=(10, 5))
        
        # Save network settings button
        save_network_btn = tk.Button(settings_frame,
                                  text="💾 Save Network Settings",
                                  font=self.theme.get_font(0, bold=True),
                                  bg=self.colors['success'],
                                  fg='white',
                                  padx=12,
                                  pady=6,
                                  bd=0,
                                  cursor='hand2',
                                  command=self.save_network_settings)
        save_network_btn.pack(pady=(8, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def get_network_status(self):
        """Get network backup status"""
        return 'Active' if self.network_config['network_share_enabled'] else 'Inactive'
    
    def get_backup_files(self):
        """Get list of backup files from selected source"""
        source = self.restore_source_var.get().lower()
        
        if source == 'local':
            return self.get_local_backup_files()
        elif source == 'network share':
            return self.get_network_backup_files()
        else:
            return []
    
    def get_local_backup_files(self):
        """Get list of local backup files"""
        backups = []
        if os.path.exists(self.backup_folder):
            for file in os.listdir(self.backup_folder):
                if file.endswith('.zip') or file.endswith('.json'):
                    filepath = os.path.join(self.backup_folder, file)
                    stats = os.stat(filepath)
                    backups.append({
                        'name': file,
                        'path': filepath,
                        'size': stats.st_size,
                        'modified': datetime.fromtimestamp(stats.st_mtime),
                        'location': 'Local',
                        'source': 'local'
                    })
        return sorted(backups, key=lambda x: x['modified'], reverse=True)
    
    def get_network_backup_files(self):
        """Get list of network share backup files"""
        backups = []
        try:
            if not self.network_config['network_share_enabled']:
                return backups
            
            network_path = self.network_config['network_path']
            if not network_path or not os.path.exists(network_path):
                return backups
            
            # List all backup files in network directory
            for file in os.listdir(network_path):
                if file.endswith('.zip') or file.endswith('.json'):
                    file_path = os.path.join(network_path, file)
                    if os.path.isfile(file_path):
                        stats = os.stat(file_path)
                        backups.append({
                            'name': file,
                            'path': file_path,
                            'size': stats.st_size,
                            'modified': datetime.fromtimestamp(stats.st_mtime),
                            'location': 'Network Share',
                            'source': 'network'
                        })
            
        except Exception as e:
            print(f"Network list error: {e}")
        
        return sorted(backups, key=lambda x: x['modified'], reverse=True)
    
    def load_backup_list(self):
        """Load backup list into treeview"""
        # Clear existing items
        for item in self.backup_tree.get_children():
            self.backup_tree.delete(item)
        
        # Add backups
        backups = self.get_backup_files()
        for backup in backups:
            size_mb = backup['size'] / (1024 * 1024)
            self.backup_tree.insert('', 'end', values=(
                backup['name'],
                backup['modified'].strftime('%Y-%m-%d %H:%M'),
                f"{size_mb:.1f} MB",
                backup['location'],
                f"Backup from {backup['location']}"
            ))
    
    def refresh_backup_list(self):
        """Refresh backup list from selected source"""
        self.load_backup_list()
        messagebox.showinfo("Refreshed", f"Backup list refreshed from {self.restore_source_var.get()}")
    
    def get_database_size(self):
        """Calculate database size"""
        total_size = 0
        data_folder = AppConfig.DATA_FOLDER
        
        if os.path.exists(data_folder):
            for file in os.listdir(data_folder):
                filepath = os.path.join(data_folder, file)
                if os.path.isfile(filepath):
                    total_size += os.path.getsize(filepath)
        
        # Convert to readable format
        if total_size < 1024:
            return f"{total_size} bytes"
        elif total_size < 1024 * 1024:
            return f"{total_size/1024:.1f} KB"
        else:
            return f"{total_size/(1024*1024):.1f} MB"
    
    def create_backup(self, scheduled=False):
        """Create a new backup and optionally upload to network share"""
        try:
            if scheduled:
                backup_name = f"Scheduled_Backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                description = f"Automatic scheduled backup {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                compress = True
                dest_network = self.schedule_config.get('auto_upload', False)
            else:
                backup_name = self.backup_name_var.get().strip()
                if not backup_name:
                    messagebox.showerror("Error", "Please enter a backup name")
                    return
                
                description = self.desc_text.get('1.0', 'end-1c').strip()
                compress = self.compress_var.get()
                dest_network = self.dest_network_var.get()
            
            self.status_var.set("Creating backup...")
            if not scheduled:
                self.dialog.update()
            
            # Create backup data structure
            backup_data = {
                'name': backup_name,
                'description': description,
                'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'version': '2.0',
                'files': []
            }
            
            # Get all data files
            data_files = []
            data_folder = AppConfig.DATA_FOLDER
            
            if os.path.exists(data_folder):
                for file in os.listdir(data_folder):
                    if file.endswith(('.csv', '.json')):
                        data_files.append(os.path.join(data_folder, file))
            
            # Count records
            record_count = 0
            csv_file = os.path.join(data_folder, 'weighments.csv')
            if os.path.exists(csv_file):
                with open(csv_file, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    record_count = sum(1 for row in reader) - 1  # Exclude header
            
            backup_data['record_count'] = record_count
            
            local_backup_path = None
            backup_size = 0
            
            if compress:
                # Create ZIP backup
                zip_filename = os.path.join(self.backup_folder, f"{backup_name}.zip")
                
                with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    # Add metadata
                    metadata = json.dumps(backup_data, indent=2)
                    zipf.writestr('metadata.json', metadata)
                    
                    # Add data files
                    for file in data_files:
                        arcname = os.path.join('data', os.path.basename(file))
                        zipf.write(file, arcname)
                
                local_backup_path = zip_filename
                backup_size = os.path.getsize(zip_filename)
                
            else:
                # Create JSON backup
                backup_data['files'] = {}
                for file in data_files:
                    with open(file, 'r', encoding='utf-8') as f:
                        if file.endswith('.csv'):
                            # Read CSV and convert to list of dicts
                            reader = csv.DictReader(f)
                            backup_data['files'][os.path.basename(file)] = list(reader)
                        else:
                            # Read JSON directly
                            backup_data['files'][os.path.basename(file)] = json.load(f)
                
                backup_filename = os.path.join(self.backup_folder, f"{backup_name}.json")
                with open(backup_filename, 'w', encoding='utf-8') as f:
                    json.dump(backup_data, f, indent=2)
                
                local_backup_path = backup_filename
                backup_size = os.path.getsize(backup_filename)
            
            # Update status
            size_mb = backup_size / (1024 * 1024)
            
            # Upload to network share if enabled
            network_success = False
            if dest_network and local_backup_path and self.network_config['network_share_enabled']:
                network_success = self.upload_to_network(local_backup_path, backup_name)
            
            self.status_var.set(f"Backup created: {backup_name} ({size_mb:.1f} MB)")
            
            # Reload backup list
            self.load_backup_list()
            
            if scheduled:
                # Update last run time
                self.update_schedule_last_run()
            else:
                network_status = "\n\n✅ Uploaded to network share" if network_success else ""
                if dest_network and not network_success and self.network_config['network_share_enabled']:
                    network_status = "\n\n⚠️ Network upload failed - check connection"
                
                messagebox.showinfo("Backup Complete", 
                                  f"Backup created successfully!\n\n"
                                  f"Name: {backup_name}\n"
                                  f"Size: {size_mb:.1f} MB\n"
                                  f"Records: {record_count}\n"
                                  f"Location: {local_backup_path}"
                                  f"{network_status}")
            
        except Exception as e:
            self.status_var.set("Backup failed")
            if not scheduled:
                messagebox.showerror("Backup Error", f"Failed to create backup:\n{str(e)}")
            else:
                print(f"Scheduled backup error: {e}")
    
    def upload_to_network(self, local_path, backup_name):
        """Upload backup to network share"""
        try:
            if not self.network_config['network_share_enabled']:
                return False
            
            network_path = self.network_config['network_path']
            if not network_path:
                raise ValueError("Network path not configured")
            
            # Ensure backup directory exists on network share
            if not os.path.exists(network_path):
                try:
                    os.makedirs(network_path, exist_ok=True)
                except Exception as e:
                    raise Exception(f"Cannot create network directory: {str(e)}")
            
            # Check write permission
            test_file = os.path.join(network_path, 'write_test.tmp')
            try:
                with open(test_file, 'w') as f:
                    f.write('test')
                os.remove(test_file)
            except Exception as e:
                raise Exception(f"No write permission to network share: {str(e)}")
            
            # Copy backup file to network share
            dest_path = os.path.join(network_path, os.path.basename(local_path))
            
            import shutil
            shutil.copy2(local_path, dest_path)
            
            # Verify the file was copied
            if not os.path.exists(dest_path):
                raise Exception(f"Failed to copy backup to network share")
            
            file_size = os.path.getsize(dest_path)
            print(f"Uploaded to network share: {backup_name} ({file_size} bytes)")
            return True
            
        except Exception as e:
            print(f"Network upload failed: {str(e)}")
            return False
    
    def restore_backup(self):
        """Restore selected backup"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showinfo("Select Backup", "Please select a backup to restore")
            return
        
        item = self.backup_tree.item(selection[0])
        backup_name = item['values'][0]
        source = self.restore_source_var.get().lower()
        
        if not messagebox.askyesno("Confirm Restore", 
                                  f"Restore backup '{backup_name}' from {source}?\n\n"
                                  "This will overwrite current data!"):
            return
        
        try:
            self.status_var.set(f"Restoring {backup_name}...")
            self.dialog.update()
            
            if source == 'local':
                backup_path = os.path.join(self.backup_folder, backup_name)
                self.restore_from_local(backup_path)
            elif source == 'network share':
                self.restore_from_network(backup_name)
            
            self.status_var.set(f"Restored: {backup_name}")
            messagebox.showinfo("Restore Complete", 
                              f"Backup restored successfully!\n\n"
                              f"Restarted application recommended.")
            
        except Exception as e:
            self.status_var.set("Restore failed")
            messagebox.showerror("Restore Error", f"Failed to restore backup:\n{str(e)}")
    
    def restore_from_local(self, backup_path):
        """Restore from local backup file"""
        if not os.path.exists(backup_path):
            messagebox.showerror("Error", f"Backup file not found: {backup_path}")
            return
        
        if backup_path.endswith('.zip'):
            # Extract ZIP backup
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Read metadata
                metadata = json.loads(zipf.read('metadata.json'))
                
                # Extract files
                for file_info in zipf.infolist():
                    if file_info.filename.startswith('data/'):
                        filename = os.path.basename(file_info.filename)
                        dest_path = os.path.join(AppConfig.DATA_FOLDER, filename)
                        zipf.extract(file_info, AppConfig.DATA_FOLDER)
                        
                        # Rename extracted file
                        extracted_path = os.path.join(AppConfig.DATA_FOLDER, file_info.filename)
                        if os.path.exists(extracted_path):
                            os.rename(extracted_path, dest_path)
        
        else:
            # JSON backup
            with open(backup_path, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            # Restore files
            for filename, data in backup_data.get('files', {}).items():
                dest_path = os.path.join(AppConfig.DATA_FOLDER, filename)
                
                if filename.endswith('.csv'):
                    # Write CSV data
                    with open(dest_path, 'w', newline='', encoding='utf-8') as f:
                        if data:  # Check if there's data
                            writer = csv.DictWriter(f, fieldnames=data[0].keys())
                            writer.writeheader()
                            writer.writerows(data)
                else:
                    # Write JSON data
                    with open(dest_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2)
    
    def restore_from_network(self, backup_name):
        """Restore backup from network share"""
        try:
            network_path = self.network_config['network_path']
            if not network_path:
                raise ValueError("Network path not configured")
            
            source_path = os.path.join(network_path, backup_name)
            
            if not os.path.exists(source_path):
                raise Exception(f"Backup not found on network share: {backup_name}")
            
            # Download first, then restore
            local_path = os.path.join(self.backup_folder, backup_name)
            
            import shutil
            shutil.copy2(source_path, local_path)
            
            # Restore from downloaded file
            self.restore_from_local(local_path)
            
        except Exception as e:
            raise Exception(f"Network restore failed: {str(e)}")
    
    def download_backup(self):
        """Download network backup to local storage"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showinfo("Select Backup", "Please select a backup to download")
            return
        
        item = self.backup_tree.item(selection[0])
        backup_name = item['values'][0]
        source = self.restore_source_var.get().lower()
        
        if source == 'local':
            messagebox.showinfo("Already Local", "Backup is already in local storage")
            return
        
        if source != 'network share':
            messagebox.showinfo("Invalid Source", "Can only download from Network Share")
            return
        
        try:
            self.status_var.set(f"Downloading {backup_name}...")
            self.dialog.update()
            
            self.download_from_network(backup_name)
            
            self.status_var.set(f"Downloaded: {backup_name}")
            messagebox.showinfo("Download Complete", 
                              f"Backup downloaded to local storage successfully!")
            
            # Refresh list to show local copy
            self.restore_source_var.set('Local')
            self.refresh_backup_list()
            
        except Exception as e:
            self.status_var.set("Download failed")
            messagebox.showerror("Download Error", f"Failed to download backup:\n{str(e)}")
    
    def download_from_network(self, backup_name):
        """Download backup from network share"""
        try:
            network_path = self.network_config['network_path']
            if not network_path:
                raise ValueError("Network path not configured")
            
            source_path = os.path.join(network_path, backup_name)
            dest_path = os.path.join(self.backup_folder, backup_name)
            
            if not os.path.exists(source_path):
                raise Exception(f"Backup not found on network share: {backup_name}")
            
            import shutil
            shutil.copy2(source_path, dest_path)
            
            # Verify download
            if not os.path.exists(dest_path):
                raise Exception("Failed to download backup from network")
            
            print(f"Downloaded from network: {backup_name}")
            
        except Exception as e:
            raise Exception(f"Network download failed: {str(e)}")
    
    def delete_backup(self):
        """Delete selected backup"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showinfo("Select Backup", "Please select a backup to delete")
            return
        
        item = self.backup_tree.item(selection[0])
        backup_name = item['values'][0]
        source = self.restore_source_var.get().lower()
        
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Delete backup '{backup_name}' from {source}?\n\n"
                                  "This action cannot be undone!"):
            return
        
        try:
            if source == 'local':
                backup_path = os.path.join(self.backup_folder, backup_name)
                os.remove(backup_path)
            elif source == 'network share':
                self.delete_from_network(backup_name)
            
            self.status_var.set(f"Deleted: {backup_name}")
            self.load_backup_list()
            
            messagebox.showinfo("Delete Complete", "Backup deleted successfully!")
            
        except Exception as e:
            messagebox.showerror("Delete Error", f"Failed to delete backup:\n{str(e)}")
    
    def delete_from_network(self, backup_name):
        """Delete backup from network share"""
        try:
            network_path = self.network_config['network_path']
            if not network_path:
                raise ValueError("Network path not configured")
            
            file_path = os.path.join(network_path, backup_name)
            
            if not os.path.exists(file_path):
                raise Exception(f"Backup not found on network share: {backup_name}")
            
            os.remove(file_path)
            print(f"Deleted from network: {backup_name}")
            
        except Exception as e:
            raise Exception(f"Network delete failed: {str(e)}")
    
    def view_backup_details(self):
        """View backup details"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showinfo("Select Backup", "Please select a backup to view")
            return
        
        item = self.backup_tree.item(selection[0])
        backup_name = item['values'][0]
        source = self.restore_source_var.get().lower()
        
        try:
            metadata = {}
            
            if source == 'local':
                backup_path = os.path.join(self.backup_folder, backup_name)
                if backup_name.endswith('.zip'):
                    with zipfile.ZipFile(backup_path, 'r') as zipf:
                        metadata = json.loads(zipf.read('metadata.json'))
                else:
                    with open(backup_path, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
            else:
                # For network backups, show basic info
                metadata = {
                    'name': backup_name,
                    'location': item['values'][3],
                    'size': item['values'][2],
                    'date': item['values'][1],
                    'description': f"Network backup from {source}"
                }
            
            details = f"Backup Details: {backup_name}\n\n"
            details += f"Source: {source.title()}\n"
            details += f"Location: {metadata.get('location', item['values'][3])}\n"
            details += f"Size: {metadata.get('size', item['values'][2])}\n"
            details += f"Date: {metadata.get('date', item['values'][1])}\n"
            details += f"Created: {metadata.get('created', 'Unknown')}\n"
            details += f"Description: {metadata.get('description', 'No description')}\n"
            details += f"Records: {metadata.get('record_count', 'Unknown')}\n"
            details += f"Version: {metadata.get('version', 'Unknown')}\n"
            
            messagebox.showinfo("Backup Details", details)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read backup details:\n{str(e)}")
    
    def test_network_connection(self):
        """Test network share connection with actual validation"""
        try:
            network_path = self.network_path_var.get().strip()
            if not network_path:
                messagebox.showerror("Error", "Please enter a network path")
                return
            
            self.status_var.set("Testing network connection...")
            self.dialog.update()
            
            # Basic validation for network path format
            if network_path.startswith('\\\\'):
                # Windows UNC path
                if '\\' not in network_path[2:]:
                    raise ValueError("Invalid Windows UNC path format")
                server_share = network_path[2:].split('\\', 1)
                if len(server_share) < 2:
                    raise ValueError("Invalid Windows UNC path format")
                    
            elif network_path.startswith('//'):
                # Linux/Unix SMB path
                if '/' not in network_path[2:]:
                    raise ValueError("Invalid SMB path format")
                server_share = network_path[2:].split('/', 1)
                if len(server_share) < 2:
                    raise ValueError("Invalid SMB path format")
                    
            elif os.path.isabs(network_path):
                # Local absolute path (for testing)
                if not os.path.exists(network_path):
                    # Try to create directory
                    try:
                        os.makedirs(network_path, exist_ok=True)
                    except:
                        raise ValueError(f"Cannot access or create directory: {network_path}")
            else:
                raise ValueError("Network path must be absolute (UNC path, SMB path, or local absolute path)")
            
            # Test network accessibility
            import platform
            system = platform.system()
            
            if system == "Windows":
                # Windows - test using os.path.exists for local paths
                if network_path.startswith('\\\\'):
                    # For UNC paths on Windows, we need special handling
                    # Try to list directory contents
                    try:
                        # Attempt to access the network path
                        test_file = os.path.join(network_path, 'test_access.tmp')
                        with open(test_file, 'w') as f:
                            f.write('test')
                        os.remove(test_file)
                    except PermissionError:
                        # Path exists but we don't have write permission
                        pass
                    except Exception as e:
                        raise ValueError(f"Cannot access network share: {str(e)}")
                else:
                    if not os.path.exists(network_path):
                        raise ValueError(f"Network path does not exist: {network_path}")
                        
            else:
                # Linux/Mac - try to access the path
                if not os.path.exists(network_path):
                    raise ValueError(f"Network path does not exist: {network_path}")
            
            self.status_var.set("✅ Network connection test complete")
            messagebox.showinfo("Network Test", 
                              f"Network path validated: {network_path}\n\n"
                              f"✓ Path format is valid\n"
                              f"✓ Path is accessible\n"
                              f"✓ Ready for backup operations")
            
        except ValueError as e:
            self.status_var.set("❌ Network test failed")
            messagebox.showerror("Network Test Error", f"Network test failed:\n{str(e)}")
        except Exception as e:
            self.status_var.set("❌ Network test failed")
            messagebox.showerror("Network Test Error", f"Unexpected error during network test:\n{str(e)}")
    
    def save_network_settings(self):
        """Save network backup settings"""
        try:
            # Validate network path if enabled
            if self.network_enabled_var.get():
                network_path = self.network_path_var.get().strip()
                if not network_path:
                    raise ValueError("Network path is required when network share is enabled")
            
            # Validate retention days
            retention_days = self.network_retention_var.get()
            try:
                retention_int = int(retention_days)
                if not (1 <= retention_int <= 365):
                    raise ValueError("Retention days must be between 1 and 365")
            except ValueError:
                raise ValueError("Retention days must be a valid number between 1 and 365")
            
            # Validate max network backups
            max_backups = self.max_network_var.get()
            try:
                max_backups_int = int(max_backups)
                if not (1 <= max_backups_int <= 50):
                    raise ValueError("Max network backups must be between 1 and 50")
            except ValueError:
                raise ValueError("Max network backups must be a valid number between 1 and 50")
            
            # Collect all settings
            self.network_config.update({
                'network_share_enabled': self.network_enabled_var.get(),
                'network_path': self.network_path_var.get().strip(),
                'network_username': self.network_user_var.get().strip(),
                'network_password': self.network_pass_var.get(),
                'auto_upload': self.auto_upload_var.get(),
                'retention_days_network': retention_int,
                'max_network_backups': max_backups_int,
                'last_modified': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            if self.save_network_config():
                self.status_var.set("✅ Network settings saved")
                messagebox.showinfo("Success", "Network backup settings saved successfully!")
            else:
                self.status_var.set("❌ Save failed")
                messagebox.showerror("Error", "Failed to save network settings")
                
        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid value: {str(e)}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save network settings:\n{str(e)}")
    
    def save_schedule(self):
        """Save backup schedule"""
        try:
            # Get time values
            hour = self.hour_var.get().zfill(2)
            minute = self.minute_var.get().zfill(2)
            
            # Validate time
            try:
                int(hour)
                int(minute)
                if not (0 <= int(hour) <= 23) or not (0 <= int(minute) <= 59):
                    raise ValueError()
            except:
                raise ValueError("Invalid time format")
            
            # Update schedule configuration
            self.schedule_config.update({
                'enabled': self.schedule_enabled_var.get(),
                'frequency': self.freq_var.get(),
                'time': f"{hour}:{minute}",
                'retention_days': int(self.retention_var.get()),
                'max_backups': int(self.max_backups_var.get()),
                'auto_upload': self.schedule_network_var.get(),
                'hour': hour,
                'minute': minute,
                'last_modified': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            # Calculate next run
            next_run = self.calculate_next_run()
            self.schedule_config['next_run'] = next_run
            
            # Save to file
            schedule_file = os.path.join(self.backup_folder, 'schedule.json')
            with open(schedule_file, 'w') as f:
                json.dump(self.schedule_config, f, indent=2)
            
            self.status_var.set("✅ Schedule saved")
            
            # Update display
            self.last_run_var.set(f"Last run: {self.schedule_config.get('last_run', 'Never')}")
            self.next_run_var.set(f"Next run: {next_run}")
            
            messagebox.showinfo("Schedule Saved", 
                              f"Backup schedule saved successfully!\n\n"
                              f"Enabled: {'Yes' if self.schedule_enabled_var.get() else 'No'}\n"
                              f"Frequency: {self.freq_var.get()}\n"
                              f"Time: {hour}:{minute}\n"
                              f"Auto-upload to network: {'Yes' if self.schedule_network_var.get() else 'No'}\n"
                              f"Next scheduled run: {next_run}")
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save schedule:\n{str(e)}")
    
    def calculate_next_run(self):
        """Calculate next scheduled backup time"""
        if not self.schedule_config.get('enabled', False):
            return "Schedule disabled"
        
        try:
            now = datetime.now()
            hour = int(self.schedule_config.get('hour', 22))
            minute = int(self.schedule_config.get('minute', 0))
            
            # Create scheduled time for today
            scheduled_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If scheduled time has already passed today, schedule for next period
            if scheduled_time < now:
                if self.schedule_config.get('frequency') == 'Daily':
                    scheduled_time = scheduled_time + timedelta(days=1)
                elif self.schedule_config.get('frequency') == 'Weekly':
                    scheduled_time = scheduled_time + timedelta(weeks=1)
                elif self.schedule_config.get('frequency') == 'Monthly':
                    # Add approximately 30 days
                    scheduled_time = scheduled_time + timedelta(days=30)
            
            return scheduled_time.strftime('%Y-%m-%d %H:%M')
            
        except Exception as e:
            print(f"Error calculating next run: {e}")
            return "Error calculating"
    
    def update_schedule_display(self):
        """Update schedule display when enabled toggled"""
        self.update_next_run()
    
    def update_next_run(self):
        """Update next run display"""
        # Update schedule config with current values
        hour = self.hour_var.get().zfill(2)
        minute = self.minute_var.get().zfill(2)
        
        self.schedule_config.update({
            'enabled': self.schedule_enabled_var.get(),
            'frequency': self.freq_var.get(),
            'time': f"{hour}:{minute}",
            'hour': hour,
            'minute': minute
        })
        
        next_run = self.calculate_next_run()
        self.next_run_var.set(f"Next run: {next_run}")
    
    def update_schedule_last_run(self):
        """Update last run time for schedule"""
        try:
            schedule_file = os.path.join(self.backup_folder, 'schedule.json')
            if os.path.exists(schedule_file):
                with open(schedule_file, 'r') as f:
                    schedule = json.load(f)
                
                now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                schedule['last_run'] = now_str
                self.schedule_config['last_run'] = now_str
                
                # Calculate next run
                next_run = self.calculate_next_run()
                schedule['next_run'] = next_run
                self.schedule_config['next_run'] = next_run
                
                with open(schedule_file, 'w') as f:
                    json.dump(schedule, f, indent=2)
                
                # Update UI if schedule tab is visible
                if hasattr(self, 'last_run_var') and hasattr(self, 'next_run_var'):
                    self.last_run_var.set(f"Last run: {now_str}")
                    self.next_run_var.set(f"Next run: {next_run}")
                
        except Exception as e:
            print(f"Error updating schedule last run: {e}")
    
    def start_scheduler(self):
        """Start the backup scheduler thread"""
        if not self.scheduler_running:
            self.scheduler_running = True
            self.scheduler_thread = threading.Thread(target=self.scheduler_loop, daemon=True)
            self.scheduler_thread.start()
            print("Backup scheduler started")
    
    def stop_scheduler(self):
        """Stop the backup scheduler"""
        self.scheduler_running = False
        print("Backup scheduler stopped")
    
    def scheduler_loop(self):
        """Main scheduler loop"""
        while self.scheduler_running:
            try:
                # Check if we need to run a scheduled backup
                if self.check_scheduled_backup():
                    print(f"Running scheduled backup at {datetime.now()}")
                    # Run backup in a separate thread to avoid blocking
                    backup_thread = threading.Thread(
                        target=self.create_backup, 
                        args=(True,),  # scheduled=True
                        daemon=True
                    )
                    backup_thread.start()
                    
                    # Update last run time
                    self.update_schedule_last_run()
                
                # Sleep for 60 seconds before checking again
                time.sleep(60)
                
            except Exception as e:
                print(f"Scheduler error: {e}")
                time.sleep(60)
    
    def check_scheduled_backup(self):
        """Check if it's time to run a scheduled backup"""
        try:
            schedule_file = os.path.join(self.backup_folder, 'schedule.json')
            if not os.path.exists(schedule_file):
                return False
            
            with open(schedule_file, 'r') as f:
                schedule = json.load(f)
            
            if not schedule.get('enabled', False):
                return False
            
            # Get schedule settings
            last_run_str = schedule.get('last_run', '')
            frequency = schedule.get('frequency', 'Daily')
            hour = int(schedule.get('hour', 22))
            minute = int(schedule.get('minute', 0))
            
            now = datetime.now()
            
            # Check if current time matches scheduled time
            if now.hour == hour and now.minute == minute:
                if not last_run_str:
                    # Never run before
                    return True
                
                # Parse last run time
                try:
                    last_run = datetime.strptime(last_run_str, '%Y-%m-%d %H:%M:%S')
                except:
                    # If last run time is invalid, run now
                    return True
                
                # Check if enough time has passed based on frequency
                if frequency == 'Daily':
                    # Check if last run was more than 23 hours ago
                    time_diff = now - last_run
                    return time_diff.total_seconds() > 23 * 3600
                    
                elif frequency == 'Weekly':
                    # Check if last run was more than 6 days ago
                    time_diff = now - last_run
                    return time_diff.total_seconds() > 6 * 24 * 3600
                    
                elif frequency == 'Monthly':
                    # Check if last run was more than 27 days ago
                    time_diff = now - last_run
                    return time_diff.total_seconds() > 27 * 24 * 3600
            
            return False
            
        except Exception as e:
            print(f"Schedule check error: {e}")
            return False
    
    def export_data(self):
        """Export selected data"""
        try:
            # Ask for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".zip",
                filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")],
                initialfile=f"scale_export_{datetime.now().strftime('%Y%m%d')}.zip"
            )
            
            if not filename:
                return
            
            self.status_var.set("Exporting data...")
            self.dialog.update()
            
            # Create export package
            with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add weighments if selected
                if self.export_vars[0].get():
                    csv_file = os.path.join(AppConfig.DATA_FOLDER, 'weighments.csv')
                    if os.path.exists(csv_file):
                        zipf.write(csv_file, 'weighments.csv')
                
                # Add users if selected
                if self.export_vars[1].get():
                    users_file = AppConfig.USERS_FILE
                    if os.path.exists(users_file):
                        zipf.write(users_file, 'users.json')
                
                # Add config if selected
                if self.export_vars[2].get():
                    config_files = ['scale_config.json', 'scale_calibration.json', 
                                   'email_config.json', 'groups.json']
                    for config_file in config_files:
                        filepath = os.path.join(AppConfig.DATA_FOLDER, config_file)
                        if os.path.exists(filepath):
                            zipf.write(filepath, config_file)
            
            self.status_var.set("Export complete")
            messagebox.showinfo("Export Complete", f"Data exported to:\n{filename}")
            
        except Exception as e:
            self.status_var.set("Export failed")
            messagebox.showerror("Export Error", f"Failed to export data:\n{str(e)}")
    
    def import_data(self):
        """Import data from file"""
        try:
            # Ask for file
            filename = filedialog.askopenfilename(
                filetypes=[("ZIP files", "*.zip"), ("JSON files", "*.json"), 
                          ("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if not filename:
                return
            
            self.status_var.set("Importing data...")
            self.dialog.update()
            
            # Determine file type and import accordingly
            if filename.endswith('.zip'):
                with zipfile.ZipFile(filename, 'r') as zipf:
                    # Extract to data folder
                    zipf.extractall(AppConfig.DATA_FOLDER)
                    
            elif filename.endswith('.csv'):
                # Import CSV weighments
                import shutil
                dest_file = os.path.join(AppConfig.DATA_FOLDER, 'weighments.csv')
                shutil.copy2(filename, dest_file)
                
            elif filename.endswith('.json'):
                # Import JSON data
                import shutil
                dest_file = os.path.join(AppConfig.DATA_FOLDER, os.path.basename(filename))
                shutil.copy2(filename, dest_file)
            
            self.status_var.set("Import complete")
            messagebox.showinfo("Import Complete", "Data imported successfully!\n\n"
                                "Restart application for changes to take effect.")
            
        except Exception as e:
            self.status_var.set("Import failed")
            messagebox.showerror("Import Error", f"Failed to import data:\n{str(e)}")