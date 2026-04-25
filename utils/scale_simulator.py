# 🎮 VIRTUAL SCALE SIMULATOR - For testing without physical hardware
import threading
import time
import random
import sys
import os

# Fix import path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from core.scale_parser import ScaleParser

class VirtualScaleSimulator:
    """Simulates XK3190-D10 scale for testing purposes"""
    
    def __init__(self):
        self.is_running = False
        self.simulator_thread = None
        self.current_weight = 0.0
        self.target_weight = 0.0
        self.callback = None
        
        # Simulation settings
        self.simulation_speed = 0.5  # Weight change per second
        self.packet_interval = 0.2   # Send packet every 0.2 seconds
        self.is_stable = True
        
        # Track weight changes for realistic simulation
        self.weight_history = []
    
    def start(self, callback, initial_weight=0.0):
        """Start the virtual scale simulator"""
        self.callback = callback
        self.current_weight = initial_weight
        self.target_weight = initial_weight
        self.is_running = True
        
        self.simulator_thread = threading.Thread(
            target=self._simulation_loop,
            daemon=True
        )
        self.simulator_thread.start()
        print(f"✅ Virtual scale simulator started (weight: {initial_weight} kg)")
    
    def stop(self):
        """Stop the virtual scale simulator"""
        self.is_running = False
        if self.simulator_thread:
            self.simulator_thread.join(timeout=1)
        print("✅ Virtual scale simulator stopped")
    
    def set_weight(self, weight_kg):
        """Set a target weight for the simulator"""
        self.target_weight = float(weight_kg)
        print(f"📊 Virtual scale target weight set to: {weight_kg} kg")
    
    def _simulation_loop(self):
        """Main simulation loop - generates realistic scale data"""
        while self.is_running:
            # Gradually move toward target weight (like real scale settling)
            if abs(self.current_weight - self.target_weight) > 0.1:
                diff = self.target_weight - self.current_weight
                step = min(abs(diff), self.simulation_speed * self.packet_interval)
                self.current_weight += step if diff > 0 else -step
                self.is_stable = False
            else:
                self.is_stable = True
            
            # Generate realistic XK3190-D10 packet
            packet = self._generate_scale_packet(self.current_weight, self.is_stable)
            
            # Send to callback (just like real scale would)
            if self.callback:
                # Parse the packet using your real parser
                parsed_weight = ScaleParser.parse_weight_data(packet)
                self.callback(parsed_weight)
            
            # Store weight history
            self.weight_history.append(self.current_weight)
            if len(self.weight_history) > 100:
                self.weight_history.pop(0)
            
            time.sleep(self.packet_interval)
    
    def _generate_scale_packet(self, weight_kg, is_stable=True):
        """Generate a realistic XK3190-D10 protocol packet"""
        # Convert weight to XK3190-D10 format: +00000001B (for 0 kg)
        weight_int = int(abs(weight_kg))
        
        # Format: 6 digits, zero-padded
        weight_str = f"{weight_int:06d}"
        
        # Status character (varies based on weight and stability)
        # Real scale uses different chars: B, C, D, E, F
        status_chars = ['B', 'C', 'D', 'E', 'F']
        status_index = min(int(weight_int / 2000), 4) if weight_int > 0 else 0
        status_char = status_chars[status_index]
        
        # Add some randomness to make it feel real
        if not is_stable:
            status_char = chr(ord(status_char) + 1)  # Next char for unstable
        
        # Build packet: STX + SIGN + 6DIGITS + STATUS + ETX
        sign = '+' if weight_kg >= 0 else '-'
        packet = f"\x02{sign}{weight_str}01{status_char}\x03"
        
        return packet.encode('ascii')
    
    def add_random_load(self, min_kg=1000, max_kg=20000):
        """Add a random load for testing"""
        new_weight = random.uniform(min_kg, max_kg)
        self.set_weight(new_weight)
        return new_weight
    
    def clear_weight(self):
        """Clear weight to zero"""
        self.set_weight(0.0)
    
    def get_status(self):
        """Get simulator status"""
        return {
            'running': self.is_running,
            'current_weight': self.current_weight,
            'target_weight': self.target_weight,
            'is_stable': self.is_stable,
            'history_length': len(self.weight_history)
        }