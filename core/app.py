# 🎛️ MAIN CONTROLLER - Application orchestration with Arduino integration
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime

from ui.login import LoginWindow
from ui.dashboard import Dashboard
from utils.serial_com import ScaleCommunication
from utils.file_handlers import UserManager, DataManager
from utils.email_handler import EmailHandler
from config import AppConfig

class BridgeScaleApp:
    """Main application controller with Arduino Uno scale integration"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bridge Scale System - Arduino Uno Integration")
        self.root.geometry("1300x900")
        self.root.configure(bg='#2c3e50')
        
        # Show loading state immediately
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        
        # Initialize managers
        self.user_manager = UserManager()
        self.data_manager = DataManager()
        self.scale_com = ScaleCommunication()
        self.email_handler = EmailHandler()  # NEW: Email handler
        
        # Application state
        self.current_user = None
        self.current_scale_id = None
        self.current_mode = 'new'
        self.is_locked = False
        
        # Weight data
        self.current_weight = 0.0
        self.stable_weight = 0.0
        self.first_weight_value = None
        self.second_weight_value = None
        
        # Scale API state
        self.scale_api_enabled = True
        self.last_scale_update = None
        self.connection_status = "CHECKING..."  # Initial status
        
        # Restore cursor
        self.root.config(cursor="")
        
        # Show login first
        self.show_login()
    
    def show_login(self):
        """Show login window"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.login_window = LoginWindow(self.root, self)
    
    def authenticate(self, username, password):
        """Authenticate user"""
        print(f"\n=== AUTHENTICATION ===")
        print(f"Username: {username}")
    
        user = self.user_manager.authenticate(username, password)
        if user:
            print(f"✅ Authentication successful for {user['full_name']}")
            self.current_user = user
            if hasattr(self, 'login_window'):
                self.login_window.destroy()
            self.create_dashboard()
            return True
    
        print(f"❌ Authentication failed for {username}")
        return False

    def create_dashboard(self):
        """Create main dashboard with deferred scale connection"""
        # Show loading state
        self.root.config(cursor="watch")
        self.root.update_idletasks()
    
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.dashboard = Dashboard(self.root, self)
    
        # Restore cursor - dashboard will handle its own loading
        self.root.config(cursor="")
    
        # ✅ CRITICAL FIX: Force immediate statistics load
        # Update dashboard stats IMMEDIATELY after creation
        self.root.after(100, lambda: self.dashboard.update_all_statistics())
    
        # ✅ DEFER scale connection until after UI is responsive
        self.root.after(1000, self.start_scale_reading)
    
    def start_scale_reading(self):
        """Start scale reading with better error handling"""
        try:
            # Start in background thread to avoid blocking UI
            scale_thread = threading.Thread(
                target=self._initialize_scale_connection,
                daemon=True
            )
            scale_thread.start()
        except Exception as e:
            print(f"Scale initialization error: {e}")

    def _initialize_scale_connection(self):
        """Initialize scale connection in background"""
        try:
            self.scale_com.start_reading(self.update_weight_display)
            self.update_connection_status()
        except Exception as e:
            print(f"Scale connection error: {e}")
    
    def update_connection_status(self):
        """Update connection status every 5 seconds"""
        if hasattr(self, 'dashboard') and self.dashboard:
            # Get status from scale_com
            if hasattr(self.scale_com, 'simulation_mode') and self.scale_com.simulation_mode:
                self.connection_status = "🎮 SIMULATION MODE"
            elif hasattr(self.scale_com, 'is_connected') and self.scale_com.is_connected:
                self.connection_status = "✅ ARDUINO CONNECTED"
            else:
                self.connection_status = "❌ ARDUINO NOT CONNECTED"
        
            # Update dashboard display
            if hasattr(self.dashboard, 'update_connection_status'):
                self.dashboard.update_connection_status(self.connection_status)
        
            # Also update New Scale window if it exists
            if hasattr(self, 'new_scale_window') and self.new_scale_window:
                try:
                    self.new_scale_window.update_connection_status(self.connection_status)
                except Exception as e:
                    # Window might be closed
                    print(f"Error updating new scale window connection: {e}")
                    self.new_scale_window = None
    
        # Schedule next update in 5 seconds
        if hasattr(self, 'root') and self.root:
            self.root.after(5000, self.update_connection_status)

    def update_weight_display(self, weight):
        """Update weight display in main thread"""
        self.current_weight = weight
        self.stable_weight = weight
        self.last_scale_update = time.time()
        
        # Update dashboard if it exists
        if hasattr(self, 'dashboard'):
            self.dashboard.update_weight_display(weight)
        
        # ALSO update New Scale window if it exists
        if hasattr(self, 'new_scale_window') and self.new_scale_window:
            try:
                self.new_scale_window.update_weight_display(weight)
            except Exception as e:
                # Window might be closed
                print(f"Error updating new scale window: {e}")
                self.new_scale_window = None
    
    def update_connection_status(self):
        """Update connection status every 5 seconds"""
        if hasattr(self, 'dashboard') and self.dashboard:
            status = self.scale_com.get_connection_status()
            if status['connected']:
                self.connection_status = "✅ ARDUINO CONNECTED"
            else:
                self.connection_status = "❌ ARDUINO NOT CONNECTED"
            
            # Update dashboard display
            self.dashboard.update_connection_status(self.connection_status)
            
            # ALSO update New Scale window if it exists
            if hasattr(self, 'new_scale_window') and self.new_scale_window:
                try:
                    self.new_scale_window.update_connection_status(self.connection_status)
                except Exception as e:
                    # Window might be closed
                    print(f"Error updating new scale window connection: {e}")
                    self.new_scale_window = None
        
        # Schedule next update in 5 seconds
        if hasattr(self, 'root') and self.root:
            self.root.after(5000, self.update_connection_status)
    
    def auto_detect_scale(self):
        """Auto-detect Arduino configuration"""
        success, message = self.scale_com.auto_detect_scale()
        return success, message
    
    def test_scale_connection(self, port_name):
        """Test Arduino connection with specific port"""
        try:
            # Temporarily update configuration
            old_port = self.scale_com.scale_config['port']
            self.scale_com.scale_config['port'] = port_name
            
            # Test connection
            if self.scale_com.connect():
                self.scale_com.disconnect()
                # Restore original configuration
                self.scale_com.scale_config['port'] = old_port
                return True, f"✅ Successfully connected to {port_name}"
            else:
                # Restore original configuration
                self.scale_com.scale_config['port'] = old_port
                return False, f"❌ Failed to connect to {port_name}"
                
        except Exception as e:
            # Restore original configuration on error
            self.scale_com.scale_config['port'] = old_port
            return False, f"❌ Connection test error: {str(e)}"
    
    def save_scale_configuration(self, config_data):
        """Save Arduino configuration"""
        return self.scale_com.save_config(config_data)
    
    def get_scale_configuration(self):
        """Get current scale configuration"""
        return self.scale_com.scale_config.copy()
    
    def capture_first_weight(self):
        """Capture first weight"""
        if self.is_locked:
            messagebox.showwarning("Locked", "This scale is completed and locked.")
            return False
    
        # TEMPORARY FIX FOR TESTING - Allow capture if simulation is on
        if hasattr(self.scale_com, 'simulation_mode') and self.scale_com.simulation_mode:
            # Simulation mode is active - allow capture
            pass
        elif not self.scale_com.is_connected:
            messagebox.showerror("Scale Error", "Arduino is not connected!")
            return False
    
        self.first_weight_value = self.stable_weight
        self.current_mode = 'load'
        return True
    
    def capture_second_weight(self):
        """Capture second weight"""
        if self.is_locked:
            messagebox.showwarning("Locked", "This scale is completed and locked.")
            return False
    
        # TEMPORARY FIX FOR TESTING - Allow capture if simulation is on
        if hasattr(self.scale_com, 'simulation_mode') and self.scale_com.simulation_mode:
            # Simulation mode is active - allow capture
            pass
        elif not self.scale_com.is_connected:
            messagebox.showerror("Scale Error", "Arduino is not connected!")
            return False
    
        if self.first_weight_value is None:
            messagebox.showwarning("No 1st Weight", "Please capture 1st weight first!")
            return False
    
        self.second_weight_value = self.stable_weight
        self.current_mode = 'unload'
        return True

    def save_scale_data(self, form_data):
        """Save NEW scale data (creates new scale ID) - UPDATED FOR DD:MM:YY"""
        if self.is_locked:
            messagebox.showwarning("Locked", "This scale is completed and locked.")
            return None
        
        # Validate mandatory fields
        missing_fields = self.validate_mandatory_fields(form_data)
        if missing_fields:
            messagebox.showerror("Missing Fields", 
                               "Please fill all mandatory fields:\n• " + "\n• ".join(missing_fields))
            return None
        
        # Check if we have weights
        if not self.first_weight_value and not self.second_weight_value:
            messagebox.showerror("No Weights", "Please capture at least one weight!")
            return None
        
        try:
            # Get current datetime in DD:MM:YY HH:MM format
            from utils.date_utils import DateUtils
            current_time = DateUtils.get_current_datetime()
            
            # Save data (creates new scale ID)
            scale_id = self.data_manager.save_weighment(
                form_data, 
                self.first_weight_value, 
                self.second_weight_value, 
                self.current_user
            )
            
            self.current_scale_id = scale_id
            
            # Create scale data for email
            scale_data = {
                'id': scale_id,
                'voucher_number': f"VOUCHER-{scale_id}",
                'load_operator': self.current_user['full_name'],
                'load_time': current_time if self.first_weight_value else '',
                'unload_time': current_time if self.second_weight_value else ''
            }
            
            # Send email if configured - NEW EMAIL FEATURE
            email_config = self.email_handler.get_config()
            if email_config.get('enabled', False) and email_config.get('send_on_save', True):
                # Run email sending in background thread to not block UI
                email_thread = threading.Thread(
                    target=self._send_scale_email,
                    args=(scale_data, form_data),
                    daemon=True
                )
                email_thread.start()
            
            return scale_id
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save data:\n{str(e)}")
            return None

    def update_scale_data(self, form_data, scale_id):
        """UPDATE existing scale data (uses existing scale ID) - UPDATED FOR DD:MM:YY"""
        if self.is_locked:
            messagebox.showwarning("Locked", "This scale is completed and locked.")
            return None
        
        # Validate mandatory fields
        missing_fields = self.validate_mandatory_fields(form_data)
        if missing_fields:
            messagebox.showerror("Missing Fields", 
                               "Please fill all mandatory fields:\n• " + "\n• ".join(missing_fields))
            return None
        
        # Check if we have weights
        if not self.first_weight_value and not self.second_weight_value:
            messagebox.showerror("No Weights", "Please capture at least one weight!")
            return None
        
        try:
            # Get current datetime in DD:MM:YY HH:MM format
            from utils.date_utils import DateUtils
            current_time = DateUtils.get_current_datetime()
            
            # Update existing record
            success = self.data_manager.update_weighment(
                scale_id,
                form_data, 
                self.first_weight_value, 
                self.second_weight_value, 
                self.current_user
            )
            
            if success:
                # Create scale data for email
                scale_data = {
                    'id': scale_id,
                    'voucher_number': f"VOUCHER-{scale_id}",
                    'load_operator': self.current_user['full_name'],
                    'load_time': current_time if self.first_weight_value else '',
                    'unload_time': current_time if self.second_weight_value else ''
                }
                
                # Send email if configured - NEW EMAIL FEATURE
                email_config = self.email_handler.get_config()
                if email_config.get('enabled', False) and email_config.get('send_on_save', True):
                    # Run email sending in background thread
                    email_thread = threading.Thread(
                        target=self._send_scale_email,
                        args=(scale_data, form_data),
                        daemon=True
                    )
                    email_thread.start()
                
                return scale_id
            else:
                messagebox.showerror("Update Error", "Failed to update scale data!")
                return None
                
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to update data:\n{str(e)}")
            return None
    
    def _send_scale_email(self, scale_data, form_data):
        """Send scale report via email in background thread"""
        try:
            success, message = self.email_handler.send_scale_report(
                scale_data,
                self.first_weight_value,
                self.second_weight_value,
                form_data
            )
            
            # Show notification in UI thread
            if success:
                def show_success():
                    messagebox.showinfo("Email Sent", "✅ Scale report emailed successfully!")
                self.root.after(0, show_success)
            else:
                def show_error():
                    messagebox.showwarning("Email Failed", f"⚠️ {message}")
                self.root.after(0, show_error)
                
        except Exception as e:
            print(f"Email sending error: {e}")
    
    def validate_mandatory_fields(self, form_data):
        """Validate mandatory form fields"""
        mandatory_fields = [
            ('material_name', 'Material Name'),
            ('seller_name', 'Seller Name'),
            ('seller_address', 'Seller Address'),
            ('customer_name', 'Customer Name'),
            ('truck_number', 'Truck Number'),
            ('scale_charge', 'Scale Charge'),
            ('price_per_kg', 'Price per Kg'),
            ('reduction_percent', 'Reduction %'),
            ('dust', 'Dust'),
            ('quantity', 'Quantity')
        ]
        
        missing_fields = []
        for field_key, field_name in mandatory_fields:
            if not form_data.get(field_key, '').strip():
                missing_fields.append(field_name)
        
        return missing_fields
    
    def new_scale(self):
        """Reset for new scale"""
        self.first_weight_value = None
        self.second_weight_value = None
        self.current_scale_id = None
        self.current_mode = 'new'
        self.is_locked = False
    
    def logout(self):
        """Logout user and return to login screen"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            try:
                # Disconnect scale
                self.scale_com.disconnect()
                
                # Clear user data
                self.current_user = None
                self.current_scale_id = None
                self.current_mode = 'new'
                self.is_locked = False
                self.first_weight_value = None
                self.second_weight_value = None
                self.current_weight = 0.0
                self.stable_weight = 0.0
                self.connection_status = "CHECKING..."
                
                # Destroy dashboard if it exists
                if hasattr(self, 'dashboard'):
                    try:
                        self.dashboard.destroy()
                    except:
                        pass
                    # Remove reference
                    del self.dashboard
                
                # Clear all widgets from root window
                for widget in self.root.winfo_children():
                    try:
                        widget.destroy()
                    except:
                        continue
                
                # Show login window again
                self.show_login()
                
            except Exception as e:
                print(f"Logout error: {e}")
                # Fallback: show error and force close
                messagebox.showerror("Logout Error", "Failed to logout properly. The application will restart.")
                self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()
    
    def __del__(self):
        """Cleanup"""
        self.scale_com.disconnect()