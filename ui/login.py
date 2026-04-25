# 🔐 LOGIN SCREEN - Professional Redesigned UI
import tkinter as tk
from tkinter import ttk, messagebox

class LoginWindow:
    """Professional login window - Redesigned like login_old.py"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        
        # Professional color scheme matching dashboard
        self.colors = {
            'primary': '#f89344',      # Orange from login_old.py
            'primary_light': '#e6833a',
            'secondary': '#FF7043',
            'accent': '#4CAF50',
            
            'bg_dark': '#2C3E50',      # Dark Blue from login_old.py
            'bg_main': '#34495E',      # Card background
            'bg_card': '#34495E',
            'bg_light': '#4A6572',
            
            'text_primary': '#ECF0F1',
            'text_secondary': '#BDC3C7',
            'text_muted': '#95A5A6',
            
            'success': '#4CAF50',
            'warning': '#FF9800',
            'error': '#F44336',
            'info': '#2196F3',
            
            'border_dark': '#2D364E',
            'border_light': '#3A4255',
        }
        
        self.create_window()
    
    def create_window(self):
        """Create professional login window with login_old.py design"""
        # Clear any existing widgets
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        # Configure main window
        self.parent.title("⚖️ Bridge Scale System - Login")
        self.parent.geometry("450x530")
        self.parent.configure(bg=self.colors['bg_dark'])
        self.parent.resizable(False, False)
        
        # Center window
        self.parent.update_idletasks()
        screen_width = self.parent.winfo_screenwidth()
        screen_height = self.parent.winfo_screenheight()
        x = (screen_width - 450) // 2
        y = (screen_height - 530) // 2
        self.parent.geometry(f"450x530+{x}+{y}")
        
        # Main container
        main_frame = tk.Frame(self.parent, bg=self.colors['bg_dark'])
        main_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Header - Matching login_old.py
        header_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        # Logo/Title
        logo_label = tk.Label(header_frame,
                             text="⚖️",
                             font=('Arial', 48),
                             bg=self.colors['bg_dark'],
                             fg=self.colors['primary'])
        logo_label.pack(pady=(0, 10))
        
        title_label = tk.Label(header_frame,
                              text="SCALE MATRIX pro",
                              font=('Arial', 18, 'bold'),
                              bg=self.colors['bg_dark'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 5))
        
        subtitle_label = tk.Label(header_frame,
                                 text="Secure Login",
                                 font=('Arial', 11),
                                 bg=self.colors['bg_dark'],
                                 fg=self.colors['primary'])
        subtitle_label.pack()
        
        # Login form container - Card style
        form_frame = tk.Frame(main_frame,
                             bg=self.colors['bg_main'],
                             bd=1,
                             relief='flat',
                             highlightbackground=self.colors['border_dark'],
                             highlightthickness=1)
        form_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Form title
        form_title = tk.Label(form_frame,
                             text="Login Credentials",
                             font=('Arial', 12, 'bold'),
                             bg=self.colors['bg_main'],
                             fg=self.colors['text_primary'],
                             pady=15)
        form_title.pack(fill='x')
        
        # Form content
        form_content = tk.Frame(form_frame, bg=self.colors['bg_main'], padx=20, pady=10)
        form_content.pack(fill='both', expand=True)
        
        # Username field - SAME ROW as login_old.py
        username_frame = tk.Frame(form_content, bg=self.colors['bg_main'])
        username_frame.pack(fill='x', pady=(0, 15))
        
        username_label = tk.Label(username_frame,
                                 text="Username:",
                                 font=('Arial', 10),
                                 bg=self.colors['bg_main'],
                                 fg=self.colors['text_primary'],
                                 width=10,
                                 anchor='w')
        username_label.pack(side='left')
        
        self.username_var = tk.StringVar()
        username_entry = tk.Entry(username_frame,
                                 textvariable=self.username_var,
                                 font=('Arial', 10),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 insertbackground='white',
                                 relief='flat',
                                 bd=1,
                                 highlightbackground=self.colors['border_dark'],
                                 highlightcolor=self.colors['primary'],
                                 highlightthickness=1)
        username_entry.pack(side='left', fill='x', expand=True, padx=(10, 0), ipady=4)
        
        # Password field - SAME ROW as login_old.py
        password_frame = tk.Frame(form_content, bg=self.colors['bg_main'])
        password_frame.pack(fill='x', pady=(0, 10))
        
        password_label = tk.Label(password_frame,
                                 text="Password:",
                                 font=('Arial', 10),
                                 bg=self.colors['bg_main'],
                                 fg=self.colors['text_primary'],
                                 width=10,
                                 anchor='w')
        password_label.pack(side='left')
        
        self.password_var = tk.StringVar()
        password_entry = tk.Entry(password_frame,
                                 textvariable=self.password_var,
                                 font=('Arial', 10),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 insertbackground='white',
                                 relief='flat',
                                 bd=1,
                                 highlightbackground=self.colors['border_dark'],
                                 highlightcolor=self.colors['primary'],
                                 highlightthickness=1,
                                 show="•")
        password_entry.pack(side='left', fill='x', expand=True, padx=(10, 0), ipady=4)
        
        # Show password checkbox
        self.show_password_var = tk.BooleanVar(value=False)
        show_password_check = tk.Checkbutton(password_frame,
                                            text="Show Password",
                                            variable=self.show_password_var,
                                            command=lambda: self.toggle_password_visibility(password_entry),
                                            bg=self.colors['bg_main'],
                                            fg=self.colors['text_secondary'],
                                            selectcolor=self.colors['bg_light'],
                                            activebackground=self.colors['bg_main'],
                                            activeforeground=self.colors['text_secondary'],
                                            font=('Arial', 9))
        show_password_check.pack(side='left', padx=(10, 0), pady=(5, 0))
        
        # Loading label (initially hidden)
        self.loading_label = tk.Label(form_content,
                                     text="",
                                     font=('Arial', 9),
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_secondary'])
        self.loading_label.pack(pady=(10, 0))
        
        # Login button - Matching login_old.py style
        login_btn = tk.Button(main_frame,
                             text="🔐 LOGIN",
                             font=('Arial', 11, 'bold'),
                             bg=self.colors['primary'],
                             fg='white',
                             padx=30,
                             pady=10,
                             bd=0,
                             cursor='hand2',
                             command=self.authenticate)
        login_btn.pack(pady=(0, 15))
        
        # Hover effect for login button
        def on_enter(e):
            login_btn.configure(bg=self.colors['primary_light'])
        
        def on_leave(e):
            login_btn.configure(bg=self.colors['primary'])
        
        login_btn.bind("<Enter>", on_enter)
        login_btn.bind("<Leave>", on_leave)
        
        # Footer - Developer credit
        footer_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        footer_frame.pack(fill='x', pady=(10, 0))
        
        developer_label = tk.Label(footer_frame,
                                  text="Developed by - NUB ECSE 49 Batch",
                                  font=('Arial', 9, 'italic'),
                                  bg=self.colors['bg_dark'],
                                  fg=self.colors['primary'])
        developer_label.pack()

        # Bind Enter key to login
        self.parent.bind('<Return>', lambda e: self.authenticate())
        
        # Set focus to username field
        username_entry.focus()
        
        # Store reference to password entry for toggle function
        self.password_entry_widget = password_entry
        
        print("Login window initialized")
        print("Default credentials: admin / admin123")
    
    def toggle_password_visibility(self, password_entry):
        """Toggle password visibility"""
        if self.show_password_var.get():
            password_entry.configure(show="")
        else:
            password_entry.configure(show="•")
    
    def authenticate(self):
        """Authenticate user"""
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        print(f"Login attempt: username={username}")
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return
        
        # Show loading
        self.loading_label.configure(text="🔐 Authenticating...", fg=self.colors['info'])
        self.parent.update()
        
        # Authenticate through app controller
        if self.app.authenticate(username, password):
            self.loading_label.configure(text="✅ Login successful!", fg=self.colors['success'])
            print("Login successful!")
        else:
            self.loading_label.configure(text="❌ Invalid credentials", fg=self.colors['error'])
            print("Login failed!")
            messagebox.showerror("Login Failed", "Invalid username or password!")
    
    def destroy(self):
        """Clean up login window"""
        try:
            self.parent.unbind('<Return>')
            # Additional cleanup if needed
        except:
            pass