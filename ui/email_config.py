# ⚙️ EMAIL CONFIGURATION - Admin email settings (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
import re
from utils.theme_manager import ThemeManager
from config import AppConfig
import os
import json

class EmailConfigDialog:
    """Email configuration dialog for administrators - Theme Integrated"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Create email handler instance
        from utils.email_handler import EmailHandler
        self.email_handler = EmailHandler()
        
        self.create_dialog()
    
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
            self.create_dialog()
    
    def create_dialog(self):
        """Create email configuration dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("📧 Email Configuration - Admin Only")
        self.dialog.geometry("600x700")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center the window
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (870 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (680 // 2)
        self.dialog.geometry(f"870x680+{x}+{y}")
        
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
                              text="📧 EMAIL CONFIGURATION",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Admin badge
        admin_frame = tk.Frame(header_frame, bg=self.colors['warning'], padx=10, pady=5)
        admin_frame.pack(side='right')
        tk.Label(admin_frame,
                text="ADMIN ONLY",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['warning'],
                fg='white').pack()
        
        # Enable/Disable Toggle
        toggle_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'])
        toggle_frame.pack(fill='x', pady=10, padx=20)
        
        self.enable_var = tk.BooleanVar(value=self.email_handler.email_config.get('enabled', False))
        enable_check = tk.Checkbutton(toggle_frame, 
                                     text="Enable Email Sending", 
                                     variable=self.enable_var,
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'],
                                     font=self.theme.get_font(1, bold=True),
                                     command=self.toggle_email_fields)
        enable_check.pack(anchor='w')
        
        # Email Settings Frame
        self.settings_frame = tk.LabelFrame(scrollable_frame, 
                                           text="SMTP Server Settings", 
                                           bg=self.colors['bg_card'],
                                           fg=self.colors['text_primary'],
                                           font=self.theme.get_font(1, bold=True),
                                           padx=15, pady=15)
        self.settings_frame.pack(fill='x', pady=10, padx=20)
        
        self.create_email_form()
        
        # Test Button
        test_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'])
        test_frame.pack(fill='x', pady=10, padx=20)
        
        test_btn = tk.Button(test_frame, 
                           text="✉️ Test Email Connection", 
                           font=self.theme.get_font(0, bold=True),
                           bg=self.colors['primary'],
                           fg='white',
                           padx=15,
                           pady=8,
                           bd=0,
                           cursor='hand2',
                           command=self.test_email_connection)
        test_btn.pack()
        
        # Status
        self.status_var = tk.StringVar(value="")
        status_label = tk.Label(scrollable_frame, 
                               textvariable=self.status_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_main'],
                               fg=self.colors['warning'])
        status_label.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=20, padx=20)
        
        save_btn = tk.Button(button_frame,
                           text="💾 Save Configuration",
                           font=self.theme.get_font(1, bold=True),
                           bg=self.colors['success'],
                           fg='white',
                           padx=15,
                           pady=8,
                           bd=0,
                           cursor='hand2',
                           command=self.save_configuration)
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame,
                             text="❌ Cancel",
                             font=self.theme.get_font(1, bold=True),
                             bg=self.colors['error'],
                             fg='white',
                             padx=15,
                             pady=8,
                             bd=0,
                             cursor='hand2',
                             command=self.on_close)
        cancel_btn.pack(side='left', padx=5)
        
        # Help text
        help_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], padx=15, pady=15)
        help_frame.pack(fill='x', pady=10, padx=20)
        
        help_text = """💡 Email Configuration Help:
• Gmail: Use smtp.gmail.com, port 587 with TLS
• Outlook: Use smtp.office365.com, port 587 with TLS
• Yahoo: Use smtp.mail.yahoo.com, port 587 with TLS
• For Gmail, you may need to enable "Less secure app access" 
  or use an "App Password" if 2FA is enabled
• Test connection before saving to verify settings work"""
        
        help_label = tk.Label(help_frame, 
                            text=help_text,
                            font=self.theme.get_font(-1),
                            bg=self.colors['bg_card'],
                            fg=self.colors['text_secondary'],
                            justify='left')
        help_label.pack()
        
        # Configure scrollable frame
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        # Initial state
        self.toggle_email_fields()
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_email_form(self):
        """Create email configuration form with theme colors"""
        config = self.email_handler.email_config
        
        # SMTP Server
        row1 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row1.pack(fill='x', pady=5)
        
        tk.Label(row1, 
                text="SMTP Server:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.smtp_var = tk.StringVar(value=config.get('smtp_server', 'smtp.gmail.com'))
        smtp_combo = ttk.Combobox(row1, 
                                 textvariable=self.smtp_var, 
                                 width=30,
                                 font=self.theme.get_font())
        smtp_combo['values'] = ['smtp.gmail.com', 'smtp.office365.com', 'smtp.mail.yahoo.com', 
                               'smtp.mail.me.com', 'smtp.zoho.com', 'smtp.sendgrid.net']
        smtp_combo.pack(side='left', padx=5, fill='x', expand=True)
        
        # SMTP Port and TLS
        row2 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row2.pack(fill='x', pady=5)
        
        tk.Label(row2, 
                text="SMTP Port:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.port_var = tk.StringVar(value=str(config.get('smtp_port', 587)))
        port_combo = ttk.Combobox(row2, 
                                 textvariable=self.port_var, 
                                 width=8,
                                 font=self.theme.get_font())
        port_combo['values'] = ['587', '465', '25', '2525']
        port_combo.pack(side='left', padx=5)
        
        tk.Label(row2, 
                text="Use TLS:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=8,
                anchor='e').pack(side='left', padx=(20, 2))
        
        self.tls_var = tk.BooleanVar(value=config.get('use_tls', True))
        tls_check = tk.Checkbutton(row2, 
                                  variable=self.tls_var,
                                  bg=self.colors['bg_card'],
                                  selectcolor=self.colors['bg_light'])
        tls_check.pack(side='left')
        
        # Sender Email
        row3 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row3.pack(fill='x', pady=5)
        
        tk.Label(row3, 
                text="Sender Email:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.sender_var = tk.StringVar(value=config.get('sender_email', ''))
        sender_entry = tk.Entry(row3, 
                               textvariable=self.sender_var, 
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=35)
        sender_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Sender Password
        row4 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row4.pack(fill='x', pady=5)
        
        tk.Label(row4, 
                text="Sender Password:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.password_var = tk.StringVar(value=config.get('sender_password', ''))
        password_entry = tk.Entry(row4, 
                                 textvariable=self.password_var, 
                                 show="*",
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=35)
        password_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Receiver Email
        row5 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row5.pack(fill='x', pady=5)
        
        tk.Label(row5, 
                text="Receiver Email:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.receiver_var = tk.StringVar(value=config.get('receiver_email', ''))
        receiver_entry = tk.Entry(row5, 
                                 textvariable=self.receiver_var, 
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=35)
        receiver_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Subject Prefix
        row6 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row6.pack(fill='x', pady=5)
        
        tk.Label(row6, 
                text="Subject Prefix:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.subject_var = tk.StringVar(value=config.get('subject_prefix', 'Scale Report: '))
        subject_entry = tk.Entry(row6, 
                                textvariable=self.subject_var, 
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=35)
        subject_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Email Body
        row7 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row7.pack(fill='x', pady=5)
        
        tk.Label(row7, 
                text="Email Body:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='nw').pack(side='left')
        
        body_frame = tk.Frame(row7, bg=self.colors['bg_card'])
        body_frame.pack(side='left', padx=5, fill='x', expand=True)
        
        self.body_var = tk.StringVar(value=config.get('email_body', 'Please find attached the scale weighment report.'))
        self.body_text_widget = tk.Text(body_frame, 
                                       height=4, 
                                       font=self.theme.get_font(),
                                       bg=self.colors['bg_light'],
                                       fg=self.colors['text_primary'],
                                       insertbackground=self.colors['text_primary'])
        self.body_text_widget.pack(fill='x', expand=True)
        self.body_text_widget.insert('1.0', self.body_var.get())
        
        # Send on Save Option
        row8 = tk.Frame(self.settings_frame, bg=self.colors['bg_card'])
        row8.pack(fill='x', pady=5)
        
        tk.Label(row8, 
                text="Auto Send:", 
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.auto_send_var = tk.BooleanVar(value=config.get('send_on_save', True))
        auto_send_check = tk.Checkbutton(row8, 
                                        text="Send email automatically when operator saves data", 
                                        variable=self.auto_send_var,
                                        bg=self.colors['bg_card'],
                                        fg=self.colors['text_primary'],
                                        selectcolor=self.colors['bg_light'],
                                        font=self.theme.get_font())
        auto_send_check.pack(side='left', padx=5)
    
    def toggle_email_fields(self):
        """Enable/disable email fields based on toggle"""
        state = 'normal' if self.enable_var.get() else 'disabled'
        
        # Disable/enable all widgets in settings frame
        for child in self.settings_frame.winfo_children():
            for widget in child.winfo_children():
                try:
                    if isinstance(widget, (tk.Entry, ttk.Combobox, tk.Checkbutton, tk.Text)):
                        widget.configure(state=state)
                    elif isinstance(widget, tk.Frame):
                        # Recursively disable children of frames
                        for subwidget in widget.winfo_children():
                            if isinstance(subwidget, (tk.Entry, ttk.Combobox, tk.Text)):
                                subwidget.configure(state=state)
                except:
                    pass
    
    def test_email_connection(self):
        """Test email connection with current settings"""
        if not self.enable_var.get():
            messagebox.showinfo("Email Disabled", "Please enable email sending first.")
            return
        
        # Validate required fields
        required = {
            'SMTP Server': self.smtp_var.get(),
            'SMTP Port': self.port_var.get(),
            'Sender Email': self.sender_var.get(),
            'Sender Password': self.password_var.get(),
            'Receiver Email': self.receiver_var.get()
        }
        
        missing = [field for field, value in required.items() if not value]
        if missing:
            messagebox.showerror("Missing Fields", 
                               "Please fill all required fields:\n• " + "\n• ".join(missing))
            return
        
        # Validate email format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.sender_var.get()):
            messagebox.showerror("Invalid Email", "Please enter a valid sender email address.")
            return
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.receiver_var.get()):
            messagebox.showerror("Invalid Email", "Please enter a valid receiver email address.")
            return
        
        # Test connection
        try:
            config = {
                'enabled': True,
                'smtp_server': self.smtp_var.get(),
                'smtp_port': int(self.port_var.get()),
                'sender_email': self.sender_var.get(),
                'sender_password': self.password_var.get(),
                'receiver_email': self.receiver_var.get(),
                'use_tls': self.tls_var.get()
            }
            
            # Test SMTP connection
            import smtplib
            self.status_var.set("Testing connection...")
            self.dialog.update()
            
            server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
            server.ehlo()
            if config['use_tls']:
                server.starttls()
                server.ehlo()
            server.login(config['sender_email'], config['sender_password'])
            server.quit()
            
            self.status_var.set("✅ Connection successful!")
            messagebox.showinfo("Success", "Email connection test successful!")
            
        except smtplib.SMTPAuthenticationError:
            self.status_var.set("❌ Authentication failed")
            messagebox.showerror("Authentication Failed", 
                               "Email authentication failed. Please check:\n"
                               "1. Email and password are correct\n"
                               "2. 'Less secure app access' is enabled (for Gmail)\n"
                               "3. Use App Password if 2FA is enabled")
        except Exception as e:
            self.status_var.set("❌ Connection failed")
            messagebox.showerror("Connection Failed", f"Failed to connect to email server:\n{str(e)}")
    
    def save_configuration(self):
        """Save email configuration"""
        try:
            # Get body text from Text widget
            body_text = self.body_text_widget.get('1.0', 'end-1c')
            
            config = {
                'enabled': self.enable_var.get(),
                'smtp_server': self.smtp_var.get(),
                'smtp_port': int(self.port_var.get()) if self.port_var.get() else 587,
                'sender_email': self.sender_var.get(),
                'sender_password': self.password_var.get(),
                'receiver_email': self.receiver_var.get(),
                'subject_prefix': self.subject_var.get(),
                'email_body': body_text,
                'use_tls': self.tls_var.get(),
                'send_on_save': self.auto_send_var.get()
            }
            
            # Save to email_config.json in scale_data folder
            config_file = os.path.join(AppConfig.DATA_FOLDER, 'email_config.json')
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=4)
            
            # Update email handler
            self.email_handler.email_config = config
            
            self.status_var.set("✅ Configuration saved")
            messagebox.showinfo("Success", "Email configuration saved successfully!")
            self.on_close()
            
        except Exception as e:
            self.status_var.set("❌ Save failed")
            messagebox.showerror("Error", f"Failed to save email configuration:\n{str(e)}")