# 🖨️ PRINTING SYSTEM - Generate and print scale slips (THEME INTEGRATED)
import tkinter as tk
import tempfile
import os
import threading
import webbrowser
import base64
from datetime import datetime
from tkinter import ttk, messagebox
import sys

from utils.theme_manager import ThemeManager

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

class PrintSlipManager:
    """Manage printing of scale slips with theme support"""
    
    def __init__(self, app_controller):
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.colors = self.theme.get_colors()
    
    def apply_theme(self):
        """Apply current theme to all widgets"""
        self.colors = self.theme.get_colors()
    
    def get_logo_base64(self):
        """Convert logo image to base64 for HTML embedding"""
        try:
            logo_path = "ui/logo.png"
            
            # Check if logo exists
            if os.path.exists(logo_path):
                with open(logo_path, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                return f"data:image/png;base64,{encoded_string}"
            
            # Try alternative path
            logo_path_alt = get_resource_path("ui/logo.png")
            if os.path.exists(logo_path_alt):
                with open(logo_path_alt, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                return f"data:image/png;base64,{encoded_string}"
            
            return None
        except Exception as e:
            print(f"⚠️ Error loading logo: {e}")
            return None
    
    def calculate_proper_weights(self, gross_weight, tare_weight):
        """Calculate proper weights ensuring net weight is always positive"""
        from core.scale_parser import ScaleParser
        
        # Convert to float safely
        gross_val = float(ScaleParser.safe_float_convert(gross_weight)) if gross_weight else 0
        tare_val = float(ScaleParser.safe_float_convert(tare_weight)) if tare_weight else 0
        
        # Identify which weight is actually gross (load) and which is tare (unload)
        # Bigger weight = Gross (Load), Smaller weight = Tare (Unload)
        if gross_val >= tare_val:
            actual_gross = gross_val
            actual_tare = tare_val
            gross_is_load = True
        else:
            # If weights are reversed, swap them
            actual_gross = tare_val
            actual_tare = gross_val
            gross_is_load = False
        
        net_weight = actual_gross - actual_tare  # This will always be positive or zero
        
        return {
            'gross_weight': actual_gross,
            'tare_weight': actual_tare,
            'net_weight': net_weight,
            'gross_is_load': gross_is_load,
            'original_gross': gross_val,
            'original_tare': tare_val
        }
    
    def format_weight_display(self, weight, include_unit=True):
        """Format weight with proper decimal places for values < 1 kg"""
        if weight is None or weight == 0:
            return '---' + (' Kg' if include_unit else '')
        
        # Show 3 decimal places for weights less than 1 kg, otherwise show integer
        if weight < 1:
            return f"{weight:.3f}" + (' Kg' if include_unit else '')
        else:
            return f"{weight:,.0f}" + (' Kg' if include_unit else '')
    
    def generate_print_content(self, scale_data):
        """Generate printable slip content - A5 LANDSCAPE - UPDATED FOR DD:MM:YY"""
        from core.scale_parser import ScaleParser
        from utils.date_utils import DateUtils
        
        gross_weight = scale_data.get('gross_weight', '')
        tare_weight = scale_data.get('tare_weight', '')
        
        # Use proper weight calculation
        weight_calc = self.calculate_proper_weights(gross_weight, tare_weight)
        
        gross_val = weight_calc['gross_weight']
        tare_val = weight_calc['tare_weight']
        net_weight = weight_calc['net_weight']
        gross_is_load = weight_calc['gross_is_load']
        
        load_time = scale_data.get('load_time', '')
        unload_time = scale_data.get('unload_time', '')
        
        # Format dates using DateUtils for DD:MM:YY format
        load_date_info = self.parse_date(load_time)
        unload_date_info = self.parse_date(unload_time)
        
        # Helper function for safe display
        def safe_display(value, default=''):
            if value is None or value == '':
                return default
            return str(value)
        
        # Get current date and time for footer in DD:MM:YY format
        current_time = DateUtils.get_current_datetime()
        
        # Determine weight type based on available weights
        if gross_weight and tare_weight:
            weight_type = "IN/OUT WEIGHT"
        elif gross_weight:
            weight_type = "IN WEIGHT"
        else:
            weight_type = "OUT WEIGHT"
        
        # Get quantity and unit from dashboard
        quantity = safe_display(scale_data.get('quantity', '0.00'), '0.00')
        quantity_unit = safe_display(scale_data.get('quantity_unit', 'kg'), 'kg')
        
        # Format weights with proper decimal places
        gross_display = self.format_weight_display(gross_val, include_unit=False) if gross_weight else '---'
        tare_display = self.format_weight_display(tare_val, include_unit=False) if tare_weight else '---'
        net_display = self.format_weight_display(net_weight, include_unit=False)
        
        # Create slip content
        slip_content = f"""
{''.join(['=' for _ in range(80)])}
{'MATADOR PLASTIC AND RUBBER INDUSTRIES LTD.'.center(80)}
{'Shahpur, Madhabpur, Habiganj'.center(80)}
{''.join(['=' for _ in range(80)])}

 Weight id           : {safe_display(scale_data.get('id'), '---').ljust(20)} Operator Name     : {safe_display(scale_data.get('load_operator'), '---')}
 Weight Type         : {weight_type.ljust(20)} Operator Name     : {safe_display(scale_data.get('unload_operator'), '---') if scale_data.get('tare_weight') else '---'}
 Material Name       : {safe_display(scale_data.get('material_name'), '---').ljust(20)} Seller Name       : {safe_display(scale_data.get('seller_name'), '---')}
 Quantity            : {f"{quantity} {quantity_unit}".ljust(20)} Seller Address    : {safe_display(scale_data.get('seller_address'), '---')}
 Driver Name         : {safe_display(scale_data.get('driver_name'), '---').ljust(20)} Customer Name     : {safe_display(scale_data.get('customer_name'), '---')}
 Truck Number        : {safe_display(scale_data.get('truck_number'), '---').ljust(20)} Customer Address  : {safe_display(scale_data.get('customer_address'), '---')}
 Challan No          : {safe_display(scale_data.get('challan_no'), '---').ljust(20)} Note              : {safe_display(scale_data.get('note', 'N/A'), 'N/A')}

{''.join(['-' for _ in range(80)])}
{'GROSS WEIGHT (LOAD)'.center(26)}{'TARE WEIGHT (UNLOAD)'.center(26)}{'NET WEIGHT'.center(28)}
{''.join(['-' for _ in range(80)])}
{'  Date: ' + load_date_info['date'].ljust(20)}{'Date: ' + unload_date_info['date'].ljust(20)}{''.ljust(28)}
{'  Time: ' + load_date_info['time'].ljust(20)}{'Time: ' + unload_date_info['time'].ljust(20)}{''.ljust(28)}
{f"{gross_display} Kg".center(26) if gross_weight else '---'.center(26)}{f"{tare_display} Kg".center(26) if tare_weight else '---'.center(26)}{f"{net_display} Kg".center(28)}
{''.join(['-' for _ in range(80)])}
{''.join(['' for _ in range(40)])} 
{'Generated on: ' + current_time.ljust(40)} {''.join(['_' for _ in range(20)])}

                                                        Operator Signature
"""
        return slip_content
    
    def parse_date(self, date_string):
        """Parse date string with DD:MM:YY format support"""
        if not date_string or date_string == '':
            return {'date': '--', 'time': '--'}
        
        # Use DateUtils for consistent parsing
        from utils.date_utils import DateUtils
        
        dt = DateUtils.parse_date(date_string)
        
        if dt:
            return {
                'date': dt.strftime('%d:%m:%y'),  # DD:MM:YY format
                'time': dt.strftime('%I:%M %p')
            }
        else:
            return {'date': '--', 'time': '--'}
    
    def generate_html_print_content(self, scale_data):
        """Generate HTML content for printing with DD:MM:YY format and decimal support"""
        from core.scale_parser import ScaleParser
        from utils.date_utils import DateUtils
        
        gross_weight = scale_data.get('gross_weight', '')
        tare_weight = scale_data.get('tare_weight', '')
        
        # Use proper weight calculation
        weight_calc = self.calculate_proper_weights(gross_weight, tare_weight)
        
        gross_val = weight_calc['gross_weight']
        tare_val = weight_calc['tare_weight']
        net_weight = weight_calc['net_weight']
        gross_is_load = weight_calc['gross_is_load']
        
        load_time = scale_data.get('load_time', '')
        unload_time = scale_data.get('unload_time', '')
        
        # Use DateUtils for consistent date handling in DD:MM:YY format
        load_dt = DateUtils.parse_date(load_time)
        unload_dt = DateUtils.parse_date(unload_time)
        
        if load_dt:
            load_date = load_dt.strftime('%d:%m:%y')  # DD:MM:YY format
            load_time_str = load_dt.strftime('%I:%M %p')
        else:
            load_date = '--'
            load_time_str = '--'
        
        if unload_dt:
            unload_date = unload_dt.strftime('%d:%m:%y')  # DD:MM:YY format
            unload_time_str = unload_dt.strftime('%I:%M %p')
        else:
            unload_date = '--'
            unload_time_str = '--'
        
        # Get logo base64
        logo_base64 = self.get_logo_base64()
        
        # Format weights with proper decimal places
        gross_display = self.format_weight_display(gross_val, include_unit=True) if gross_weight else '---'
        tare_display = self.format_weight_display(tare_val, include_unit=True) if tare_weight else '---'
        net_display = self.format_weight_display(net_weight, include_unit=True)
        
        # Helper function like PHP version
        def safe_display(value, default='---'):
            if value is None or value == '':
                return default
            return str(value)
        
        # Get quantity and unit from dashboard
        quantity = safe_display(scale_data.get('quantity', '0.00'), '0.00')
        quantity_unit = safe_display(scale_data.get('quantity_unit', 'kg'), 'kg')
        
        # Generate HTML content matching PHP design with logo
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Print Slip - Bridge Scale (DD:MM:YY)</title>
    <meta charset="UTF-8">
    <style>
        /* A4 Portrait Page Size with 45% height */
        @page {{
            size: A4 portrait;
            margin: 5mm;
        }}
        
        body {{
            font-family: 'Arial', sans-serif;
            margin: 0;
            padding: 0;
            background: white;
            color: black;
            width: 210mm;
            height: 148mm; /* Approximately 45% of A4 height */
            font-size: 11px;
            line-height: 1.2;
        }}
        
        .slip-container {{
            width: 100%;
            height: 100%;
            margin: 0 auto;
            padding: 6mm;
            border: 1px solid #000;
            box-sizing: border-box;
            position: relative;
        }}
        
        .company-header {{
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 6px;
            border-bottom: 2px solid #333;
            padding-bottom: 4px;
            text-align: center;
        }}
        
        .company-logo {{
            width: 110px;
            height: 50px;
            margin-right: 10px;
        }}
        
        .company-info {{
            flex: 1;
            text-align: center;
        }}
        
        .company-name {{
            font-size: 13px;
            font-weight: bold;
            margin-bottom: 1px;
            text-transform: uppercase;
        }}
        
        .company-address {{
            font-size: 13px;
        }}
        
        .details-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 8px;
            font-size: 11px;
        }}
        
        .details-table td {{
            padding: 7px 1px;
            border: 1.2px solid #ddd;
            vertical-align: top;
        }}
        
        /* Left column - Bold and narrower width */
        .details-table td:first-child {{
            font-weight: bold;
            width: 15%;
            background: #f5f5f5;
        }}
        
        /* Right column - Also bold and takes less space */
        .details-table td:nth-child(3) {{
            font-weight: bold;
            width: 15%;
            background: #f5f5f5;
        }}
        
        .weight-section {{
            display: flex;
            justify-content: space-between;
            margin-top: 8px;
            gap: 6px;
        }}
        
        .weight-column {{
            text-align: center;
            width: 32%;
        }}
        
        .weight-item {{
            padding: 5px;
            border: 2px solid #333;
            border-radius: 3px;
            margin-top: 4px;
            background: #f9f9f9;
            min-height: 60px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        
        .weight-header {{
            margin-bottom: 3px;
        }}
        
        .weight-label {{
            font-weight: bold;
            margin-bottom: 1px;
            font-size: 11px;
        }}
        
        .weight-date-time {{
            font-size: 8px;
            margin-bottom: 3px;
            line-height: 1.5;
        }}
        
        .weight-value {{
            font-size: 13px;
            font-weight: bold;
            margin-top: auto;
        }}
        
        .separator {{
            border-top: 1px solid #333;
            margin: 6px 0;
        }}
        
        .footer-info {{
            text-align: center;
            margin-top: 6px;
            font-size: 11px;
            color: #666;
            border-top: 1px solid #ccc;
            padding-top: 3px;
        }}
        
        .footer-content {{
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
        }}
        
        .voucher-info {{
            text-align: left;
        }}
        
        .signature-area {{
            text-align: center;
        }}
        
        .signature-line {{
            border-top: 1px solid #666;
            width: 150px;
            margin-bottom: 3px;
        }}
        
        /* Print Styles - HIDE PRINT CONTROLS */
        @media print {{
            body {{
                margin: 0;
                padding: 0;
                width: 210mm;
                height: 148mm;
            }}
            .slip-container {{
                border: 1px solid #000;
                padding: 6mm;
                page-break-inside: avoid;
            }}
            .print-controls {{
                display: none !important;
            }}
        }}
        
        /* Print Preview Styles */
        @media screen {{
            body {{
                background: #f0f0f0;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                padding: 20px;
            }}
            .slip-container {{
                background: white;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
        }}
        
        .print-controls {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
        }}
        
        .print-btn {{
            background: #007bff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            margin: 5px;
        }}
        
        .print-btn:hover {{
            background: #0056b3;
        }}
        
        .close-btn {{
            background: #6c757d;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            margin: 5px;
        }}
        
        .close-btn:hover {{
            background: #545b62;
        }}
    </style>
    <script>
        function printSlip() {{
            window.print();
        }}
        
        function closePreview() {{
            window.close();
        }}
        
        // Add print controls when page loads
        window.onload = function() {{
            // Create print controls div
            const printControls = document.createElement('div');
            printControls.className = 'print-controls';
            printControls.innerHTML = `
                <button class="print-btn" onclick="printSlip()">🖨️ Print Slip</button>
                <button class="close-btn" onclick="closePreview()">❌ Close</button>
            `;
            document.body.appendChild(printControls);
        }};
    </script>
</head>
<body>
    <div class="slip-container">
        <!-- Company Header with Logo -->
        <div class="company-header">
            {('<img src="' + logo_base64 + '" class="company-logo" alt="Company Logo">') if logo_base64 else ""}
            <div class="company-info">
                <div class="company-name">MATADOR PLASTIC AND RUBBER INDUSTRIES LTD.</div>
                <div class="company-address">Shahpur, Madhabpur, Habiganj</div>
            </div>
        </div>
        
        <!-- Details Table -->
        <table class="details-table">
            <tr>
                <td>Weight id</td>
                <td>: {safe_display(scale_data.get('id'))}</td>
                <td>Operator Name (Load)</td>
                <td>: {safe_display(scale_data.get('load_operator'))}</td>
            </tr>
            <tr>
                <td>Weight Type</td>
                <td>: IN/OUT WEIGHT</td>
                <td>Operator Name (Unload)</td>
                <td>: {safe_display(scale_data.get('unload_operator')) if scale_data.get('unload_operator') and scale_data.get('tare_weight') else '---'}</td>
            </tr>
            <tr>
                <td>Material Name</td>
                <td>: {safe_display(scale_data.get('material_name'))}</td>
                <td>Seller Name</td>
                <td>: {safe_display(scale_data.get('seller_name'))}</td>
            </tr>
            <tr>
                <td>Quantity</td>
                <td>: {f"{quantity} {quantity_unit}"}</td>
                <td>Seller Address</td>
                <td>: {safe_display(scale_data.get('seller_address'))}</td>
            </tr>
            <tr>
                <td>Driver Name</td>
                <td>: {safe_display(scale_data.get('driver_name'))}</td>
                <td>Customer Name</td>
                <td>: {safe_display(scale_data.get('customer_name'))}</td>
            </tr>
            <tr>
                <td>Truck Number</td>
                <td>: {safe_display(scale_data.get('truck_number'))}</td>
                <td>Customer Address</td>
                <td>: {safe_display(scale_data.get('customer_address'))}</td>
            </tr>
            <tr>
                <td>Challan No</td>
                <td>: {safe_display(scale_data.get('challan_no'))}</td>
                <td>Note</td>
                <td>: {safe_display(scale_data.get('note', 'N/A'))}</td>
            </tr>
        </table>

        <div class="separator"></div>

        <!-- Weight Section -->
        <div class="weight-section">
            <!-- Gross Weight Column -->
            <div class="weight-column">
                <div class="weight-item">
                    <div class="weight-header">
                        <div class="weight-label">Gross Weight (Load)</div>
                        <div class="weight-date-time">
                            <div><strong>Date: {load_date}</strong></div>
                            <div><strong>Time: {load_time_str}</strong></div>
                        </div>
                    </div>
                    <div class="weight-value">
                        {gross_display}
                    </div>
                </div>
            </div>
            
            <!-- Tare Weight Column -->
            <div class="weight-column">
                <div class="weight-item">
                    <div class="weight-header">
                        <div class="weight-label">Tare Weight (Unload)</div>
                        <div class="weight-date-time">
                            <div><strong>Date: {unload_date}</strong></div>
                            <div><strong>Time: {unload_time_str}</strong></div>
                        </div>
                    </div>
                    <div class="weight-value">
                        {tare_display}
                    </div>
                </div>
            </div>
            
            <!-- Net Weight Column -->
            <div class="weight-column">
                <div class="weight-item">
                    <div class="weight-header">
                        <div class="weight-label">Net Weight</div>
                        <div class="weight-date-time" style="visibility: hidden;">
                            <div><strong>Date: ---</strong></div>
                            <div><strong>Time: ---</strong></div>
                        </div>
                    </div>
                    <div class="weight-value">{net_display}</div>
                </div>
            </div>
        </div>
        
        <!-- Footer Information with Operator Signature -->
        <div class="separator"></div>
        <div class="footer-info">
            <div class="footer-content">
                <div class="voucher-info">
                    <p>Generated on: {DateUtils.get_current_datetime()}</p>
                    <p>Voucher No: {safe_display(scale_data.get('voucher_number'))}</p>
                </div>
                <div class="signature-area">
                    <div class="signature-line"></div>
                    <p style="margin: 0;">Operator Signature</p>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""
        return html_content
    
    def show_html_preview(self, scale_data):
        """Show HTML print preview in browser with print controls"""
        try:
            # Generate HTML content
            html_content = self.generate_html_print_content(scale_data)
            
            # Create temporary HTML file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
                f.write(html_content)
                temp_file = f.name
            
            # Open in default browser for print preview
            webbrowser.open(f'file://{temp_file}')
            
            messagebox.showinfo("Print Preview", 
                              "HTML print preview opened in your browser.\n\n" 
                              "Use the print button in the preview to select printer and print.")
            
            # Clean up temporary file after a delay
            threading.Timer(30.0, lambda: os.unlink(temp_file) if os.path.exists(temp_file) else None).start()
            
        except Exception as e:
            messagebox.showerror("Print Preview Error", f"Cannot open print preview:\n{str(e)}")
    
    def show_print_preview(self, scale_data):
        """Show print preview window (Standard format only - No Compact Format)"""
        preview_window = tk.Toplevel(self.app.root)
        preview_window.title("Print Preview - SCALE MATRIX Pro")
        preview_window.geometry("985x1000")
        preview_window.configure(bg=self.colors['bg_main'])
        preview_window.transient(self.app.root)
        preview_window.grab_set()
        
        # Handle window close
        preview_window.protocol("WM_DELETE_WINDOW", preview_window.destroy)
        
        # Set window icon
        try:
            icon_path = get_resource_path("ui/icon.png")
            if os.path.exists(icon_path):
                preview_window.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not load window icon: {e}")
        
        # Main frame
        main_frame = tk.Frame(preview_window, bg=self.colors['bg_main'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        header_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(header_frame,
                              text="🖨️ PRINT PREVIEW",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Preview content frame
        preview_frame = tk.Frame(main_frame, bg=self.colors['bg_card'])
        preview_frame.pack(fill='both', expand=True, pady=10)
        
        # Create text widget for preview
        text_widget = tk.Text(preview_frame, wrap='none', font=('Courier New', 9),
                            bg='white', fg='black', height=30, width=100)
        
        # Add both horizontal and vertical scrollbars
        v_scrollbar = ttk.Scrollbar(preview_frame, orient="vertical", command=text_widget.yview)
        h_scrollbar = ttk.Scrollbar(preview_frame, orient="horizontal", command=text_widget.xview)
        text_widget.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack everything
        text_widget.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)
        
        # Generate and display content (Standard format only)
        content = self.generate_print_content(scale_data)
        text_widget.insert('1.0', content)
        text_widget.config(state='disabled')
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
        button_frame.pack(fill='x', pady=10)
        
        def create_modern_button(parent, text, bg_color, command):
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
            
            def on_enter(e):
                btn.configure(bg=self.theme.lighten_color(bg_color, 10))
            def on_leave(e):
                btn.configure(bg=bg_color)
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            return btn
        
        # HTML Preview Button
        html_btn = create_modern_button(
            button_frame,
            text="🖨️ HTML Print Preview",
            bg_color=self.colors['info'],
            command=lambda: self.show_html_preview(scale_data)
        )
        html_btn.pack(side='left', padx=5)
        
        # Text Print Button
        def print_text_slip():
            """Print the text version of the slip"""
            try:
                print_content = self.generate_print_content(scale_data)
                
                # Create temporary file with text content
                with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
                    f.write(print_content)
                    temp_file = f.name
                
                # Try to print using system print dialog
                try:
                    # For Windows - using notepad print
                    if os.name == 'nt':
                        os.system(f'notepad /p {temp_file}')
                    else:
                        # For Linux/Mac - using lpr
                        os.system(f'lpr {temp_file}')
                    
                    messagebox.showinfo("Print", "Slip sent to printer successfully!")
                    preview_window.destroy()
                    
                except Exception as e:
                    messagebox.showinfo("Print", 
                                      f"Print dialog opened. Please select your printer.\n\n"
                                      f"If printing fails, you can manually print the file:\n{temp_file}")
                
                # Clean up temporary file after a delay
                threading.Timer(10.0, lambda: os.unlink(temp_file) if os.path.exists(temp_file) else None).start()
                
            except Exception as e:
                messagebox.showerror("Print Error", f"Cannot print slip:\n{str(e)}")
        
        print_btn = create_modern_button(
            button_frame,
            text="🖨️ Print Text Slip",
            bg_color=self.colors['success'],
            command=print_text_slip
        )
        print_btn.pack(side='left', padx=5)
        
        # Close button
        close_btn = create_modern_button(
            button_frame,
            text="❌ Close",
            bg_color=self.colors['error'],
            command=preview_window.destroy
        )
        close_btn.pack(side='right', padx=5)
        
        # Info label
        info_label = tk.Label(main_frame,
                             text="💡 Tip: Use 'HTML Print Preview' for better formatting",
                             font=self.theme.get_font(-1),
                             bg=self.colors['bg_main'],
                             fg=self.colors['text_secondary'])
        info_label.pack(pady=5)