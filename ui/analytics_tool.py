# 📈 ANALYTICS TOOL - Basic Analytics Viewer (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import os
import csv
from collections import defaultdict

from utils.theme_manager import ThemeManager
from utils.date_utils import DateUtils

class AnalyticsTool:
    """Minimalistic analytics viewer with theme support"""
    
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
            self.dialog.destroy()
            self.create_dialog()
    
    def create_dialog(self):
        """Create analytics dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("📈 Analytics Dashboard")
        self.dialog.geometry("800x650")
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
                text="📈 ANALYTICS DASHBOARD",
                font=self.theme.get_font(4, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Period selector
        self.period_var = tk.StringVar(value="Week")
        period_combo = ttk.Combobox(header,
                                   textvariable=self.period_var,
                                   values=['Day', 'Week', 'Month', 'Year'],
                                   state='readonly',
                                   width=10)
        period_combo.pack(side='right', padx=(10, 0))
        period_combo.bind('<<ComboboxSelected>>', lambda e: self.load_analytics())
        
        # Content notebook
        notebook = ttk.Notebook(main)
        notebook.pack(fill='both', expand=True)
        
        # Tab 1: Overview
        overview_tab = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(overview_tab, text="📊 Overview")
        self.create_overview_tab(overview_tab)
        
        # Tab 2: Materials
        materials_tab = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(materials_tab, text="📦 Materials")
        self.create_materials_tab(materials_tab)
        
        # Tab 3: Operators
        operators_tab = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(operators_tab, text="👥 Operators")
        self.create_operators_tab(operators_tab)
        
        # Close button
        close_btn = self.create_button(main,
                                     text="❌ Close",
                                     bg_color=self.colors['error'],
                                     command=self.on_close)
        close_btn.pack(pady=(20, 0))
        
        # Load data
        self.load_analytics()
    
    def center_window(self):
        """Center the dialog"""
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
                       pady=5,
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
    
    def create_overview_tab(self, parent):
        """Create overview tab with theme colors"""
        # Stats frame
        stats_frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=15, pady=15)
        stats_frame.pack(fill='x')
        
        self.overview_vars = {
            'total': tk.StringVar(value="--"),
            'net_weight': tk.StringVar(value="--"),
            'avg_weight': tk.StringVar(value="--"),
            'max_weight': tk.StringVar(value="--")
        }
        
        # Create stat boxes
        stats = [
            ("Total Records", self.overview_vars['total'], self.colors['primary']),
            ("Net Weight", self.overview_vars['net_weight'], self.colors['success']),
            ("Avg Weight", self.overview_vars['avg_weight'], self.colors['info']),
            ("Max Weight", self.overview_vars['max_weight'], self.colors['warning'])
        ]
        
        for i, (label, var, color) in enumerate(stats):
            frame = tk.Frame(stats_frame, bg=self.colors['bg_light'], padx=10, pady=10,
                           relief='flat', bd=1, highlightbackground=self.colors['border_dark'], highlightthickness=1)
            frame.grid(row=0, column=i, padx=5, sticky='nsew')
            
            tk.Label(frame,
                    text=label,
                    font=self.theme.get_font(-1),
                    bg=self.colors['bg_light'],
                    fg=self.colors['text_secondary']).pack()
            
            tk.Label(frame,
                    textvariable=var,
                    font=self.theme.get_font(2, bold=True),
                    bg=self.colors['bg_light'],
                    fg=color).pack()
            
            stats_frame.columnconfigure(i, weight=1)
        
        # Chart placeholder
        chart_frame = tk.Frame(parent, bg=self.colors['bg_light'], padx=15, pady=15)
        chart_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        tk.Label(chart_frame,
                text="📊 Activity Chart",
                font=self.theme.get_font(2, bold=True),
                bg=self.colors['bg_light'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 10))
        
        # Simple chart representation
        self.chart_canvas = tk.Canvas(chart_frame,
                                    bg=self.colors['bg_card'],
                                    height=150,
                                    highlightthickness=0)
        self.chart_canvas.pack(fill='x')
    
    def create_materials_tab(self, parent):
        """Create materials tab with theme colors"""
        # Treeview for materials
        columns = ('Material', 'Count', 'Weight', 'Avg Weight')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Analytics.Treeview",
                       background=self.colors['bg_light'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_light'],
                       borderwidth=0)
        style.configure("Analytics.Treeview.Heading",
                       background=self.colors['primary'],
                       foreground='white',
                       relief='flat',
                       font=self.theme.get_font(0, bold=True))
        style.map("Analytics.Treeview.Heading",
                 background=[('active', self.theme.lighten_color(self.colors['primary'], 10))])
        
        self.materials_tree = ttk.Treeview(parent, columns=columns, show='headings',
                                          style="Analytics.Treeview", height=8)
        
        # Define headings
        headings = {'Material': 150, 'Count': 80, 'Weight': 100, 'Avg Weight': 100}
        for col, width in headings.items():
            self.materials_tree.heading(col, text=col)
            self.materials_tree.column(col, width=width, anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.materials_tree.yview)
        self.materials_tree.configure(yscrollcommand=scrollbar.set)
        
        self.materials_tree.pack(side='left', fill='both', expand=True, padx=15, pady=15)
        scrollbar.pack(side='right', fill='y', pady=15)
    
    def create_operators_tab(self, parent):
        """Create operators tab with theme colors"""
        # Treeview for operators
        columns = ('Operator', 'Scales', 'Weight', 'Completion')
        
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
        
        self.operators_tree = ttk.Treeview(parent, columns=columns, show='headings',
                                          style="Operator.Treeview", height=8)
        
        # Define headings
        headings = {'Operator': 150, 'Scales': 80, 'Weight': 100, 'Completion': 100}
        for col, width in headings.items():
            self.operators_tree.heading(col, text=col)
            self.operators_tree.column(col, width=width, anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.operators_tree.yview)
        self.operators_tree.configure(yscrollcommand=scrollbar.set)
        
        self.operators_tree.pack(side='left', fill='both', expand=True, padx=15, pady=15)
        scrollbar.pack(side='right', fill='y', pady=15)
    
    def load_analytics(self):
        """Load analytics data"""
        try:
            csv_file = "scale_data/weighments.csv"
            if not os.path.exists(csv_file):
                return
            
            # Load weighments
            weighments = []
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    weighments.append(row)
            
            # Calculate period
            period = self.period_var.get()
            today = datetime.now().date()
            
            if period == 'Day':
                start_date = today
            elif period == 'Week':
                start_date = today - timedelta(days=7)
            elif period == 'Month':
                start_date = today - timedelta(days=30)
            else:  # Year
                start_date = today - timedelta(days=365)
            
            # Filter by period
            filtered = []
            for w in weighments:
                date_str = w.get('load_time', '')
                dt = DateUtils.parse_date(date_str)
                if dt and dt.date() >= start_date:
                    filtered.append(w)
            
            # Update overview
            total = len(filtered)
            total_net = 0
            max_weight = 0
            
            material_data = defaultdict(lambda: {'count': 0, 'weight': 0})
            operator_data = defaultdict(lambda: {'count': 0, 'weight': 0, 'completed': 0})
            
            for w in filtered:
                gross = self.safe_float(w.get('gross_weight', 0))
                tare = self.safe_float(w.get('tare_weight', 0))
                net = gross - tare
                total_net += net
                max_weight = max(max_weight, gross)
                
                material = w.get('material_name', 'Unknown')
                material_data[material]['count'] += 1
                material_data[material]['weight'] += net
                
                operator = w.get('load_operator', 'Unknown')
                operator_data[operator]['count'] += 1
                operator_data[operator]['weight'] += net
                if gross > 0 and tare > 0:
                    operator_data[operator]['completed'] += 1
            
            avg = total_net / total if total > 0 else 0
            
            self.overview_vars['total'].set(str(total))
            self.overview_vars['net_weight'].set(f"{total_net:,.0f} kg")
            self.overview_vars['avg_weight'].set(f"{avg:,.0f} kg")
            self.overview_vars['max_weight'].set(f"{max_weight:,.0f} kg")
            
            # Update materials tree
            for item in self.materials_tree.get_children():
                self.materials_tree.delete(item)
            
            for material, data in material_data.items():
                avg_mat = data['weight'] / data['count'] if data['count'] > 0 else 0
                self.materials_tree.insert('', 'end', values=(
                    material,
                    data['count'],
                    f"{data['weight']:,.0f} kg",
                    f"{avg_mat:,.0f} kg"
                ))
            
            # Update operators tree
            for item in self.operators_tree.get_children():
                self.operators_tree.delete(item)
            
            for operator, data in operator_data.items():
                rate = (data['completed'] / data['count'] * 100) if data['count'] > 0 else 0
                self.operators_tree.insert('', 'end', values=(
                    operator,
                    data['count'],
                    f"{data['weight']:,.0f} kg",
                    f"{rate:.1f}%"
                ))
            
            # Draw simple chart
            self.draw_chart(material_data)
            
        except Exception as e:
            print(f"Analytics error: {e}")
    
    def draw_chart(self, material_data):
        """Draw simple bar chart with theme colors"""
        self.chart_canvas.delete("all")
        
        if not material_data:
            self.chart_canvas.create_text(300, 75,
                                        text="No data available",
                                        fill=self.colors['text_secondary'],
                                        font=self.theme.get_font(2))
            return
        
        # Get top 5 materials
        top_materials = sorted(material_data.items(),
                             key=lambda x: x[1]['weight'],
                             reverse=True)[:5]
        
        max_weight = max(d['weight'] for d in material_data.values())
        if max_weight == 0:
            return
        
        width = 500
        height = 120
        bar_width = 60
        spacing = 30
        x_start = 50
        
        for i, (material, data) in enumerate(top_materials):
            x = x_start + i * (bar_width + spacing)
            bar_height = (data['weight'] / max_weight) * (height - 40)
            
            # Bar
            self.chart_canvas.create_rectangle(x, height - bar_height,
                                             x + bar_width, height - 20,
                                             fill=self.colors['primary'],
                                             outline="")
            
            # Material name (truncated)
            short_name = material[:8] + ".." if len(material) > 10 else material
            self.chart_canvas.create_text(x + bar_width//2, height - 10,
                                        text=short_name,
                                        fill=self.colors['text_secondary'],
                                        font=self.theme.get_font(-2))
    
    def safe_float(self, value, default=0.0):
        """Safely convert to float"""
        try:
            return float(value) if value else default
        except:
            return default