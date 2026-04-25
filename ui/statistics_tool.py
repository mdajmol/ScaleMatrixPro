# 📊 STATISTICS TOOL - System Statistics Viewer (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import os
import csv
from utils.theme_manager import ThemeManager

class StatisticsTool:
    """Statistics viewer with theme support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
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
        """Create statistics dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("📊 System Statistics")
        self.dialog.geometry("800x600")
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
        header.pack(fill='x', pady=(0, 20))
        
        tk.Label(header,
                text="📊 SYSTEM STATISTICS",
                font=self.theme.get_font(4, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Refresh button
        refresh_btn = self.create_button(header,
                                       text="🔄 Refresh",
                                       bg_color=self.colors['primary'],
                                       command=self.load_statistics)
        refresh_btn.pack(side='right')
        
        # Statistics content
        self.create_statistics_content(main)
        
        # Close button
        close_btn = self.create_button(main,
                                     text="❌ Close",
                                     bg_color=self.colors['error'],
                                     command=self.on_close)
        close_btn.pack(pady=(20, 0))
        
        # Load data
        self.load_statistics()
    
    def center_window(self):
        """Center the dialog on parent"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 800) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 600) // 2
        self.dialog.geometry(f"800x600+{x}+{y}")
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_button(self, parent, text, bg_color, command):
        """Create styled button with theme colors"""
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
    
    def create_statistics_content(self, parent):
        """Create statistics display with theme colors"""
        # Stats container
        stats_frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=20, pady=20)
        stats_frame.pack(fill='both', expand=True)
        
        # Statistics variables
        self.stats_vars = {
            'total_records': tk.StringVar(value="--"),
            'today_records': tk.StringVar(value="--"),
            'week_records': tk.StringVar(value="--"),
            'month_records': tk.StringVar(value="--"),
            'total_weight': tk.StringVar(value="--"),
            'avg_weight': tk.StringVar(value="--"),
            'active_users': tk.StringVar(value="--"),
            'completion_rate': tk.StringVar(value="--")
        }
        
        # Create stat cards grid (2x4)
        stats = [
            ("📊 Total Records", self.stats_vars['total_records'], self.colors['primary']),
            ("📅 Today", self.stats_vars['today_records'], self.colors['success']),
            ("📆 This Week", self.stats_vars['week_records'], self.colors['info']),
            ("📅 This Month", self.stats_vars['month_records'], self.colors['warning']),
            ("⚖️ Total Weight", self.stats_vars['total_weight'], self.colors['secondary']),
            ("📈 Avg Weight", self.stats_vars['avg_weight'], self.colors['accent']),
            ("👥 Active Users", self.stats_vars['active_users'], self.colors['primary']),
            ("✅ Completion", self.stats_vars['completion_rate'], self.colors['success'])
        ]
        
        for i, (label, var, color) in enumerate(stats):
            row = i // 2
            col = i % 2
            
            card = tk.Frame(stats_frame,
                          bg=self.colors['bg_light'],
                          bd=1,
                          relief='flat',
                          highlightbackground=self.colors['border_dark'],
                          highlightthickness=1)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Icon and label
            icon_frame = tk.Frame(card, bg=self.colors['bg_light'])
            icon_frame.pack(fill='x', padx=15, pady=(15, 5))
            
            icon = label.split()[0]
            text = ' '.join(label.split()[1:])
            
            tk.Label(icon_frame,
                    text=icon,
                    font=('Segoe UI', 16),
                    bg=self.colors['bg_light'],
                    fg=color).pack(side='left', padx=(0, 8))
            
            tk.Label(icon_frame,
                    text=text,
                    font=self.theme.get_font(),
                    bg=self.colors['bg_light'],
                    fg=self.colors['text_secondary']).pack(side='left')
            
            # Value
            tk.Label(card,
                    textvariable=var,
                    font=self.theme.get_font(4, bold=True),
                    bg=self.colors['bg_light'],
                    fg=color).pack(anchor='w', padx=15, pady=(0, 15))
            
            stats_frame.grid_columnconfigure(col, weight=1)
            stats_frame.grid_rowconfigure(row, weight=1)
    
    def load_statistics(self):
        """Load statistics from data"""
        try:
            csv_file = "scale_data/weighments.csv"
            if not os.path.exists(csv_file):
                self.set_default_stats()
                return
            
            # Load weighments
            weighments = []
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    weighments.append(row)
            
            # Calculate statistics
            total = len(weighments)
            today = datetime.now().date()
            week_ago = today - timedelta(days=7)
            month_ago = today - timedelta(days=30)
            
            today_count = 0
            week_count = 0
            month_count = 0
            total_weight = 0
            completed = 0
            
            for w in weighments:
                # Parse date
                date_str = w.get('load_time', '')
                try:
                    from utils.date_utils import DateUtils
                    dt = DateUtils.parse_date(date_str)
                    if dt:
                        if dt.date() == today:
                            today_count += 1
                        if dt.date() >= week_ago:
                            week_count += 1
                        if dt.date() >= month_ago:
                            month_count += 1
                except:
                    pass
                
                # Weights
                gross = self.safe_float(w.get('gross_weight', 0))
                tare = self.safe_float(w.get('tare_weight', 0))
                total_weight += gross
                
                if gross > 0 and tare > 0:
                    completed += 1
            
            # Update display
            self.stats_vars['total_records'].set(f"{total:,}")
            self.stats_vars['today_records'].set(f"{today_count}")
            self.stats_vars['week_records'].set(f"{week_count}")
            self.stats_vars['month_records'].set(f"{month_count}")
            self.stats_vars['total_weight'].set(f"{total_weight:,.0f} kg")
            
            avg = total_weight / total if total > 0 else 0
            self.stats_vars['avg_weight'].set(f"{avg:,.0f} kg")
            
            self.stats_vars['active_users'].set("1")  # Current user
            
            rate = (completed / total * 100) if total > 0 else 0
            self.stats_vars['completion_rate'].set(f"{rate:.1f}%")
            
        except Exception as e:
            print(f"Error loading stats: {e}")
            self.set_default_stats()
    
    def set_default_stats(self):
        """Set default values"""
        for var in self.stats_vars.values():
            var.set("0")
    
    def safe_float(self, value, default=0.0):
        """Safely convert to float"""
        try:
            return float(value) if value else default
        except:
            return default