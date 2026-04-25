# 📁 FILE HANDLERS - Data storage and retrieval with enhanced statistics
import json
import csv
import os
import hashlib
from datetime import datetime
from config import AppConfig

# Import the date utility
from utils.date_utils import DateUtils

class UserManager:
    """Manager for user authentication and management"""
    
    def __init__(self):
        self.users_file = AppConfig.USERS_FILE
        self.load_users()
    
    def load_users(self):
        """Load users from JSON file"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r') as f:
                    data = f.read().strip()
                    
                    # Check if file is empty or contains invalid JSON
                    if not data:
                        print("Users file is empty, creating default admin...")
                        self.create_default_admin()
                        return
                    
                    try:
                        self.users = json.loads(data)
                        print(f"Loaded {len(self.users)} users from {self.users_file}")
                        
                        # Ensure users is a list
                        if not isinstance(self.users, list):
                            print(f"Warning: users data is not a list, converting...")
                            if isinstance(self.users, dict):
                                # If it's a dict with users inside
                                if 'users' in self.users:
                                    self.users = self.users['users']
                                else:
                                    # Convert dict to list
                                    self.users = [self.users]
                            else:
                                self.create_default_admin()
                                return
                        
                    except json.JSONDecodeError as e:
                        print(f"Error parsing users JSON: {e}")
                        print(f"File content: {data[:100]}...")
                        self.create_default_admin()
            else:
                print(f"Users file not found at {self.users_file}, creating default admin...")
                self.create_default_admin()
                
        except Exception as e:
            print(f"Error loading users: {e}")
            self.create_default_admin()
    
    def create_default_admin(self):
        """Create default admin user"""
        print("Creating default admin user...")
        self.users = [
            {
                "id": 1,
                "username": "admin",
                "full_name": "System Administrator",
                "password": self.hash_password("admin123"),  # Hash for "admin123"
                "role": "admin",
                "group": "Administrators",
                "status": "Active",
                "created_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "last_login": "",
                "login_count": 0
            }
        ]
        self.save_users()
        print(f"Default admin created. Password hash: {self.users[0]['password'][:20]}...")
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def save_users(self):
        """Save users to JSON file"""
        try:
            os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
            with open(self.users_file, 'w') as f:
                json.dump(self.users, f, indent=2)
            print(f"Users saved to {self.users_file}")
            return True
        except Exception as e:
            print(f"Error saving users: {e}")
            return False
    
    def authenticate(self, username, password):
        """Authenticate user with username and password"""
        print(f"\n=== AUTHENTICATION ===")
        print(f"Username: {username}")
        print(f"Number of users in database: {len(self.users)}")
        
        # Debug: Print all users
        for i, user in enumerate(self.users):
            print(f"User {i}: {type(user)} - {user}")
        
        # Hash the provided password
        hashed_password = self.hash_password(password)
        print(f"Password hash: {hashed_password[:20]}...")
        
        for i, user in enumerate(self.users):
            print(f"\nChecking user #{i+1}:")
            
            # Ensure user is a dictionary
            if not isinstance(user, dict):
                print(f"  ❌ User {i} is not a dictionary: {type(user)}")
                continue
            
            print(f"  Username in DB: {user.get('username', 'NO_USERNAME')}")
            print(f"  Status: {user.get('status', 'Active')}")
            
            if user.get('username') == username:
                print(f"  ✅ Username matches!")
                print(f"  Stored hash: {user.get('password', 'NO_PASSWORD')[:20]}...")
                print(f"  Provided hash: {hashed_password[:20]}...")
                
                if user.get('password') == hashed_password:
                    print(f"  ✅ Password matches!")
                    
                    # Check if user is active
                    if user.get('status', 'Active') != 'Active':
                        print(f"  ❌ User is not active")
                        return None
                    
                    print(f"  ✅ User is active")
                    print(f"✅ Authentication successful for {username}")
                    
                    # Update last login
                    user['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    user['login_count'] = user.get('login_count', 0) + 1
                    self.save_users()
                    
                    return user
                else:
                    print(f"  ❌ Password does not match")
            else:
                print(f"  ❌ Username does not match")
        
        print(f"\n❌ No matching user found for {username}")
        return None
    
    def create_user(self, user_data):
        """Create new user"""
        try:
            # Generate new ID
            new_id = max([u.get('id', 0) for u in self.users], default=0) + 1
            
            new_user = {
                "id": new_id,
                "username": user_data['username'],
                "full_name": user_data['full_name'],
                "password": self.hash_password(user_data['password']),
                "role": user_data.get('role', 'operator'),
                "group": user_data.get('group', 'Operators'),
                "status": user_data.get('status', 'Active'),
                "created_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "last_login": "",
                "login_count": 0
            }
            
            self.users.append(new_user)
            return self.save_users()
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
    
    def update_user(self, user_id, user_data):
        """Update existing user"""
        try:
            for i, user in enumerate(self.users):
                if user.get('id') == user_id:
                    # Update fields
                    for key, value in user_data.items():
                        if key != 'password' and key != 'id':
                            self.users[i][key] = value
                    
                    # Update password if provided
                    if 'password' in user_data and user_data['password']:
                        self.users[i]['password'] = self.hash_password(user_data['password'])
                    
                    return self.save_users()
            return False
        except Exception as e:
            print(f"Error updating user: {e}")
            return False
    
    def delete_user(self, user_id):
        """Delete user by ID"""
        try:
            self.users = [u for u in self.users if u.get('id') != user_id]
            return self.save_users()
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
    
    def get_user(self, user_id):
        """Get user by ID"""
        for user in self.users:
            if user.get('id') == user_id:
                return user
        return None
    
    def get_all_users(self):
        """Get all users"""
        return self.users.copy()


class DataManager:
    """Manager for scale data and statistics"""
    
    def __init__(self):
        self.weighments_file = AppConfig.WEIGHMENTS_FILE
        self.input_history_file = AppConfig.INPUT_HISTORY_FILE
        self.scale_config_file = AppConfig.SCALE_CONFIG_FILE
        
    def load_weighments(self):
        """Load weighments from CSV file"""
        weighments = []
        try:
            if os.path.exists(self.weighments_file):
                with open(self.weighments_file, 'r', newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        # Convert numeric fields
                        try:
                            row['id'] = int(row['id']) if row['id'] else 0
                            row['gross_weight'] = float(row['gross_weight']) if row['gross_weight'] else 0
                            row['tare_weight'] = float(row['tare_weight']) if row['tare_weight'] else 0
                            row['net_weight'] = float(row['net_weight']) if row['net_weight'] else 0
                            row['price_per_kg'] = float(row['price_per_kg']) if row['price_per_kg'] else 0
                            row['scale_charge'] = float(row['scale_charge']) if row['scale_charge'] else 0
                            row['reduction_percent'] = float(row['reduction_percent']) if row['reduction_percent'] else 0
                            row['dust'] = float(row['dust']) if row['dust'] else 0
                            row['quantity'] = float(row['quantity']) if row['quantity'] else 0
                        except (ValueError, TypeError):
                            pass
                        weighments.append(row)
        except Exception as e:
            print(f"Error loading weighments: {e}")
        
        return weighments
    
    def save_weighments(self, weighments):
        """Save weighments to CSV file"""
        try:
            os.makedirs(os.path.dirname(self.weighments_file), exist_ok=True)
            
            if weighments:
                # Define fieldnames
                fieldnames = [
                    'id', 'voucher_number', 'truck_number', 'driver_name', 'material_name',
                    'customer_name', 'seller_name', 'seller_address', 'customer_address',
                    'gross_weight', 'tare_weight', 'net_weight', 'price_per_kg',
                    'scale_charge', 'reduction_percent', 'dust', 'quantity',
                    'quantity_unit', 'challan_no', 'note', 'load_time', 'unload_time',
                    'load_operator', 'unload_operator', 'status'
                ]
                
                with open(self.weighments_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(weighments)
            else:
                # Create empty file with headers
                fieldnames = [
                    'id', 'voucher_number', 'truck_number', 'driver_name', 'material_name',
                    'customer_name', 'seller_name', 'seller_address', 'customer_address',
                    'gross_weight', 'tare_weight', 'net_weight', 'price_per_kg',
                    'scale_charge', 'reduction_percent', 'dust', 'quantity',
                    'quantity_unit', 'challan_no', 'note', 'load_time', 'unload_time',
                    'load_operator', 'unload_operator', 'status'
                ]
                
                with open(self.weighments_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
            
            return True
        except Exception as e:
            print(f"Error saving weighments: {e}")
            return False
    
    # In the DataManager class, update the save_weighment method:

    def save_weighment(self, form_data, first_weight, second_weight, current_user):
        """Save weighment data to CSV - UPDATED FOR DD:MM:YY"""
        try:
            from utils.date_utils import DateUtils
        
            # Generate unique ID
            scale_id = self._generate_scale_id()
        
            # Prepare data with DD:MM:YY format
            current_time = DateUtils.get_current_datetime()
        
            weighment_data = {
                'id': scale_id,
                'voucher_number': f"VCR-{scale_id}",
                'truck_number': form_data.get('truck_number', ''),
                'driver_name': form_data.get('driver_name', ''),
                'material_name': form_data.get('material_name', ''),
                'customer_name': form_data.get('customer_name', ''),
                'seller_name': form_data.get('seller_name', ''),
                'seller_address': form_data.get('seller_address', ''),
                'customer_address': form_data.get('customer_address', ''),
                'gross_weight': first_weight if first_weight else 0,
                'tare_weight': second_weight if second_weight else 0,
                'net_weight': (first_weight - second_weight) if first_weight and second_weight else 0,
                'price_per_kg': form_data.get('price_per_kg', '0.00'),
                'scale_charge': form_data.get('scale_charge', '0.00'),
                'reduction_percent': form_data.get('reduction_percent', '0.00'),
                'dust': form_data.get('dust', '0.00'),
                'quantity': form_data.get('quantity', '0.00'),
                'quantity_unit': form_data.get('quantity_unit', 'kg'),
                'challan_no': form_data.get('challan_no', ''),
                'note': form_data.get('note', 'N/A'),
                'load_time': current_time if first_weight else '',
                'unload_time': current_time if second_weight else '',
                'load_operator': current_user['full_name'],
                'unload_operator': current_user['full_name'] if second_weight else '',
                'status': 'completed' if first_weight and second_weight else 'load'
            }
            weighments.append(weighment)
            
            if self.save_weighments(weighments):
                # Update input history
                self.update_input_history(form_data)
                return new_id
            else:
                return None
                
        except Exception as e:
            print(f"Error saving weighment: {e}")
            return None
    
    def update_weighment(self, scale_id, form_data, first_weight, second_weight, user):
        """Update existing weighment"""
        try:
            weighments = self.load_weighments()
            
            for i, w in enumerate(weighments):
                if int(w.get('id', 0)) == int(scale_id):
                    # Calculate net weight
                    gross = float(first_weight) if first_weight else float(w.get('gross_weight', 0))
                    tare = float(second_weight) if second_weight else float(w.get('tare_weight', 0))
                    net = gross - tare if gross > 0 and tare > 0 else gross
                    
                    # Update weighment
                    weighments[i].update({
                        'truck_number': form_data.get('truck_number', w.get('truck_number', '')),
                        'driver_name': form_data.get('driver_name', w.get('driver_name', '')),
                        'material_name': form_data.get('material_name', w.get('material_name', '')),
                        'customer_name': form_data.get('customer_name', w.get('customer_name', '')),
                        'seller_name': form_data.get('seller_name', w.get('seller_name', '')),
                        'seller_address': form_data.get('seller_address', w.get('seller_address', '')),
                        'customer_address': form_data.get('customer_address', w.get('customer_address', '')),
                        'gross_weight': str(gross) if gross else w.get('gross_weight', ''),
                        'tare_weight': str(tare) if tare else w.get('tare_weight', ''),
                        'net_weight': str(net) if net > 0 else w.get('net_weight', ''),
                        'price_per_kg': form_data.get('price_per_kg', w.get('price_per_kg', '0.00')),
                        'scale_charge': form_data.get('scale_charge', w.get('scale_charge', '100.00')),
                        'reduction_percent': form_data.get('reduction_percent', w.get('reduction_percent', '0.00')),
                        'dust': form_data.get('dust', w.get('dust', '0.00')),
                        'quantity': form_data.get('quantity', w.get('quantity', '0.00')),
                        'quantity_unit': form_data.get('quantity_unit', w.get('quantity_unit', 'kg')),
                        'challan_no': form_data.get('challan_no', w.get('challan_no', '')),
                        'note': form_data.get('note', w.get('note', 'N/A')),
                        'unload_time': datetime.now().strftime('%d-%m-%y %H:%M') if second_weight else w.get('unload_time', ''),
                        'unload_operator': user['full_name'] if second_weight else w.get('unload_operator', ''),
                        'status': 'completed' if gross > 0 and tare > 0 else 'load' if gross > 0 else 'new'
                    })
                    
                    # Update load time if first weight was captured now
                    if first_weight and not w.get('load_time'):
                        weighments[i]['load_time'] = datetime.now().strftime('%d-%m-%y %H:%M')
                        weighments[i]['load_operator'] = user['full_name']
                    
                    break
            
            if self.save_weighments(weighments):
                # Update input history
                self.update_input_history(form_data)
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Error updating weighment: {e}")
            return False
    
    def get_weighment(self, scale_id):
        """Get weighment by ID"""
        try:
            weighments = self.load_weighments()
            for w in weighments:
                if int(w.get('id', 0)) == int(scale_id):
                    return w
            return None
        except Exception as e:
            print(f"Error getting weighment: {e}")
            return None
    
    def delete_weighment(self, scale_id):
        """Delete weighment by ID"""
        try:
            weighments = self.load_weighments()
            weighments = [w for w in weighments if int(w.get('id', 0)) != int(scale_id)]
            return self.save_weighments(weighments)
        except Exception as e:
            print(f"Error deleting weighment: {e}")
            return False
    
    def load_input_history(self):
        """Load input history from JSON file"""
        try:
            if os.path.exists(self.input_history_file):
                with open(self.input_history_file, 'r') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            print(f"Error loading input history: {e}")
            return {}
    
    def save_input_history(self, history):
        """Save input history to JSON file"""
        try:
            os.makedirs(os.path.dirname(self.input_history_file), exist_ok=True)
            with open(self.input_history_file, 'w') as f:
                json.dump(history, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving input history: {e}")
            return False
    
    def update_input_history(self, form_data):
        """Update input history with form data"""
        try:
            history = self.load_input_history()
            
            for field, value in form_data.items():
                if value and value.strip():
                    if field not in history:
                        history[field] = []
                    
                    # Add value if not already in history
                    if value not in history[field]:
                        history[field].insert(0, value)
                        
                        # Limit history size
                        if len(history[field]) > 20:
                            history[field] = history[field][:20]
            
            return self.save_input_history(history)
        except Exception as e:
            print(f"Error updating input history: {e}")
            return False
    
    def save_scale_config(self, config_data):
        """Save scale configuration"""
        try:
            os.makedirs(os.path.dirname(self.scale_config_file), exist_ok=True)
            with open(self.scale_config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving scale config: {e}")
            return False
    
    def load_scale_config(self):
        """Load scale configuration"""
        try:
            if os.path.exists(self.scale_config_file):
                with open(self.scale_config_file, 'r') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            print(f"Error loading scale config: {e}")
            return {}
    
    # ===== ENHANCED STATISTICS METHODS USING DateUtils =====
        
    def get_todays_statistics(self):
        """Get today's statistics from database using DateUtils"""
        try:
            today = datetime.now().date()
            scales = self.load_weighments()
            
            if not scales:
                return self.get_empty_stats()
            
            todays_count = 0
            todays_load_weight = 0
            todays_unload_weight = 0
            pending_count = 0
            completed_today = 0
            completed_load_weight = 0
            completed_unload_weight = 0
            total_scales = len(scales)
            total_load_weight = 0
            total_unload_weight = 0
            
            for scale in scales:
                # Get weights using safe_float
                gross = self.safe_float(scale.get('gross_weight', 0))
                tare = self.safe_float(scale.get('tare_weight', 0))
                
                # Total weights (for ALL scales)
                total_load_weight += gross
                total_unload_weight += tare
                
                # Check if this scale is from today using DateUtils
                date_str = scale.get('load_time', '')
                is_today = False
                
                if date_str:
                    dt = DateUtils.parse_date(date_str)
                    if dt and dt.date() == today:
                        is_today = True
                
                if is_today:
                    todays_count += 1
                    todays_load_weight += gross
                    todays_unload_weight += tare
                    
                    # Check if completed (both weights)
                    if gross > 0 and tare > 0:
                        completed_today += 1
                        completed_load_weight += gross
                        completed_unload_weight += tare
                
                # Check if pending (only first weight, regardless of date)
                if gross > 0 and tare == 0:
                    pending_count += 1
            
            return {
                'todays_count': todays_count,
                'todays_load_weight': todays_load_weight,
                'todays_unload_weight': todays_unload_weight,
                'pending_count': pending_count,
                'completed_today': completed_today,
                'completed_load_weight': completed_load_weight,
                'completed_unload_weight': completed_unload_weight,
                'total_scales': total_scales,
                'total_load_weight': total_load_weight,
                'total_unload_weight': total_unload_weight
            }
            
        except Exception as e:
            print(f"Error getting today's stats: {e}")
            import traceback
            traceback.print_exc()
            return self.get_empty_stats()
    
    def get_user_statistics(self, user_id):
        """Get statistics for specific user"""
        try:
            scales = self.load_weighments()
            
            if not scales:
                return {
                    'user_scales': 0,
                    'user_load_weight': 0,
                    'user_unload_weight': 0,
                    'completed_scales': 0
                }
            
            user_scales = 0
            user_load_weight = 0
            user_unload_weight = 0
            completed_scales = 0
            
            for scale in scales:
                # Check if this scale belongs to the user
                load_operator = scale.get('load_operator', '')
                
                # Admin (id=1) sees all scales
                # Regular users only see their scales
                if user_id > 1 and (not load_operator or str(user_id) not in load_operator):
                    continue
                
                user_scales += 1
                
                gross = self.safe_float(scale.get('gross_weight', 0))
                tare = self.safe_float(scale.get('tare_weight', 0))
                
                user_load_weight += gross
                user_unload_weight += tare
                
                if gross > 0 and tare > 0:
                    completed_scales += 1
            
            return {
                'user_scales': user_scales,
                'user_load_weight': user_load_weight,
                'user_unload_weight': user_unload_weight,
                'completed_scales': completed_scales
            }
            
        except Exception as e:
            print(f"Error getting user stats: {e}")
            import traceback
            traceback.print_exc()
            return {
                'user_scales': 0,
                'user_load_weight': 0,
                'user_unload_weight': 0,
                'completed_scales': 0
            }
    
    def get_todays_user_statistics(self, user_id):
        """Get today's statistics for specific user using DateUtils"""
        try:
            today = datetime.now().date()
            scales = self.load_weighments()
            
            if not scales:
                return {
                    'today_scales': 0,
                    'today_load': 0,
                    'today_unload': 0
                }
            
            today_scales = 0
            today_load = 0
            today_unload = 0
            
            for scale in scales:
                # Check if this scale belongs to the user
                load_operator = scale.get('load_operator', '')
                
                # Admin (id=1) sees all scales
                # Regular users only see their scales
                if user_id > 1 and (not load_operator or str(user_id) not in load_operator):
                    continue
                
                # Check if today's scale using DateUtils
                date_str = scale.get('load_time', '')
                is_today = False
                
                if date_str:
                    dt = DateUtils.parse_date(date_str)
                    if dt and dt.date() == today:
                        is_today = True
                
                if is_today:
                    today_scales += 1
                    
                    gross = self.safe_float(scale.get('gross_weight', 0))
                    tare = self.safe_float(scale.get('tare_weight', 0))
                    
                    today_load += gross
                    today_unload += tare
            
            return {
                'today_scales': today_scales,
                'today_load': today_load,
                'today_unload': today_unload
            }
            
        except Exception as e:
            print(f"Error getting today's user stats: {e}")
            import traceback
            traceback.print_exc()
            return {
                'today_scales': 0,
                'today_load': 0,
                'today_unload': 0
            }
    
    def get_todays_user_weights(self, user_id):
        """Get today's load/unload weights for user (legacy method for compatibility)"""
        stats = self.get_todays_user_statistics(user_id)
        return {
            'load_weight': stats.get('today_load', 0),
            'unload_weight': stats.get('today_unload', 0)
        }
    
    def get_empty_stats(self):
        """Return empty statistics"""
        return {
            'todays_count': 0,
            'todays_load_weight': 0,
            'todays_unload_weight': 0,
            'pending_count': 0,
            'completed_today': 0,
            'completed_load_weight': 0,
            'completed_unload_weight': 0,
            'total_scales': 0,
            'total_load_weight': 0,
            'total_unload_weight': 0
        }
    
    def safe_float(self, value, default=0.0):
        """Safely convert to float"""
        try:
            if value is None or value == '':
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def get_total_weight_stats(self):
        """Get total weight statistics"""
        try:
            stats = self.get_todays_statistics()
            return {
                'total_scales': stats.get('total_scales', 0),
                'total_load_weight': stats.get('total_load_weight', 0),
                'total_unload_weight': stats.get('total_unload_weight', 0),
            }
        except Exception as e:
            print(f"Error getting total weight stats: {e}")
            return {
                'total_scales': 0,
                'total_load_weight': 0,
                'total_unload_weight': 0,
            }
    
    def get_todays_weighments_count(self, date=None):
        """Get count of today's weighments"""
        try:
            stats = self.get_todays_statistics()
            return stats.get('todays_count', 0)
        except Exception as e:
            print(f"Error getting today's weighments count: {e}")
            return 0
    
    def get_pending_scales_count(self):
        """Get count of pending scales"""
        try:
            stats = self.get_todays_statistics()
            return stats.get('pending_count', 0)
        except Exception as e:
            print(f"Error getting pending scales count: {e}")
            return 0
    
    def get_user_scales_count(self, user_id):
        """Get count of scales for specific user"""
        try:
            stats = self.get_user_statistics(user_id)
            return stats.get('user_scales', 0)
        except Exception as e:
            print(f"Error getting user scales count: {e}")
            return 0