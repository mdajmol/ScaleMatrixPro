# 📊 OPTIMIZED REPORTING INTERFACE - Redesigned with Dashboard Theme (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import csv
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import defaultdict
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import warnings
warnings.filterwarnings('ignore')

# Import utilities
from utils.date_utils import DateUtils
from utils.theme_manager import ThemeManager

class ReportsManager:
    """Optimized Scale Reports with Theme Support"""
    
    def __init__(self, app_controller):
        self.app = app_controller
        self.theme = ThemeManager()
        self.theme.register_window(self)
        self.data_folder = "scale_data"
        self.weighments_file = os.path.join(self.data_folder, "weighments.csv")
        self.current_reports = []
        self.filtered_reports = []
        
        self.colors = self.theme.get_colors()
    
    def apply_theme(self):
        self.colors = self.theme.get_colors()
        if hasattr(self, 'reports_window') and self.reports_window:
            self.recreate_window()
    
    def recreate_window(self):
        if hasattr(self, 'reports_window') and self.reports_window:
            self.reports_window.destroy()
            self.show_reports_window()
    
    def calculate_load_unload(self, gross_weight, tare_weight):
        """Determine which weight is Load (bigger) and which is Unload (smaller)"""
        gross = self.safe_float(gross_weight, 0)
        tare = self.safe_float(tare_weight, 0)
        
        if gross >= tare:
            return gross, tare  # Load = Gross, Unload = Tare
        else:
            return tare, gross  # Load = Tare, Unload = Gross
    
    def show_reports_window(self):
        try:
            self.current_reports = self.load_weighments()
            if not self.current_reports:
                messagebox.showinfo("No Data", "No scale records found yet. Please save some scale data first.")
                return
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load reports:\n{str(e)}")
            return

        self.reports_window = tk.Toplevel(self.app.root)
        self.reports_window.title("📊 Scale Analytics - Professional Dashboard")
        self.reports_window.configure(bg=self.colors['bg_main'])
        self.reports_window.protocol("WM_DELETE_WINDOW", self.on_close)
        self.reports_window.attributes('-fullscreen', True)
        self.reports_window.bind('<Escape>', lambda e: self.on_close())
        
        main_container = tk.Frame(self.reports_window, bg=self.colors['bg_main'], padx=20, pady=20)
        main_container.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(header_frame,
                              text="📊 SCALE ANALYTICS DASHBOARD",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Window control buttons
        control_frame = tk.Frame(header_frame, bg=self.colors['bg_main'])
        control_frame.pack(side='right')
        
        minimize_btn = self.create_modern_button(control_frame, text="─", bg_color=self.colors['warning'], command=lambda: self.reports_window.state('iconic'), width=3)
        minimize_btn.pack(side='left', padx=2)
        
        self.maximized = True
        self.maximize_btn = self.create_modern_button(control_frame, text="⛶", bg_color=self.colors['info'], command=self.toggle_maximize, width=3)
        self.maximize_btn.pack(side='left', padx=2)
        
        close_btn = self.create_modern_button(control_frame, text="✕", bg_color=self.colors['error'], command=self.on_close, width=3)
        close_btn.pack(side='left', padx=2)
        
        # Quick Stats Cards
        self.create_quick_stats(main_container)
        
        # Filter Section - REDUCED HEIGHT
        filter_card = self.create_card(main_container, "🔍 FILTER OPTIONS")
        filter_card.pack(fill='x', pady=(0, 15))
        
        filter_content = tk.Frame(filter_card, bg=self.colors['bg_card'], padx=15, pady=10)
        filter_content.pack(fill='x')
        
        filter_row = tk.Frame(filter_content, bg=self.colors['bg_card'])
        filter_row.pack(fill='x')
        
        date_label = tk.Label(filter_row, text="Date Range:", font=self.theme.get_font(), bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        date_label.pack(side='left', padx=(0, 5))
        
        self.start_date_var = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        start_entry = tk.Entry(filter_row, textvariable=self.start_date_var, font=self.theme.get_font(), bg=self.colors['bg_light'], fg=self.colors['text_primary'], width=12, relief='flat')
        start_entry.pack(side='left', padx=(0, 5))
        
        tk.Label(filter_row, text="to", font=self.theme.get_font(), bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(side='left', padx=5)
        
        self.end_date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        end_entry = tk.Entry(filter_row, textvariable=self.end_date_var, font=self.theme.get_font(), bg=self.colors['bg_light'], fg=self.colors['text_primary'], width=12, relief='flat')
        end_entry.pack(side='left', padx=(5, 10))
        
        quick_buttons = [
            ("Today", self.set_today_filter),
            ("Week", self.set_week_filter),
            ("Month", self.set_month_filter),
            ("All", self.set_all_filter)
        ]
        
        for text, command in quick_buttons:
            btn = self.create_modern_button(filter_row, text=text, bg_color=self.colors['primary'], command=command, width=5)
            btn.pack(side='left', padx=2)
        
        self.operator_var = tk.StringVar()
        self.operator_combo = ttk.Combobox(filter_row, textvariable=self.operator_var, font=self.theme.get_font(), state='readonly', width=12)
        operator_values = ['All Operators'] + sorted(list(set(r.get('load_operator', '') for r in self.current_reports if r.get('load_operator') and r.get('load_operator').strip())))
        self.operator_combo['values'] = operator_values
        self.operator_combo.set('All Operators')
        self.operator_combo.pack(side='left', padx=(0, 5))
        
        apply_btn = self.create_modern_button(filter_row, text="Apply", bg_color=self.colors['success'], command=self.apply_filters, width=5)
        apply_btn.pack(side='left', padx=2)
        
        reset_btn = self.create_modern_button(filter_row, text="Reset", bg_color=self.colors['warning'], command=self.reset_filters, width=5)
        reset_btn.pack(side='left', padx=2)
        
        excel_btn = self.create_modern_button(filter_row, text="Excel", bg_color='#27ae60', command=self.export_excel, width=5)
        excel_btn.pack(side='left', padx=2)
        
        pdf_btn = self.create_modern_button(filter_row, text="PDF", bg_color='#e74c3c', command=self.export_pdf, width=5)
        pdf_btn.pack(side='left', padx=2)
        
        self.status_label = tk.Label(filter_row, text=f"Showing: {len(self.current_reports)} records", font=self.theme.get_font(-1), bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
        self.status_label.pack(side='right')
        
        # Create notebook for tabs - USING CUSTOM FRAMES
        notebook_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        notebook_frame.pack(fill='both', expand=True)
        
        # Custom Tab Bar
        tab_bar = tk.Frame(notebook_frame, bg=self.colors['bg_main'])
        tab_bar.pack(fill='x', pady=(0, 5))
        
        self.tab1_btn = tk.Button(tab_bar, text="📈 Analytics Dashboard", 
                                  font=self.theme.get_font(1, bold=True),
                                  bg=self.colors['primary'], fg='white',
                                  padx=15, pady=5, bd=0, cursor='hand2',
                                  command=lambda: self.switch_tab(0))
        self.tab1_btn.pack(side='left', padx=(0, 2))
        
        self.tab2_btn = tk.Button(tab_bar, text="📋 Detailed Records",
                                  font=self.theme.get_font(1, bold=True),
                                  bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                                  padx=15, pady=5, bd=0, cursor='hand2',
                                  command=lambda: self.switch_tab(1))
        self.tab2_btn.pack(side='left', padx=2)
        
        self.tab_frames = []
        
        self.summary_tab = tk.Frame(notebook_frame, bg=self.colors['bg_main'])
        self.tab_frames.append(self.summary_tab)
        
        self.details_tab = tk.Frame(notebook_frame, bg=self.colors['bg_main'])
        self.tab_frames.append(self.details_tab)
        
        self.current_tab = 0
        self.summary_tab.pack(fill='both', expand=True)
        
        self._build_summary_tab()
        self._build_details_tab()
        
        self.apply_filters()
    
    def switch_tab(self, tab_index):
        self.current_tab = tab_index
        
        for tab in self.tab_frames:
            tab.pack_forget()
        
        if tab_index == 0:
            self.tab1_btn.configure(bg=self.colors['primary'], fg='white')
            self.tab2_btn.configure(bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
            self.summary_tab.pack(fill='both', expand=True)
        else:
            self.tab1_btn.configure(bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
            self.tab2_btn.configure(bg=self.colors['primary'], fg='white')
            self.details_tab.pack(fill='both', expand=True)
    
    def on_close(self):
        self.theme.unregister_window(self)
        if hasattr(self, 'reports_window'):
            self.reports_window.destroy()

    def create_quick_stats(self, parent):
        stats_frame = tk.Frame(parent, bg=self.colors['bg_main'])
        stats_frame.pack(fill='x', pady=(0, 15))
        
        stats = self._calculate_metrics(self.current_reports)
        
        stat_cards = [
            {"title": "Total Records", "value": f"{stats['total']:,}", "color": self.colors['primary'], "icon": "📊"},
            {"title": "Load Weight", "value": f"{stats['load_weight']:,.0f} kg", "color": self.colors['success'], "icon": "⬇️"},
            {"title": "Unload Weight", "value": f"{stats['unload_weight']:,.0f} kg", "color": self.colors['warning'], "icon": "⬆️"},
            {"title": "Operators", "value": f"{stats['operators']}", "color": self.colors['info'], "icon": "👥"}
        ]
        
        for i, card_data in enumerate(stat_cards):
            card = self.create_stat_card(stats_frame, card_data)
            padx = (0, 15) if i < 3 else (0, 0)
            card.pack(side='left', fill='both', expand=True, padx=padx)

    def create_stat_card(self, parent, data):
        card = tk.Frame(parent, bg=self.colors['bg_card'], bd=1, relief='flat', highlightbackground=self.colors['border_dark'], highlightthickness=1, height=90)
        card.pack_propagate(False)
        
        content = tk.Frame(card, bg=self.colors['bg_card'], padx=12, pady=10)
        content.pack(fill='both', expand=True)
        
        header = tk.Frame(content, bg=self.colors['bg_card'])
        header.pack(fill='x', pady=(0, 3))
        
        icon = tk.Label(header, text=data['icon'], font=('Segoe UI Symbol', 18), bg=self.colors['bg_card'], fg=data['color'])
        icon.pack(side='left')
        
        title = tk.Label(header, text=data['title'], font=self.theme.get_font(), bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
        title.pack(side='left', padx=(8, 0))
        
        value_label = tk.Label(content, text=data['value'], font=self.theme.get_font(3, bold=True), bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        value_label.pack(expand=True)
        
        return card

    def create_card(self, parent, title):
        card = tk.Frame(parent, bg=self.colors['bg_card'], bd=1, relief='flat', highlightbackground=self.colors['border_dark'], highlightthickness=1)
        
        header = tk.Frame(card, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=15, pady=8)
        
        title_label = tk.Label(header, text=title, font=self.theme.get_font(2, bold=True), bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card

    def create_modern_button(self, parent, text, bg_color, command=None, width=None):
        btn = tk.Button(parent, text=text, font=self.theme.get_font(0, bold=True), bg=bg_color, fg='white', padx=10 if not width else 6, pady=5, bd=0, cursor='hand2', width=width, command=command)
        
        def on_enter(e):
            btn.configure(bg=self.theme.lighten_color(bg_color, 10))
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def toggle_maximize(self):
        if self.maximized:
            self.reports_window.attributes('-fullscreen', False)
            self.reports_window.geometry("1200x800")
            self.maximized = False
            self.maximize_btn.configure(text="⛶")
        else:
            self.reports_window.attributes('-fullscreen', True)
            self.maximized = True
            self.maximize_btn.configure(text="🗗")

    def _build_summary_tab(self):
        canvas_frame = tk.Frame(self.summary_tab, bg=self.colors['bg_main'])
        canvas_frame.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_main'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_main'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        charts_container = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=10, pady=10)
        charts_container.pack(fill='both', expand=True)
        
        row1 = tk.Frame(charts_container, bg=self.colors['bg_main'])
        row1.pack(fill='both', expand=True, pady=(0, 10))
        row1.grid_rowconfigure(0, weight=1)
        row1.grid_columnconfigure(0, weight=1)
        row1.grid_columnconfigure(1, weight=1)
        
        left_chart_card = self.create_card(row1, "📈 Daily Load Weight Trend")
        left_chart_card.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
        self.left_chart_frame = tk.Frame(left_chart_card, bg=self.colors['bg_card'])
        self.left_chart_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        right_chart_card = self.create_card(row1, "📊 Material Distribution (Load)")
        right_chart_card.grid(row=0, column=1, sticky='nsew', padx=(5, 0))
        self.right_chart_frame = tk.Frame(right_chart_card, bg=self.colors['bg_card'])
        self.right_chart_frame.pack(fill='both', expand=True, padx=10, pady=10)

    def _build_details_tab(self):
        table_container = tk.Frame(self.details_tab, bg=self.colors['bg_main'])
        table_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        tree_frame = tk.Frame(table_container, bg=self.colors['bg_main'])
        tree_frame.pack(fill='both', expand=True)
        
        v_scrollbar = tk.Scrollbar(tree_frame, orient="vertical")
        h_scrollbar = tk.Scrollbar(tree_frame, orient="horizontal")
        
        columns = ('ID', 'Date', 'Truck', 'Material', 'Load', 'Unload', 'Net', 'Operator', 'Status')
        
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                                yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set,
                                height=20)
        
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Treeview.Heading",
                       background=self.colors['primary'],
                       foreground='white',
                       font=self.theme.get_font(0, bold=True),
                       relief='flat',
                       borderwidth=0)
        
        style.map("Treeview.Heading",
                 background=[('active', self.theme.lighten_color(self.colors['primary'], 10))])
        
        style.configure("Treeview",
                       background=self.colors['bg_light'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_light'],
                       borderwidth=0,
                       rowheight=25)
        
        style.map("Treeview",
                 background=[('selected', self.colors['primary'])],
                 foreground=[('selected', 'white')])
        
        headings = {
            'ID': 'ID',
            'Date': 'Date',
            'Truck': 'Truck No',
            'Material': 'Material',
            'Load': 'Load (kg)',
            'Unload': 'Unload (kg)',
            'Net': 'Net (kg)',
            'Operator': 'Operator',
            'Status': 'Status'
        }
        
        column_widths = {
            'ID': 60,
            'Date': 100,
            'Truck': 100,
            'Material': 120,
            'Load': 90,
            'Unload': 90,
            'Net': 90,
            'Operator': 100,
            'Status': 80
        }
        
        for col, text in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=column_widths.get(col, 100), anchor='center')
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    def apply_filters(self):
        try:
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            operator_filter = self.operator_var.get()
            
            filtered_reports = []
            for report in self.current_reports:
                report_date_str = report.get('load_time', '')
                date_match = True
                
                if start_date and end_date and report_date_str:
                    try:
                        report_dt = DateUtils.parse_date(report_date_str)
                        if report_dt:
                            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                            date_match = start_dt.date() <= report_dt.date() <= end_dt.date()
                    except ValueError:
                        pass
                
                operator_match = True
                if operator_filter and operator_filter != 'All Operators':
                    operator = report.get('load_operator', '')
                    operator_match = operator_filter == operator
                
                if date_match and operator_match:
                    filtered_reports.append(report)
            
            self.filtered_reports = filtered_reports
            self._update_display(filtered_reports)
            
            # Update stat cards
            stats = self._calculate_metrics(filtered_reports)
            self._update_stat_cards(stats)
            
        except Exception as e:
            messagebox.showerror("Filter Error", f"Error applying filters: {str(e)}")
    
    def _update_stat_cards(self, stats):
        """Update the stat cards with new values"""
        try:
            # Find the stats frame and update its children
            for widget in self.reports_window.winfo_children():
                if isinstance(widget, tk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Frame) and child.winfo_children():
                            for card in child.winfo_children():
                                if isinstance(card, tk.Frame):
                                    for content in card.winfo_children():
                                        if isinstance(content, tk.Frame):
                                            for label in content.winfo_children():
                                                if isinstance(label, tk.Label):
                                                    text = label.cget('text')
                                                    if text == "📊":
                                                        # Find the value label in the same card
                                                        for val_label in content.winfo_children():
                                                            if isinstance(val_label, tk.Label) and val_label != label:
                                                                if val_label.cget('text') != "Total Records" and val_label.cget('text') != "Load Weight" and val_label.cget('text') != "Unload Weight" and val_label.cget('text') != "Operators":
                                                                    val_label.config(text=f"{stats['total']:,}")
                                                    elif text == "⬇️":
                                                        for val_label in content.winfo_children():
                                                            if isinstance(val_label, tk.Label) and val_label != label:
                                                                if val_label.cget('text') != "Total Records" and val_label.cget('text') != "Load Weight" and val_label.cget('text') != "Unload Weight" and val_label.cget('text') != "Operators":
                                                                    val_label.config(text=f"{stats['load_weight']:,.0f} kg")
                                                    elif text == "⬆️":
                                                        for val_label in content.winfo_children():
                                                            if isinstance(val_label, tk.Label) and val_label != label:
                                                                if val_label.cget('text') != "Total Records" and val_label.cget('text') != "Load Weight" and val_label.cget('text') != "Unload Weight" and val_label.cget('text') != "Operators":
                                                                    val_label.config(text=f"{stats['unload_weight']:,.0f} kg")
                                                    elif text == "👥":
                                                        for val_label in content.winfo_children():
                                                            if isinstance(val_label, tk.Label) and val_label != label:
                                                                if val_label.cget('text') != "Total Records" and val_label.cget('text') != "Load Weight" and val_label.cget('text') != "Unload Weight" and val_label.cget('text') != "Operators":
                                                                    val_label.config(text=f"{stats['operators']}")
        except Exception as e:
            print(f"Error updating stat cards: {e}")

    def _update_display(self, reports):
        self.status_label.config(text=f"Find: {len(reports)} records")
        self._update_summary(reports)
        self._update_details(reports)

    def _update_summary(self, reports):
        self._update_charts(reports)

    def _update_charts(self, reports):
        if not reports:
            for widget in self.left_chart_frame.winfo_children():
                widget.destroy()
            for widget in self.right_chart_frame.winfo_children():
                widget.destroy()
            tk.Label(self.left_chart_frame, text="No data available", bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(expand=True)
            tk.Label(self.right_chart_frame, text="No data available", bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(expand=True)
            return
        
        for widget in self.left_chart_frame.winfo_children():
            widget.destroy()
        for widget in self.right_chart_frame.winfo_children():
            widget.destroy()
        
        self._create_trend_chart(reports)
        self._create_material_chart(reports)

    def _create_trend_chart(self, reports):
        try:
            daily_load = defaultdict(float)
            for report in reports:
                date_str = report.get('load_time', '')
                if date_str:
                    report_dt = DateUtils.parse_date(date_str)
                    if report_dt:
                        date_key = report_dt.strftime('%m-%d')
                        gross = self.safe_float(report.get('gross_weight', 0))
                        tare = self.safe_float(report.get('tare_weight', 0))
                        load_weight, unload_weight = self.calculate_load_unload(gross, tare)
                        daily_load[date_key] += load_weight
            
            if not daily_load:
                tk.Label(self.left_chart_frame, text="No trend data", bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(expand=True)
                return
            
            dates = sorted(daily_load.keys())[-7:]
            weights = [daily_load[date] for date in dates]
            
            fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.colors['bg_card'])
            ax.bar(dates, weights, color=self.colors['primary'], alpha=0.7)
            ax.set_title('Daily Load Weight', color=self.colors['text_primary'], fontsize=10)
            ax.set_ylabel('Weight (kg)', color=self.colors['text_secondary'], fontsize=9)
            ax.tick_params(axis='x', rotation=45, colors=self.colors['text_secondary'], labelsize=8)
            ax.tick_params(axis='y', colors=self.colors['text_secondary'], labelsize=8)
            ax.set_facecolor(self.colors['bg_card'])
            
            fig.patch.set_facecolor(self.colors['bg_card'])
            fig.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, self.left_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            print(f"Trend chart error: {e}")
            tk.Label(self.left_chart_frame, text="Chart error", bg=self.colors['bg_card'], fg=self.colors['error']).pack(expand=True)

    def _create_material_chart(self, reports):
        try:
            material_load = defaultdict(float)
            for report in reports:
                material = report.get('material_name', 'Unknown')
                if len(material) > 15:
                    material = material[:12] + "..."
                gross = self.safe_float(report.get('gross_weight', 0))
                tare = self.safe_float(report.get('tare_weight', 0))
                load_weight, unload_weight = self.calculate_load_unload(gross, tare)
                material_load[material] += load_weight
            
            if not material_load:
                tk.Label(self.right_chart_frame, text="No material data", bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(expand=True)
                return
            
            top_materials = sorted(material_load.items(), key=lambda x: x[1], reverse=True)[:4]
            labels = [mat[0] for mat in top_materials]
            sizes = [mat[1] for mat in top_materials]
            
            fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.colors['bg_card'])
            colors_list = [self.colors['primary'], self.colors['success'], self.colors['warning'], self.colors['info']]
            ax.pie(sizes, labels=labels, autopct='%1.0f%%', startangle=90, colors=colors_list, textprops={'color': self.colors['text_primary'], 'fontsize': 8})
            ax.set_title('Material Distribution (Load)', color=self.colors['text_primary'], fontsize=10)
            
            fig.patch.set_facecolor(self.colors['bg_card'])
            fig.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, self.right_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            print(f"Material chart error: {e}")
            tk.Label(self.right_chart_frame, text="Chart error", bg=self.colors['bg_card'], fg=self.colors['error']).pack(expand=True)

    def _update_details(self, reports):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for report in reports:
            gross = self.safe_float(report.get('gross_weight', 0))
            tare = self.safe_float(report.get('tare_weight', 0))
            
            # Calculate Load (bigger) and Unload (smaller)
            load_weight, unload_weight = self.calculate_load_unload(gross, tare)
            net_weight = load_weight - unload_weight
            
            date_str = report.get('load_time', '')
            display_date = '---'
            if date_str:
                report_dt = DateUtils.parse_date(date_str)
                if report_dt:
                    display_date = report_dt.strftime('%d:%m:%y')
                else:
                    display_date = date_str[:10]
            
            status = "🟢 New"
            if load_weight > 0 and unload_weight > 0:
                status = "✅ Completed"
            elif load_weight > 0:
                status = "🟡 Loaded"
            
            self.tree.insert('', 'end', values=(
                report.get('id', '---'),
                display_date,
                report.get('truck_number', '---'),
                report.get('material_name', '---'),
                f"{load_weight:,.0f}",
                f"{unload_weight:,.0f}",
                f"{net_weight:,.0f}",
                report.get('load_operator', '---'),
                status
            ))

    def _calculate_metrics(self, reports):
        """Calculate metrics - Load = bigger weight, Unload = smaller weight"""
        if not reports:
            return {'total': 0, 'load_weight': 0, 'unload_weight': 0, 'operators': 0}
        
        total_load = 0
        total_unload = 0
        operators = set()
        
        for report in reports:
            gross = self.safe_float(report.get('gross_weight', 0))
            tare = self.safe_float(report.get('tare_weight', 0))
            
            # Determine which is Load (bigger) and Unload (smaller)
            if gross >= tare:
                load_weight = gross
                unload_weight = tare
            else:
                load_weight = tare
                unload_weight = gross
            
            total_load += load_weight
            total_unload += unload_weight
            
            operator = report.get('load_operator', '')
            if operator:
                operators.add(operator)
        
        return {
            'total': len(reports),
            'load_weight': total_load,
            'unload_weight': total_unload,
            'operators': len(operators)
        }

    def set_today_filter(self):
        today = datetime.now().strftime('%Y-%m-%d')
        self.start_date_var.set(today)
        self.end_date_var.set(today)
        self.apply_filters()

    def set_week_filter(self):
        end = datetime.now()
        start = end - timedelta(days=7)
        self.start_date_var.set(start.strftime('%Y-%m-%d'))
        self.end_date_var.set(end.strftime('%Y-%m-%d'))
        self.apply_filters()

    def set_month_filter(self):
        end = datetime.now()
        start = end - timedelta(days=30)
        self.start_date_var.set(start.strftime('%Y-%m-%d'))
        self.end_date_var.set(end.strftime('%Y-%m-%d'))
        self.apply_filters()

    def set_all_filter(self):
        dates = []
        for report in self.current_reports:
            date_str = report.get('load_time', '')
            if date_str:
                report_dt = DateUtils.parse_date(date_str)
                if report_dt:
                    dates.append(report_dt)
        
        if dates:
            start_date = min(dates).strftime('%Y-%m-%d')
            end_date = max(dates).strftime('%Y-%m-%d')
        else:
            start_date = '2024-01-01'
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        self.start_date_var.set(start_date)
        self.end_date_var.set(end_date)
        self.apply_filters()

    def reset_filters(self):
        self.start_date_var.set((datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        self.end_date_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.operator_var.set('All Operators')
        self.apply_filters()

    def export_excel(self):
        """Excel export using CSV (no openpyxl required)"""
        try:
            reports = self.filtered_reports if self.filtered_reports else self.current_reports
            if not reports:
                messagebox.showwarning("No Data", "No data to export!")
                return
        
            default_filename = f"scale_report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Report As",
                initialfile=default_filename
            )
        
            if not filename:
                return
        
            # If user wants .xlsx, change extension to .csv (pandas requires openpyxl)
            if filename.endswith('.xlsx'):
                filename = filename[:-5] + '.csv'
                messagebox.showinfo("Note", "Saved as CSV format. Use Excel to open it.")
        
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
            
                # Write headers
                headers = ['ID', 'Date', 'Truck', 'Material', 'Load (kg)', 'Unload (kg)', 'Net (kg)', 'Operator']
                writer.writerow(headers)
            
                # Write data
                for report in reports:
                    gross = self.safe_float(report.get('gross_weight', 0))
                    tare = self.safe_float(report.get('tare_weight', 0))
                
                    load_weight, unload_weight = self.calculate_load_unload(gross, tare)
                    net_weight = load_weight - unload_weight
                
                    date_str = report.get('load_time', '')
                    display_date = ''
                    if date_str:
                        report_dt = DateUtils.parse_date(date_str)
                        if report_dt:
                            display_date = report_dt.strftime('%d:%m:%y')
                        else:
                            display_date = date_str[:10]
                
                    writer.writerow([
                        report.get('id', ''),
                        display_date,
                        report.get('truck_number', ''),
                        report.get('material_name', ''),
                        f"{load_weight:,.0f}",
                        f"{unload_weight:,.0f}",
                        f"{net_weight:,.0f}",
                        report.get('load_operator', '')
                    ])
        
            messagebox.showinfo("Export Successful", f"Report saved to:\n{filename}")
        
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export:\n{str(e)}")
    

    def export_pdf(self):
        try:
            reports = self.filtered_reports if self.filtered_reports else self.current_reports
            if not reports:
                messagebox.showwarning("No Data", "No data to export!")
                return
            
            default_filename = f"scale_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
            filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")], title="Save PDF Report As", initialfile=default_filename)
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            title = Paragraph("Scale Matrix Pro - Weighment Report", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            summary_text = f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>Total Records: {len(reports)}<br/>Date Range: {self.start_date_var.get()} to {self.end_date_var.get()}<br/>"
            operator_filter = self.operator_var.get()
            if operator_filter != 'All Operators':
                summary_text += f"Operator: {operator_filter}<br/>"
            
            summary = Paragraph(summary_text, styles['Normal'])
            elements.append(summary)
            elements.append(Spacer(1, 12))
            
            table_data = [['ID', 'Date', 'Truck', 'Material', 'Load', 'Unload', 'Net', 'Operator']]
            
            for report in reports:
                gross = self.safe_float(report.get('gross_weight', 0))
                tare = self.safe_float(report.get('tare_weight', 0))
                
                load_weight, unload_weight = self.calculate_load_unload(gross, tare)
                net_weight = load_weight - unload_weight
                
                date_str = report.get('load_time', '')
                display_date = ''
                if date_str:
                    report_dt = DateUtils.parse_date(date_str)
                    if report_dt:
                        display_date = report_dt.strftime('%d:%m:%y')
                    else:
                        display_date = date_str[:10]
                
                table_data.append([
                    report.get('id', ''),
                    display_date,
                    report.get('truck_number', ''),
                    report.get('material_name', ''),
                    f"{load_weight:,.0f}",
                    f"{unload_weight:,.0f}",
                    f"{net_weight:,.0f}",
                    report.get('load_operator', '')
                ])
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            
            elements.append(table)
            doc.build(elements)
            messagebox.showinfo("Export Successful", f"PDF report saved to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export to PDF:\n{str(e)}")

    def load_weighments(self):
        try:
            if not os.path.exists(self.weighments_file):
                return []
            with open(self.weighments_file, 'r', encoding='utf-8') as f:
                return list(csv.DictReader(f))
        except Exception:
            return []

    def safe_float(self, value, default=0.0):
        try:
            return float(value) if value else default
        except (ValueError, TypeError):
            return default