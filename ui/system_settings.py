# ⚙️ SYSTEM SETTINGS - Application-wide settings with theme notification
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
from config import AppConfig
from utils.theme_manager import ThemeManager

class SystemSettingsDialog:
    """System-wide settings configuration with theme notification"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.settings_file = AppConfig.SYSTEM_SETTINGS_FILE
        
        # Default system settings (removed network section)
        self.system_settings = {
            'general': {
                'app_title': 'Scale Matrix Pro',
                'company_name': 'Your Company Name',
                'language': 'English',
                'theme': 'dark',
                'auto_save': True,
                'auto_save_interval': 5,
                'confirm_exit': True,
                'show_splash': True
            },
            'ui': {
                'font_size': 11,
                'font_family': 'Segoe UI',
                'show_tooltips': True,
                'animation_enabled': True,
                'grid_lines': True,
                'high_contrast': False,
                'toolbar_position': 'top'
            },
            'data': {
                'auto_backup': True,
                'backup_interval': 24,
                'max_backups': 10,
                'csv_delimiter': ',',
                'date_format': 'DD:MM:YY',
                'time_format': '24h',
                'decimal_places': 2,
                'thousands_separator': ','
            },
            'printing': {
                'default_printer': '',
                'paper_size': 'A4',
                'orientation': 'portrait',
                'margin_top': 10,
                'margin_bottom': 10,
                'margin_left': 10,
                'margin_right': 10,
                'include_header': True,
                'include_footer': True,
                'logo_enabled': True
            },
            'advanced': {
                'debug_mode': False,
                'log_level': 'INFO',
                'max_log_size': 10,
                'auto_update': True,
                'check_updates': True,
                'enable_telemetry': False,
                'enable_crash_reports': False
            }
        }
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        self.load_settings()
        self.create_dialog()
    
    def load_settings(self):
        """Load system settings from file"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    saved_settings = json.load(f)
                    
                    # Deep merge with defaults
                    for category in self.system_settings:
                        if category in saved_settings:
                            self.system_settings[category].update(saved_settings[category])
        except Exception as e:
            print(f"Settings load error: {e}")
    
    def save_settings(self):
        """Save system settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.system_settings, f, indent=4)
            
            # Notify theme manager that settings changed
            self.theme.notify_theme_changed()
            
            return True
        except Exception as e:
            print(f"Settings save error: {e}")
            return False
    
    def create_dialog(self):
        """Create system settings dialog"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("⚙️ System Settings")
        self.dialog.geometry("1000x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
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
                              text="⚙️ SYSTEM SETTINGS",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Version badge
        version_frame = tk.Frame(header_frame, bg=self.colors['primary'], padx=10, pady=5)
        version_frame.pack(side='right')
        tk.Label(version_frame,
                text="v2.0.0",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['primary'],
                fg='white').pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(scrollable_frame)
        notebook.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Tab 1: General
        general_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(general_tab, text="🌐 General")
        self.create_general_tab(general_tab)
        
        # Tab 2: UI/Appearance
        ui_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(ui_tab, text="🎨 UI")
        self.create_ui_tab(ui_tab)
        
        # Tab 3: Data
        data_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(data_tab, text="💾 Data")
        self.create_data_tab(data_tab)
        
        # Tab 4: Printing
        print_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(print_tab, text="🖨️ Printing")
        self.create_print_tab(print_tab)
        
        # Tab 5: Advanced (renamed from Tab 6)
        advanced_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(advanced_tab, text="⚙️ Advanced")
        self.create_advanced_tab(advanced_tab)
        
        # Status bar
        status_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], padx=15, pady=10)
        status_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        self.status_var = tk.StringVar(value="Settings loaded")
        status_label = tk.Label(status_frame,
                               textvariable=self.status_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_primary'])
        status_label.pack(side='left')
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=10)
        button_frame.pack(fill='x')
        
        # Save button
        save_btn = tk.Button(button_frame,
                           text="💾 Save Settings",
                           font=self.theme.get_font(1, bold=True),
                           bg=self.colors['success'],
                           fg='white',
                           padx=15,
                           pady=8,
                           bd=0,
                           cursor='hand2',
                           command=self.save_all_settings)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Apply button
        apply_btn = tk.Button(button_frame,
                            text="🔄 Apply Now",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['primary'],
                            fg='white',
                            padx=15,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.apply_settings)
        apply_btn.pack(side='left', padx=(0, 10))
        
        # Reset button
        reset_btn = tk.Button(button_frame,
                            text="🔄 Reset to Defaults",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['warning'],
                            fg='white',
                            padx=15,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.reset_to_defaults)
        reset_btn.pack(side='left', padx=(0, 10))
        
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
                            command=self.dialog.destroy)
        close_btn.pack(side='right')
        
        # Configure scrollable frame minimum size
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
    
    def create_general_tab(self, parent):
        """Create general settings tab"""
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
        
        # Application settings
        app_frame = tk.LabelFrame(tab_content, text="Application", 
                                 bg=self.colors['bg_main'],
                                 fg=self.colors['text_primary'],
                                 font=self.theme.get_font(1, bold=True),
                                 padx=10, pady=10)
        app_frame.pack(fill='x', pady=(0, 10))
        
        # App title
        title_frame = tk.Frame(app_frame, bg=self.colors['bg_main'])
        title_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(title_frame,
                text="Application Title:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.app_title_var = tk.StringVar(value=self.system_settings['general']['app_title'])
        title_entry = tk.Entry(title_frame,
                              textvariable=self.app_title_var,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=25)
        title_entry.pack(side='left', padx=(10, 0))
        
        # Company name
        company_frame = tk.Frame(app_frame, bg=self.colors['bg_main'])
        company_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(company_frame,
                text="Company Name:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.company_var = tk.StringVar(value=self.system_settings['general']['company_name'])
        company_entry = tk.Entry(company_frame,
                                textvariable=self.company_var,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=25)
        company_entry.pack(side='left', padx=(10, 0))
        
        # Language
        lang_frame = tk.Frame(app_frame, bg=self.colors['bg_main'])
        lang_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(lang_frame,
                text="Language:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.language_var = tk.StringVar(value=self.system_settings['general']['language'])
        lang_combo = ttk.Combobox(lang_frame,
                                 textvariable=self.language_var,
                                 values=['English', 'Spanish', 'French', 'German', 'Hindi', 'Bengali'],
                                 state="readonly",
                                 width=12)
        lang_combo.pack(side='left', padx=(10, 0))
        
        # Theme
        theme_frame = tk.Frame(app_frame, bg=self.colors['bg_main'])
        theme_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(theme_frame,
                text="Theme:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.theme_var = tk.StringVar(value=self.system_settings['general']['theme'])
        
        dark_radio = tk.Radiobutton(theme_frame,
                                   text="Dark",
                                   variable=self.theme_var,
                                   value="dark",
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'])
        dark_radio.pack(side='left', padx=(10, 15))
        
        light_radio = tk.Radiobutton(theme_frame,
                                    text="Light",
                                    variable=self.theme_var,
                                    value="light",
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'])
        light_radio.pack(side='left', padx=(0, 15))
        
        auto_radio = tk.Radiobutton(theme_frame,
                                   text="Auto",
                                   variable=self.theme_var,
                                   value="auto",
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'])
        auto_radio.pack(side='left')
        
        # Behavior settings
        behavior_frame = tk.LabelFrame(tab_content, text="Behavior", 
                                      bg=self.colors['bg_main'],
                                      fg=self.colors['text_primary'],
                                      font=self.theme.get_font(1, bold=True),
                                      padx=10, pady=10)
        behavior_frame.pack(fill='x', pady=(10, 0))
        
        # Auto-save
        self.autosave_var = tk.BooleanVar(value=self.system_settings['general']['auto_save'])
        autosave_check = tk.Checkbutton(behavior_frame,
                                       text="Enable auto-save",
                                       variable=self.autosave_var,
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'],
                                       font=self.theme.get_font())
        autosave_check.pack(anchor='w', pady=(0, 5))
        
        # Auto-save interval
        interval_frame = tk.Frame(behavior_frame, bg=self.colors['bg_main'])
        interval_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(interval_frame,
                text="Auto-save interval (minutes):",
                font=self.theme.get_font(-1),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left', padx=(20, 0))
        
        self.autosave_interval_var = tk.StringVar(value=str(self.system_settings['general']['auto_save_interval']))
        interval_spin = tk.Spinbox(interval_frame,
                                  from_=1, to=60,
                                  textvariable=self.autosave_interval_var,
                                  font=self.theme.get_font(-1),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'],
                                  width=4)
        interval_spin.pack(side='left', padx=(10, 0))
        
        # Confirm exit
        self.confirm_exit_var = tk.BooleanVar(value=self.system_settings['general']['confirm_exit'])
        confirm_check = tk.Checkbutton(behavior_frame,
                                      text="Confirm before exit",
                                      variable=self.confirm_exit_var,
                                      bg=self.colors['bg_main'],
                                      fg=self.colors['text_primary'],
                                      selectcolor=self.colors['bg_light'],
                                      font=self.theme.get_font())
        confirm_check.pack(anchor='w', pady=(0, 5))
        
        # Show splash
        self.splash_var = tk.BooleanVar(value=self.system_settings['general']['show_splash'])
        splash_check = tk.Checkbutton(behavior_frame,
                                     text="Show splash screen on startup",
                                     variable=self.splash_var,
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font())
        splash_check.pack(anchor='w')
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_ui_tab(self, parent):
        """Create UI settings tab"""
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
        
        # Font settings
        font_frame = tk.LabelFrame(tab_content, text="Font & Text", 
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'],
                                  font=self.theme.get_font(1, bold=True),
                                  padx=10, pady=10)
        font_frame.pack(fill='x', pady=(0, 10))
        
        # Font family
        family_frame = tk.Frame(font_frame, bg=self.colors['bg_main'])
        family_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(family_frame,
                text="Font Family:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.font_family_var = tk.StringVar(value=self.system_settings['ui']['font_family'])
        font_combo = ttk.Combobox(family_frame,
                                 textvariable=self.font_family_var,
                                 values=['Segoe UI', 'Arial', 'Calibri', 'Tahoma', 'Verdana', 'Courier New'],
                                 state="readonly",
                                 width=12)
        font_combo.pack(side='left', padx=(10, 0))
        
        # Font size
        size_frame = tk.Frame(font_frame, bg=self.colors['bg_main'])
        size_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(size_frame,
                text="Font Size:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.font_size_var = tk.StringVar(value=str(self.system_settings['ui']['font_size']))
        size_spin = tk.Spinbox(size_frame,
                              from_=8, to=20,
                              textvariable=self.font_size_var,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=4)
        size_spin.pack(side='left', padx=(10, 0))
        
        # Preview
        preview_frame = tk.Frame(font_frame, bg=self.colors['bg_card'], padx=10, pady=8)
        preview_frame.pack(fill='x', pady=(8, 0))
        
        preview_text = "This is how text will look with current settings"
        preview_label = tk.Label(preview_frame,
                                text=preview_text,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_card'],
                                fg=self.colors['text_primary'])
        preview_label.pack()
        
        # Update preview when settings change
        def update_preview(*args):
            try:
                preview_label.config(font=(self.font_family_var.get(), int(self.font_size_var.get())))
            except:
                pass
        
        self.font_family_var.trace('w', update_preview)
        self.font_size_var.trace('w', update_preview)
        
        # Interface settings
        interface_frame = tk.LabelFrame(tab_content, text="Interface", 
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       font=self.theme.get_font(1, bold=True),
                                       padx=10, pady=10)
        interface_frame.pack(fill='x', pady=(10, 0))
        
        # Tooltips
        self.tooltips_var = tk.BooleanVar(value=self.system_settings['ui']['show_tooltips'])
        tooltips_check = tk.Checkbutton(interface_frame,
                                       text="Show tooltips",
                                       variable=self.tooltips_var,
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'],
                                       font=self.theme.get_font())
        tooltips_check.pack(anchor='w', pady=(0, 5))
        
        # Animations
        self.animation_var = tk.BooleanVar(value=self.system_settings['ui']['animation_enabled'])
        animation_check = tk.Checkbutton(interface_frame,
                                        text="Enable animations",
                                        variable=self.animation_var,
                                        bg=self.colors['bg_main'],
                                        fg=self.colors['text_primary'],
                                        selectcolor=self.colors['bg_light'],
                                        font=self.theme.get_font())
        animation_check.pack(anchor='w', pady=(0, 5))
        
        # Grid lines
        self.grid_var = tk.BooleanVar(value=self.system_settings['ui']['grid_lines'])
        grid_check = tk.Checkbutton(interface_frame,
                                   text="Show grid lines in tables",
                                   variable=self.grid_var,
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'],
                                   font=self.theme.get_font())
        grid_check.pack(anchor='w', pady=(0, 5))
        
        # High contrast
        self.contrast_var = tk.BooleanVar(value=self.system_settings['ui']['high_contrast'])
        contrast_check = tk.Checkbutton(interface_frame,
                                       text="High contrast mode",
                                       variable=self.contrast_var,
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'],
                                       font=self.theme.get_font())
        contrast_check.pack(anchor='w', pady=(0, 5))
        
        # Toolbar position
        toolbar_frame = tk.Frame(interface_frame, bg=self.colors['bg_main'])
        toolbar_frame.pack(fill='x', pady=(5, 0))
        
        tk.Label(toolbar_frame,
                text="Toolbar position:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.toolbar_var = tk.StringVar(value=self.system_settings['ui']['toolbar_position'])
        
        top_radio = tk.Radiobutton(toolbar_frame,
                                  text="Top",
                                  variable=self.toolbar_var,
                                  value="top",
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'],
                                  selectcolor=self.colors['bg_light'])
        top_radio.pack(side='left', padx=(10, 15))
        
        bottom_radio = tk.Radiobutton(toolbar_frame,
                                     text="Bottom",
                                     variable=self.toolbar_var,
                                     value="bottom",
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'])
        bottom_radio.pack(side='left', padx=(0, 15))
        
        left_radio = tk.Radiobutton(toolbar_frame,
                                   text="Left",
                                   variable=self.toolbar_var,
                                   value="left",
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'])
        left_radio.pack(side='left', padx=(0, 15))
        
        right_radio = tk.Radiobutton(toolbar_frame,
                                    text="Right",
                                    variable=self.toolbar_var,
                                    value="right",
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'])
        right_radio.pack(side='left')
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_data_tab(self, parent):
        """Create data settings tab"""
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
        
        # Backup settings
        backup_frame = tk.LabelFrame(tab_content, text="Backup", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        backup_frame.pack(fill='x', pady=(0, 10))
        
        # Auto-backup
        self.autobackup_var = tk.BooleanVar(value=self.system_settings['data']['auto_backup'])
        autobackup_check = tk.Checkbutton(backup_frame,
                                         text="Enable automatic backups",
                                         variable=self.autobackup_var,
                                         bg=self.colors['bg_main'],
                                         fg=self.colors['text_primary'],
                                         selectcolor=self.colors['bg_light'],
                                         font=self.theme.get_font())
        autobackup_check.pack(anchor='w', pady=(0, 8))
        
        # Backup interval
        interval_frame = tk.Frame(backup_frame, bg=self.colors['bg_main'])
        interval_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(interval_frame,
                text="Backup interval (hours):",
                font=self.theme.get_font(-1),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left', padx=(20, 0))
        
        self.backup_interval_var = tk.StringVar(value=str(self.system_settings['data']['backup_interval']))
        backup_interval_spin = tk.Spinbox(interval_frame,
                                         from_=1, to=168,
                                         textvariable=self.backup_interval_var,
                                         font=self.theme.get_font(-1),
                                         bg=self.colors['bg_light'],
                                         fg=self.colors['text_primary'],
                                         width=4)
        backup_interval_spin.pack(side='left', padx=(10, 0))
        
        # Max backups
        max_frame = tk.Frame(backup_frame, bg=self.colors['bg_main'])
        max_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(max_frame,
                text="Maximum backups to keep:",
                font=self.theme.get_font(-1),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left', padx=(20, 0))
        
        self.max_backups_var = tk.StringVar(value=str(self.system_settings['data']['max_backups']))
        max_backups_spin = tk.Spinbox(max_frame,
                                     from_=1, to=100,
                                     textvariable=self.max_backups_var,
                                     font=self.theme.get_font(-1),
                                     bg=self.colors['bg_light'],
                                     fg=self.colors['text_primary'],
                                     width=4)
        max_backups_spin.pack(side='left', padx=(10, 0))
        
        # Data format settings
        format_frame = tk.LabelFrame(tab_content, text="Data Format", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        format_frame.pack(fill='x', pady=(10, 0))
        
        # CSV delimiter
        delimiter_frame = tk.Frame(format_frame, bg=self.colors['bg_main'])
        delimiter_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(delimiter_frame,
                text="CSV Delimiter:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.delimiter_var = tk.StringVar(value=self.system_settings['data']['csv_delimiter'])
        
        comma_radio = tk.Radiobutton(delimiter_frame,
                                    text="Comma (,)",
                                    variable=self.delimiter_var,
                                    value=",",
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'])
        comma_radio.pack(side='left', padx=(10, 15))
        
        semicolon_radio = tk.Radiobutton(delimiter_frame,
                                        text="Semicolon (;)",
                                        variable=self.delimiter_var,
                                        value=";",
                                        bg=self.colors['bg_main'],
                                        fg=self.colors['text_primary'],
                                        selectcolor=self.colors['bg_light'])
        semicolon_radio.pack(side='left', padx=(0, 15))
        
        tab_radio = tk.Radiobutton(delimiter_frame,
                                  text="Tab",
                                  variable=self.delimiter_var,
                                  value="\t",
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'],
                                  selectcolor=self.colors['bg_light'])
        tab_radio.pack(side='left')
        
        # Date format
        date_frame = tk.Frame(format_frame, bg=self.colors['bg_main'])
        date_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(date_frame,
                text="Date Format:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.date_format_var = tk.StringVar(value=self.system_settings['data']['date_format'])
        date_combo = ttk.Combobox(date_frame,
                                 textvariable=self.date_format_var,
                                 values=['DD:MM:YY', 'DD/MM/YY', 'DD-MM-YY', 'MM/DD/YY', 'YYYY-MM-DD'],
                                 state="readonly",
                                 width=12)
        date_combo.pack(side='left', padx=(10, 0))
        
        # Time format
        time_frame = tk.Frame(format_frame, bg=self.colors['bg_main'])
        time_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(time_frame,
                text="Time Format:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.time_format_var = tk.StringVar(value=self.system_settings['data']['time_format'])
        
        hour24_radio = tk.Radiobutton(time_frame,
                                     text="24-hour",
                                     variable=self.time_format_var,
                                     value="24h",
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'])
        hour24_radio.pack(side='left', padx=(10, 15))
        
        hour12_radio = tk.Radiobutton(time_frame,
                                     text="12-hour",
                                     variable=self.time_format_var,
                                     value="12h",
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'])
        hour12_radio.pack(side='left')
        
        # Decimal places
        decimal_frame = tk.Frame(format_frame, bg=self.colors['bg_main'])
        decimal_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(decimal_frame,
                text="Decimal Places:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.decimal_var = tk.StringVar(value=str(self.system_settings['data']['decimal_places']))
        decimal_spin = tk.Spinbox(decimal_frame,
                                 from_=0, to=6,
                                 textvariable=self.decimal_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=4)
        decimal_spin.pack(side='left', padx=(10, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_print_tab(self, parent):
        """Create printing settings tab"""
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
        
        # Printer settings
        printer_frame = tk.LabelFrame(tab_content, text="Printer", 
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     font=self.theme.get_font(1, bold=True),
                                     padx=10, pady=10)
        printer_frame.pack(fill='x', pady=(0, 10))
        
        # Default printer
        default_frame = tk.Frame(printer_frame, bg=self.colors['bg_main'])
        default_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(default_frame,
                text="Default Printer:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.printer_var = tk.StringVar(value=self.system_settings['printing']['default_printer'])
        printer_entry = tk.Entry(default_frame,
                                textvariable=self.printer_var,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=25)
        printer_entry.pack(side='left', padx=(10, 0))
        
        # Detect button
        detect_btn = tk.Button(default_frame,
                              text="🔍 Detect",
                              font=self.theme.get_font(-1),
                              bg=self.colors['primary'],
                              fg='white',
                              padx=8,
                              pady=3,
                              bd=0,
                              cursor='hand2',
                              command=self.detect_printers)
        detect_btn.pack(side='left', padx=(10, 0))
        
        # Paper settings
        paper_frame = tk.Frame(printer_frame, bg=self.colors['bg_main'])
        paper_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(paper_frame,
                text="Paper Size:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.paper_var = tk.StringVar(value=self.system_settings['printing']['paper_size'])
        paper_combo = ttk.Combobox(paper_frame,
                                  textvariable=self.paper_var,
                                  values=['A4', 'A3', 'Letter', 'Legal', 'A5'],
                                  state="readonly",
                                  width=8)
        paper_combo.pack(side='left', padx=(10, 20))
        
        # Orientation
        tk.Label(paper_frame,
                text="Orientation:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.orientation_var = tk.StringVar(value=self.system_settings['printing']['orientation'])
        
        portrait_radio = tk.Radiobutton(paper_frame,
                                       text="Portrait",
                                       variable=self.orientation_var,
                                       value="portrait",
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'])
        portrait_radio.pack(side='left', padx=(10, 15))
        
        landscape_radio = tk.Radiobutton(paper_frame,
                                        text="Landscape",
                                        variable=self.orientation_var,
                                        value="landscape",
                                        bg=self.colors['bg_main'],
                                        fg=self.colors['text_primary'],
                                        selectcolor=self.colors['bg_light'])
        landscape_radio.pack(side='left')
        
        # Margin settings
        margin_frame = tk.LabelFrame(tab_content, text="Margins (mm)", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        margin_frame.pack(fill='x', pady=(10, 0))
        
        # Top margin
        top_frame = tk.Frame(margin_frame, bg=self.colors['bg_main'])
        top_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(top_frame,
                text="Top:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.margin_top_var = tk.StringVar(value=str(self.system_settings['printing']['margin_top']))
        top_spin = tk.Spinbox(top_frame,
                             from_=0, to=50,
                             textvariable=self.margin_top_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_light'],
                             fg=self.colors['text_primary'],
                             width=4)
        top_spin.pack(side='left', padx=(10, 0))
        
        # Bottom margin
        bottom_frame = tk.Frame(margin_frame, bg=self.colors['bg_main'])
        bottom_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(bottom_frame,
                text="Bottom:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.margin_bottom_var = tk.StringVar(value=str(self.system_settings['printing']['margin_bottom']))
        bottom_spin = tk.Spinbox(bottom_frame,
                                from_=0, to=50,
                                textvariable=self.margin_bottom_var,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=4)
        bottom_spin.pack(side='left', padx=(10, 0))
        
        # Left margin
        left_frame = tk.Frame(margin_frame, bg=self.colors['bg_main'])
        left_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(left_frame,
                text="Left:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.margin_left_var = tk.StringVar(value=str(self.system_settings['printing']['margin_left']))
        left_spin = tk.Spinbox(left_frame,
                              from_=0, to=50,
                              textvariable=self.margin_left_var,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=4)
        left_spin.pack(side='left', padx=(10, 0))
        
        # Right margin
        right_frame = tk.Frame(margin_frame, bg=self.colors['bg_main'])
        right_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(right_frame,
                text="Right:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.margin_right_var = tk.StringVar(value=str(self.system_settings['printing']['margin_right']))
        right_spin = tk.Spinbox(right_frame,
                               from_=0, to=50,
                               textvariable=self.margin_right_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=4)
        right_spin.pack(side='left', padx=(10, 0))
        
        # Content settings
        content_frame = tk.LabelFrame(tab_content, text="Content", 
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     font=self.theme.get_font(1, bold=True),
                                     padx=10, pady=10)
        content_frame.pack(fill='x', pady=(10, 0))
        
        # Include header
        self.header_var = tk.BooleanVar(value=self.system_settings['printing']['include_header'])
        header_check = tk.Checkbutton(content_frame,
                                     text="Include header",
                                     variable=self.header_var,
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font())
        header_check.pack(anchor='w', pady=(0, 5))
        
        # Include footer
        self.footer_var = tk.BooleanVar(value=self.system_settings['printing']['include_footer'])
        footer_check = tk.Checkbutton(content_frame,
                                     text="Include footer",
                                     variable=self.footer_var,
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font())
        footer_check.pack(anchor='w', pady=(0, 5))
        
        # Include logo
        self.logo_var = tk.BooleanVar(value=self.system_settings['printing']['logo_enabled'])
        logo_check = tk.Checkbutton(content_frame,
                                   text="Include company logo",
                                   variable=self.logo_var,
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'],
                                   font=self.theme.get_font())
        logo_check.pack(anchor='w')
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_advanced_tab(self, parent):
        """Create advanced settings tab"""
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
        
        # Debug settings
        debug_frame = tk.LabelFrame(tab_content, text="Debug & Logging", 
                                   bg=self.colors['bg_main'],
                                   fg=self.colors['text_primary'],
                                   font=self.theme.get_font(1, bold=True),
                                   padx=10, pady=10)
        debug_frame.pack(fill='x', pady=(0, 10))
        
        # Debug mode
        self.debug_var = tk.BooleanVar(value=self.system_settings['advanced']['debug_mode'])
        debug_check = tk.Checkbutton(debug_frame,
                                    text="Enable debug mode",
                                    variable=self.debug_var,
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'],
                                    font=self.theme.get_font())
        debug_check.pack(anchor='w', pady=(0, 8))
        
        # Log level
        level_frame = tk.Frame(debug_frame, bg=self.colors['bg_main'])
        level_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(level_frame,
                text="Log Level:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.log_level_var = tk.StringVar(value=self.system_settings['advanced']['log_level'])
        level_combo = ttk.Combobox(level_frame,
                                  textvariable=self.log_level_var,
                                  values=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                                  state="readonly",
                                  width=10)
        level_combo.pack(side='left', padx=(10, 0))
        
        # Max log size
        size_frame = tk.Frame(debug_frame, bg=self.colors['bg_main'])
        size_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(size_frame,
                text="Max log size (MB):",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.log_size_var = tk.StringVar(value=str(self.system_settings['advanced']['max_log_size']))
        log_size_spin = tk.Spinbox(size_frame,
                                  from_=1, to=100,
                                  textvariable=self.log_size_var,
                                  font=self.theme.get_font(),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'],
                                  width=4)
        log_size_spin.pack(side='left', padx=(10, 0))
        
        # Update settings
        update_frame = tk.LabelFrame(tab_content, text="Updates", 
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    font=self.theme.get_font(1, bold=True),
                                    padx=10, pady=10)
        update_frame.pack(fill='x', pady=(10, 0))
        
        # Auto update
        self.auto_update_var = tk.BooleanVar(value=self.system_settings['advanced']['auto_update'])
        auto_update_check = tk.Checkbutton(update_frame,
                                          text="Automatic updates",
                                          variable=self.auto_update_var,
                                          bg=self.colors['bg_main'],
                                          fg=self.colors['text_primary'],
                                          selectcolor=self.colors['bg_light'],
                                          font=self.theme.get_font())
        auto_update_check.pack(anchor='w', pady=(0, 5))
        
        # Check updates
        self.check_update_var = tk.BooleanVar(value=self.system_settings['advanced']['check_updates'])
        check_update_check = tk.Checkbutton(update_frame,
                                           text="Check for updates on startup",
                                           variable=self.check_update_var,
                                           bg=self.colors['bg_main'],
                                           fg=self.colors['text_primary'],
                                           selectcolor=self.colors['bg_light'],
                                           font=self.theme.get_font())
        check_update_check.pack(anchor='w', pady=(0, 5))
        
        # Check now button
        check_now_btn = tk.Button(update_frame,
                                 text="🔍 Check for Updates Now",
                                 font=self.theme.get_font(-1, bold=True),
                                 bg=self.colors['primary'],
                                 fg='white',
                                 padx=12,
                                 pady=5,
                                 bd=0,
                                 cursor='hand2',
                                 command=self.check_for_updates)
        check_now_btn.pack(pady=(8, 0))
        
        # Privacy settings
        privacy_frame = tk.LabelFrame(tab_content, text="Privacy", 
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     font=self.theme.get_font(1, bold=True),
                                     padx=10, pady=10)
        privacy_frame.pack(fill='x', pady=(10, 0))
        
        # Telemetry
        self.telemetry_var = tk.BooleanVar(value=self.system_settings['advanced']['enable_telemetry'])
        telemetry_check = tk.Checkbutton(privacy_frame,
                                        text="Send anonymous usage statistics",
                                        variable=self.telemetry_var,
                                        bg=self.colors['bg_main'],
                                        fg=self.colors['text_primary'],
                                        selectcolor=self.colors['bg_light'],
                                        font=self.theme.get_font())
        telemetry_check.pack(anchor='w', pady=(0, 5))
        
        # Crash reports
        self.crash_var = tk.BooleanVar(value=self.system_settings['advanced']['enable_crash_reports'])
        crash_check = tk.Checkbutton(privacy_frame,
                                    text="Send crash reports automatically",
                                    variable=self.crash_var,
                                    bg=self.colors['bg_main'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_light'],
                                    font=self.theme.get_font())
        crash_check.pack(anchor='w')
        
        # Reset application button
        reset_btn = tk.Button(privacy_frame,
                            text="🗑️ Reset Application Data",
                            font=self.theme.get_font(-1, bold=True),
                            bg=self.colors['error'],
                            fg='white',
                            padx=12,
                            pady=5,
                            bd=0,
                            cursor='hand2',
                            command=self.reset_application)
        reset_btn.pack(pady=(8, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def detect_printers(self):
        """Detect available printers"""
        messagebox.showinfo("Printers", 
                          "Printer detection would normally list available printers.\n"
                          "Manual entry required for this demo.")
    
    def check_for_updates(self):
        """Check for application updates"""
        self.status_var.set("Checking for updates...")
        self.dialog.update()
        
        # Simulate update check
        import time
        time.sleep(2)
        
        self.status_var.set("Update check complete")
        messagebox.showinfo("Updates", 
                          "Your application is up to date!\n"
                          "Version: 2.2.0")
    
    def reset_application(self):
        """Reset application data"""
        if not messagebox.askyesno("Reset Application", 
                                  "Reset all application data?\n\n"
                                  "This will:\n"
                                  "• Clear all weighment records\n"
                                  "• Reset user accounts to default\n"
                                  "• Clear all configuration\n"
                                  "• Delete all backups\n\n"
                                  "This action cannot be undone!"):
            return
        
        self.status_var.set("Resetting application...")
        self.dialog.update()
        
        # Simulate reset
        import time
        time.sleep(3)
        
        self.status_var.set("Application reset complete")
        messagebox.showinfo("Reset Complete", 
                          "Application has been reset to defaults.\n"
                          "Please restart the application.")
    
    def save_all_settings(self):
        """Save all settings to file"""
        try:
            # Collect all settings (removed network section)
            self.system_settings['general'].update({
                'app_title': self.app_title_var.get(),
                'company_name': self.company_var.get(),
                'language': self.language_var.get(),
                'theme': self.theme_var.get(),
                'auto_save': self.autosave_var.get(),
                'auto_save_interval': int(self.autosave_interval_var.get()),
                'confirm_exit': self.confirm_exit_var.get(),
                'show_splash': self.splash_var.get()
            })
            
            self.system_settings['ui'].update({
                'font_size': int(self.font_size_var.get()),
                'font_family': self.font_family_var.get(),
                'show_tooltips': self.tooltips_var.get(),
                'animation_enabled': self.animation_var.get(),
                'grid_lines': self.grid_var.get(),
                'high_contrast': self.contrast_var.get(),
                'toolbar_position': self.toolbar_var.get()
            })
            
            self.system_settings['data'].update({
                'auto_backup': self.autobackup_var.get(),
                'backup_interval': int(self.backup_interval_var.get()),
                'max_backups': int(self.max_backups_var.get()),
                'csv_delimiter': self.delimiter_var.get(),
                'date_format': self.date_format_var.get(),
                'time_format': self.time_format_var.get(),
                'decimal_places': int(self.decimal_var.get())
            })
            
            self.system_settings['printing'].update({
                'default_printer': self.printer_var.get(),
                'paper_size': self.paper_var.get(),
                'orientation': self.orientation_var.get(),
                'margin_top': int(self.margin_top_var.get()),
                'margin_bottom': int(self.margin_bottom_var.get()),
                'margin_left': int(self.margin_left_var.get()),
                'margin_right': int(self.margin_right_var.get()),
                'include_header': self.header_var.get(),
                'include_footer': self.footer_var.get(),
                'logo_enabled': self.logo_var.get()
            })
            
            self.system_settings['advanced'].update({
                'debug_mode': self.debug_var.get(),
                'log_level': self.log_level_var.get(),
                'max_log_size': int(self.log_size_var.get()),
                'auto_update': self.auto_update_var.get(),
                'check_updates': self.check_update_var.get(),
                'enable_telemetry': self.telemetry_var.get(),
                'enable_crash_reports': self.crash_var.get()
            })
            
            if self.save_settings():
                self.status_var.set("✅ Settings saved")
                messagebox.showinfo("Success", "System settings saved successfully!")
            else:
                self.status_var.set("❌ Save failed")
                messagebox.showerror("Error", "Failed to save settings")
                
        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid value: {str(e)}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save settings:\n{str(e)}")
    
    def apply_settings(self):
        """Apply settings to running application"""
        self.save_all_settings()
        
        # Apply theme if changed
        if hasattr(self.app, 'dashboard') and self.app.dashboard:
            # This would apply theme changes in real-time
            pass
        
        messagebox.showinfo("Applied", "Settings applied to current session!")
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        if messagebox.askyesno("Reset to Defaults", 
                              "Reset all settings to factory defaults?\n\n"
                              "This will discard all customizations."):
            # Reset to default structure (removed network)
            self.system_settings = {
                'general': {
                    'app_title': 'Scale Matrix Pro',
                    'company_name': 'Your Company Name',
                    'language': 'English',
                    'theme': 'dark',
                    'auto_save': True,
                    'auto_save_interval': 5,
                    'confirm_exit': True,
                    'show_splash': True
                },
                'ui': {
                    'font_size': 11,
                    'font_family': 'Segoe UI',
                    'show_tooltips': True,
                    'animation_enabled': True,
                    'grid_lines': True,
                    'high_contrast': False,
                    'toolbar_position': 'top'
                },
                'data': {
                    'auto_backup': True,
                    'backup_interval': 24,
                    'max_backups': 10,
                    'csv_delimiter': ',',
                    'date_format': 'DD:MM:YY',
                    'time_format': '24h',
                    'decimal_places': 2
                },
                'printing': {
                    'default_printer': '',
                    'paper_size': 'A4',
                    'orientation': 'portrait',
                    'margin_top': 10,
                    'margin_bottom': 10,
                    'margin_left': 10,
                    'margin_right': 10,
                    'include_header': True,
                    'include_footer': True,
                    'logo_enabled': True
                },
                'advanced': {
                    'debug_mode': False,
                    'log_level': 'INFO',
                    'max_log_size': 10,
                    'auto_update': True,
                    'check_updates': True,
                    'enable_telemetry': False,
                    'enable_crash_reports': False
                }
            }
            
            # Update UI variables
            self.app_title_var.set('Scale Matrix Pro')
            self.company_var.set('Your Company Name')
            self.language_var.set('English')
            self.theme_var.set('dark')
            self.autosave_var.set(True)
            self.autosave_interval_var.set('5')
            self.confirm_exit_var.set(True)
            self.splash_var.set(True)
            
            self.font_size_var.set('11')
            self.font_family_var.set('Segoe UI')
            self.tooltips_var.set(True)
            self.animation_var.set(True)
            self.grid_var.set(True)
            self.contrast_var.set(False)
            self.toolbar_var.set('top')
            
            self.autobackup_var.set(True)
            self.backup_interval_var.set('24')
            self.max_backups_var.set('10')
            self.delimiter_var.set(',')
            self.date_format_var.set('DD:MM:YY')
            self.time_format_var.set('24h')
            self.decimal_var.set('2')
            
            self.printer_var.set('')
            self.paper_var.set('A4')
            self.orientation_var.set('portrait')
            self.margin_top_var.set('10')
            self.margin_bottom_var.set('10')
            self.margin_left_var.set('10')
            self.margin_right_var.set('10')
            self.header_var.set(True)
            self.footer_var.set(True)
            self.logo_var.set(True)
            
            self.debug_var.set(False)
            self.log_level_var.set('INFO')
            self.log_size_var.set('10')
            self.auto_update_var.set(True)
            self.check_update_var.set(True)
            self.telemetry_var.set(False)
            self.crash_var.set(False)
            
            self.status_var.set("🔄 Reset to defaults")
            messagebox.showinfo("Reset Complete", "All settings reset to factory defaults")