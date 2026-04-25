# 📋 DETAILED RECORDS - Tabular Data View
# File: ui/detailed_records.py

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import csv
import os
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from utils.date_utils import DateUtils

class DetailedRecords:
    """Detailed Records View with Table - Separated from reports.py"""
    
    def __init__(self, app_controller):
        self.app = app_controller
        self.data_folder = "scale_data"
        self.weighments_file = os.path.join(self.data_folder, "weighments.csv")
        self.current_reports = []
        self.filtered_reports = []
        
        # Color scheme
        self.colors = {
            'primary': '#2A5C82',
            'primary_light': '#3A7CA5',
            'bg_dark': '#121826',
            'bg_main': '#1A2035',
            'bg_card': '#242B43',
            'bg_light': '#2D364E',
            'text_primary': '#FFFFFF',
            'text_secondary': '#B0B7C3',
            'text_muted': '#8A919E',
            'success': '#4CAF50',
            'warning': '#FF9800',
            'error': '#F44336',
            'info': '#2196F3',
            'border_dark': '#2D364E',
        }
        
    def show_records(self):
        """Show detailed records window"""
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
        self.window.title("📋 Detailed Records")
        self.window.configure(bg=self.colors['bg_main'])
        
        # Fullscreen like dashboard
        self.window.attributes('-fullscreen', True)
        self.window.bind('<Escape>', lambda e: self.window.destroy())
        
        # Main container
        main_container = tk.Frame(self.window, bg=self.colors['bg_main'], padx=20, pady=20)
        main_container.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(header_frame,
                              text="📋 DETAILED RECORDS",
                              font=('Segoe UI', 18, 'bold'),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Window controls
        control_frame = tk.Frame(header_frame, bg=self.colors['bg_main'])
        control_frame.pack(side='right')
        
        close_btn = self.create_button(control_frame,
                                      text="✕",
                                      bg_color=self.colors['error'],
                                      command=self.window.destroy,
                                      width=3)
        close_btn.pack(side='left', padx=2)
        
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
                font=('Segoe UI', 11),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left', padx=(0, 5))
        
        self.start_date_var = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        start_entry = tk.Entry(filter_row,
                              textvariable=self.start_date_var,
                              font=('Segoe UI', 11),
                              bg=self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              width=12,
                              relief='flat')
        start_entry.pack(side='left', padx=(0, 5))
        
        tk.Label(filter_row,
                text="to",
                font=('Segoe UI', 11),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left', padx=5)
        
        self.end_date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        end_entry = tk.Entry(filter_row,
                            textvariable=self.end_date_var,
                            font=('Segoe UI', 11),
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
                                          font=('Segoe UI', 11),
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
        
        # Print button
        print_btn = self.create_button(filter_row,
                                      text="🖨️ Print",
                                      bg_color=self.colors['info'],
                                      command=self.print_records,
                                      width=6)
        print_btn.pack(side='left', padx=2)
        
        # Status label
        self.status_label = tk.Label(filter_row,
                                    text=f"Showing: {len(self.current_reports)} records",
                                    font=('Segoe UI', 11),
                                    bg=self.colors['bg_card'],
                                    fg=self.colors['text_secondary'])
        self.status_label.pack(side='right')
        
        # Table container
        table_container = tk.Frame(main_container, bg=self.colors['bg_main'])
        table_container.pack(fill='both', expand=True)
        
        # Create treeview
        columns = ('ID', 'Date', 'Truck', 'Material', 'Gross', 'Tare', 'Net', 'Operator', 'Status')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Custom.Treeview",
                       background=self.colors['bg_light'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_light'],
                       borderwidth=0)
        style.configure("Custom.Treeview.Heading",
                       background=self.colors['primary'],
                       foreground='white',
                       relief='flat',
                       font=('Segoe UI', 10, 'bold'))
        
        self.tree = ttk.Treeview(table_container, columns=columns, show='headings',
                                style="Custom.Treeview", height=20)
        
        # Define headings
        headings = {
            'ID': 'ID',
            'Date': 'Date',
            'Truck': 'Truck No',
            'Material': 'Material',
            'Gross': 'Gross (kg)',
            'Tare': 'Tare (kg)',
            'Net': 'Net (kg)',
            'Operator': 'Operator',
            'Status': 'Status'
        }
        
        column_widths = {
            'ID': 60,
            'Date': 100,
            'Truck': 100,
            'Material': 120,
            'Gross': 90,
            'Tare': 90,
            'Net': 90,
            'Operator': 100,
            'Status': 80
        }
        
        for col, text in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=column_widths.get(col, 100), anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)
        
        # Bind double-click for details
        self.tree.bind('<Double-1>', self.show_record_details)
        
        # Load initial data
        self.apply_filters()
    
    def create_button(self, parent, text, bg_color, command=None, width=None):
        """Create modern button"""
        btn = tk.Button(parent,
                       text=text,
                       font=('Segoe UI', 10, 'bold'),
                       bg=bg_color,
                       fg='white',
                       padx=12 if not width else 8,
                       pady=8,
                       bd=0,
                       cursor='hand2',
                       width=width,
                       command=command)
        
        def on_enter(e):
            btn.configure(bg=self.lighten_color(bg_color, 10))
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def create_card(self, parent, title):
        """Create professional card"""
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
                              font=('Segoe UI', 14, 'bold'),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card
    
    def lighten_color(self, hex_color, percent):
        """Lighten hex color"""
        import colorsys
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        h, l, s = colorsys.rgb_to_hls(rgb[0]/255, rgb[1]/255, rgb[2]/255)
        l = min(1.0, l * (1 + percent/100))
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}'
    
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
            self.update_table(filtered_reports)
            
        except Exception as e:
            messagebox.showerror("Filter Error", str(e))
    
    def update_table(self, reports):
        """Update table with filtered data"""
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Populate with filtered data
        for report in reports:
            gross = int(self.safe_float(report.get('gross_weight', 0)))
            tare = int(self.safe_float(report.get('tare_weight', 0)))
            net = gross - tare
            
            date_str = report.get('load_time', '')
            display_date = '---'
            if date_str:
                report_dt = DateUtils.parse_date(date_str)
                if report_dt:
                    display_date = report_dt.strftime('%d:%m:%y')
                else:
                    display_date = date_str[:10]
            
            # Determine status
            status = "🟢 New"
            if gross > 0 and tare > 0:
                status = "✅ Completed"
            elif gross > 0:
                status = "🟡 Loaded"
            
            self.tree.insert('', 'end', values=(
                report.get('id', '---'),
                display_date,
                report.get('truck_number', '---'),
                report.get('material_name', '---'),
                f"{gross:,}",
                f"{tare:,}",
                f"{net:,}",
                report.get('load_operator', '---'),
                status
            ))
    
    def show_record_details(self, event):
        """Show detailed record on double-click"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        
        # Find the full record
        record_id = values[0]
        record = None
        for r in self.filtered_reports:
            if r.get('id') == record_id:
                record = r
                break
        
        if not record:
            return
        
        # Create details dialog
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Record Details - ID: {record_id}")
        dialog.geometry("400x500")
        dialog.configure(bg=self.colors['bg_main'])
        dialog.transient(self.window)
        dialog.grab_set()
        
        # Center
        dialog.update_idletasks()
        x = self.window.winfo_x() + (self.window.winfo_width() - 400) // 2
        y = self.window.winfo_y() + (self.window.winfo_height() - 500) // 2
        dialog.geometry(f"400x500+{x}+{y}")
        
        # Content
        main = tk.Frame(dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main.pack(fill='both', expand=True)
        
        tk.Label(main,
                text=f"Record Details - #{record_id}",
                font=('Segoe UI', 14, 'bold'),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(pady=(0, 15))
        
        # Details frame
        details_frame = tk.Frame(main, bg=self.colors['bg_card'], padx=15, pady=15)
        details_frame.pack(fill='both', expand=True)
        
        # Display all fields
        fields = [
            ('ID', 'id'),
            ('Date', 'load_time'),
            ('Truck Number', 'truck_number'),
            ('Material', 'material_name'),
            ('Seller', 'seller_name'),
            ('Customer', 'customer_name'),
            ('Gross Weight', 'gross_weight'),
            ('Tare Weight', 'tare_weight'),
            ('Net Weight', None),  # Calculate
            ('Scale Charge', 'scale_charge'),
            ('Price/kg', 'price_per_kg'),
            ('Reduction %', 'reduction_percent'),
            ('Dust', 'dust'),
            ('Quantity', 'quantity'),
            ('Load Operator', 'load_operator'),
            ('Unload Operator', 'unload_operator')
        ]
        
        for label, key in fields:
            frame = tk.Frame(details_frame, bg=self.colors['bg_card'])
            frame.pack(fill='x', pady=2)
            
            tk.Label(frame,
                    text=f"{label}:",
                    font=('Segoe UI', 10, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_secondary'],
                    width=15,
                    anchor='w').pack(side='left')
            
            if key is None:  # Net weight
                gross = self.safe_float(record.get('gross_weight', 0))
                tare = self.safe_float(record.get('tare_weight', 0))
                value = f"{gross - tare:,.0f} kg"
            else:
                value = record.get(key, '---')
            
            tk.Label(frame,
                    text=str(value),
                    font=('Segoe UI', 10),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary'],
                    anchor='w').pack(side='left', padx=(10, 0))
        
        # Close button
        close_btn = self.create_button(main,
                                      text="Close",
                                      bg_color=self.colors['primary'],
                                      command=dialog.destroy)
        close_btn.pack(pady=(15, 0))
    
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
                initialfile=f"records_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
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
                    report.get('truck_number', ''),
                    report.get('material_name', ''),
                    gross,
                    tare,
                    net,
                    report.get('load_operator', '')
                ])
            
            df = pd.DataFrame(data, columns=['ID', 'Date', 'Truck', 'Material', 'Gross', 'Tare', 'Net', 'Operator'])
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
                initialfile=f"records_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
            )
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            title = Paragraph("Scale Matrix Pro - Detailed Records", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            summary = Paragraph(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>"
                               f"Total Records: {len(reports)}<br/>"
                               f"Date Range: {self.start_date_var.get()} to {self.end_date_var.get()}",
                               styles['Normal'])
            elements.append(summary)
            elements.append(Spacer(1, 12))
            
            table_data = [['ID', 'Date', 'Truck', 'Material', 'Gross', 'Tare', 'Net', 'Operator']]
            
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
                    report.get('truck_number', ''),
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
    
    def print_records(self):
        """Print records"""
        try:
            # Simple print simulation
            messagebox.showinfo("Print", "Print dialog would open here.\n\nIn a full application, this would send the current view to printer.")
        except Exception as e:
            messagebox.showerror("Error", f"Print failed:\n{str(e)}")
    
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