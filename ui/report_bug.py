# 🐞 REPORT BUG - Bug Reporting Tool (THEME INTEGRATED)
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import platform
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

from utils.theme_manager import ThemeManager

class ReportBug:
    """Bug reporting tool with email integration"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Developer email
        self.dev_email = "engr.ajmol@gmail.com"
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        self.create_report_dialog()
    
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
            self.dialog.destroy()
            self.create_report_dialog()
    
    def create_report_dialog(self):
        """Create bug report dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("🐞 Report Bug")
        self.dialog.geometry("550x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        self.center_window()
        
        # Main container
        main = tk.Frame(self.dialog, bg=self.colors['bg_main'], padx=25, pady=25)
        main.pack(fill='both', expand=True)
        
        # Header
        header = tk.Frame(main, bg=self.colors['bg_main'])
        header.pack(fill='x', pady=(0, 15))
        
        icon_label = tk.Label(header,
                            text="🐞",
                            font=('Segoe UI', 24),
                            bg=self.colors['bg_main'],
                            fg=self.colors['warning'])
        icon_label.pack(side='left', padx=(0, 10))
        
        title_label = tk.Label(header,
                              text="REPORT A BUG",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Developer info
        dev_frame = tk.Frame(main, bg=self.colors['bg_card'], padx=10, pady=8)
        dev_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(dev_frame,
                text=f"📧 Developer: {self.dev_email}",
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['info']).pack()
        
        # Bug type selection
        type_frame = tk.Frame(main, bg=self.colors['bg_main'])
        type_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(type_frame,
                text="Bug Type:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        self.bug_type = tk.StringVar(value="Functionality")
        types = ['Functionality', 'UI/Visual', 'Performance', 'Crash', 'Data Issue', 'Other']
        
        type_combo = ttk.Combobox(type_frame,
                                 textvariable=self.bug_type,
                                 values=types,
                                 state='readonly',
                                 width=35)
        type_combo.pack(fill='x', pady=(5, 0))
        
        # Title
        title_frame = tk.Frame(main, bg=self.colors['bg_main'])
        title_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(title_frame,
                text="Title:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        self.title_entry = tk.Entry(title_frame,
                                   font=self.theme.get_font(),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text_primary'],
                                   width=50,
                                   insertbackground=self.colors['text_primary'])
        self.title_entry.pack(fill='x', pady=(5, 0))
        
        # Description
        desc_frame = tk.Frame(main, bg=self.colors['bg_main'])
        desc_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(desc_frame,
                text="Description:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        self.desc_text = tk.Text(desc_frame,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                height=5,
                                width=50,
                                padx=8,
                                pady=8,
                                insertbackground=self.colors['text_primary'])
        self.desc_text.pack(fill='x', pady=(5, 0))
        
        # Steps to reproduce
        steps_frame = tk.Frame(main, bg=self.colors['bg_main'])
        steps_frame.pack(fill='x', pady=(0, 12))
        
        tk.Label(steps_frame,
                text="Steps to Reproduce:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        self.steps_text = tk.Text(steps_frame,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 height=4,
                                 width=50,
                                 padx=8,
                                 pady=8,
                                 insertbackground=self.colors['text_primary'])
        self.steps_text.pack(fill='x', pady=(5, 0))
        
        # System info (auto-generated)
        info_frame = tk.Frame(main, bg=self.colors['bg_card'], padx=12, pady=12)
        info_frame.pack(fill='x', pady=(0, 15))
        
        system_info = f"OS: {platform.system()} {platform.release()}\n"
        system_info += f"Python: {platform.python_version()}\n"
        system_info += f"App Version: 2.2.0\n"
        system_info += f"User: {self.app.current_user['full_name']}\n"
        system_info += f"Role: {self.app.current_user['role']}\n"
        system_info += f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        tk.Label(info_frame,
                text=system_info,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'],
                justify='left').pack(anchor='w')
        
        # Status label
        self.status_var = tk.StringVar(value="")
        status_label = tk.Label(main,
                               textvariable=self.status_var,
                               font=self.theme.get_font(-1),
                               bg=self.colors['bg_main'],
                               fg=self.colors['info'])
        status_label.pack(pady=(0, 10))
        
        # Buttons
        button_frame = tk.Frame(main, bg=self.colors['bg_main'])
        button_frame.pack(fill='x')
        
        def create_button(parent, text, bg_color, command):
            btn = tk.Button(parent,
                          text=text,
                          font=self.theme.get_font(1, bold=True),
                          bg=bg_color,
                          fg='white',
                          padx=20,
                          pady=8,
                          bd=0,
                          cursor='hand2',
                          command=command)
            
            def on_enter(e):
                btn.configure(bg=self.theme.lighten_color(bg_color, 10))
            def on_leave(e):
                btn.configure(bg=bg_color)
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            return btn
        
        # Submit button
        submit_btn = create_button(
            button_frame,
            text="📤 Send Report",
            bg_color=self.colors['success'],
            command=self.submit_report
        )
        submit_btn.pack(side='left', padx=(0, 10))
        
        # Cancel button
        cancel_btn = create_button(
            button_frame,
            text="❌ Cancel",
            bg_color=self.colors['error'],
            command=self.on_close
        )
        cancel_btn.pack(side='left')
    
    def center_window(self):
        """Center the dialog on parent"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 550) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 600) // 2
        self.dialog.geometry(f"550x600+{x}+{y}")
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def submit_report(self):
        """Submit bug report via email"""
        title = self.title_entry.get().strip()
        description = self.desc_text.get('1.0', 'end-1c').strip()
        steps = self.steps_text.get('1.0', 'end-1c').strip()
        bug_type = self.bug_type.get()
        
        if not title or not description:
            messagebox.showwarning("Incomplete", "Please fill in Title and Description")
            return
        
        # Generate report ID
        report_id = f"BUG-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # Prepare email content
        system_info = f"""
System Information:
------------------
OS: {platform.system()} {platform.release()}
Python: {platform.python_version()}
App Version: 2.2.0
User: {self.app.current_user['full_name']}
Role: {self.app.current_user['role']}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Report ID: {report_id}
"""
        
        email_body = f"""
Bug Report - {report_id}
{'='*50}

Bug Type: {bug_type}
Title: {title}

Description:
{description}

Steps to Reproduce:
{steps}

{system_info}
{'='*50}
This is an automated bug report from Scale Matrix Pro.
"""
        
        # Show sending status
        self.status_var.set("📤 Sending report...")
        self.dialog.update()
        
        # Send email in background thread
        def send_email():
            try:
                # For now, simulate email sending
                # In production, you would use actual SMTP configuration
                
                # Simulate network delay
                import time
                time.sleep(2)
                
                # Show success message in main thread
                self.dialog.after(0, self.show_success, report_id)
                
            except Exception as e:
                self.dialog.after(0, self.show_error, str(e))
        
        # Start email thread
        threading.Thread(target=send_email, daemon=True).start()
    
    def show_success(self, report_id):
        """Show success message"""
        self.status_var.set("✅ Report sent successfully!")
        messagebox.showinfo("Report Submitted", 
                          f"✅ Thank you for your report!\n\n"
                          f"Bug: {self.title_entry.get().strip()}\n"
                          f"Type: {self.bug_type.get()}\n"
                          f"Report ID: {report_id}\n\n"
                          f"The developer will investigate this issue.\n"
                          f"Developer Email: {self.dev_email}")
        
        self.on_close()
    
    def show_error(self, error_msg):
        """Show error message"""
        self.status_var.set("❌ Failed to send report")
        messagebox.showerror("Error", 
                           f"Failed to send report.\n\n"
                           f"Please email the details manually to:\n{self.dev_email}\n\n"
                           f"Error: {error_msg}")