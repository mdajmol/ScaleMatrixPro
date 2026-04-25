# ⚙️ SCALE CONFIGURATION - Arduino Uno Scale Integration (THEME INTEGRATED)
import tkinter as tk
from tkinter import ttk, messagebox
import serial.tools.list_ports
import json
import os
from datetime import datetime
from config import AppConfig
from utils.theme_manager import ThemeManager

class ScaleConfigurationDialog:
    """Arduino Uno Scale Configuration Dialog with Theme Support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()
        self.theme.register_window(self)
        self.config_file = AppConfig.SCALE_CONFIG_FILE
        
        # Arduino specific settings
        self.arduino_config = {
            'port': 'COM1',
            'baudrate': 9600,
            'timeout': 1,
            'arduino_auto_detect': True,
            'data_format': 'plain',  # 'plain' or 'g_suffix'
            'read_interval': 0.2,
            'unit': 'kg'
        }
        
        self.colors = self.theme.get_colors()
        self.load_config()
        self.create_dialog()
    
    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    saved_config = json.load(f)
                    self.arduino_config.update(saved_config)
        except Exception as e:
            print(f"Config load error: {e}")
    
    def save_config_to_file(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.arduino_config, f, indent=4)
            return True
        except Exception as e:
            print(f"Config save error: {e}")
            return False
    
    def create_dialog(self):
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("⚙️ Arduino Uno Scale Configuration")
        self.dialog.geometry("900x600")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Handle dialog close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - 900) // 2
        y = (screen_height - 600) // 2
        self.dialog.geometry(f"900x600+{x}+{y}")
        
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
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=15)
        header_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(header_frame,
                              text="⚙️ ARDUINO UNO SCALE CONFIGURATION",
                              font=self.theme.get_font(4, bold=True),
                              bg=self.colors['bg_main'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        # Arduino badge
        badge_frame = tk.Frame(header_frame, bg='#00979D', padx=10, pady=5)
        badge_frame.pack(side='right')
        tk.Label(badge_frame,
                text="Arduino Uno",
                font=self.theme.get_font(1, bold=True),
                bg='#00979D',
                fg='white').pack()
        
        # Connection Settings Card
        connection_card = self.create_card(scrollable_frame, "🔌 Connection Settings")
        connection_card.pack(fill='x', pady=(0, 15), padx=20)
        
        connection_content = tk.Frame(connection_card, bg=self.colors['bg_card'], padx=15, pady=15)
        connection_content.pack(fill='x')
        
        # COM Port
        port_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        port_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(port_frame,
                text="COM Port:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=12,
                anchor='w').pack(side='left')
        
        # Get available ports
        ports = [port.device for port in serial.tools.list_ports.comports()]
        ports.insert(0, "Auto-detect")
        
        self.port_var = tk.StringVar(value=self.arduino_config.get('port', 'COM1'))
        port_combo = ttk.Combobox(port_frame,
                                 textvariable=self.port_var,
                                 values=ports,
                                 state="readonly",
                                 width=15)
        port_combo.pack(side='left', padx=(10, 10))
        
        # Refresh ports
        refresh_btn = tk.Button(port_frame,
                               text="🔄 Refresh",
                               font=self.theme.get_font(-1),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               padx=8,
                               pady=3,
                               bd=0,
                               cursor='hand2',
                               command=lambda: self.refresh_ports(port_combo))
        refresh_btn.pack(side='left')
        
        # Auto-detect checkbox
        auto_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        auto_frame.pack(fill='x', pady=(0, 10))
        
        self.autodetect_var = tk.BooleanVar(value=self.arduino_config.get('arduino_auto_detect', True))
        auto_check = tk.Checkbutton(auto_frame,
                                   text="Auto-detect Arduino on startup",
                                   variable=self.autodetect_var,
                                   bg=self.colors['bg_card'],
                                   fg=self.colors['text_primary'],
                                   selectcolor=self.colors['bg_light'],
                                   font=self.theme.get_font())
        auto_check.pack(anchor='w')
        
        # Baud Rate
        baud_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        baud_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(baud_frame,
                text="Baud Rate:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=12,
                anchor='w').pack(side='left')
        
        baud_rates = ['9600', '4800', '2400', '19200', '38400', '115200']
        self.baud_var = tk.StringVar(value=str(self.arduino_config.get('baudrate', 9600)))
        baud_combo = ttk.Combobox(baud_frame,
                                 textvariable=self.baud_var,
                                 values=baud_rates,
                                 state="readonly",
                                 width=8)
        baud_combo.pack(side='left')
        
        # Timeout
        timeout_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        timeout_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(timeout_frame,
                text="Timeout (sec):",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=12,
                anchor='w').pack(side='left')
        
        self.timeout_var = tk.StringVar(value=str(self.arduino_config.get('timeout', 1)))
        timeout_entry = tk.Entry(timeout_frame,
                                textvariable=self.timeout_var,
                                font=self.theme.get_font(),
                                bg=self.colors['bg_light'],
                                fg=self.colors['text_primary'],
                                width=8)
        timeout_entry.pack(side='left')
        
        # Read Interval
        interval_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        interval_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(interval_frame,
                text="Read Interval:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=12,
                anchor='w').pack(side='left')
        
        self.interval_var = tk.StringVar(value=str(self.arduino_config.get('read_interval', 0.2)))
        interval_entry = tk.Entry(interval_frame,
                                 textvariable=self.interval_var,
                                 font=self.theme.get_font(),
                                 bg=self.colors['bg_light'],
                                 fg=self.colors['text_primary'],
                                 width=8)
        interval_entry.pack(side='left')
        
        tk.Label(interval_frame,
                text="seconds",
                font=self.theme.get_font(-1),
                bg=self.colors['bg_card'],
                fg=self.colors['text_muted']).pack(side='left', padx=(5, 0))
        
        # Unit Selection
        unit_frame = tk.Frame(connection_content, bg=self.colors['bg_card'])
        unit_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(unit_frame,
                text="Display Unit:",
                font=self.theme.get_font(0, bold=True),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary'],
                width=12,
                anchor='w').pack(side='left')
        
        self.unit_var = tk.StringVar(value=self.arduino_config.get('unit', 'kg'))
        unit_combo = ttk.Combobox(unit_frame,
                                 textvariable=self.unit_var,
                                 values=['kg', 'lb', 'g', 'ton'],
                                 state="readonly",
                                 width=8)
        unit_combo.pack(side='left')
        
        # Arduino Info Card
        info_card = self.create_card(scrollable_frame, "📟 Arduino Information")
        info_card.pack(fill='x', pady=(0, 15), padx=20)
        
        info_content = tk.Frame(info_card, bg=self.colors['bg_card'], padx=15, pady=15)
        info_content.pack(fill='x')
        
        info_text = """• Arduino Uno reads load cell data via HX711 amplifier
• Sends weight data as simple numbers via serial
• Default format: "12345" or "12345 g" (grams)
• Baud rate: 9600 (default, matches Arduino sketch)
• No parity, 8 data bits, 1 stop bit (standard Arduino)
• Make sure Arduino Serial Monitor is CLOSED when using this software"""
        
        info_label = tk.Label(info_content,
                             text=info_text,
                             font=self.theme.get_font(-1),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_primary'],
                             justify='left')
        info_label.pack(anchor='w')
        
        # Test Connection Frame
        test_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], padx=12, pady=10)
        test_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        self.status_var = tk.StringVar(value="🟡 Ready to configure")
        status_label = tk.Label(test_frame,
                               textvariable=self.status_var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_primary'])
        status_label.pack(side='left')
        
        test_btn = tk.Button(test_frame,
                            text="🔍 Test Connection",
                            font=self.theme.get_font(0, bold=True),
                            bg=self.colors['primary'],
                            fg='white',
                            padx=12,
                            pady=6,
                            bd=0,
                            cursor='hand2',
                            command=self.test_connection)
        test_btn.pack(side='right')
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_main'], padx=20, pady=10)
        button_frame.pack(fill='x')
        
        save_btn = tk.Button(button_frame,
                           text="💾 Save Configuration",
                           font=self.theme.get_font(1, bold=True),
                           bg=self.colors['success'],
                           fg='white',
                           padx=15,
                           pady=8,
                           bd=0,
                           cursor='hand2',
                           command=self.save_configuration)
        save_btn.pack(side='left', padx=(0, 10))
        
        apply_btn = tk.Button(button_frame,
                            text="🔄 Apply Settings",
                            font=self.theme.get_font(1, bold=True),
                            bg=self.colors['info'],
                            fg='white',
                            padx=15,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.apply_settings)
        apply_btn.pack(side='left', padx=(0, 10))
        
        autodetect_btn = tk.Button(button_frame,
                                 text="🎯 Auto-Detect Arduino",
                                 font=self.theme.get_font(0, bold=True),
                                 bg=self.colors['warning'],
                                 fg='white',
                                 padx=12,
                                 pady=6,
                                 bd=0,
                                 cursor='hand2',
                                 command=self.auto_detect_arduino)
        autodetect_btn.pack(side='left', padx=(0, 10))
        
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
    
    def create_card(self, parent, title):
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=1,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1)
        
        header = tk.Frame(card, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=15, pady=10)
        
        title_label = tk.Label(header,
                              text=title,
                              font=self.theme.get_font(2, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card
    
    def on_close(self):
        """Handle dialog close - unregister from theme manager"""
        self.theme.unregister_window(self)
        self.dialog.destroy()
    
    def refresh_ports(self, combo_widget):
        ports = [port.device for port in serial.tools.list_ports.comports()]
        ports.insert(0, "Auto-detect")
        combo_widget['values'] = ports
        messagebox.showinfo("Ports Refreshed", f"Found {len(ports)-1} COM port(s)")
    
    def test_connection(self):
        self.status_var.set("🔌 Testing connection...")
        self.dialog.update()
        
        port = self.port_var.get()
        
        if port == "Auto-detect":
            messagebox.showinfo("Test Connection", "Please select a specific COM port to test")
            self.status_var.set("🟡 Select a COM port")
            return
        
        try:
            import serial
            
            test_serial = serial.Serial(
                port=port,
                baudrate=int(self.baud_var.get()),
                timeout=float(self.timeout_var.get())
            )
            
            time.sleep(2)
            
            # Try to read a line
            data_received = False
            data_sample = ""
            start_time = time.time()
            while time.time() - start_time < 3:
                if test_serial.in_waiting > 0:
                    line = test_serial.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        data_received = True
                        data_sample = line
                        break
                time.sleep(0.1)
            
            test_serial.close()
            
            if data_received:
                self.status_var.set("✅ Arduino connected!")
                messagebox.showinfo("Test Connection", 
                                  f"✅ Successfully connected to {port}!\n\n"
                                  f"Data received: {data_sample}\n\n"
                                  f"Arduino is working correctly.")
            else:
                self.status_var.set("⚠️ Connected but no data")
                messagebox.showwarning("Test Connection", 
                                      f"Connected to {port} but no data received.\n\n"
                                      f"Make sure Arduino is sending data.")
                
        except serial.SerialException as e:
            self.status_var.set("❌ Connection failed")
            messagebox.showerror("Connection Error", f"Failed to connect:\n{str(e)}")
        except Exception as e:
            self.status_var.set("❌ Test failed")
            messagebox.showerror("Test Error", str(e))
    
    def auto_detect_arduino(self):
        """Auto-detect Arduino by scanning ports"""
        self.status_var.set("🔍 Scanning for Arduino...")
        self.dialog.update()
        
        try:
            from utils.arduino_parser import ArduinoParser
            import serial
            
            ports = serial.tools.list_ports.comports()
            detected_ports = []
            
            for port in ports:
                try:
                    print(f"Testing {port.device}...")
                    test_serial = serial.Serial(
                        port=port.device,
                        baudrate=int(self.baud_var.get()),
                        timeout=2
                    )
                    time.sleep(2)
                    
                    # Read a few lines
                    data_found = False
                    start_time = time.time()
                    while time.time() - start_time < 3:
                        if test_serial.in_waiting > 0:
                            line = test_serial.readline().decode('utf-8', errors='ignore').strip()
                            if line and ArduinoParser.is_valid_arduino_data(line):
                                data_found = True
                                break
                    
                    test_serial.close()
                    
                    if data_found:
                        detected_ports.append(port.device)
                        
                except:
                    continue
            
            if detected_ports:
                self.port_var.set(detected_ports[0])
                self.status_var.set(f"✅ Arduino found on {detected_ports[0]}")
                messagebox.showinfo("Auto-Detect", 
                                  f"✅ Arduino detected on {detected_ports[0]}!\n\n"
                                  f"Port configured automatically.")
            else:
                self.status_var.set("❌ No Arduino found")
                messagebox.showwarning("Auto-Detect", 
                                     "❌ No Arduino detected.\n\n"
                                     "Check:\n"
                                     "• USB connection\n"
                                     "• Correct drivers installed\n"
                                     "• Arduino is sending data\n"
                                     "• Arduino Serial Monitor is CLOSED")
                
        except Exception as e:
            self.status_var.set("❌ Detection failed")
            messagebox.showerror("Error", f"Auto-detect failed:\n{str(e)}")
    
    def save_configuration(self):
        try:
            self.arduino_config.update({
                'port': self.port_var.get(),
                'baudrate': int(self.baud_var.get()),
                'timeout': float(self.timeout_var.get()),
                'read_interval': float(self.interval_var.get()),
                'arduino_auto_detect': self.autodetect_var.get(),
                'unit': self.unit_var.get(),
                'last_modified': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            if self.save_config_to_file():
                self.status_var.set("✅ Configuration saved")
                messagebox.showinfo("Success", "Arduino configuration saved successfully!")
            else:
                self.status_var.set("❌ Save failed")
                messagebox.showerror("Error", "Failed to save configuration")
            
        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid value: {str(e)}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))
    
    def apply_settings(self):
        """Apply settings to running application"""
        try:
            if hasattr(self.app, 'scale_com'):
                # Update app's scale config
                self.app.scale_com.scale_config.update({
                    'port': self.port_var.get(),
                    'baudrate': int(self.baud_var.get()),
                    'timeout': float(self.timeout_var.get()),
                    'arduino_auto_detect': self.autodetect_var.get()
                })
                
                # Reconnect with new settings
                if hasattr(self.app.scale_com, 'is_connected') and self.app.scale_com.is_connected:
                    self.app.scale_com.disconnect()
                    self.app.scale_com.connect()
                
                self.status_var.set("✅ Settings applied")
                messagebox.showinfo("Success", "Arduino settings applied successfully!")
            else:
                messagebox.showwarning("Not Available", "Scale controller not available")
                
        except Exception as e:
            messagebox.showerror("Apply Error", f"Failed to apply settings:\n{str(e)}")