# ⚖️ SCALE CALIBRATION - Arduino Uno Calibration System (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
import time
from config import AppConfig
from utils.theme_manager import ThemeManager

class ScaleCalibrationDialog:
    """Arduino Uno Scale Calibration System with Theme Support"""    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        self.calibration_file = AppConfig.CALIBRATION_FILE
        
        # Calibration data structure
        self.calibration_data = {
            'last_calibrated': '',
            'calibration_factor': 1.0,
            'zero_offset': 0.0,
            'span_calibration': [],
            'linearity_points': [],
            'tolerance_percent': 0.5,
            'calibration_status': 'Not Calibrated',
            'certificate_number': '',
            'technician': '',
            'next_calibration_due': ''
        }
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Calibration weights (in kg)
        self.calibration_weights = [
            {'name': 'Zero', 'weight': 0.0, 'color': '#666666'},
            {'name': '100g', 'weight': 0.1, 'color': '#4CAF50'},
            {'name': '500g', 'weight': 0.5, 'color': '#2196F3'},
            {'name': '1kg', 'weight': 1.0, 'color': '#FF9800'},
            {'name': '5kg', 'weight': 5.0, 'color': '#FF5722'},
            {'name': '10kg', 'weight': 10.0, 'color': '#E91E63'},
            {'name': '20kg', 'weight': 20.0, 'color': '#9C27B0'},
            {'name': '50kg', 'weight': 50.0, 'color': '#3F51B5'}
        ]
        
        self.current_step = 0
        self.calibration_in_progress = False
        self.measurements = []
        
        self.load_calibration()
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
    
    def load_calibration(self):
        """Load calibration data from file"""
        try:
            if os.path.exists(self.calibration_file):
                with open(self.calibration_file, 'r') as f:
                    saved_data = json.load(f)
                    self.calibration_data.update(saved_data)
        except Exception as e:
            print(f"Calibration load error: {e}")
    
    def save_calibration(self):
        """Save calibration data to file"""
        try:
            with open(self.calibration_file, 'w') as f:
                json.dump(self.calibration_data, f, indent=4)
            return True
        except Exception as e:
            print(f"Calibration save error: {e}")
            return False
    
    def create_dialog(self):
        """Create calibration dialog with theme colors"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("⚖️ Scale Calibration - XK3190-D10")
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
        
        # Main container with scrollbar
        main_container = tk.Frame(self.dialog, bg=self.colors['bg_main'])
        main_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, bg=self.colors['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_main'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=15)
        header_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(header_frame,
                              text="⚖️ XK3190-D10 SCALE CALIBRATION",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Status badge
        status_color = self.colors['success'] if self.calibration_data['calibration_status'] == 'Calibrated' else self.colors['warning']
        status_frame = tk.Frame(header_frame, bg=status_color, padx=10, pady=5)
        status_frame.pack(side='right')
        self.status_label = tk.Label(status_frame,
                                    text=self.calibration_data['calibration_status'],
                                    font=self.theme.get_font(1, bold=True),
                                    bg=status_color,
                                    fg='white')
        self.status_label.pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(scrollable_frame)
        notebook.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Tab 1: Zero Calibration
        zero_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(zero_tab, text="🎯 Zero")
        self.create_zero_tab(zero_tab)
        
        # Tab 2: Span Calibration
        span_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(span_tab, text="📊 Span")
        self.create_span_tab(span_tab)
        
        # Tab 3: Linearity Test
        linearity_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(linearity_tab, text="📈 Linearity")
        self.create_linearity_tab(linearity_tab)
        
        # Tab 4: Certificate
        certificate_tab = tk.Frame(notebook, bg=self.colors['bg_main'])
        notebook.add(certificate_tab, text="📄 Certificate")
        self.create_certificate_tab(certificate_tab)
        
        # Progress Frame
        progress_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], padx=15, pady=10)
        progress_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        # Progress label
        self.progress_var = tk.StringVar(value="Ready for calibration")
        progress_label = tk.Label(progress_frame,
                                 textvariable=self.progress_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_card'],
                                 fg=self.colors['text_primary'])
        progress_label.pack(side='left')
        
        # Current reading
        self.reading_var = tk.StringVar(value="Current: --- kg")
        reading_label = tk.Label(progress_frame,
                                textvariable=self.reading_var,
                                font=self.theme.get_font(1, bold=True),
                                bg=self.colors['bg_card'],
                                fg=self.colors['primary'])
        reading_label.pack(side='right')
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=10)
        button_frame.pack(fill='x')
        
        # Start calibration button
        self.start_btn = tk.Button(button_frame,
                                 text="🚀 Start Calibration",
                                 font=self.theme.get_font(1, bold=True),
                                 bg=self.colors['success'],
                                 fg='white',
                                 padx=15,
                                 pady=8,
                                 bd=0,
                                 cursor='hand2',
                                 command=self.start_calibration)
        self.start_btn.pack(side='left', padx=(0, 10))
        
        # Capture reading button
        self.capture_btn = tk.Button(button_frame,
                                    text="📷 Capture Reading",
                                    font=self.theme.get_font(1, bold=True),
                                    bg=self.colors['info'],
                                    fg='white',
                                    padx=15,
                                    pady=8,
                                    bd=0,
                                    cursor='hand2',
                                    command=self.capture_reading,
                                    state='disabled')
        self.capture_btn.pack(side='left', padx=(0, 10))
        
        # Save calibration button
        self.save_btn = tk.Button(button_frame,
                                text="💾 Save Calibration",
                                font=self.theme.get_font(1, bold=True),
                                bg=self.colors['warning'],
                                fg='white',
                                padx=15,
                                pady=8,
                                bd=0,
                                cursor='hand2',
                                command=self.save_calibration_data,
                                state='disabled')
        self.save_btn.pack(side='left', padx=(0, 10))
        
        # Close button
        close_btn = tk.Button(button_frame,
                            text="❌ Close",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['error'],
                            fg='white',
                            padx=15,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.on_close)
        close_btn.pack(side='right')
        
        # Configure scrollable frame minimum size
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        # Start reading scale data
        self.start_scale_reading()
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def create_zero_tab(self, parent):
        """Create zero calibration tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Instructions
        instructions_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        instructions_frame.pack(fill='x', pady=(0, 15))
        
        instructions = """🎯 ZERO CALIBRATION INSTRUCTIONS:
1. Ensure scale platform is EMPTY
2. Remove all objects from scale
3. Wait for reading to stabilize
4. Click 'Capture Reading' when stable
5. System will calculate zero offset"""
        
        tk.Label(instructions_frame,
                text=instructions,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                justify='left').pack(anchor='w')
        
        # Zero calibration display
        zero_display_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        zero_display_frame.pack(fill='x', pady=(0, 15))
        
        # Zero reading
        zero_reading_frame = tk.Frame(zero_display_frame, bg=self.colors['bg_light'], padx=12, pady=12)
        zero_reading_frame.pack(fill='x')
        
        tk.Label(zero_reading_frame,
                text="ZERO READING:",
                font=self.theme.get_font(1, bold=True),
                bg=self.colors['bg_light'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 8))
        
        self.zero_reading_var = tk.StringVar(value="--- kg")
        zero_value_label = tk.Label(zero_reading_frame,
                                   textvariable=self.zero_reading_var,
                                   font=self.theme.get_font(4, bold=True),
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['primary'])
        zero_value_label.pack()
        
        # Current zero offset
        offset_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        offset_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(offset_frame,
                text="Current Zero Offset:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.offset_var = tk.StringVar(value=f"{self.calibration_data['zero_offset']:.3f} kg")
        offset_label = tk.Label(offset_frame,
                               textvariable=self.offset_var,
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['bg_main'],
                               fg=self.colors['accent'])
        offset_label.pack(side='left', padx=(10, 0))
        
        # Auto-zero button
        autozero_btn = tk.Button(tab_content,
                                text="🔄 Auto-Zero Now",
                                font=self.theme.get_font(0, bold=True),
                                bg=self.colors['primary'],
                                fg='white',
                                padx=12,
                                pady=6,
                                bd=0,
                                cursor='hand2',
                                command=self.auto_zero)
        autozero_btn.pack(pady=(10, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_span_tab(self, parent):
        """Create span calibration tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Instructions
        instructions_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        instructions_frame.pack(fill='x', pady=(0, 15))
        
        instructions = """📊 SPAN CALIBRATION INSTRUCTIONS:
1. Place KNOWN weight on scale
2. Recommended: 50% of maximum capacity
3. Wait for reading to stabilize
4. Enter actual weight below
5. Click 'Calibrate Span'"""
        
        tk.Label(instructions_frame,
                text=instructions,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                justify='left').pack(anchor='w')
        
        # Weight entry
        weight_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        weight_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(weight_frame,
                text="Known Weight (kg):",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.known_weight_var = tk.StringVar(value="50.0")
        weight_entry = tk.Entry(weight_frame,
                               textvariable=self.known_weight_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=8)
        weight_entry.pack(side='left', padx=(10, 20))
        
        # Current reading
        tk.Label(weight_frame,
                text="Scale Reading:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.span_reading_var = tk.StringVar(value="--- kg")
        span_reading_label = tk.Label(weight_frame,
                                     textvariable=self.span_reading_var,
                                     font=self.theme.get_font(0, bold=True),
                                     bg=self.colors['bg_main'],
                                     fg=self.colors['primary'])
        span_reading_label.pack(side='left', padx=(10, 0))
        
        # Calibration factor
        factor_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        factor_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(factor_frame,
                text="Calibration Factor:",
                font=self.theme.get_font(),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(side='left')
        
        self.factor_var = tk.StringVar(value=f"{self.calibration_data['calibration_factor']:.6f}")
        factor_label = tk.Label(factor_frame,
                               textvariable=self.factor_var,
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['bg_main'],
                               fg=self.colors['accent'])
        factor_label.pack(side='left', padx=(10, 0))
        
        # Span calibration button
        span_btn = tk.Button(tab_content,
                            text="⚖️ Calibrate Span",
                            font=self.theme.get_font(0, bold=True),
                            bg=self.colors['success'],
                            fg='white',
                            padx=12,
                            pady=6,
                            bd=0,
                            cursor='hand2',
                            command=self.calibrate_span)
        span_btn.pack()
        
        # Calibration weights display
        weights_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        weights_frame.pack(fill='x', pady=(20, 0))
        
        tk.Label(weights_frame,
                text="RECOMMENDED CALIBRATION WEIGHTS:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_main'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 8))
        
        # Create weight buttons
        weights_grid = tk.Frame(weights_frame, bg=self.colors['bg_main'])
        weights_grid.pack(fill='x')
        
        for i, weight in enumerate(self.calibration_weights):
            if weight['weight'] == 0:
                continue
                
            weight_btn = tk.Button(weights_grid,
                                 text=f"{weight['name']}\n({weight['weight']}kg)",
                                 font=self.theme.get_font(-2),
                                 bg=weight['color'],
                                 fg='white',
                                 width=6,
                                 height=2,
                                 bd=0,
                                 cursor='hand2',
                                 command=lambda w=weight['weight']: self.set_known_weight(w))
            weight_btn.grid(row=i//4, column=i%4, padx=3, pady=3)
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_linearity_tab(self, parent):
        """Create linearity test tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Instructions
        instructions_frame = tk.Frame(tab_content, bg=self.colors['bg_card'], padx=12, pady=12)
        instructions_frame.pack(fill='x', pady=(0, 15))
        
        instructions = """📈 LINEARITY TEST INSTRUCTIONS:
1. Test scale at multiple points
2. Add weights incrementally
3. Record readings at each step
4. System will calculate linearity error
5. Maximum ±0.5% error recommended"""
        
        tk.Label(instructions_frame,
                text=instructions,
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                justify='left').pack(anchor='w')
        
        # Linearity test table
        table_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        table_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        # Table headers
        headers = ['Step', 'Actual Weight', 'Scale Reading', 'Error (%)', 'Status']
        for col, header in enumerate(headers):
            header_label = tk.Label(table_frame,
                                  text=header,
                                  font=self.theme.get_font(-1, bold=True),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'],
                                  padx=8,
                                  pady=4,
                                  relief='ridge',
                                  bd=1)
            header_label.grid(row=0, column=col, sticky='nsew')
        
        # Create table rows
        self.linearity_rows = []
        for row in range(6):
            row_data = []
            for col in range(5):
                if col == 0:
                    text = f"Step {row+1}"
                else:
                    text = "---"
                    
                cell = tk.Label(table_frame,
                              text=text,
                              font=self.theme.get_font(-2),
                              bg=self.colors['bg_main'] if row % 2 == 0 else self.colors['bg_light'],
                              fg=self.colors['text_primary'],
                              padx=8,
                              pady=4,
                              relief='ridge',
                              bd=1)
                cell.grid(row=row+1, column=col, sticky='nsew')
                row_data.append(cell)
            self.linearity_rows.append(row_data)
        
        # Configure grid weights
        for col in range(5):
            table_frame.grid_columnconfigure(col, weight=1)
        
        # Results
        results_frame = tk.Frame(tab_content, bg=self.colors['bg_main'])
        results_frame.pack(fill='x', pady=(10, 0))
        
        self.linearity_result_var = tk.StringVar(value="Linearity: Not tested")
        result_label = tk.Label(results_frame,
                               textvariable=self.linearity_result_var,
                               font=self.theme.get_font(0, bold=True),
                               bg=self.colors['bg_main'],
                               fg=self.colors['text_primary'])
        result_label.pack(side='left')
        
        # Start linearity test button
        linearity_btn = tk.Button(results_frame,
                                 text="🧪 Start Linearity Test",
                                 font=self.theme.get_font(0, bold=True),
                                 bg=self.colors['info'],
                                 fg='white',
                                 padx=12,
                                 pady=6,
                                 bd=0,
                                 cursor='hand2',
                                 command=self.start_linearity_test)
        linearity_btn.pack(side='right')
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def create_certificate_tab(self, parent):
        """Create calibration certificate tab"""
        content = tk.Frame(parent, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create scrollable content for this tab
        tab_canvas = tk.Canvas(content, bg=self.colors['bg_main'], highlightthickness=0)
        tab_scrollbar = ttk.Scrollbar(content, orient="vertical", command=tab_canvas.yview)
        tab_content = tk.Frame(tab_canvas, bg=self.colors['bg_main'])
        
        tab_content.bind(
            "<Configure>",
            lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all"))
        )
        
        tab_canvas.create_window((0, 0), window=tab_content, anchor="nw")
        tab_canvas.configure(yscrollcommand=tab_scrollbar.set)
        
        tab_canvas.pack(side="left", fill="both", expand=True)
        tab_scrollbar.pack(side="right", fill="y")
        
        # Certificate frame
        cert_frame = tk.Frame(tab_content, bg='white', padx=20, pady=20, relief='groove', bd=2)
        cert_frame.pack(fill='both', expand=True)
        
        # Certificate title
        title_label = tk.Label(cert_frame,
                              text="SCALE CALIBRATION CERTIFICATE",
                              font=('Times New Roman', 16, 'bold'),
                              bg='white',
                              fg='black')
        title_label.pack(pady=(0, 15))
        
        # Certificate number
        cert_num_frame = tk.Frame(cert_frame, bg='white')
        cert_num_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(cert_num_frame,
                text="Certificate No:",
                font=('Times New Roman', 10),
                bg='white',
                fg='black').pack(side='left')
        
        self.cert_num_var = tk.StringVar(value=self.calibration_data.get('certificate_number', 'CAL-2024-001'))
        cert_num_entry = tk.Entry(cert_num_frame,
                                 textvariable=self.cert_num_var,
                                 font=('Times New Roman', 10, 'bold'),
                                 bg='white',
                                 fg='black',
                                 width=15,
                                 relief='flat',
                                 bd=1)
        cert_num_entry.pack(side='left', padx=(8, 0))
        
        # Calibration details table
        details = [
            ("Scale Model:", "XK3190-D10"),
            ("Serial No:", "XK-3190-2024"),
            ("Maximum Capacity:", "60,000 kg"),
            ("Resolution:", "10 kg"),
            ("Last Calibration:", self.calibration_data.get('last_calibrated', 'Not calibrated')),
            ("Calibration Status:", self.calibration_data['calibration_status']),
            ("Technician:", ""),
            ("Next Calibration Due:", "")
        ]
        
        for i, (label, value) in enumerate(details):
            detail_frame = tk.Frame(cert_frame, bg='white')
            detail_frame.pack(fill='x', pady=(3, 0))
            
            tk.Label(detail_frame,
                    text=label,
                    font=('Times New Roman', 10),
                    bg='white',
                    fg='black',
                    width=20,
                    anchor='w').pack(side='left')
            
            if label == "Technician:":
                self.tech_var = tk.StringVar(value=self.calibration_data.get('technician', ''))
                tech_entry = tk.Entry(detail_frame,
                                     textvariable=self.tech_var,
                                     font=('Times New Roman', 10),
                                     bg='white',
                                     fg='black',
                                     width=25,
                                     relief='flat',
                                     bd=1)
                tech_entry.pack(side='left')
            elif label == "Next Calibration Due:":
                self.next_cal_var = tk.StringVar(value=self.calibration_data.get('next_calibration_due', ''))
                next_entry = tk.Entry(detail_frame,
                                     textvariable=self.next_cal_var,
                                     font=('Times New Roman', 10),
                                     bg='white',
                                     fg='black',
                                     width=25,
                                     relief='flat',
                                     bd=1)
                next_entry.pack(side='left')
            else:
                tk.Label(detail_frame,
                        text=value,
                        font=('Times New Roman', 10, 'bold'),
                        bg='white',
                        fg='black',
                        width=25,
                        anchor='w').pack(side='left')
        
        # Footer
        footer_frame = tk.Frame(cert_frame, bg='white')
        footer_frame.pack(fill='x', pady=(20, 0))
        
        # Signature lines
        signature_frame = tk.Frame(footer_frame, bg='white')
        signature_frame.pack(fill='x')
        
        # Technician signature
        tech_sign_frame = tk.Frame(signature_frame, bg='white')
        tech_sign_frame.pack(side='left', padx=(0, 30))
        
        tk.Label(tech_sign_frame,
                text="________________________",
                font=('Times New Roman', 10),
                bg='white',
                fg='black').pack()
        
        tk.Label(tech_sign_frame,
                text="Technician Signature",
                font=('Times New Roman', 8),
                bg='white',
                fg='black').pack()
        
        # Supervisor signature
        super_sign_frame = tk.Frame(signature_frame, bg='white')
        super_sign_frame.pack(side='left')
        
        tk.Label(super_sign_frame,
                text="________________________",
                font=('Times New Roman', 10),
                bg='white',
                fg='black').pack()
        
        tk.Label(super_sign_frame,
                text="Supervisor Signature",
                font=('Times New Roman', 8),
                bg='white',
                fg='black').pack()
        
        # Print certificate button
        print_btn = tk.Button(cert_frame,
                             text="🖨️ Print Certificate",
                             font=self.theme.get_font(0, bold=True),
                             bg=self.colors['primary'],
                             fg='white',
                             padx=12,
                             pady=6,
                             bd=0,
                             cursor='hand2',
                             command=self.print_certificate)
        print_btn.pack(pady=(20, 0))
        
        # Configure tab content size
        tab_content.update_idletasks()
        tab_canvas.config(scrollregion=tab_canvas.bbox("all"))
    
    def start_scale_reading(self):
        """Start reading scale data"""
        self.update_scale_reading()
    
    def update_scale_reading(self):
        """Update scale reading display"""
        if hasattr(self, 'dialog') and self.dialog:
            if hasattr(self.app, 'current_weight'):
                current = self.app.current_weight
                self.reading_var.set(f"Current: {current:.2f} kg")
                
                # Update zero tab
                if hasattr(self, 'zero_reading_var'):
                    self.zero_reading_var.set(f"{current:.3f} kg")
                
                # Update span tab
                if hasattr(self, 'span_reading_var'):
                    self.span_reading_var.set(f"{current:.2f} kg")
            
            # Update every 200ms
            self.dialog.after(200, self.update_scale_reading)
    
    def start_calibration(self):
        """Start the calibration process"""
        self.calibration_in_progress = True
        self.current_step = 0
        self.measurements = []
        
        self.start_btn.configure(state='disabled', bg=self.colors['bg_light'])
        self.capture_btn.configure(state='normal', bg=self.colors['info'])
        
        self.progress_var.set("🎯 Step 1: Remove all weights from scale")
        messagebox.showinfo("Calibration Started", 
                          "Please follow these steps:\n\n"
                          "1. Remove ALL weights from scale\n"
                          "2. Wait for reading to stabilize\n"
                          "3. Click 'Capture Reading' when ready")
    
    def capture_reading(self):
        """Capture current reading for calibration"""
        if not self.calibration_in_progress:
            return
        
        current_weight = self.app.current_weight if hasattr(self.app, 'current_weight') else 0.0
        
        if self.current_step == 0:
            # Zero calibration
            self.calibration_data['zero_offset'] = current_weight
            self.offset_var.set(f"{current_weight:.3f} kg")
            self.progress_var.set("📊 Step 2: Place known weight on scale")
            
            messagebox.showinfo("Zero Captured", 
                              f"Zero reading captured: {current_weight:.3f} kg\n\n"
                              "Now place a known weight on the scale.")
            
            self.current_step = 1
            
        elif self.current_step == 1:
            # Span calibration
            try:
                known_weight = float(self.known_weight_var.get())
                if known_weight <= 0:
                    messagebox.showerror("Invalid Weight", "Please enter a positive weight value")
                    return
                
                # Calculate calibration factor
                measured = current_weight - self.calibration_data['zero_offset']
                if measured <= 0:
                    messagebox.showerror("Invalid Reading", "Measured weight must be greater than zero")
                    return
                
                factor = known_weight / measured
                self.calibration_data['calibration_factor'] = factor
                self.factor_var.set(f"{factor:.6f}")
                
                self.progress_var.set("✅ Calibration complete!")
                self.capture_btn.configure(state='disabled')
                self.save_btn.configure(state='normal', bg=self.colors['warning'])
                
                self.calibration_data['calibration_status'] = 'Calibrated'
                self.calibration_data['last_calibrated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # Update status display
                self.status_label.configure(text='Calibrated', bg=self.colors['success'])
                
                messagebox.showinfo("Calibration Complete", 
                                  f"Calibration successful!\n\n"
                                  f"Known Weight: {known_weight} kg\n"
                                  f"Measured: {measured:.3f} kg\n"
                                  f"Calibration Factor: {factor:.6f}")
                
                self.calibration_in_progress = False
                
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number for weight")
    
    def auto_zero(self):
        """Perform auto-zero calibration"""
        if messagebox.askyesno("Auto-Zero", 
                              "Perform auto-zero calibration?\n\n"
                              "Scale must be empty and stable."):
            self.progress_var.set("🔄 Performing auto-zero...")
            self.dialog.update()
            
            # Simulate auto-zero process
            time.sleep(2)
            
            if hasattr(self.app, 'current_weight'):
                self.calibration_data['zero_offset'] = self.app.current_weight
                self.offset_var.set(f"{self.app.current_weight:.3f} kg")
                self.progress_var.set("✅ Auto-zero complete!")
                
                messagebox.showinfo("Auto-Zero Complete", 
                                  f"Zero offset set to: {self.app.current_weight:.3f} kg")
            else:
                messagebox.showerror("Error", "Cannot read scale weight")
    
    def calibrate_span(self):
        """Calibrate span with known weight"""
        try:
            known_weight = float(self.known_weight_var.get())
            if known_weight <= 0:
                messagebox.showerror("Invalid Weight", "Please enter a positive weight value")
                return
            
            current = self.app.current_weight if hasattr(self.app, 'current_weight') else 0.0
            measured = current - self.calibration_data['zero_offset']
            
            if measured <= 0:
                messagebox.showerror("Invalid Reading", "Measured weight must be greater than zero")
                return
            
            factor = known_weight / measured
            self.calibration_data['calibration_factor'] = factor
            self.factor_var.set(f"{factor:.6f}")
            
            # Save to span calibration history
            span_point = {
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'known_weight': known_weight,
                'measured': measured,
                'factor': factor
            }
            self.calibration_data['span_calibration'].append(span_point)
            
            self.calibration_data['calibration_status'] = 'Calibrated'
            self.calibration_data['last_calibrated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Update status display
            self.status_label.configure(text='Calibrated', bg=self.colors['success'])
            
            messagebox.showinfo("Span Calibrated", 
                              f"Span calibration successful!\n\n"
                              f"Calibration Factor: {factor:.6f}\n"
                              f"Applied to all future measurements.")
            
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid number for weight")
    
    def set_known_weight(self, weight):
        """Set known weight from button click"""
        self.known_weight_var.set(str(weight))
    
    def start_linearity_test(self):
        """Start linearity test"""
        self.progress_var.set("🧪 Starting linearity test...")
        messagebox.showinfo("Linearity Test", 
                          "Linearity test started.\n\n"
                          "Add weights incrementally and capture readings.")
    
    def save_calibration_data(self):
        """Save calibration data to file"""
        # Update certificate data
        self.calibration_data['certificate_number'] = self.cert_num_var.get()
        self.calibration_data['technician'] = self.tech_var.get()
        self.calibration_data['next_calibration_due'] = self.next_cal_var.get()
        
        if self.save_calibration():
            self.progress_var.set("💾 Calibration data saved")
            self.save_btn.configure(state='disabled', bg=self.colors['bg_light'])
            messagebox.showinfo("Success", "Calibration data saved successfully!")
        else:
            messagebox.showerror("Error", "Failed to save calibration data")
    
    def print_certificate(self):
        """Print calibration certificate"""
        # Update certificate data
        self.calibration_data['certificate_number'] = self.cert_num_var.get()
        self.calibration_data['technician'] = self.tech_var.get()
        self.calibration_data['next_calibration_due'] = self.next_cal_var.get()
        
        if self.save_calibration():
            messagebox.showinfo("Print Certificate", 
                              "Certificate saved and ready for printing.\n\n"
                              "Connect to printer and select 'Print'.")
        else:
            messagebox.showerror("Error", "Failed to save certificate data")