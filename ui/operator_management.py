# 👤 OPERATOR MANAGEMENT - User/Operator management for administrators (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import hashlib
from config import AppConfig
from datetime import datetime
from utils.theme_manager import ThemeManager

class OperatorManagementDialog:
    """Operator/User management dialog for administrators with theme support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.users_file = AppConfig.USERS_FILE
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        self.load_users()
        self.load_groups()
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
    
    def load_users(self):
        """Load users from JSON file"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r') as f:
                    self.users = json.load(f)
            else:
                self.users = []
        except Exception as e:
            print(f"Error loading users: {e}")
            self.users = []
    
    def load_groups(self):
        """Load groups from JSON file"""
        self.groups_file = os.path.join(AppConfig.DATA_FOLDER, "groups.json")
        try:
            if os.path.exists(self.groups_file):
                with open(self.groups_file, 'r') as f:
                    self.groups = json.load(f)
            else:
                self.groups = []
        except Exception as e:
            print(f"Error loading groups: {e}")
            self.groups = []
    
    def save_users(self):
        """Save users to JSON file"""
        try:
            os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
            with open(self.users_file, 'w') as f:
                json.dump(self.users, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving users: {e}")
            return False
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_dialog(self):
        """Create operator management dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("👤 Operator Management")
        self.dialog.geometry("1000x750")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - 1000) // 2
        y = (screen_height - 650) // 2
        self.dialog.geometry(f"1000x650+{x}+{y}")
        
        # Main container
        main_container = tk.Frame(self.dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main_container.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(header_frame,
                              text="👤 OPERATOR/USER MANAGEMENT",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Refresh button
        refresh_btn = self.create_modern_button(
            header_frame,
            text="🔄 Refresh",
            bg_color=self.colors['primary'],
            command=self.refresh_users
        )
        refresh_btn.pack(side='right')
        
        # Search and filter frame
        filter_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        filter_frame.pack(fill='x', pady=(0, 15))
        
        # Search
        search_label = tk.Label(filter_frame,
                               text="Search:",
                               font=self.theme.get_font(),
                               bg=self.colors['bg_main'],
                               fg=self.colors['text_secondary'])
        search_label.pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame,
                               textvariable=self.search_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=25,
                               relief='flat',
                               insertbackground=self.colors['text_primary'])
        search_entry.pack(side='left', padx=(0, 20))
        search_entry.bind('<KeyRelease>', lambda e: self.filter_users())
        
        # Status filter
        status_label = tk.Label(filter_frame,
                               text="Status:",
                               font=self.theme.get_font(),
                               bg=self.colors['bg_main'],
                               fg=self.colors['text_secondary'])
        status_label.pack(side='left', padx=(0, 10))
        
        self.status_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(filter_frame,
                                   textvariable=self.status_var,
                                   values=["All", "Active", "Inactive"],
                                   state="readonly",
                                   width=12)
        status_combo.pack(side='left', padx=(0, 20))
        status_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_users())
        
        # Role filter
        role_label = tk.Label(filter_frame,
                             text="Role:",
                             font=self.theme.get_font(),
                             bg=self.colors['bg_main'],
                             fg=self.colors['text_secondary'])
        role_label.pack(side='left', padx=(0, 10))
        
        self.role_var = tk.StringVar(value="All")
        roles = ["All"] + sorted(list(set([user.get('role', '') for user in self.users])))
        role_combo = ttk.Combobox(filter_frame,
                                 textvariable=self.role_var,
                                 values=roles,
                                 state="readonly",
                                 width=12)
        role_combo.pack(side='left')
        role_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_users())
        
        # Users list frame
        list_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        list_frame.pack(fill='both', expand=True)
        
        # Treeview for users
        columns = ('ID', 'Username', 'Full Name', 'Role', 'Group', 'Status', 'Last Login', 'Created')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Operator.Treeview",
                       background=self.colors['bg_light'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_light'],
                       borderwidth=0)
        style.configure("Operator.Treeview.Heading",
                       background=self.colors['primary'],
                       foreground='white',
                       relief='flat',
                       font=self.theme.get_font(0, bold=True))
        style.map("Operator.Treeview.Heading",
                 background=[('active', self.theme.lighten_color(self.colors['primary'], 10))])
        
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', 
                                 style="Operator.Treeview", height=15)
        
        # Define headings
        column_widths = {
            'ID': 50,
            'Username': 100,
            'Full Name': 150,
            'Role': 80,
            'Group': 100,
            'Status': 80,
            'Last Login': 120,
            'Created': 100
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths.get(col, 100), anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # Stats frame
        stats_frame = tk.Frame(main_container, bg=self.colors['bg_card'], padx=10, pady=10)
        stats_frame.pack(fill='x', pady=(15, 10))
        
        # Calculate stats
        total_users = len(self.users)
        active_users = len([u for u in self.users if u.get('status', '') == 'Active'])
        admin_users = len([u for u in self.users if u.get('role', '') == 'admin'])
        
        stats_text = f"📊 Stats: Total Users: {total_users} | Active: {active_users} | Admins: {admin_users}"
        stats_label = tk.Label(stats_frame,
                              text=stats_text,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        stats_label.pack()
        
        # Button frame
        button_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Action buttons
        add_btn = self.create_modern_button(
            button_frame,
            text="➕ Add Operator",
            bg_color=self.colors['success'],
            command=self.add_operator
        )
        add_btn.pack(side='left', padx=(0, 10))
        
        edit_btn = self.create_modern_button(
            button_frame,
            text="✏️ Edit Operator",
            bg_color=self.colors['primary'],
            command=self.edit_operator
        )
        edit_btn.pack(side='left', padx=(0, 10))
        
        delete_btn = self.create_modern_button(
            button_frame,
            text="🗑️ Delete Operator",
            bg_color=self.colors['error'],
            command=self.delete_operator
        )
        delete_btn.pack(side='left', padx=(0, 10))
        
        reset_btn = self.create_modern_button(
            button_frame,
            text="🔑 Reset Password",
            bg_color=self.colors['warning'],
            command=self.reset_password
        )
        reset_btn.pack(side='left')
        
        # Close button
        close_btn = tk.Button(main_container,
                             text="❌ Close",
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_primary'],
                             font=self.theme.get_font(),
                             padx=30,
                             pady=8,
                             bd=0,
                             cursor='hand2',
                             command=self.on_close)
        close_btn.pack(pady=(20, 0))
        
        # Bind events
        self.tree.bind('<Double-1>', lambda e: self.edit_operator())
        
        # Load initial data
        self.load_users_to_tree()
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_modern_button(self, parent, text, bg_color, command=None):
        """Create a modern styled button with theme colors"""
        btn = tk.Button(parent,
                       text=text,
                       font=self.theme.get_font(0, bold=True),
                       bg=bg_color,
                       fg='white',
                       padx=15,
                       pady=8,
                       bd=0,
                       cursor='hand2',
                       command=command)
        
        # Hover effect
        def on_enter(e):
            btn.configure(bg=self.theme.lighten_color(bg_color, 10))
        
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    def load_users_to_tree(self):
        """Load users into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filters
        search_text = self.search_var.get().lower()
        status_filter = self.status_var.get()
        role_filter = self.role_var.get()
        
        # Add users to tree
        for user in self.users:
            # Apply filters
            if search_text:
                if (search_text not in user.get('username', '').lower() and 
                    search_text not in user.get('full_name', '').lower()):
                    continue
            
            if status_filter != "All" and user.get('status', '') != status_filter:
                continue
            
            if role_filter != "All" and user.get('role', '') != role_filter:
                continue
            
            # Format dates
            last_login = user.get('last_login', '')
            if last_login:
                try:
                    last_login = last_login.split(' ')[0]  # Show only date
                except:
                    pass
            
            created = user.get('created_date', '')
            if created:
                try:
                    created = created.split(' ')[0]  # Show only date
                except:
                    pass
            
            self.tree.insert('', 'end', values=(
                user.get('id', ''),
                user.get('username', ''),
                user.get('full_name', ''),
                user.get('role', ''),
                user.get('group', ''),
                user.get('status', ''),
                last_login,
                created
            ))
    
    def filter_users(self):
        """Filter users based on criteria"""
        self.load_users_to_tree()
    
    def refresh_users(self):
        """Refresh users list"""
        self.load_users()
        self.load_users_to_tree()
        messagebox.showinfo("Refreshed", "Users list refreshed!")
    
    def add_operator(self):
        """Add new operator dialog"""
        dialog = tk.Toplevel(self.dialog)
        dialog.title("➕ Add New Operator")
        dialog.geometry("500x700")
        dialog.configure(bg=self.colors['bg_main'])
        dialog.transient(self.dialog)
        dialog.grab_set()
        
        # Center window
        dialog.update_idletasks()
        x = self.dialog.winfo_x() + (self.dialog.winfo_width() - 500) // 2
        y = self.dialog.winfo_y() + (self.dialog.winfo_height() - 700) // 2
        dialog.geometry(f"500x700+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame,
                              text="➕ ADD NEW OPERATOR",
                              font=self.theme.get_font(3, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 20))
        
        # Form variables
        username_var = tk.StringVar()
        full_name_var = tk.StringVar()
        password_var = tk.StringVar()
        confirm_password_var = tk.StringVar()
        role_var = tk.StringVar()
        group_var = tk.StringVar()
        status_var = tk.StringVar(value="Active")
        
        # Form fields
        fields_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        fields_frame.pack(fill='both', expand=True)
        
        # Username
        tk.Label(fields_frame,
                text="Username:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        username_entry = tk.Entry(fields_frame,
                                 textvariable=username_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=40)
        username_entry.pack(fill='x', pady=(0, 15))
        
        # Full Name
        tk.Label(fields_frame,
                text="Full Name:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        full_name_entry = tk.Entry(fields_frame,
                                  textvariable=full_name_var,
                                  font=self.theme.get_font(),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'],
                                  width=40)
        full_name_entry.pack(fill='x', pady=(0, 15))
        
        # Password
        tk.Label(fields_frame,
                text="Password:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        password_entry = tk.Entry(fields_frame,
                                 textvariable=password_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=40,
                                 show="●")
        password_entry.pack(fill='x', pady=(0, 10))
        
        # Confirm Password
        tk.Label(fields_frame,
                text="Confirm Password:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        confirm_password_entry = tk.Entry(fields_frame,
                                         textvariable=confirm_password_var,
                                         font=self.theme.get_font(),
                                         bg=self.colors['bg_light'],
                                         fg=self.colors['text_primary'],
                                         width=40,
                                         show="●")
        confirm_password_entry.pack(fill='x', pady=(0, 15))
        
        # Role
        tk.Label(fields_frame,
                text="Role:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        # Get available roles from groups
        roles = sorted(list(set([group.get('role', '') for group in self.groups])))
        if not roles:
            roles = ['admin', 'operator', 'viewer']
        
        role_combo = ttk.Combobox(fields_frame,
                                 textvariable=role_var,
                                 values=roles,
                                 state="readonly",
                                 width=38)
        role_combo.pack(fill='x', pady=(0, 15))
        if roles:
            role_combo.set(roles[0])
        
        # Group
        tk.Label(fields_frame,
                text="Group:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        # Get available groups
        groups = sorted(list(set([group.get('name', '') for group in self.groups])))
        if not groups:
            groups = ['Administrators', 'Operators', 'Viewers']
        
        group_combo = ttk.Combobox(fields_frame,
                                  textvariable=group_var,
                                  values=groups,
                                  state="readonly",
                                  width=38)
        group_combo.pack(fill='x', pady=(0, 15))
        if groups:
            group_combo.set(groups[0])
        
        # Status
        tk.Label(fields_frame,
                text="Status:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        status_frame = tk.Frame(fields_frame, bg=self.colors['bg_main'])
        status_frame.pack(fill='x', pady=(0, 15))
        
        active_radio = tk.Radiobutton(status_frame,
                                     text="Active",
                                     variable=status_var,
                                     value="Active",
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'])
        active_radio.pack(side='left', padx=(0, 20))
        
        inactive_radio = tk.Radiobutton(status_frame,
                                       text="Inactive",
                                       variable=status_var,
                                       value="Inactive",
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'])
        inactive_radio.pack(side='left')
        
        def save_operator():
            """Save new operator"""
            username = username_var.get().strip()
            full_name = full_name_var.get().strip()
            password = password_var.get()
            confirm_password = confirm_password_var.get()
            role = role_var.get()
            group = group_var.get()
            status = status_var.get()
            
            # Validate
            if not username or not full_name or not password:
                messagebox.showerror("Error", "Username, Full Name, and Password are required!")
                return
            
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters!")
                return
            
            # Check if username already exists
            for user in self.users:
                if user.get('username', '').lower() == username.lower():
                    messagebox.showerror("Error", f"Username '{username}' already exists!")
                    return
            
            # Create new user
            new_id = max([u.get('id', 0) for u in self.users], default=0) + 1
            new_user = {
                "id": new_id,
                "username": username,
                "full_name": full_name,
                "password": self.hash_password(password),
                "role": role,
                "group": group,
                "status": status,
                "created_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "last_login": "",
                "login_count": 0
            }
            
            self.users.append(new_user)
            if self.save_users():
                messagebox.showinfo("Success", f"Operator '{full_name}' added successfully!")
                dialog.destroy()
                self.load_users_to_tree()
            else:
                messagebox.showerror("Error", "Failed to save operator!")
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=(20, 0))
        
        save_btn = self.create_modern_button(
            button_frame,
            text="💾 Save Operator",
            bg_color=self.colors['success'],
            command=save_operator
        )
        save_btn.pack(side='left', padx=(0, 10))
        
        cancel_btn = self.create_modern_button(
            button_frame,
            text="❌ Cancel",
            bg_color=self.colors['error'],
            command=dialog.destroy
        )
        cancel_btn.pack(side='left')
        
        # Set focus
        username_entry.focus()
    
    def edit_operator(self):
        """Edit selected operator"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select Operator", "Please select an operator to edit!")
            return
        
        item = self.tree.item(selection[0])
        user_id = item['values'][0]
        
        # Find the user
        user = None
        for u in self.users:
            if u.get('id', '') == user_id:
                user = u
                break
        
        if not user:
            messagebox.showerror("Error", "Operator not found!")
            return
        
        # Create edit dialog
        dialog = tk.Toplevel(self.dialog)
        dialog.title("✏️ Edit Operator")
        dialog.geometry("500x600")
        dialog.configure(bg=self.colors['bg_main'])
        dialog.transient(self.dialog)
        dialog.grab_set()
        
        # Center window
        dialog.update_idletasks()
        x = self.dialog.winfo_x() + (self.dialog.winfo_width() - 500) // 2
        y = self.dialog.winfo_y() + (self.dialog.winfo_height() - 600) // 2
        dialog.geometry(f"500x600+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame,
                              text=f"✏️ EDIT OPERATOR: {user.get('username', '')}",
                              font=self.theme.get_font(3, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 20))
        
        # Form variables
        full_name_var = tk.StringVar(value=user.get('full_name', ''))
        role_var = tk.StringVar(value=user.get('role', ''))
        group_var = tk.StringVar(value=user.get('group', ''))
        status_var = tk.StringVar(value=user.get('status', 'Active'))
        
        # Form fields
        fields_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        fields_frame.pack(fill='both', expand=True)
        
        # Username (read-only)
        tk.Label(fields_frame,
                text="Username:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        username_label = tk.Label(fields_frame,
                                 text=user.get('username', ''),
                                 font=self.theme.get_font(0, bold=True),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 anchor='w',
                                 relief='flat',
                                 padx=10,
                                 pady=5)
        username_label.pack(fill='x', pady=(0, 15))
        
        # Full Name
        tk.Label(fields_frame,
                text="Full Name:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        full_name_entry = tk.Entry(fields_frame,
                                  textvariable=full_name_var,
                                  font=self.theme.get_font(),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'],
                                  width=40)
        full_name_entry.pack(fill='x', pady=(0, 15))
        
        # Role
        tk.Label(fields_frame,
                text="Role:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        # Get available roles from groups
        roles = sorted(list(set([group.get('role', '') for group in self.groups])))
        if not roles:
            roles = ['admin', 'operator', 'viewer']
        
        role_combo = ttk.Combobox(fields_frame,
                                 textvariable=role_var,
                                 values=roles,
                                 state="readonly",
                                 width=38)
        role_combo.pack(fill='x', pady=(0, 15))
        
        # Group
        tk.Label(fields_frame,
                text="Group:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        # Get available groups
        groups = sorted(list(set([group.get('name', '') for group in self.groups])))
        if not groups:
            groups = ['Administrators', 'Operators', 'Viewers']
        
        group_combo = ttk.Combobox(fields_frame,
                                  textvariable=group_var,
                                  values=groups,
                                  state="readonly",
                                  width=38)
        group_combo.pack(fill='x', pady=(0, 15))
        
        # Status
        tk.Label(fields_frame,
                text="Status:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        status_frame = tk.Frame(fields_frame, bg=self.colors['bg_main'])
        status_frame.pack(fill='x', pady=(0, 15))
        
        active_radio = tk.Radiobutton(status_frame,
                                     text="Active",
                                     variable=status_var,
                                     value="Active",
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['text_primary'],
                                     selectcolor=self.colors['bg_light'])
        active_radio.pack(side='left', padx=(0, 20))
        
        inactive_radio = tk.Radiobutton(status_frame,
                                       text="Inactive",
                                       variable=status_var,
                                       value="Inactive",
                                       bg=self.colors['bg_main'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_light'])
        inactive_radio.pack(side='left')
        
        # Last login info
        last_login = user.get('last_login', 'Never')
        login_count = user.get('login_count', 0)
        
        info_label = tk.Label(fields_frame,
                             text=f"Last Login: {last_login} | Total Logins: {login_count}",
                             font=self.theme.get_font(-1),
                             bg=self.colors['bg_main'],
                             fg=self.colors['text_secondary'])
        info_label.pack(pady=(10, 0))
        
        def save_changes():
            """Save operator changes"""
            full_name = full_name_var.get().strip()
            role = role_var.get()
            group = group_var.get()
            status = status_var.get()
            
            if not full_name:
                messagebox.showerror("Error", "Full Name is required!")
                return
            
            # Update user
            user['full_name'] = full_name
            user['role'] = role
            user['group'] = group
            user['status'] = status
            
            if self.save_users():
                messagebox.showinfo("Success", f"Operator '{user['username']}' updated successfully!")
                dialog.destroy()
                self.load_users_to_tree()
            else:
                messagebox.showerror("Error", "Failed to update operator!")
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=(20, 0))
        
        save_btn = self.create_modern_button(
            button_frame,
            text="💾 Save Changes",
            bg_color=self.colors['success'],
            command=save_changes
        )
        save_btn.pack(side='left', padx=(0, 10))
        
        cancel_btn = self.create_modern_button(
            button_frame,
            text="❌ Cancel",
            bg_color=self.colors['error'],
            command=dialog.destroy
        )
        cancel_btn.pack(side='left')
        
        # Set focus
        full_name_entry.focus()
        full_name_entry.select_range(0, tk.END)
    
    def delete_operator(self):
        """Delete selected operator"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select Operator", "Please select an operator to delete!")
            return
        
        item = self.tree.item(selection[0])
        user_id = item['values'][0]
        username = item['values'][1]
        full_name = item['values'][2]
        
        # Prevent deleting yourself
        current_user = self.app.current_user
        if current_user and current_user.get('username') == username:
            messagebox.showerror("Cannot Delete", "You cannot delete your own account!")
            return
        
        if messagebox.askyesno("Confirm Delete", 
                             f"Are you sure you want to delete operator '{full_name}'?\n\n"
                             f"Username: {username}\n\n"
                             "This action cannot be undone!"):
            # Remove user
            self.users = [u for u in self.users if u.get('id', '') != user_id]
            if self.save_users():
                messagebox.showinfo("Success", f"Operator '{full_name}' deleted successfully!")
                self.load_users_to_tree()
            else:
                messagebox.showerror("Error", "Failed to delete operator!")
    
    def reset_password(self):
        """Reset operator password"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select Operator", "Please select an operator to reset password!")
            return
        
        item = self.tree.item(selection[0])
        user_id = item['values'][0]
        username = item['values'][1]
        full_name = item['values'][2]
        
        # Find the user
        user = None
        for u in self.users:
            if u.get('id', '') == user_id:
                user = u
                break
        
        if not user:
            messagebox.showerror("Error", "Operator not found!")
            return
        
        # Create password reset dialog
        dialog = tk.Toplevel(self.dialog)
        dialog.title("🔑 Reset Password")
        dialog.geometry("400x300")
        dialog.configure(bg=self.colors['bg_main'])
        dialog.transient(self.dialog)
        dialog.grab_set()
        
        # Center window
        dialog.update_idletasks()
        x = self.dialog.winfo_x() + (self.dialog.winfo_width() - 400) // 2
        y = self.dialog.winfo_y() + (self.dialog.winfo_height() - 300) // 2
        dialog.geometry(f"400x300+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame,
                              text="🔑 RESET PASSWORD",
                              font=self.theme.get_font(3, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        
        # Operator info
        info_label = tk.Label(main_frame,
                             text=f"Operator: {full_name}\nUsername: {username}",
                             font=self.theme.get_font(),
                             bg=self.colors['bg_main'],
                             fg=self.colors['text_secondary'],
                             justify='center')
        info_label.pack(pady=(0, 20))
        
        # Password fields
        tk.Label(main_frame,
                text="New Password:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        password_var = tk.StringVar()
        password_entry = tk.Entry(main_frame,
                                 textvariable=password_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=30,
                                 show="●")
        password_entry.pack(fill='x', pady=(0, 10))
        
        tk.Label(main_frame,
                text="Confirm Password:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
        
        confirm_password_var = tk.StringVar()
        confirm_password_entry = tk.Entry(main_frame,
                                         textvariable=confirm_password_var,
                                         font=self.theme.get_font(),
                                         bg=self.colors['bg_light'],
                                         fg=self.colors['text_primary'],
                                         width=30,
                                         show="●")
        confirm_password_entry.pack(fill='x', pady=(0, 20))
        
        def reset_password():
            """Reset the password"""
            password = password_var.get()
            confirm_password = confirm_password_var.get()
            
            if not password:
                messagebox.showerror("Error", "Password is required!")
                return
            
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters!")
                return
            
            # Update password
            user['password'] = self.hash_password(password)
            
            if self.save_users():
                messagebox.showinfo("Success", f"Password for '{full_name}' has been reset!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to reset password!")
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        reset_btn = self.create_modern_button(
            button_frame,
            text="🔑 Reset Password",
            bg_color=self.colors['warning'],
            command=reset_password
        )
        reset_btn.pack(side='left', padx=(0, 10))
        
        cancel_btn = self.create_modern_button(
            button_frame,
            text="❌ Cancel",
            bg_color=self.colors['error'],
            command=dialog.destroy
        )
        cancel_btn.pack(side='left')
        
        # Set focus
        password_entry.focus()