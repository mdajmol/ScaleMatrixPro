# 🎨 THEME MANAGER - Centralized theme control for entire application
import json
import os
from config import AppConfig

class ThemeManager:
    """Single source of truth for all UI themes"""
    
    _instance = None  # Singleton pattern
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        
        # List of windows to notify on theme change
        self.theme_listeners = []
        
        # Default theme (will be overridden by settings)
        self.current_theme = {
            'mode': 'dark',
            'primary': '#2A5C82',
            'primary_light': '#3A7CA5',
            'secondary': '#FF7043',
            'accent': '#4CAF50',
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
            'border_light': '#3A4255',
            'font_family': 'Segoe UI',
            'font_size': 11
        }
        
        # Light theme override
        self.light_theme = {
            'mode': 'light',
            'primary': '#2A5C82',
            'primary_light': '#3A7CA5',
            'secondary': '#FF7043',
            'accent': '#4CAF50',
            'bg_dark': '#E5E9F0',
            'bg_main': '#F0F4F8',
            'bg_card': '#FFFFFF',
            'bg_light': '#FAFAFA',
            'text_primary': '#2C3E50',
            'text_secondary': '#5D6D7E',
            'text_muted': '#7F8C8D',
            'success': '#27AE60',
            'warning': '#F39C12',
            'error': '#E74C3C',
            'info': '#3498DB',
            'border_dark': '#BDC3C7',
            'border_light': '#D5DBDB',
            'font_family': 'Segoe UI',
            'font_size': 11
        }
        
        # Load settings from file
        self.load_settings()
    
    def load_settings(self):
        """Load theme settings from system_settings.json"""
        try:
            if os.path.exists(AppConfig.SYSTEM_SETTINGS_FILE):
                with open(AppConfig.SYSTEM_SETTINGS_FILE, 'r') as f:
                    settings = json.load(f)
                    
                    # Extract theme and font settings
                    general = settings.get('general', {})
                    ui = settings.get('ui', {})
                    
                    # Update theme mode
                    theme_mode = general.get('theme', 'dark')
                    self.current_theme['mode'] = theme_mode
                    
                    # Update font settings
                    self.current_theme['font_family'] = ui.get('font_family', 'Segoe UI')
                    self.current_theme['font_size'] = ui.get('font_size', 11)
                    
                    # Apply appropriate theme colors
                    if theme_mode == 'light':
                        self._apply_light_theme()
                    else:
                        self._apply_dark_theme()
                        
                    print(f"🎨 Theme loaded: {theme_mode} mode")
                    
        except Exception as e:
            print(f"⚠️ Error loading theme: {e}")
    
    def _apply_dark_theme(self):
        """Apply dark theme colors"""
        self.current_theme.update({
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
            'border_light': '#3A4255',
        })
    
    def _apply_light_theme(self):
        """Apply light theme colors"""
        self.current_theme.update(self.light_theme)
    
    def get_colors(self):
        """Return current color scheme"""
        return self.current_theme
    
    def get_color(self, key):
        """Get specific color by key"""
        return self.current_theme.get(key, '#000000')
    
    def get_font(self, size_modifier=0, bold=False):
        """Return font tuple with optional size adjustment"""
        family = self.current_theme['font_family']
        size = self.current_theme['font_size'] + size_modifier
        weight = 'bold' if bold else 'normal'
        return (family, size, weight)
    
    def register_window(self, window):
        """Register a window for theme updates"""
        if window not in self.theme_listeners:
            self.theme_listeners.append(window)
            print(f"📝 Registered window for theme updates: {window.__class__.__name__}")
    
    def unregister_window(self, window):
        """Unregister a window"""
        if window in self.theme_listeners:
            self.theme_listeners.remove(window)
    
    def notify_theme_changed(self):
        """Notify all registered windows that theme has changed"""
        print(f"🎨 Notifying {len(self.theme_listeners)} windows about theme change")
        
        # Reload settings first
        self.load_settings()
        
        # Notify each window
        for window in self.theme_listeners[:]:  # Use slice to avoid modification during iteration
            try:
                if hasattr(window, 'apply_theme') and callable(window.apply_theme):
                    window.apply_theme()
                elif hasattr(window, 'update_theme') and callable(window.update_theme):
                    window.update_theme()
            except Exception as e:
                print(f"⚠️ Error notifying window {window.__class__.__name__}: {e}")
                # Remove dead windows
                self.theme_listeners.remove(window)
    
    def lighten_color(self, hex_color, percent):
        """Lighten a hex color by percentage"""
        import colorsys
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        h, l, s = colorsys.rgb_to_hls(rgb[0]/255, rgb[1]/255, rgb[2]/255)
        l = min(1.0, l * (1 + percent/100))
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}'
    
    def darken_color(self, hex_color, percent):
        """Darken a hex color by percentage"""
        import colorsys
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        h, l, s = colorsys.rgb_to_hls(rgb[0]/255, rgb[1]/255, rgb[2]/255)
        l = max(0.0, l * (1 - percent/100))
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}'