# 📖 USER MANUAL - Application User Guide (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk
from utils.theme_manager import ThemeManager

class UserManual:
    """User manual with theme support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        self.create_manual()
    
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
            self.create_manual()
    
    def create_manual(self):
        """Create user manual dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("📖 User Manual")
        self.dialog.geometry("700x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        self.center_window()
        
        # Main container
        main = tk.Frame(self.dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main.pack(fill='both', expand=True)
        
        # Header
        header = tk.Frame(main, bg=self.colors['bg_main'])
        header.pack(fill='x', pady=(0, 15))
        
        icon_label = tk.Label(header,
                            text="📖",
                            font=('Segoe UI', 24),
                            bg=self.colors['bg_main'],
                            fg=self.colors['primary'])
        icon_label.pack(side='left', padx=(0, 10))
        
        title_label = tk.Label(header,
                              text="USER MANUAL",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Content with tabs
        notebook = ttk.Notebook(main)
        notebook.pack(fill='both', expand=True)
        
        # Style the notebook
        style = ttk.Style()
        style.configure("Manual.TNotebook", background=self.colors['bg_main'])
        style.configure("Manual.TNotebook.Tab",
                       background=self.colors['bg_card'],
                       foreground=self.colors['text_primary'],
                       padding=[10, 5],
                       font=self.theme.get_font())
        style.map("Manual.TNotebook.Tab",
                 background=[("selected", self.colors['primary'])],
                 foreground=[("selected", 'white')])
        
        # Tab 1: Getting Started
        getting_started = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(getting_started, text="🚀 Getting Started")
        self.create_getting_started(getting_started)
        
        # Tab 2: Weighing Process
        weighing = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(weighing, text="⚖️ Weighing Process")
        self.create_weighing_process(weighing)
        
        # Tab 3: Reports
        reports = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(reports, text="📊 Reports")
        self.create_reports_guide(reports)
        
        # Tab 4: Admin Functions
        admin = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(admin, text="⚙️ Admin Functions")
        self.create_admin_guide(admin)
        
        
        # Close button
        close_btn = tk.Button(main,
                             text="❌ Close",
                             font=self.theme.get_font(1, bold=True),
                             bg=self.colors['error'],
                             fg='white',
                             padx=30,
                             pady=8,
                             bd=0,
                             cursor='hand2',
                             command=self.on_close)
        close_btn.pack(pady=(15, 0))
        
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
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 700) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 600) // 2
        self.dialog.geometry(f"700x600+{x}+{y}")
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_getting_started(self, parent):
        """Create getting started content"""
        frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        content = """🚀 GETTING STARTED

1. LOGIN
   • You can login as Admin/Operator/Viewer
   • Admin has full access
   • Operator and Viewer has limited access

2. DASHBOARD OVERVIEW
   • Top Menu: Access all features
   • System Overview: Quick statistics cards
   • Live Scale Display: Real-time weight
   • User Overview: Your performance stats
   • Status Bar: Connection status

3. FIRST STEPS
   • Ensure scale is connected (check status)
   • Or enable Simulation Mode for testing
   • Click 'New Scale' to start weighing
   • Fill mandatory fields (marked with *)
   • Capture weights and save

4. CONNECTION STATUS
   • 🟢 Connected - Scale ready
   • 🔴 Not Connected - Check connections
   • 🎮 Simulation Mode - Testing mode
   • ⚪ Checking - Initializing

For detailed help, refer to specific sections."""
        
        text = tk.Text(frame,
                      font=self.theme.get_font(),
                      bg=self.colors['bg_light'],
                      fg=self.colors['text_primary'],
                      wrap='word',
                      padx=15,
                      pady=15)
        text.pack(fill='both', expand=True)
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_weighing_process(self, parent):
        """Create weighing process content"""
        frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        content = """⚖️ WEIGHING PROCESS

1. NEW SCALE
   • Click 'New Scale' button
   • New Scale window opens with form

2. CAPTURE FIRST WEIGHT (GROSS)
   • Vehicle arrives with load
   • Wait for stable weight reading
   • Click '1st WEIGHT' button
   • Gross weight is recorded automatically

3. ENTER DETAILS
   • Fill in all mandatory fields:
     - Material Name
     - Seller Name & Address
     - Customer Name
     - Truck Number
     - Scale Charge
     - Price per Kg
     - Reduction %
     - Dust
     - Quantity

4. CAPTURE SECOND WEIGHT (TARE)
   • Vehicle returns empty/unloaded
   • Wait for stable weight reading
   • Click '2nd WEIGHT' button
   • Tare weight is recorded automatically

5. SAVE & PRINT
   • Click 'Save Data' to store the record
   • Net weight calculated automatically
   • Click 'Print Slip' to generate ticket
   • Email notification sent if configured

Note: Both weights must be captured to complete a transaction."""
        
        text = tk.Text(frame,
                      font=self.theme.get_font(),
                      bg=self.colors['bg_light'],
                      fg=self.colors['text_primary'],
                      wrap='word',
                      padx=15,
                      pady=15)
        text.pack(fill='both', expand=True)
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_reports_guide(self, parent):
        """Create reports guide content"""
        frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        content = """📊 REPORTS GUIDE

1. ACCESSING REPORTS
   • Click 'Reports' menu in top bar
   • Select 'Comprehensive Report'
   • Reports window opens with analytics

2. FILTERING DATA
   • Select date range (start and end date)
   • Filter by operator from dropdown
   • Quick filters: Today, Week, Month, All
   • Click 'Apply' to refresh data

3. ANALYTICS DASHBOARD TAB
   • Daily Trends Chart - Weight by day
   • Material Distribution - Pie chart
   • Quick Stats Cards - Key metrics
   • Operator Performance - Table view

4. DETAILED RECORDS TAB
   • Complete list of weighments
   • Sort by clicking column headers
   • Scroll to view all records
   • Status indicators:
     - 🟢 New (gross only)
     - 🟡 Loaded (gross recorded)
     - ✅ Completed (both weights)

5. EXPORT OPTIONS
   • Excel - Full data export to .xlsx
   • PDF - Professional report format
   • Print - Direct printing"""
        
        text = tk.Text(frame,
                      font=self.theme.get_font(),
                      bg=self.colors['bg_light'],
                      fg=self.colors['text_primary'],
                      wrap='word',
                      padx=15,
                      pady=15)
        text.pack(fill='both', expand=True)
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_admin_guide(self, parent):
        """Create admin functions guide"""
        frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        content = """⚙️ ADMIN FUNCTIONS

1. USER MANAGEMENT
   • Manage Operators: Add/Edit/Delete users
   • Group/Role Setup: Configure permissions
   • Default roles: Admin, Operator, Viewer

2. SCALE CONFIGURATION
   • Connection Settings: COM port, baud rate
   • Protocol Settings: XK3190-D10 specific
   • Test Connection: Verify scale communication
   • Calibration: Zero and span calibration

3. SYSTEM SETTINGS
   • General: App title, company name
   • UI: Theme (Dark/Light), font settings
   • Data: Auto-backup, CSV delimiter
   • Printing: Paper size, margins
   • Network: Sync settings

4. DATABASE BACKUP
   • Create Backup: Manual backup with name
   • Restore: Recover from backup files
   • Schedule: Automatic backups
   • Network Share: Backup to network drive

5. EMAIL CONFIGURATION
   • SMTP Settings: Server, port, credentials
   • Test Connection: Verify email setup
   • Auto-send: Email on save
   • Customize subject and body"""
        
        text = tk.Text(frame,
                      font=self.theme.get_font(),
                      bg=self.colors['bg_light'],
                      fg=self.colors['text_primary'],
                      wrap='word',
                      padx=15,
                      pady=15)
        text.pack(fill='both', expand=True)
        text.insert('1.0', content)
        text.config(state='disabled')
    
