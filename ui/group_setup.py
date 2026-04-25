# 👥 GROUP SETUP - Role and Permission Management (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
from config import AppConfig
from utils.theme_manager import ThemeManager

class GroupSetupDialog:
    """Group/Role management dialog - Theme Integrated"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.groups_file = AppConfig.GROUPS_FILE
        
        # Default groups structure
        self.groups = {
            'admin': {
                'name': 'Administrator',
                'permissions': {
                    'can_create_scale': True,
                    'can_edit_scale': True,
                    'can_delete_scale': True,
                    'can_view_reports': True,
                    'can_manage_users': True,
                    'can_configure_system': True,
                    'can_calibrate_scale': True,
                    'can_access_settings': True,
                    'can_print_slips': True,
                    'can_email_reports': True
                },
                'description': 'Full system access',
                'created': '2024-01-01',
                'members': []
            },
            'operator': {
                'name': 'Operator',
                'permissions': {
                    'can_create_scale': True,
                    'can_edit_scale': True,
                    'can_delete_scale': False,
                    'can_view_reports': True,
                    'can_manage_users': False,
                    'can_configure_system': False,
                    'can_calibrate_scale': False,
                    'can_access_settings': False,
                    'can_print_slips': True,
                    'can_email_reports': False
                },
                'description': 'Daily scale operations',
                'created': '2024-01-01',
                'members': []
            },
            'viewer': {
                'name': 'Viewer',
                'permissions': {
                    'can_create_scale': False,
                    'can_edit_scale': False,
                    'can_delete_scale': False,
                    'can_view_reports': True,
                    'can_manage_users': False,
                    'can_configure_system': False,
                    'can_calibrate_scale': False,
                    'can_access_settings': False,
                    'can_print_slips': False,
                    'can_email_reports': False
                },
                'description': 'Read-only access',
                'created': '2024-01-01',
                'members': []
            }
        }
        
        # Permission definitions for display
        self.permission_labels = {
            'can_create_scale': 'Create Scale Records',
            'can_edit_scale': 'Edit Scale Records',
            'can_delete_scale': 'Delete Scale Records',
            'can_view_reports': 'View Reports',
            'can_manage_users': 'Manage Users',
            'can_configure_system': 'Configure System',
            'can_calibrate_scale': 'Calibrate Scale',
            'can_access_settings': 'Access Settings',
            'can_print_slips': 'Print Slips',
            'can_email_reports': 'Email Reports'
        }
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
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
    
    def load_groups(self):
        """Load groups from file"""
        try:
            if os.path.exists(self.groups_file):
                with open(self.groups_file, 'r') as f:
                    saved_groups = json.load(f)
                    # Update existing groups, preserving default structure for new keys
                    for group_id, group_data in saved_groups.items():
                        if group_id in self.groups:
                            self.groups[group_id].update(group_data)
                        else:
                            self.groups[group_id] = group_data
        except Exception as e:
            print(f"Groups load error: {e}")
    
    def save_groups(self):
        """Save groups to file"""
        try:
            with open(self.groups_file, 'w') as f:
                json.dump(self.groups, f, indent=4)
            return True
        except Exception as e:
            print(f"Groups save error: {e}")
            return False
    
    def create_dialog(self):
        """Create group setup dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("👥 Group & Role Management")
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
        
        # Main container
        main_container = tk.Frame(self.dialog, bg=self.colors['bg_main'])
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Configure grid weights
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=2)
        
        # ===== LEFT PANEL - Group List =====
        left_panel = tk.Frame(main_container, bg=self.colors['bg_card'], relief='groove', bd=1)
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
        
        # Left panel header
        left_header = tk.Frame(left_panel, bg=self.colors['bg_card'])
        left_header.pack(fill='x', padx=10, pady=10)
        
        tk.Label(left_header,
                text="👥 GROUPS & ROLES",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Add group button
        add_btn = tk.Button(left_header,
                           text="➕ Add Group",
                           font=self.theme.get_font(-1, bold=True),
                           bg=self.colors['success'],
                           fg='white',
                           padx=8,
                           pady=3,
                           bd=0,
                           cursor='hand2',
                           command=self.add_group)
        add_btn.pack(side='right')
        
        # Group listbox with scrollbar
        list_frame = tk.Frame(left_panel, bg=self.colors['bg_card'])
        list_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        self.group_listbox = tk.Listbox(list_frame,
                                       bg=self.colors['bg_light'],
                                       fg=self.colors['text_primary'],
                                       selectbackground=self.colors['primary'],
                                       selectforeground='white',
                                       font=self.theme.get_font(),
                                       height=15,
                                       bd=0,
                                       highlightthickness=1,
                                       highlightbackground=self.colors['border_dark'])
        self.group_listbox.pack(side='left', fill='both', expand=True)
        
        # Scrollbar for listbox
        scrollbar = tk.Scrollbar(list_frame,
                                bg=self.colors['bg_light'],
                                command=self.group_listbox.yview)
        scrollbar.pack(side='right', fill='y')
        self.group_listbox.config(yscrollcommand=scrollbar.set)
        
        # Bind selection event
        self.group_listbox.bind('<<ListboxSelect>>', self.on_group_select)
        
        # ===== RIGHT PANEL - Group Details =====
        right_panel = tk.Frame(main_container, bg=self.colors['bg_card'], relief='groove', bd=1)
        right_panel.grid(row=0, column=1, sticky='nsew', padx=(5, 0))
        
        # Create scrollable content for right panel
        canvas = tk.Canvas(right_panel, bg=self.colors['bg_card'], highlightthickness=0)
        scrollbar = tk.Scrollbar(right_panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_card'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Group Details Header
        details_header = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        details_header.pack(fill='x', padx=15, pady=15)
        
        tk.Label(details_header,
                text="GROUP DETAILS",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Delete button (only for non-default groups)
        self.delete_btn = tk.Button(details_header,
                                   text="🗑️ Delete Group",
                                   font=self.theme.get_font(-1, bold=True),
                                   bg=self.colors['error'],
                                   fg='white',
                                   padx=8,
                                   pady=3,
                                   bd=0,
                                   cursor='hand2',
                                   command=self.delete_group)
        self.delete_btn.pack(side='right')
        
        # Group ID (hidden field)
        self.current_group_id = tk.StringVar()
        
        # Group Name
        name_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        name_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(name_frame,
                text="Group Name:",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.group_name_var = tk.StringVar()
        name_entry = tk.Entry(name_frame,
                             textvariable=self.group_name_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_light'],
                             fg=self.colors['text_primary'],
                             width=30)
        name_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Group Description
        desc_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        desc_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(desc_frame,
                text="Description:",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=15,
                anchor='w').pack(side='left')
        
        self.group_desc_var = tk.StringVar()
        desc_entry = tk.Entry(desc_frame,
                             textvariable=self.group_desc_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_light'],
                             fg=self.colors['text_primary'],
                             width=30)
        desc_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Separator
        separator = tk.Frame(scrollable_frame, height=2, bg=self.colors['border_dark'])
        separator.pack(fill='x', padx=15, pady=15)
        
        # Permissions Section
        perm_header = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        perm_header.pack(fill='x', padx=15, pady=(0, 10))
        
        tk.Label(perm_header,
                text="🔑 PERMISSIONS",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Select/Deselect All buttons
        select_all_btn = tk.Button(perm_header,
                                  text="Select All",
                                  font=self.theme.get_font(-1),
                                  bg=self.colors['primary'],
                                  fg='white',
                                  padx=6,
                                  pady=2,
                                  bd=0,
                                  cursor='hand2',
                                  command=self.select_all_permissions)
        select_all_btn.pack(side='right', padx=(0, 5))
        
        deselect_all_btn = tk.Button(perm_header,
                                    text="Deselect All",
                                    font=self.theme.get_font(-1),
                                    bg=self.colors['bg_light'],
                                    fg=self.colors['text_primary'],
                                    padx=6,
                                    pady=2,
                                    bd=0,
                                    cursor='hand2',
                                    command=self.deselect_all_permissions)
        deselect_all_btn.pack(side='right', padx=(0, 5))
        
        # Permissions grid
        permissions_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        permissions_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        # Create permission checkboxes
        self.permission_vars = {}
        row = 0
        col = 0
        for perm_id, perm_label in self.permission_labels.items():
            # Create frame for each permission
            perm_frame = tk.Frame(permissions_frame, bg=self.colors['bg_card'])
            perm_frame.grid(row=row, column=col, sticky='w', padx=5, pady=5)
            
            # Create variable
            var = tk.BooleanVar()
            self.permission_vars[perm_id] = var
            
            # Create checkbox
            cb = tk.Checkbutton(perm_frame,
                               text=perm_label,
                               variable=var,
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_primary'],
                               selectcolor=self.colors['bg_light'],
                               font=self.theme.get_font())
            cb.pack(side='left')
            
            # Update grid position
            col += 1
            if col > 1:  # 2 columns
                col = 0
                row += 1
        
        # Member Count (read-only)
        member_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        member_frame.pack(fill='x', padx=15, pady=15)
        
        tk.Label(member_frame,
                text="Members in this group:",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.member_count_var = tk.StringVar(value="0")
        member_label = tk.Label(member_frame,
                               textvariable=self.member_count_var,
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['bg_card'],
                               fg=self.colors['accent'])
        member_label.pack(side='left', padx=(5, 0))
        
        # Created date (read-only)
        date_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        date_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        tk.Label(date_frame,
                text="Created:",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.created_date_var = tk.StringVar(value="")
        date_label = tk.Label(date_frame,
                             textvariable=self.created_date_var,
                             font=self.theme.get_font(),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_secondary'])
        date_label.pack(side='left', padx=(5, 0))
        
        # Buttons Frame
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', padx=15, pady=20)
        
        # Save button
        save_btn = tk.Button(button_frame,
                           text="💾 Save Changes",
                           font=self.theme.get_font(1, bold=True),
                           bg=self.colors['success'],
                           fg='white',
                           padx=20,
                           pady=8,
                           bd=0,
                           cursor='hand2',
                           command=self.save_group)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Reset button
        reset_btn = tk.Button(button_frame,
                            text="🔄 Reset",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['warning'],
                            fg='white',
                            padx=20,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.reset_form)
        reset_btn.pack(side='left', padx=(0, 10))
        
        # Close button
        close_btn = tk.Button(button_frame,
                            text="❌ Close",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['error'],
                            fg='white',
                            padx=20,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.on_close)
        close_btn.pack(side='right')
        
        # Load initial group list
        self.load_group_list()
        
        # Configure canvas scroll region
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def load_group_list(self):
        """Load groups into listbox"""
        self.group_listbox.delete(0, tk.END)
        for group_id, group_data in self.groups.items():
            display_text = f"{group_data['name']} ({group_id})"
            self.group_listbox.insert(tk.END, display_text)
        
        # Select first item if available
        if self.group_listbox.size() > 0:
            self.group_listbox.selection_set(0)
            self.on_group_select()
    
    def on_group_select(self, event=None):
        """Handle group selection from listbox"""
        selection = self.group_listbox.curselection()
        if not selection:
            return
        
        # Get group ID from selection
        index = selection[0]
        display_text = self.group_listbox.get(index)
        group_id = display_text.split('(')[-1].rstrip(')')
        
        # Load group data
        if group_id in self.groups:
            self.load_group_data(group_id)
    
    def load_group_data(self, group_id):
        """Load group data into form"""
        self.current_group_id.set(group_id)
        group = self.groups[group_id]
        
        # Set basic info
        self.group_name_var.set(group['name'])
        self.group_desc_var.set(group.get('description', ''))
        
        # Set permissions
        permissions = group.get('permissions', {})
        for perm_id, var in self.permission_vars.items():
            var.set(permissions.get(perm_id, False))
        
        # Set member count
        member_count = len(group.get('members', []))
        self.member_count_var.set(str(member_count))
        
        # Set created date
        self.created_date_var.set(group.get('created', 'Unknown'))
        
        # Disable delete button for default groups
        if group_id in ['admin', 'operator', 'viewer']:
            self.delete_btn.configure(state='disabled', bg=self.colors['bg_light'])
        else:
            self.delete_btn.configure(state='normal', bg=self.colors['error'])
    
    def add_group(self):
        """Add a new group"""
        # Generate new group ID
        base_id = "new_group"
        counter = 1
        new_id = base_id
        while new_id in self.groups:
            new_id = f"{base_id}_{counter}"
            counter += 1
        
        # Create new group
        self.groups[new_id] = {
            'name': 'New Group',
            'permissions': {perm: False for perm in self.permission_vars.keys()},
            'description': '',
            'created': datetime.now().strftime('%Y-%m-%d'),
            'members': []
        }
        
        # Refresh list and select new group
        self.load_group_list()
        
        # Find and select the new group
        for i in range(self.group_listbox.size()):
            if new_id in self.group_listbox.get(i):
                self.group_listbox.selection_set(i)
                self.load_group_data(new_id)
                break
        
        messagebox.showinfo("Success", f"New group 'New Group' created successfully!")
    
    def delete_group(self):
        """Delete current group"""
        group_id = self.current_group_id.get()
        
        # Prevent deletion of default groups
        if group_id in ['admin', 'operator', 'viewer']:
            messagebox.showerror("Error", "Cannot delete default system groups!")
            return
        
        # Check if group has members
        if len(self.groups[group_id].get('members', [])) > 0:
            if not messagebox.askyesno("Confirm Delete", 
                                      f"Group '{self.groups[group_id]['name']}' has members.\n"
                                      "Deleting this group may affect user permissions.\n\n"
                                      "Are you sure you want to delete?"):
                return
        else:
            if not messagebox.askyesno("Confirm Delete", 
                                      f"Delete group '{self.groups[group_id]['name']}'?"):
                return
        
        # Delete group
        del self.groups[group_id]
        
        # Save changes
        self.save_groups()
        
        # Refresh list
        self.load_group_list()
        
        # Clear form
        self.reset_form()
        
        messagebox.showinfo("Success", "Group deleted successfully!")
    
    def select_all_permissions(self):
        """Select all permission checkboxes"""
        for var in self.permission_vars.values():
            var.set(True)
    
    def deselect_all_permissions(self):
        """Deselect all permission checkboxes"""
        for var in self.permission_vars.values():
            var.set(False)
    
    def save_group(self):
        """Save current group changes"""
        group_id = self.current_group_id.get()
        if not group_id:
            messagebox.showwarning("No Group", "Please select a group to save.")
            return
        
        # Validate group name
        group_name = self.group_name_var.get().strip()
        if not group_name:
            messagebox.showerror("Error", "Group name cannot be empty!")
            return
        
        # Update group data
        self.groups[group_id]['name'] = group_name
        self.groups[group_id]['description'] = self.group_desc_var.get().strip()
        
        # Update permissions
        permissions = {}
        for perm_id, var in self.permission_vars.items():
            permissions[perm_id] = var.get()
        self.groups[group_id]['permissions'] = permissions
        
        # Save to file
        if self.save_groups():
            # Refresh list to show updated name
            self.load_group_list()
            
            # Reselect current group
            for i in range(self.group_listbox.size()):
                if group_id in self.group_listbox.get(i):
                    self.group_listbox.selection_set(i)
                    break
            
            messagebox.showinfo("Success", f"Group '{group_name}' saved successfully!")
        else:
            messagebox.showerror("Error", "Failed to save group!")
    
    def reset_form(self):
        """Reset form to current saved state"""
        group_id = self.current_group_id.get()
        if group_id:
            self.load_group_data(group_id)
        else:
            # Clear form
            self.group_name_var.set('')
            self.group_desc_var.set('')
            for var in self.permission_vars.values():
                var.set(False)
            self.member_count_var.set('0')
            self.created_date_var.set('')