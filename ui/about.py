import tkinter as tk
from datetime import datetime
from utils.theme_manager import ThemeManager

class About:
    """About dialog with theme support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        self.create_about()
    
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
            # Destroy old dialog
            self.dialog.destroy()
            # Create new dialog
            self.create_about()
    
    def create_about(self):
        """Create about dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("ℹ️ About")
        self.dialog.geometry("500x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        self.center_window()
        
        # Main container
        main = tk.Frame(self.dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main.pack(fill='both', expand=True)
        
        # Icon
        icon_label = tk.Label(main,
                             text="⚖️",
                             font=('Segoe UI', 64),
                             bg=self.colors['bg_main'],
                             fg=self.colors['primary'])
        icon_label.pack(pady=(0, 10))
        
        # Title
        title_label = tk.Label(main,
                              text="SCALE MATRIX PRO",
                              font=self.theme.get_font(5, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack()
        
        # Version
        version_label = tk.Label(main,
                               text="Version 2.0.0",
                               font=self.theme.get_font(1),
                               bg=self.colors['bg_main'],
                               fg=self.colors['text_secondary'])
        version_label.pack(pady=(5, 20))
        
        # Separator
        separator = tk.Frame(main, height=1, bg=self.colors['border_dark'])
        separator.pack(fill='x', pady=(0, 10))
        
        # Info card
        info_card = tk.Frame(main,
                            bg=self.colors['bg_card'],
                            relief='flat',
                            bd=1,
                            highlightbackground=self.colors['border_dark'],
                            highlightthickness=1)
        info_card.pack(fill='both', expand=True, pady=(0, 15))
        
        # Card header
        card_header = tk.Frame(info_card, bg=self.colors['bg_card'])
        card_header.pack(fill='x', padx=15, pady=10)
        
        header_icon = tk.Label(card_header,
                              text="📋",
                              font=('Segoe UI', 16),
                              bg=self.colors['bg_card'],
                              fg=self.colors['primary'])
        header_icon.pack(side='left', padx=(0, 5))
        
        header_text = tk.Label(card_header,
                              text="Application Information",
                              font=self.theme.get_font(1, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        header_text.pack(side='left')
        
        # Content frame
        content_frame = tk.Frame(info_card, bg=self.colors['bg_card'], padx=20, pady=15)
        content_frame.pack(fill='both', expand=True)
        
        # Company info
        company_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        company_frame.pack(fill='x', pady=3)
        
        tk.Label(company_frame,
                text="© 2026",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(company_frame,
                text="Northern University Bangladesh",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Developer
        dev_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        dev_frame.pack(fill='x', pady=3)
        
        tk.Label(dev_frame,
                text="Developer:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(dev_frame,
                text="Md Agmol Hossain",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # License
        license_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        license_frame.pack(fill='x', pady=3)
        
        tk.Label(license_frame,
                text="License:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(license_frame,
                text="For Project",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Website
        web_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        web_frame.pack(fill='x', pady=3)
        
        tk.Label(web_frame,
                text="Website:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        web_link = tk.Label(web_frame,
                           text="www.pro-acad.com",
                           font=self.theme.get_font(),
                           bg=self.colors['bg_card'],
                           fg=self.colors['info'],
                           cursor='hand2')
        web_link.pack(side='left')
        
        # Support
        support_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        support_frame.pack(fill='x', pady=3)
        
        tk.Label(support_frame,
                text="Support:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(support_frame,
                text="info@pro-acad.com",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Separator line
        line = tk.Frame(content_frame, height=1, bg=self.colors['border_dark'])
        line.pack(fill='x', pady=15)
        
        # User info
        user_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        user_frame.pack(fill='x', pady=3)
        
        tk.Label(user_frame,
                text="Current User:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(user_frame,
                text=self.app.current_user['full_name'],
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['success']).pack(side='left')
        
        role_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        role_frame.pack(fill='x', pady=3)
        
        tk.Label(role_frame,
                text="Role:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        role_text = self.app.current_user['role'].upper()
        role_color = self.colors['warning'] if role_text == 'ADMIN' else self.colors['info']
        tk.Label(role_frame,
                text=role_text,
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=role_color).pack(side='left')
        
        login_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        login_frame.pack(fill='x', pady=3)
        
        tk.Label(login_frame,
                text="Login Time:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(login_frame,
                text=datetime.now().strftime('%Y-%m-%d %H:%M'),
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Python info
        py_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        py_frame.pack(fill='x', pady=3)
        
        tk.Label(py_frame,
                text="Python:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        import sys
        tk.Label(py_frame,
                text=f"{sys.version.split()[0]}",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # GUI
        gui_frame = tk.Frame(content_frame, bg=self.colors['bg_card'])
        gui_frame.pack(fill='x', pady=3)
        
        tk.Label(gui_frame,
                text="GUI:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['primary'],
                width=12,
                anchor='w').pack(side='left')
        
        tk.Label(gui_frame,
                text="Tkinter",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Close button
        close_btn = tk.Button(main,
                             text="❌ Close",
                             font=self.theme.get_font(1, bold=True),
                             bg=self.colors['error'],
                             fg='white',
                             padx=40,
                             pady=10,
                             bd=0,
                             cursor='hand2',
                             command=self.on_close)
        close_btn.pack(pady=(10, 0))
        
        # Hover effect for close button
        def on_enter(e):
            close_btn.configure(bg=self.theme.lighten_color(self.colors['error'], 10))
        
        def on_leave(e):
            close_btn.configure(bg=self.colors['error'])
        
        close_btn.bind("<Enter>", on_enter)
        close_btn.bind("<Leave>", on_leave)
    
    def center_window(self):
        """Center the dialog on parent"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 500) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 620) // 2
        self.dialog.geometry(f"500x620+{x}+{y}")
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()