# 📡 SCALE COMMUNICATION - Arduino Uno Integration (FIXED)
import serial
import serial.tools.list_ports
import threading
import time
import json
import os
import re
from serial import SerialException
from utils.arduino_parser import ArduinoParser
from utils.scale_simulator import VirtualScaleSimulator

class ScaleCommunication:
    """Arduino Uno scale communication - FIXED for your Arduino code format"""
    
    def __init__(self):
        self.serial_port = None
        self.is_connected = False
        self.scale_thread = None
        self.stop_scale_thread = False
        self.connection_check_thread = None
        
        # Scale configuration
        from config import AppConfig
        self.config_file = AppConfig.SCALE_CONFIG_FILE
        self.current_weight = 0.0
        self.callback = None
        
        # Arduino settings
        self.read_interval = 0.2
        self.raw_data_buffer = ''
        
        # Connection monitoring
        self.last_connection_check = 0
        self.connection_check_interval = 5
        
        # Simulation mode
        self.simulation_mode = False
        self.virtual_scale = VirtualScaleSimulator()
        
        # Arduino parser
        self.parser = ArduinoParser()
        
        # Load configuration
        self.scale_config = self.load_config()
    
    def load_config(self):
        """Load Arduino configuration"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    if 'arduino_auto_detect' not in config:
                        config['arduino_auto_detect'] = True
                    return config
        except Exception as e:
            print(f"❌ Config load error: {e}")
        
        return {
            'port': self.detect_arduino_port(),
            'baudrate': 9600,
            'timeout': 1,
            'arduino_auto_detect': True,
            'data_format': 'plain'
        }
    
    def save_config(self, config):
        """Save Arduino configuration"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Config save error: {e}")
            return False
    
    def detect_arduino_port(self):
        """Auto-detect Arduino Uno by VID/PID or name"""
        try:
            ports = serial.tools.list_ports.comports()
            
            arduino_vid_pids = [
                (0x2341, 0x0043),  # Arduino Uno
                (0x2341, 0x0001),  # Arduino Uno R3
                (0x2A03, 0x0043),  # Arduino Uno (clone)
                (0x1A86, 0x7523),  # CH340 (common clone)
            ]
            
            for port in ports:
                if port.vid and port.pid:
                    if (port.vid, port.pid) in arduino_vid_pids:
                        print(f"✅ Found Arduino Uno: {port.device}")
                        return port.device
                
                if 'Arduino' in port.description or 'CH340' in port.description:
                    print(f"✅ Found Arduino: {port.device} ({port.description})")
                    return port.device
            
            available = [port.device for port in ports]
            if available:
                print(f"⚠️ No Arduino detected, using {available[0]}")
                return available[0]
            
        except Exception as e:
            print(f"Error detecting Arduino: {e}")
        
        return "COM1"
    
    def connect(self):
        """Connect to Arduino Uno"""
        if self.simulation_mode:
            self.is_connected = True
            print("✅ Connected to VIRTUAL Arduino (simulation mode)")
            return True
        
        try:
            if self.serial_port and self.serial_port.is_open:
                self.serial_port.close()
            
            print(f"🔌 Connecting to Arduino on {self.scale_config['port']}...")
            
            self.serial_port = serial.Serial(
                port=self.scale_config['port'],
                baudrate=self.scale_config.get('baudrate', 9600),
                timeout=self.scale_config.get('timeout', 1)
            )
            
            time.sleep(2)
            
            self.is_connected = True
            print(f"✅ Successfully connected to Arduino on {self.scale_config['port']}")
            return True
            
        except SerialException as e:
            self.is_connected = False
            print(f"❌ Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Arduino"""
        self.stop_scale_thread = True
        self.stop_connection_check = True
        
        if self.scale_thread and self.scale_thread.is_alive():
            self.scale_thread.join(timeout=2)
        
        if self.connection_check_thread and self.connection_check_thread.is_alive():
            self.connection_check_thread.join(timeout=2)
        
        try:
            if self.serial_port and self.serial_port.is_open:
                self.serial_port.close()
        except:
            pass
        
        self.is_connected = False
        print("✅ Arduino disconnected")
    
    def parse_arduino_line(self, line):
        """
        Parse Arduino output line like: "Weight: 0.00 kg" or "Weight: 0.00 g"
        Returns weight in kg
        """
        try:
            print(f"🔍 Parsing line: '{line}'")
            
            # Method 1: Look for "Weight: X.XX kg" format
            match_kg = re.search(r'Weight:\s*([0-9.]+)\s*kg', line, re.IGNORECASE)
            if match_kg:
                weight_kg = float(match_kg.group(1))
                print(f"✅ Parsed kg directly: {weight_kg} kg")
                return weight_kg
            
            # Method 2: Look for "Weight: X.XX g" format (your Arduino sends grams)
            match_g = re.search(r'Weight:\s*([0-9.]+)\s*g', line, re.IGNORECASE)
            if match_g:
                weight_grams = float(match_g.group(1))
                weight_kg = weight_grams / 1000.0
                print(f"✅ Parsed {weight_grams}g → {weight_kg:.3f} kg")
                return weight_kg
            
            # Method 3: Just a plain number
            numbers = re.findall(r'[-+]?\d*\.?\d+', line)
            if numbers:
                # Get the first number
                value = float(numbers[0])
                # If the line has 'g' or 'gram', convert to kg
                if 'g' in line.lower() and 'kg' not in line.lower():
                    weight_kg = value / 1000.0
                    print(f"✅ Found number {value} with 'g' → {weight_kg:.3f} kg")
                    return weight_kg
                # If the number is small (likely kg), use as is
                elif value < 100:
                    print(f"✅ Found small number {value} → treating as kg")
                    return value
                else:
                    # Large number, likely grams
                    weight_kg = value / 1000.0
                    print(f"✅ Found large number {value} → converting to {weight_kg:.3f} kg")
                    return weight_kg
            
            print(f"❌ Could not parse weight from: '{line}'")
            return None
            
        except Exception as e:
            print(f"Parse error: {e}")
            return None
    
    def read_scale_data(self):
        """Read data from Arduino"""
        error_count = 0
        max_errors = 10
        last_valid_weight = 0.0

        while not self.stop_scale_thread:
            try:
                if not self.serial_port or not self.serial_port.is_open:
                    time.sleep(0.1)
                    error_count += 1
                    if error_count >= max_errors:
                        print("❌ Serial port closed, stopping read thread")
                        break
                    continue
            
                if self.serial_port.in_waiting > 0:
                    lines = []
                    while self.serial_port.in_waiting > 0:
                        try:
                            line = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
                            if line:
                                lines.append(line)
                        except Exception as e:
                            print(f"Read error: {e}")
                            break
                    
                    if lines:
                        latest_line = lines[-1]
                        print(f"📥 Arduino raw: '{latest_line}'")
                        
                        weight_kg = self.parse_arduino_line(latest_line)
                        
                        if weight_kg is not None and weight_kg >= 0:
                            self.current_weight = weight_kg
                            last_valid_weight = weight_kg
                            print(f"⚖️ WEIGHT: {self.current_weight:.3f} kg")
                            
                            if self.callback:
                                self.callback(self.current_weight)
                            
                            error_count = 0
                        else:
                            print(f"⚠️ Using last valid weight: {last_valid_weight:.3f} kg")
                            # Keep showing last valid weight instead of 0
                            if self.callback and last_valid_weight > 0:
                                self.callback(last_valid_weight)
            
                time.sleep(0.05)
            
            except Exception as e:
                error_count += 1
                print(f"Arduino reading error: {e}")
                if error_count >= max_errors:
                    print("❌ Too many errors, stopping read thread")
                    break
                time.sleep(0.1)
    
    def start_connection_monitoring(self):
        """Start connection monitoring thread"""
        self.stop_connection_check = False
        self.connection_check_thread = threading.Thread(
            target=self._monitor_connection,
            daemon=True
        )
        self.connection_check_thread.start()
        print("🔍 Started connection monitoring")

    def _monitor_connection(self):
        """Monitor scale connection status"""
        while not self.stop_connection_check:
            try:
                if self.simulation_mode:
                    self.is_connected = True
                else:
                    if self.serial_port and self.serial_port.is_open:
                        try:
                            if self.serial_port.in_waiting >= 0:
                                self.is_connected = True
                            else:
                                self.is_connected = False
                        except:
                            self.is_connected = False
                    else:
                        self.is_connected = False
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Connection monitoring error: {e}")
                time.sleep(5)
    
    def start_reading(self, callback):
        """Start the Arduino reading thread"""
        print("🚀 Starting Arduino scale reading...")
        self.callback = callback
        
        if self.simulation_mode:
            self.virtual_scale.start(callback)
            self.is_connected = True
            self.stop_scale_thread = False
            self.start_connection_monitoring()
            print("✅ Virtual Arduino simulation started")
            return True
        
        if self.connect():
            self.stop_scale_thread = False
            self.scale_thread = threading.Thread(
                target=self.read_scale_data,
                daemon=True
            )
            self.scale_thread.start()
            self.start_connection_monitoring()
            print("✅ Arduino reading thread started")
        else:
            print("❌ Arduino not connected")
            self.start_connection_monitoring()
    
    def get_connection_status(self):
        """Get connection status"""
        return {
            'connected': self.is_connected,
            'scale_connected': self.is_connected and (self.serial_port and self.serial_port.is_open) and not self.simulation_mode,
            'simulation_mode': self.simulation_mode,
            'port': self.scale_config['port'],
            'baudrate': self.scale_config.get('baudrate', 9600),
            'current_weight': self.current_weight,
            'reading_active': not self.stop_scale_thread
        }
    
    def auto_detect_scale(self):
        """Auto-detect Arduino by scanning ports"""
        try:
            ports = serial.tools.list_ports.comports()
            detected_ports = []
            
            for port in ports:
                try:
                    test_serial = serial.Serial(
                        port=port.device,
                        baudrate=9600,
                        timeout=1
                    )
                    time.sleep(2)
                    
                    start_time = time.time()
                    while time.time() - start_time < 3:
                        if test_serial.in_waiting > 0:
                            line = test_serial.readline().decode('utf-8', errors='ignore').strip()
                            if line and ('Weight:' in line):
                                detected_ports.append(port.device)
                                break
                    
                    test_serial.close()
                    
                except:
                    continue
            
            if detected_ports:
                self.scale_config['port'] = detected_ports[0]
                self.save_config(self.scale_config)
                return True, f"✅ Arduino detected on {detected_ports[0]}"
            else:
                return False, "❌ No Arduino detected"
                
        except Exception as e:
            return False, f"Auto-detect error: {str(e)}"
    
    def set_simulation_mode(self, enabled=True, initial_weight=0.0):
        """Enable/disable simulation mode"""
        self.simulation_mode = enabled
        
        if enabled:
            print(f"🔧 Arduino simulation mode ENABLED")
            self.is_connected = True
            if initial_weight > 0:
                self.virtual_scale.set_weight(initial_weight)
        else:
            print("🔧 Arduino simulation mode DISABLED")
            self.is_connected = False
            self.virtual_scale.stop()
        
        return enabled