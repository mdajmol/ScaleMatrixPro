# 📈 ANALYTICS DASHBOARD - Charts and Analytics View (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import csv
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import defaultdict
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import warnings
warnings.filterwarnings('ignore')

from utils.date_utils import DateUtils
from utils.theme_manager import ThemeManager

class AnalyticsDashboard:
    """Analytics Dashboard with Charts - Theme Integrated"""
    
    def __init__(self, app_controller):
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.data_folder = "scale_data"
        self.weighments_file = os.path.join(self.data_folder, "weighments.csv")
        self.current_reports = []
        self.filtered_reports = []
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
    
    def apply_theme(self):
        """Apply current theme to all widgets"""
        # Refresh colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Recreate window with new theme
        if hasattr(self, 'window') and self.window:
            self.recreate_window()
    
    def recreate_window(self):
        """Recreate the window with new theme"""
        if hasattr(self, 'window') and self.window:
            # Destroy old window
            self.window.destroy()
            # Create new window
            self.show_dashboard()
    
    def show_dashboard(self):
        """Show analytics dashboard window"""
        try:
            self.current_reports = self.load_weighments()
            if not self.current_reports:
                messagebox.showinfo("No Data", "No scale records found yet.")
                return
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load data:\n{str(e)}")
            return

        # Create window
        self.window = tk.Toplevel(self.app.root)
        self.window.title("📈 Analytics Dashboard")
        self.window.configure(bg=self.colors['bg_main'])
        
        # Handle window close
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Fullscreen like dashboard
        self.window.attributes('-fullscreen', True)
        self.window.bind('<Escape>', lambda e: self.on_close())
        
        # Main container
        main_container = tk.Frame(self.window, bg=self.colors['bg_main'], padx=20, pady=20)
        main_container.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(header_frame,
                              text="📈 ANALYTICS DASHBOARD",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Window controls
        control_frame = tk.Frame(header_frame, bg=self.colors['bg_main'])
        control_frame.pack(side='right')
        
        close_btn = self.create_button(control_frame,
                                      text="✕",
                                      bg_color=self.colors['error'],
                                      command=self.on_close,
                                      width=3)
        close_btn.pack(side='left', padx=2)
        
        # Quick Stats Cards
        self.create_quick_stats(main_container)
        
        # Filter Section
        filter_card = self.create_card(main_container, "🔍 FILTER OPTIONS")
        filter_card.pack(fill='x', pady=(0, 20))
        
        filter_content = tk.Frame(filter_card, bg=self.colors['bg_card'], padx=20, pady=15)
        filter_content.pack(fill='x')
        
        filter_row = tk.Frame(filter_content, bg=self.colors['bg_card'])
        filter_row.pack(fill='x')
        
        # Date Range
        tk.Label(filter_row,
                text="Date Range:",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left', padx=(0, 5))
        
        self.start_date_var = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        start_entry = tk.Entry(filter_row,
                              textvariable=self.start_date_var,
                              font=self.theme.get_font(),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=12,
                              relief='flat')
        start_entry.pack(side='left', padx=(0, 5))
        
        tk.Label(filter_row,
                text="to",
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left', padx=5)
        
        self.end_date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        end_entry = tk.Entry(filter_row,
                            textvariable=self.end_date_var,
                            font=self.theme.get_font(),
                            bg=self.colors['bg_light'],
                            fg=self.colors['text_primary'],
                            width=12,
                            relief='flat')
        end_entry.pack(side='left', padx=(5, 10))
        
        # Quick date buttons
        quick_buttons = [
            ("Today", self.set_today_filter),
            ("Week", self.set_week_filter),
            ("Month", self.set_month_filter),
            ("All", self.set_all_filter)
        ]
        
        for text, command in quick_buttons:
            btn = self.create_button(filter_row,
                                   text=text,
                                   bg_color=self.colors['primary'],
                                   command=command,
                                   width=6)
            btn.pack(side='left', padx=2)
        
        # Operator Filter
        self.operator_var = tk.StringVar()
        self.operator_combo = ttk.Combobox(filter_row,
                                          textvariable=self.operator_var,
                                          font=self.theme.get_font(),
                                          state='readonly',
                                          width=15)
        
        operator_values = ['All Operators'] + sorted(list(set(
            r.get('load_operator', '') for r in self.current_reports 
            if r.get('load_operator') and r.get('load_operator').strip()
        )))
        self.operator_combo['values'] = operator_values
        self.operator_combo.set('All Operators')
        self.operator_combo.pack(side='left', padx=(0, 8))
        
        # Apply button
        apply_btn = self.create_button(filter_row,
                                      text="Apply",
                                      bg_color=self.colors['success'],
                                      command=self.apply_filters,
                                      width=6)
        apply_btn.pack(side='left', padx=1)
        
        # Reset button
        reset_btn = self.create_button(filter_row,
                                      text="Reset",
                                      bg_color=self.colors['warning'],
                                      command=self.reset_filters,
                                      width=6)
        reset_btn.pack(side='left', padx=2)
        
        # Export buttons
        excel_btn = self.create_button(filter_row,
                                      text="Excel",
                                      bg_color='#27ae60',
                                      command=self.export_excel,
                                      width=6)
        excel_btn.pack(side='left', padx=2)
        
        pdf_btn = self.create_button(filter_row,
                                    text="PDF",
                                    bg_color='#e74c3c',
                                    command=self.export_pdf,
                                    width=6)
        pdf_btn.pack(side='left', padx=2)
        
        # Status label
        self.status_label = tk.Label(filter_row,
                                    text=f"Showing: {len(self.current_reports)} records",
                                    font=self.theme.get_font(),
                                    bg=self.colors['bg_card'],
                                    fg=self.colors['text_secondary'])
        self.status_label.pack(side='right')
        
        # Charts container
        charts_container = tk.Frame(main_container, bg=self.colors['bg_main'])
        charts_container.pack(fill='both', expand=True)
        
        # Row 1: Two charts side by side
        row1 = tk.Frame(charts_container, bg=self.colors['bg_main'])
        row1.pack(fill='both', expand=True, pady=(0, 10))
        row1.grid_rowconfigure(0, weight=1)
        row1.grid_columnconfigure(0, weight=1)
        row1.grid_columnconfigure(1, weight=1)
        
        # Left chart - Daily Trends
        left_chart_card = self.create_card(row1, "📈 Daily Weight Trends")
        left_chart_card.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
        
        self.left_chart_frame = tk.Frame(left_chart_card, bg=self.colors['bg_card'])
        self.left_chart_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Right chart - Material Distribution
        right_chart_card = self.create_card(row1, "📊 Material Distribution")
        right_chart_card.grid(row=0, column=1, sticky='nsew', padx=(5, 0))
        
        self.right_chart_frame = tk.Frame(right_chart_card, bg=self.colors['bg_card'])
        self.right_chart_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Row 2: Operator Performance
        row2 = tk.Frame(charts_container, bg=self.colors['bg_main'])
        row2.pack(fill='both', expand=True, pady=(10, 0))
        
        operator_card = self.create_card(row2, "👥 Operator Performance")
        operator_card.pack(fill='both', expand=True)
        
        self.operator_frame = tk.Frame(operator_card, bg=self.colors['bg_card'])
        self.operator_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Load initial data
        self.apply_filters()
    
    def on_close(self):
        """Handle window close - unregister from theme manager"""
        self.theme.unregister_window(self)
        if hasattr(self, 'window'):
            self.window.destroy()
    
    def create_button(self, parent, text, bg_color, command=None, width=None):
        """Create modern button with theme colors"""
        btn = tk.Button(parent,
                       text=text,
                       font=self.theme.get_font(0, bold=True),
                       bg=bg_color,
                       fg='white',
                       padx=12 if not width else 8,
                       pady=8,
                       bd=0,
                       cursor='hand2',
                       width=width,
                       command=command)
        
        def on_enter(e):
            btn.configure(bg=self.theme.lighten_color(bg_color, 10))
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def create_card(self, parent, title):
        """Create professional card with theme colors"""
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=1,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1)
        
        header = tk.Frame(card, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=20, pady=15)
        
        title_label = tk.Label(header,
                              text=title,
                              font=self.theme.get_font(2, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card
    
    def create_quick_stats(self, parent):
        """Create quick statistics cards"""
        stats_frame = tk.Frame(parent, bg=self.colors['bg_main'])
        stats_frame.pack(fill='x', pady=(0, 20))
        
        stats = self._calculate_metrics(self.current_reports)
        
        stat_cards = [
            {"title": "Total Records", "value": f"{stats['total']:,}", "color": self.colors['primary'], "icon": "📊"},
            {"title": "Total Weight", "value": f"{stats['net_weight']:,.0f} kg", "color": self.colors['success'], "icon": "⚖️"},
            {"title": "Avg Weight", "value": f"{stats['avg_weight']:,.0f} kg", "color": self.colors['info'], "icon": "📈"},
            {"title": "Operators", "value": f"{stats['operators']}", "color": self.colors['warning'], "icon": "👥"}
        ]
        
        for i, card_data in enumerate(stat_cards):
            card = self.create_stat_card(stats_frame, card_data)
            padx = (0, 15) if i < 3 else (0, 0)
            card.pack(side='left', fill='both', expand=True, padx=padx)
    
    def create_stat_card(self, parent, data):
        """Create stat card with theme colors"""
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=1,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1,
                       height=100)
        card.pack_propagate(False)
        
        content = tk.Frame(card, bg=self.colors['bg_card'], padx=15, pady=15)
        content.pack(fill='both', expand=True)
        
        header = tk.Frame(content, bg=self.colors['bg_card'])
        header.pack(fill='x', pady=(0, 5))
        
        tk.Label(header,
                text=data['icon'],
                font=('Segoe UI Symbol', 20),
                bg=self.colors['bg_card'],
                fg=data['color']).pack(side='left')
        
        tk.Label(header,
                text=data['title'],
                font=self.theme.get_font(),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left', padx=(10, 0))
        
        tk.Label(content,
                text=data['value'],
                font=self.theme.get_font(4, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(expand=True)
        
        return card
    
    def apply_filters(self):
        """Apply date and operator filters"""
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
                    except:
                        pass
                
                operator_match = True
                if operator_filter and operator_filter != 'All Operators':
                    operator = report.get('load_operator', '')
                    operator_match = operator_filter == operator
                
                if date_match and operator_match:
                    filtered_reports.append(report)
            
            self.filtered_reports = filtered_reports
            self.status_label.config(text=f"Find: {len(filtered_reports)} records")
            self._update_charts(filtered_reports)
            
        except Exception as e:
            messagebox.showerror("Filter Error", str(e))
    
    def _update_charts(self, reports):
        """Update all charts"""
        # Clear frames
        for widget in self.left_chart_frame.winfo_children():
            widget.destroy()
        for widget in self.right_chart_frame.winfo_children():
            widget.destroy()
        for widget in self.operator_frame.winfo_children():
            widget.destroy()
        
        if not reports:
            for frame in [self.left_chart_frame, self.right_chart_frame, self.operator_frame]:
                tk.Label(frame, text="No data available", 
                        bg=self.colors['bg_card'], 
                        fg=self.colors['text_secondary']).pack(expand=True)
            return
        
        self._create_trend_chart(reports)
        self._create_material_chart(reports)
        self._create_operator_chart(reports)
    
    def _create_trend_chart(self, reports):
        """Create daily trends chart"""
        try:
            daily_data = defaultdict(float)
            for report in reports:
                date_str = report.get('load_time', '')
                if date_str:
                    report_dt = DateUtils.parse_date(date_str)
                    if report_dt:
                        date_key = report_dt.strftime('%m-%d')
                        gross = self.safe_float(report.get('gross_weight', 0))
                        tare = self.safe_float(report.get('tare_weight', 0))
                        daily_data[date_key] += (gross - tare)
            
            if not daily_data:
                tk.Label(self.left_chart_frame, text="No trend data", 
                        bg=self.colors['bg_card'], 
                        fg=self.colors['text_secondary']).pack(expand=True)
                return
            
            dates = sorted(daily_data.keys())[-7:]
            weights = [daily_data[date] for date in dates]
            
            fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.colors['bg_card'])
            ax.bar(dates, weights, color=self.colors['primary'], alpha=0.7)
            ax.set_title('Daily Weight', color=self.colors['text_primary'], fontsize=10)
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
            tk.Label(self.left_chart_frame, text="Chart error", 
                    bg=self.colors['bg_card'], 
                    fg=self.colors['error']).pack(expand=True)
    
    def _create_material_chart(self, reports):
        """Create material distribution chart"""
        try:
            material_data = defaultdict(float)
            for report in reports:
                material = report.get('material_name', 'Unknown')
                if len(material) > 15:
                    material = material[:12] + "..."
                gross = self.safe_float(report.get('gross_weight', 0))
                tare = self.safe_float(report.get('tare_weight', 0))
                material_data[material] += (gross - tare)
            
            if not material_data:
                tk.Label(self.right_chart_frame, text="No material data", 
                        bg=self.colors['bg_card'], 
                        fg=self.colors['text_secondary']).pack(expand=True)
                return
            
            top_materials = sorted(material_data.items(), key=lambda x: x[1], reverse=True)[:4]
            labels = [mat[0] for mat in top_materials]
            sizes = [mat[1] for mat in top_materials]
            
            fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.colors['bg_card'])
            colors_list = [self.colors['primary'], self.colors['success'], 
                          self.colors['warning'], self.colors['info']]
            ax.pie(sizes, labels=labels, autopct='%1.0f%%', startangle=90,
                  colors=colors_list, textprops={'color': self.colors['text_primary'], 'fontsize': 8})
            ax.set_title('Material Distribution', color=self.colors['text_primary'], fontsize=10)
            
            fig.patch.set_facecolor(self.colors['bg_card'])
            fig.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, self.right_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            print(f"Material chart error: {e}")
            tk.Label(self.right_chart_frame, text="Chart error", 
                    bg=self.colors['bg_card'], 
                    fg=self.colors['error']).pack(expand=True)
    
    def _create_operator_chart(self, reports):
        """Create operator performance chart"""
        try:
            operator_data = defaultdict(lambda: {'count': 0, 'weight': 0})
            for report in reports:
                operator = report.get('load_operator', 'Unknown')
                gross = self.safe_float(report.get('gross_weight', 0))
                tare = self.safe_float(report.get('tare_weight', 0))
                operator_data[operator]['count'] += 1
                operator_data[operator]['weight'] += (gross - tare)
            
            if not operator_data:
                tk.Label(self.operator_frame, text="No operator data", 
                        bg=self.colors['bg_card'], 
                        fg=self.colors['text_secondary']).pack(expand=True)
                return
            
            # Style for treeview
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
            
            # Create treeview for operator stats
            columns = ('Operator', 'Scales', 'Total Weight', 'Avg Weight')
            tree = ttk.Treeview(self.operator_frame, columns=columns, show='headings', 
                               style="Analytics.Treeview", height=6)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120, anchor='center')
            
            for operator, data in operator_data.items():
                avg = data['weight'] / data['count'] if data['count'] > 0 else 0
                tree.insert('', 'end', values=(
                    operator,
                    data['count'],
                    f"{data['weight']:,.0f} kg",
                    f"{avg:,.0f} kg"
                ))
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(self.operator_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
        except Exception as e:
            print(f"Operator chart error: {e}")
    
    def _calculate_metrics(self, reports):
        """Calculate essential metrics"""
        if not reports:
            return {'total': 0, 'net_weight': 0, 'avg_weight': 0, 'operators': 0}
        
        total_net = 0
        operators = set()
        
        for report in reports:
            gross = self.safe_float(report.get('gross_weight', 0))
            tare = self.safe_float(report.get('tare_weight', 0))
            total_net += (gross - tare)
            
            operator = report.get('load_operator', '')
            if operator:
                operators.add(operator)
        
        avg_weight = total_net / len(reports) if reports else 0
        
        return {
            'total': len(reports),
            'net_weight': total_net,
            'avg_weight': avg_weight,
            'operators': len(operators)
        }
    
    def set_today_filter(self):
        """Set filter to today"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.start_date_var.set(today)
        self.end_date_var.set(today)
        self.apply_filters()
    
    def set_week_filter(self):
        """Set filter to this week"""
        end = datetime.now()
        start = end - timedelta(days=7)
        self.start_date_var.set(start.strftime('%Y-%m-%d'))
        self.end_date_var.set(end.strftime('%Y-%m-%d'))
        self.apply_filters()
    
    def set_month_filter(self):
        """Set filter to this month"""
        end = datetime.now()
        start = end - timedelta(days=30)
        self.start_date_var.set(start.strftime('%Y-%m-%d'))
        self.end_date_var.set(end.strftime('%Y-%m-%d'))
        self.apply_filters()
    
    def set_all_filter(self):
        """Set filter to all time"""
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
        """Reset all filters"""
        self.start_date_var.set((datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        self.end_date_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.operator_var.set('All Operators')
        self.apply_filters()
    
    def export_excel(self):
        """Export to Excel"""
        try:
            reports = self.filtered_reports if self.filtered_reports else self.current_reports
            if not reports:
                messagebox.showwarning("No Data", "No data to export!")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                title="Save Excel Report As",
                initialfile=f"analytics_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            )
            
            if not filename:
                return
            
            data = []
            for report in reports:
                gross = int(self.safe_float(report.get('gross_weight', 0)))
                tare = int(self.safe_float(report.get('tare_weight', 0)))
                net = gross - tare
                
                date_str = report.get('load_time', '')
                display_date = ''
                if date_str:
                    report_dt = DateUtils.parse_date(date_str)
                    if report_dt:
                        display_date = report_dt.strftime('%d:%m:%y')
                
                data.append([
                    report.get('id', ''),
                    display_date,
                    report.get('material_name', ''),
                    gross,
                    tare,
                    net,
                    report.get('load_operator', '')
                ])
            
            df = pd.DataFrame(data, columns=['ID', 'Date', 'Material', 'Gross', 'Tare', 'Net', 'Operator'])
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("Success", f"Exported to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")
    
    def export_pdf(self):
        """Export to PDF"""
        try:
            reports = self.filtered_reports if self.filtered_reports else self.current_reports
            if not reports:
                messagebox.showwarning("No Data", "No data to export!")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Save PDF Report As",
                initialfile=f"analytics_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
            )
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            title = Paragraph("Scale Matrix Pro - Analytics Report", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            summary = Paragraph(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>"
                               f"Total Records: {len(reports)}<br/>"
                               f"Date Range: {self.start_date_var.get()} to {self.end_date_var.get()}",
                               styles['Normal'])
            elements.append(summary)
            elements.append(Spacer(1, 12))
            
            table_data = [['ID', 'Date', 'Material', 'Gross', 'Tare', 'Net', 'Operator']]
            
            for report in reports:
                gross = int(self.safe_float(report.get('gross_weight', 0)))
                tare = int(self.safe_float(report.get('tare_weight', 0)))
                net = gross - tare
                
                date_str = report.get('load_time', '')
                display_date = ''
                if date_str:
                    report_dt = DateUtils.parse_date(date_str)
                    if report_dt:
                        display_date = report_dt.strftime('%d:%m:%y')
                
                table_data.append([
                    report.get('id', ''),
                    display_date,
                    report.get('material_name', ''),
                    str(gross),
                    str(tare),
                    str(net),
                    report.get('load_operator', '')
                ])
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            
            elements.append(table)
            doc.build(elements)
            
            messagebox.showinfo("Success", f"PDF saved to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")
    
    def load_weighments(self):
        """Load weighments from CSV"""
        try:
            if not os.path.exists(self.weighments_file):
                return []
            with open(self.weighments_file, 'r', encoding='utf-8') as f:
                return list(csv.DictReader(f))
        except Exception:
            return []
    
    def safe_float(self, value, default=0.0):
        """Safely convert to float"""
        try:
            return float(value) if value else default
        except:
            return default