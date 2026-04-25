# 🗓️ CALENDAR TOOL - Simple Calendar
# File: ui/calendar_tool.py

import tkinter as tk
from tkinter import ttk
from datetime import datetime
import calendar

class CalendarTool:
    """Minimalistic calendar matching system_settings.py design"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        
        self.colors = {
            'primary': '#2A5C82', 'primary_light': '#3A7CA5',
            'bg_dark': '#121826', 'bg_main': '#1A2035',
            'bg_card': '#242B43', 'bg_light': '#2D364E',
            'text_primary': '#FFFFFF', 'text_secondary': '#B0B7C3',
            'success': '#4CAF50'
        }
        
        self.now = datetime.now()
        self.month = self.now.month
        self.year = self.now.year
        
        self.create_calendar()
    
    def create_calendar(self):
        """Create calendar dialog"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("🗓️ Calendar")
        self.dialog.geometry("400x450")
        self.dialog.configure(bg=self.colors['bg_main'])
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        # Center
        self.center_window()
        
        # Main container
        main = tk.Frame(self.dialog, bg=self.colors['bg_main'], padx=20, pady=20)
        main.pack(fill='both', expand=True)
        
        # Header
        header = tk.Frame(main, bg=self.colors['bg_main'])
        header.pack(fill='x', pady=(0, 15))
        
        # Previous month button
        prev_btn = tk.Button(header,
                           text="◀",
                           font=('Segoe UI', 12, 'bold'),
                           bg=self.colors['bg_light'],
                           fg=self.colors['text_primary'],
                           width=3,
                           bd=0,
                           cursor='hand2',
                           command=self.prev_month)
        prev_btn.pack(side='left')
        
        # Month/Year display
        self.month_year_var = tk.StringVar()
        month_year_label = tk.Label(header,
                                  textvariable=self.month_year_var,
                                  font=('Segoe UI', 14, 'bold'),
                                  bg=self.colors['bg_main'],
                                  fg=self.colors['text_primary'])
        month_year_label.pack(side='left', expand=True)
        
        # Next month button
        next_btn = tk.Button(header,
                           text="▶",
                           font=('Segoe UI', 12, 'bold'),
                           bg=self.colors['bg_light'],
                           fg=self.colors['text_primary'],
                           width=3,
                           bd=0,
                           cursor='hand2',
                           command=self.next_month)
        next_btn.pack(side='right')
        
        # Calendar frame
        self.calendar_frame = tk.Frame(main, bg=self.colors['bg_card'])
        self.calendar_frame.pack(fill='both', expand=True)
        
        # Today button
        today_btn = tk.Button(main,
                            text="📅 Today",
                            font=('Segoe UI', 10, 'bold'),
                            bg=self.colors['success'],
                            fg='white',
                            padx=20,
                            pady=8,
                            bd=0,
                            cursor='hand2',
                            command=self.go_today)
        today_btn.pack(pady=(15, 10))
        
        # Close button
        close_btn = tk.Button(main,
                            text="❌ Close",
                            font=('Segoe UI', 10, 'bold'),
                            bg=self.colors['bg_light'],
                            fg=self.colors['text_primary'],
                            padx=20,
                            pady=5,
                            bd=0,
                            cursor='hand2',
                            command=self.dialog.destroy)
        close_btn.pack()
        
        # Draw calendar
        self.draw_calendar()
    
    def center_window(self):
        """Center the dialog"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - 400) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - 450) // 2
        self.dialog.geometry(f"400x450+{x}+{y}")
    
    def draw_calendar(self):
        """Draw the calendar"""
        # Clear previous
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        # Update month/year display
        month_name = calendar.month_name[self.month]
        self.month_year_var.set(f"{month_name} {self.year}")
        
        # Days of week
        days_frame = tk.Frame(self.calendar_frame, bg=self.colors['bg_card'])
        days_frame.pack(pady=10)
        
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            color = self.colors['text_secondary']
            if i >= 5:  # Weekend
                color = self.colors['primary']
            
            tk.Label(days_frame,
                    text=day,
                    font=('Segoe UI', 10, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=color).grid(row=0, column=i, padx=10, pady=5)
        
        # Calendar days
        cal = calendar.monthcalendar(self.year, self.month)
        
        for week_num, week in enumerate(cal):
            for day_num, day in enumerate(week):
                if day != 0:
                    # Check if today
                    is_today = (day == self.now.day and 
                              self.month == self.now.month and 
                              self.year == self.now.year)
                    
                    bg_color = self.colors['success'] if is_today else self.colors['bg_light']
                    text_color = 'white' if is_today else self.colors['text_primary']
                    
                    day_frame = tk.Frame(days_frame,
                                       bg=bg_color,
                                       width=30,
                                       height=30)
                    day_frame.grid(row=week_num+1, column=day_num, padx=2, pady=2)
                    day_frame.grid_propagate(False)
                    
                    day_label = tk.Label(day_frame,
                                       text=str(day),
                                       font=('Segoe UI', 10),
                                       bg=bg_color,
                                       fg=text_color)
                    day_label.pack(expand=True)
    
    def prev_month(self):
        """Go to previous month"""
        if self.month == 1:
            self.month = 12
            self.year -= 1
        else:
            self.month -= 1
        self.draw_calendar()
    
    def next_month(self):
        """Go to next month"""
        if self.month == 12:
            self.month = 1
            self.year += 1
        else:
            self.month += 1
        self.draw_calendar()
    
    def go_today(self):
        """Go to current month"""
        self.month = self.now.month
        self.year = self.now.year
        self.draw_calendar()