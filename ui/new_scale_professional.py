import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from utils.file_handlers import DataManager
from utils.theme_manager import ThemeManager

class NewScaleProfessional:
    """Professional New Scale Interface with Theme Support"""
    
    def __init__(self, parent, app_controller):
        self.parent = parent
        self.app = app_controller
        self.theme = ThemeManager()  # Get theme manager instance
        self.theme.register_window(self)  # Register for theme updates
        
        # Get colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Create window
        self.window = tk.Toplevel(parent)
        self.window.title("⚖️ New Scale - Professional Interface")
        self.window.configure(bg=self.colors['bg_main'])
        self.window.transient(parent)
        self.window.grab_set()
        
        # Handle window close
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Set initial size (90% of screen)
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        initial_width = int(screen_width * 0.9)
        initial_height = int(screen_height * 0.9)
        
        # Center the window
        x = (screen_width - initial_width) // 2
        y = (screen_height - initial_height) // 2
        
        self.window.geometry(f"{initial_width}x{initial_height}+{x}+{y}")
        
        # Make window resizable
        self.window.resizable(True, True)
        
        # Create interface
        self.create_interface()
        
        # Load saved scales for navigation
        self.load_saved_scales()
        
        # Register this window with app controller
        if hasattr(self.app, 'new_scale_window'):
            try:
                self.app.new_scale_window.window.destroy()
            except:
                pass
        
        self.app.new_scale_window = self
        
        # Bind escape key to close
        self.window.bind('<Escape>', lambda e: self.on_close())
        
        # Bind window resize event
        self.window.bind('<Configure>', self.on_window_resize)
    
    def apply_theme(self):
        """Apply current theme to all widgets"""
        # Refresh colors from theme manager
        self.colors = self.theme.get_colors()
        
        # Recreate window with new theme
        if hasattr(self, 'window') and self.window:
            self.recreate_window()
    
    def recreate_window(self):
        """Recreate the window with new theme"""
        if hasattr(self, 'window') and self.window:
            # Save current state
            current_scale_id = self.app.current_scale_id
            first_weight = self.app.first_weight_value
            second_weight = self.app.second_weight_value
            form_data = {}
            
            # Save form data if exists
            if hasattr(self, 'form_vars'):
                for key, var in self.form_vars.items():
                    if isinstance(var, tk.StringVar):
                        form_data[key] = var.get()
            
            # Destroy old window
            self.window.destroy()
            
            # Create new window
            self.__init__(self.parent, self.app)
            
            # Restore state
            self.app.current_scale_id = current_scale_id
            self.app.first_weight_value = first_weight
            self.app.second_weight_value = second_weight
            
            # Restore form data
            if hasattr(self, 'form_vars') and form_data:
                for key, value in form_data.items():
                    if key in self.form_vars:
                        self.form_vars[key].set(value)
            
            # Update displays
            self.update_weight_displays()
            self.update_ui_state()
    
    def on_close(self):
        """Handle window close - unregister from theme manager"""
        self.theme.unregister_window(self)
        if hasattr(self.app, 'new_scale_window'):
            if self.app.new_scale_window == self:
                self.app.new_scale_window = None
        self.window.destroy()
    
    def create_interface(self):
        """Create the professional new scale interface with theme colors"""
        # Main container with responsive grid
        main_container = tk.Frame(self.window, bg=self.colors['bg_main'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Configure main container grid
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # ===== HEADER =====
        header_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        header_frame.grid(row=0, column=0, sticky='ew', pady=(0, 20))
        
        # Left side: Back button and Action buttons
        left_header = tk.Frame(header_frame, bg=self.colors['bg_main'])
        left_header.pack(side='left', fill='both', expand=True)
        
        # Back button
        back_btn = self.create_modern_button(
            left_header,
            text="← Back to Dashboard",
            bg_color=self.colors['bg_card'],
            command=self.on_close,
            width=15
        )
        back_btn.pack(side='left', padx=(0, 10))
        
        # Navigation/Action Buttons
        clear_btn = self.create_modern_button(
            left_header,
            text="🗑️ Clear All",
            bg_color=self.colors['error'],
            command=self.reset_form
        )
        clear_btn.pack(side='left', padx=(0, 10))
        
        save_close_btn = self.create_modern_button(
            left_header,
            text="💾 Save & Close →",
            bg_color=self.colors['success'],
            command=self.save_and_close
        )
        save_close_btn.pack(side='left', padx=(0, 20))
        
        # Middle: Select Scale ID Button
        middle_header = tk.Frame(header_frame, bg=self.colors['bg_main'])
        middle_header.pack(side='left', fill='y')
        
        # Select Scale ID Button
        scale_select_btn = self.create_modern_button(
            middle_header,
            text="📋 Select Scale ID ▼",
            bg_color=self.colors['info'],
            command=self.show_scale_dropdown
        )
        scale_select_btn.pack(side='left', padx=10)
        
        # Right side: Scale Navigation and Title
        right_header = tk.Frame(header_frame, bg=self.colors['bg_main'])
        right_header.pack(side='right', fill='y')
        
        # Scale Navigation Frame
        scale_nav_frame = tk.Frame(right_header, bg=self.colors['bg_main'])
        scale_nav_frame.pack(side='top', fill='x', pady=(0, 5))
        
        # Previous Scale Button
        prev_btn = self.create_modern_button(
            scale_nav_frame,
            text="◀ Previous",
            bg_color=self.colors['bg_card'],
            command=self.load_previous_scale,
            width=8
        )
        prev_btn.pack(side='left', padx=(0, 5))
        
        # Current Scale ID Display
        self.current_scale_var = tk.StringVar(value="New Scale")
        scale_id_frame = tk.Frame(scale_nav_frame, bg=self.colors['primary_light'], padx=10, pady=5)
        scale_id_frame.pack(side='left', padx=5)
        
        self.scale_id_label = tk.Label(scale_id_frame,
                                      textvariable=self.current_scale_var,
                                      font=self.theme.get_font(2, bold=True),
                                      bg=self.colors['primary_light'],
                                      fg='white')
        self.scale_id_label.pack()
        
        # Next Scale Button
        next_btn = self.create_modern_button(
            scale_nav_frame,
            text="Next ▶",
            bg_color=self.colors['bg_card'],
            command=self.load_next_scale,
            width=8
        )
        next_btn.pack(side='left', padx=(5, 0))
        
        # ===== PROGRESS STEPS =====
        steps_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        steps_frame.grid(row=1, column=0, sticky='ew', pady=(0, 20))
        
        steps = ["1. Basic Info", "2. Weights", "3. Details", "4. Review"]
        self.current_step = 0
        
        for i, step in enumerate(steps):
            step_frame = tk.Frame(steps_frame, bg=self.colors['bg_main'])
            step_frame.pack(side='left', padx=(0, 40))
            
            # Step circle
            circle = tk.Canvas(step_frame, width=30, height=30, 
                              highlightthickness=0, bg=self.colors['bg_main'])
            circle.pack()
            
            color = self.colors['primary'] if i == 0 else self.colors['border_dark']
            circle.create_oval(5, 5, 25, 25, fill=color, outline='')
            circle.create_text(15, 15, text=str(i+1), fill='white',
                              font=self.theme.get_font(2, bold=True))
            
            # Step label
            label = tk.Label(step_frame, text=step,
                           font=self.theme.get_font(),
                           bg=self.colors['bg_main'],
                           fg=self.colors['text_secondary'] if i > 0 else self.colors['primary'])
            label.pack(pady=(5, 0))
        
        # ===== CONTENT AREA =====
        content_container = tk.Frame(main_container, bg=self.colors['bg_main'])
        content_container.grid(row=2, column=0, sticky='nsew')
        
        # Configure content container grid
        content_container.grid_rowconfigure(0, weight=1)
        content_container.grid_columnconfigure(0, weight=1)
        
        # Create a paned window for resizable left-right split
        self.paned_window = tk.PanedWindow(content_container, 
                                          orient='horizontal',
                                          bg=self.colors['bg_main'],
                                          sashwidth=10,
                                          sashrelief='raised')
        # Removed invalid sashbg option
        self.paned_window.grid(row=0, column=0, sticky='nsew')
        
        # Left: Form Section
        left_column = tk.Frame(self.paned_window, bg=self.colors['bg_main'])
        
        # Form Card
        form_card = self.create_card(left_column, "SCALE INFORMATION")
        form_card.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create form with scrollbar
        self.create_scrollable_form(form_card)
        
        # Right: Weight & Actions Section
        right_column = tk.Frame(self.paned_window, bg=self.colors['bg_main'])
        
        # Configure right column grid for responsive layout
        right_column.grid_rowconfigure(0, weight=1)
        right_column.grid_rowconfigure(1, weight=1)
        right_column.grid_columnconfigure(0, weight=1)
        
        # Weight Display Card
        weight_card = self.create_card(right_column, "WEIGHT CONTROL")
        weight_card.grid(row=0, column=0, sticky='nsew', padx=5, pady=(5, 10))
        
        # Live Weight Display
        weight_display_frame = tk.Frame(weight_card, bg=self.colors['bg_card'], padx=15, pady=15)
        weight_display_frame.pack(fill='both', expand=True)
        
        self.weight_var = tk.StringVar(value="0.00")
        weight_label = tk.Label(weight_display_frame,
                               textvariable=self.weight_var,
                               font=self.theme.get_font(10, bold=True),
                               bg=self.colors['bg_card'],
                               fg=self.colors['primary'])
        weight_label.pack(expand=True)
        
        kg_label = tk.Label(weight_display_frame,
                           text="LIVE WEIGHT (kg)",
                           font=self.theme.get_font(1),
                           bg=self.colors['bg_card'],
                           fg=self.colors['text_secondary'])
        kg_label.pack(pady=(5, 0))
        
        # Connection Status
        self.connection_var = tk.StringVar(value="⚪ CHECKING...")
        connection_label = tk.Label(weight_card,
                                   textvariable=self.connection_var,
                                   font=self.theme.get_font(1),
                                   bg=self.colors['bg_card'],
                                   fg=self.colors['text_muted'],
                                   pady=5)
        connection_label.pack()
        
        # Weight Capture Buttons Frame
        weight_buttons_frame = tk.Frame(weight_card, bg=self.colors['bg_card'], pady=10)
        weight_buttons_frame.pack(fill='x', padx=10)
        
        # 1st Weight Button
        self.first_weight_btn = self.create_modern_button(
            weight_buttons_frame,
            text="⚖️ 1st WEIGHT",
            bg_color=self.colors['success'],
            command=self.capture_first_weight,
            width=10
        )
        self.first_weight_btn.pack(side='left', padx=(0, 5), fill='x', expand=True)
        
        # 2nd Weight Button
        self.second_weight_btn = self.create_modern_button(
            weight_buttons_frame,
            text="⚖️ 2nd WEIGHT",
            bg_color=self.colors['warning'],
            command=self.capture_second_weight,
            width=10
        )
        self.second_weight_btn.pack(side='left', padx=(5, 0), fill='x', expand=True)
        self.second_weight_btn.configure(state='disabled')
       
        # Action Card
        action_card = self.create_card(right_column, "QUICK ACTIONS")
        action_card.grid(row=1, column=0, sticky='nsew', padx=5, pady=(10, 5))
        
        # Action Buttons Grid
        action_frame = tk.Frame(action_card, bg=self.colors['bg_card'])
        action_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        actions = [
            ("💾", "Save Data", self.save_data),
            ("🖨️", "Print Slip", self.print_slip),
            ("🔄", "Reset Form", self.reset_form),
            ("📋", "Load Template", self.load_template),
            ("📊", "Calculate", self.calculate_totals),
            ("📧", "Email Report", self.email_report),
        ]
        
        # Create a 3x2 grid with responsive buttons
        for i, (icon, text, command) in enumerate(actions):
            row = i // 2
            col = i % 2
            
            # Create button with smaller height for better fit
            btn_frame = tk.Frame(action_frame, bg=self.colors['bg_card'])
            btn_frame.grid(row=row, column=col, padx=3, pady=3, sticky='nsew')
            btn_frame.grid_rowconfigure(0, weight=1)
            btn_frame.grid_columnconfigure(0, weight=1)
            
            btn = tk.Button(btn_frame,
                          text=f"{icon}\n{text}",
                          font=self.theme.get_font(0, bold=True),
                          bg=self.colors['bg_light'],
                          fg='white',
                          bd=0,
                          cursor='hand2',
                          command=command,
                          wraplength=80)
            btn.pack(fill='both', expand=True)
            
            # Hover effect
            def make_hover_func(button, bg_color):
                def on_enter(e):
                    button.configure(bg=self.theme.lighten_color(bg_color, 10))
                def on_leave(e):
                    button.configure(bg=bg_color)
                return on_enter, on_leave
            
            on_enter, on_leave = make_hover_func(btn, self.colors['bg_light'])
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            
            action_frame.grid_columnconfigure(col, weight=1)
            action_frame.grid_rowconfigure(row, weight=1)
        
        # Add frames to paned window
        self.paned_window.add(left_column, width=700, minsize=400)
        self.paned_window.add(right_column, width=300, minsize=250)
        
        # ===== BOTTOM STATUS =====
        status_frame = tk.Frame(main_container, bg=self.colors['bg_main'])
        status_frame.grid(row=3, column=0, sticky='ew', pady=(20, 0))
        
        self.status_var = tk.StringVar(value="🟢 Ready for 1st Weight")
        status_label = tk.Label(status_frame,
                               textvariable=self.status_var,
                               font=self.theme.get_font(1, bold=True),
                               bg=self.colors['bg_main'],
                               fg=self.colors['success'])
        status_label.pack(side='left')
        
        # Initialize UI state
        self.update_ui_state()
    
    def create_card(self, parent, title):
        """Create a professional card with theme colors"""
        card = tk.Frame(parent,
                       bg=self.colors['bg_card'],
                       bd=1,
                       relief='flat',
                       highlightbackground=self.colors['border_dark'],
                       highlightthickness=1)
        
        # Card header
        header = tk.Frame(card, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=15, pady=10)
        
        title_label = tk.Label(header,
                              text=title,
                              font=self.theme.get_font(2, bold=True),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'])
        title_label.pack(side='left')
        
        return card
    
    def create_modern_button(self, parent, text, bg_color, command=None, width=None, height=None):
        """Create a modern styled button"""
        btn = tk.Button(parent,
                       text=text,
                       font=self.theme.get_font(0, bold=True),
                       bg=bg_color,
                       fg='white',
                       padx=12 if not width else 8,
                       pady=8,
                       bd=0,
                       cursor='hand2',
                       width=width,
                       height=height,
                       command=command)
        
        # Hover effect
        def on_enter(e):
            btn.configure(bg=self.theme.lighten_color(bg_color, 10))
        
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    def create_scrollable_form(self, parent):
        """Create form with scrollbar for responsiveness"""
        # Create main container
        form_container = tk.Frame(parent, bg=self.colors['bg_card'])
        form_container.pack(fill='both', expand=True)
        
        # Create canvas with scrollbar
        canvas_frame = tk.Frame(form_container, bg=self.colors['bg_card'])
        canvas_frame.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_card'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        self.scrollable_form_frame = tk.Frame(canvas, bg=self.colors['bg_card'])
        
        self.scrollable_form_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_form_frame, anchor="nw", width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind canvas resize to update scrollable frame width
        canvas.bind('<Configure>', lambda e: canvas.itemconfig('all', width=e.width))
        
        # Create form
        self.create_form(self.scrollable_form_frame)
    
    def create_form(self, parent):
        """Create the scale information form with theme colors"""
        form_frame = tk.Frame(parent, bg=self.colors['bg_card'], padx=15, pady=15)
        form_frame.pack(fill='both', expand=True)
        
        # Form grid
        form_grid = tk.Frame(form_frame, bg=self.colors['bg_card'])
        form_grid.pack(fill='both', expand=True)
        
        # ===== WEIGHT DISPLAY BOXES =====
        weight_row = tk.Frame(form_grid, bg=self.colors['bg_card'])
        weight_row.grid(row=0, column=0, columnspan=4, sticky='ew', pady=(0, 15))
        
        # 1st Weight Display Box
        first_weight_frame = tk.Frame(weight_row, bg=self.colors['bg_light'], relief='groove', bd=1, padx=10, pady=8)
        first_weight_frame.pack(side='left', padx=(0, 10), fill='both', expand=True)
        
        tk.Label(first_weight_frame, text="1st WEIGHT", font=self.theme.get_font(-1, bold=True),
                bg=self.colors['bg_light'], fg=self.colors['text_secondary']).pack()
        
        self.first_weight_display_var = tk.StringVar(value="---")
        self.first_weight_display_label = tk.Label(first_weight_frame,
                                                  textvariable=self.first_weight_display_var,
                                                  font=self.theme.get_font(2, bold=True),
                                                  bg=self.colors['bg_light'],
                                                  fg=self.colors['primary'])
        self.first_weight_display_label.pack()
        
        # 2nd Weight Display Box
        second_weight_frame = tk.Frame(weight_row, bg=self.colors['bg_light'], relief='groove', bd=1, padx=10, pady=8)
        second_weight_frame.pack(side='left', padx=10, fill='both', expand=True)
        
        tk.Label(second_weight_frame, text="2nd WEIGHT", font=self.theme.get_font(-1, bold=True),
                bg=self.colors['bg_light'], fg=self.colors['text_secondary']).pack()
        
        self.second_weight_display_var = tk.StringVar(value="---")
        self.second_weight_display_label = tk.Label(second_weight_frame,
                                                   textvariable=self.second_weight_display_var,
                                                   font=self.theme.get_font(2, bold=True),
                                                   bg=self.colors['bg_light'],
                                                   fg=self.colors['warning'])
        self.second_weight_display_label.pack()
        
        # Net Weight Display Box
        net_weight_frame = tk.Frame(weight_row, bg=self.colors['bg_light'], relief='groove', bd=1, padx=10, pady=8)
        net_weight_frame.pack(side='left', padx=(10, 0), fill='both', expand=True)
        
        tk.Label(net_weight_frame, text="NET WEIGHT", font=self.theme.get_font(-1, bold=True),
                bg=self.colors['bg_light'], fg=self.colors['text_secondary']).pack()
        
        self.net_weight_display_var = tk.StringVar(value="---")
        self.net_weight_display_label = tk.Label(net_weight_frame,
                                                textvariable=self.net_weight_display_var,
                                                font=self.theme.get_font(2, bold=True),
                                                bg=self.colors['bg_light'],
                                                fg=self.colors['success'])
        self.net_weight_display_label.pack()
        
        # ===== FORM FIELDS =====
        # Initialize form variables
        self.form_vars = {
            'material': tk.StringVar(),
            'truck': tk.StringVar(),
            'driver': tk.StringVar(),
            'seller': tk.StringVar(),
            'seller_address': tk.StringVar(),
            'customer': tk.StringVar(),
            'customer_address': tk.StringVar(),
            'scale_charge': tk.StringVar(value="100.00"),
            'price': tk.StringVar(value="0.00"),
            'reduction': tk.StringVar(value="0.00"),
            'dust': tk.StringVar(value="0.00"),
            'quantity': tk.StringVar(value="0.00"),
            'quantity_unit': tk.StringVar(value="kg"),
            'challan': tk.StringVar(),
            'note': tk.StringVar(value="N/A"),
        }
     
        # Form fields configuration
        fields = [
            # (Label, Variable, Row, Col, Width, Required)
            ("Material Name *", self.form_vars['material'], 1, 0, 25, True),
            ("Truck Number *", self.form_vars['truck'], 1, 2, 20, True),
            ("Driver Name", self.form_vars['driver'], 2, 0, 25, False),
            ("Customer Name *", self.form_vars['customer'], 2, 2, 20, True),
            ("Seller Name *", self.form_vars['seller'], 3, 0, 25, True),
            ("Scale Charge *", self.form_vars['scale_charge'], 3, 2, 20, True),
            ("Seller Address *", self.form_vars['seller_address'], 4, 0, 25, True),
            ("Price per Kg *", self.form_vars['price'], 4, 2, 20, True),
            ("Customer Address", self.form_vars['customer_address'], 5, 0, 25, False),
            ("Reduction % *", self.form_vars['reduction'], 5, 2, 20, True),
            ("Dust *", self.form_vars['dust'], 6, 0, 25, True),
            ("Quantity *", self.form_vars['quantity'], 6, 2, 20, True),
            ("Challan No", self.form_vars['challan'], 7, 0, 25, False),
            ("Note", self.form_vars['note'], 7, 2, 20, False),
        ]
        
        for label_text, var, row, col, width, required in fields:
            # Label
            label = tk.Label(form_grid,
                           text=label_text,
                           font=self.theme.get_font(-1),
                           bg=self.colors['bg_card'],
                           fg=self.colors['text_secondary'] if not required else self.colors['text_primary'])
            label.grid(row=row, column=col, padx=(0, 8), pady=6, sticky='w')
            
            # Entry field
            if label_text == "Quantity *":
                # Quantity with unit dropdown
                qty_frame = tk.Frame(form_grid, bg=self.colors['bg_card'])
                qty_frame.grid(row=row, column=col+1, padx=(0, 15), pady=6, sticky='ew')
                
                entry = tk.Entry(qty_frame,
                               textvariable=var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=width-8,
                               relief='flat',
                               bd=1,
                               highlightbackground=self.colors['border_dark'],
                               highlightcolor=self.colors['primary'])
                entry.pack(side='left', fill='x', expand=True)
                
                # Unit dropdown
                units = ["kg", "Pcs", "Bag", "Ltr"]
                unit_combo = ttk.Combobox(qty_frame,
                                         textvariable=self.form_vars['quantity_unit'],
                                         values=units,
                                         state="readonly",
                                         width=5)
                unit_combo.pack(side='left', padx=(5, 0))
                
            else:
                entry = tk.Entry(form_grid,
                               textvariable=var,
                               font=self.theme.get_font(),
                               bg=self.colors['bg_light'],
                               fg=self.colors['text_primary'],
                               width=width,
                               relief='flat',
                               bd=1,
                               highlightbackground=self.colors['border_dark'],
                               highlightcolor=self.colors['primary'])
                entry.grid(row=row, column=col+1, padx=(0, 15), pady=6, sticky='ew')
            
            # Configure grid columns
            form_grid.columnconfigure(col+1, weight=1)
        
        # Configure grid rows
        for i in range(8):
            form_grid.rowconfigure(i, weight=1)
    
    def on_window_resize(self, event):
        """Handle window resize events"""
        if event.widget == self.window:
            pass
    
    def update_weight_displays(self):
        """Update all weight display boxes"""
        try:
            # Update 1st weight display
            if self.app.first_weight_value is not None:
                self.first_weight_display_var.set(f"{self.app.first_weight_value:.2f} kg")
            else:
                self.first_weight_display_var.set("---")
            
            # Update 2nd weight display
            if self.app.second_weight_value is not None:
                self.second_weight_display_var.set(f"{self.app.second_weight_value:.2f} kg")
            else:
                self.second_weight_display_var.set("---")
            
            # Calculate and update net weight
            self.calculate_net_weight()
            
        except Exception as e:
            print(f"Error updating weight displays: {e}")
    
    # ===== WEIGHT CAPTURE METHODS =====
    
    def capture_first_weight(self):
        """Capture first weight"""
        try:
            # Check if scale is connected (unless in simulation mode)
            if not self.app.scale_com.is_connected and not getattr(self.app.scale_com, 'simulation_mode', False):
                messagebox.showerror("Scale Error", "Scale is not connected!")
                return False
            
            if self.app.is_locked:
                messagebox.showwarning("Locked", "This scale is completed and locked.")
                return False
            
            # Capture the current stable weight as first weight
            self.app.first_weight_value = self.app.stable_weight
            self.app.current_mode = 'load'
            
            # Update weight displays
            self.weight_var.set(f"{self.app.first_weight_value:.2f}")
            self.first_weight_display_var.set(f"{self.app.first_weight_value:.2f} kg")
            
            # Calculate and update net weight
            self.calculate_net_weight()
            
            # Update UI state
            self.update_ui_state()
            
            # Update status message
            self.status_var.set("🟢 First weight captured! Ready for 2nd weight.")
            
            messagebox.showinfo("Success", "First weight captured successfully!")
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture first weight: {str(e)}")
            return False
    
    def capture_second_weight(self):
        """Capture second weight"""
        try:
            # Check if first weight exists
            if self.app.first_weight_value is None:
                messagebox.showwarning("No First Weight", "Please capture first weight first!")
                return False
            
            # Check if scale is connected (unless in simulation mode)
            if not self.app.scale_com.is_connected and not getattr(self.app.scale_com, 'simulation_mode', False):
                messagebox.showerror("Scale Error", "Scale is not connected!")
                return False
            
            if self.app.is_locked:
                messagebox.showwarning("Locked", "This scale is completed and locked.")
                return False
            
            # Capture the current stable weight as second weight
            self.app.second_weight_value = self.app.stable_weight
            self.app.current_mode = 'unload'
            
            # Update weight displays
            self.weight_var.set(f"{self.app.second_weight_value:.2f}")
            self.second_weight_display_var.set(f"{self.app.second_weight_value:.2f} kg")
            
            # Calculate and update net weight
            self.calculate_net_weight()
            
            # Update UI state
            self.update_ui_state()
            
            # Update status message
            self.status_var.set("🟢 Second weight captured! Ready to save.")
            
            messagebox.showinfo("Success", "Second weight captured successfully!")
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture second weight: {str(e)}")
            return False
    
    def calculate_net_weight(self):
        """Calculate and display net weight"""
        try:
            if self.app.first_weight_value is not None and self.app.second_weight_value is not None:
                net = abs(self.app.first_weight_value - self.app.second_weight_value)
                self.net_weight_display_var.set(f"{net:.2f} kg")
            elif self.app.first_weight_value is not None:
                self.net_weight_display_var.set(f"{self.app.first_weight_value:.2f} kg (Load only)")
            elif self.app.second_weight_value is not None:
                self.net_weight_display_var.set(f"{self.app.second_weight_value:.2f} kg (Unload only)")
            else:
                self.net_weight_display_var.set("---")
        except Exception as e:
            print(f"Error calculating net weight: {e}")
            self.net_weight_display_var.set("---")
    
    def update_ui_state(self):
        """Update UI based on current mode"""
        try:
            if self.app.current_scale_id:
                # Scale ID exists (loaded or saved scale)
                if self.app.first_weight_value is not None:
                    # 1st weight is done
                    self.first_weight_btn.configure(state='disabled')
                    if self.app.second_weight_value is None:
                        # 2nd weight not done yet
                        self.second_weight_btn.configure(state='normal')
                    else:
                        # Both weights done
                        self.second_weight_btn.configure(state='disabled')
                else:
                    # Scale ID exists but no 1st weight
                    self.first_weight_btn.configure(state='normal')
                    self.second_weight_btn.configure(state='disabled')
            else:
                # New scale (no scale ID)
                self.first_weight_btn.configure(state='normal')
                self.second_weight_btn.configure(state='disabled')
            
            # Update status based on current mode
            if self.app.current_mode == 'completed':
                self.status_var.set("🔒 Scale Completed & Locked")
            elif self.app.current_mode == 'unload':
                self.status_var.set("⚡ Ready for 2nd Weight")
            elif self.app.first_weight_value is not None:
                self.status_var.set("🟢 First weight captured! Ready for 2nd weight.")
            else:
                self.status_var.set("🟢 Ready for 1st Weight")
                
        except Exception as e:
            print(f"Error updating UI state: {e}")
    
    # ===== SAVE DATA METHOD - FIXED WORKING VERSION =====
    
    def save_data(self):
        """Save scale data - WORKING VERSION with email support"""
        try:
            # Collect form data
            form_data = {
                'material_name': self.form_vars['material'].get().strip(),
                'seller_name': self.form_vars['seller'].get().strip(),
                'seller_address': self.form_vars['seller_address'].get().strip(),
                'driver_name': self.form_vars['driver'].get().strip(),
                'truck_number': self.form_vars['truck'].get().strip(),
                'customer_name': self.form_vars['customer'].get().strip(),
                'customer_address': self.form_vars['customer_address'].get().strip(),
                'scale_charge': self.form_vars['scale_charge'].get().strip(),
                'price_per_kg': self.form_vars['price'].get().strip(),
                'reduction_percent': self.form_vars['reduction'].get().strip(),
                'dust': self.form_vars['dust'].get().strip(),
                'quantity': self.form_vars['quantity'].get().strip(),
                'quantity_unit': self.form_vars['quantity_unit'].get().strip(),
                'challan_no': self.form_vars['challan'].get().strip(),
                'note': self.form_vars['note'].get().strip()
            }
            
            # Debug: Print form data
            print(f"\n=== DEBUG SAVE DATA ===")
            print(f"Form Data: {form_data}")
            print(f"First Weight: {self.app.first_weight_value}")
            print(f"Second Weight: {self.app.second_weight_value}")
            print(f"Current Scale ID: {self.app.current_scale_id}")
            print(f"Current Mode: {self.app.current_mode}")
            print(f"Is Locked: {self.app.is_locked}")
            
            # Validate mandatory fields
            mandatory_fields = [
                ('material_name', 'Material Name'),
                ('seller_name', 'Seller Name'),
                ('seller_address', 'Seller Address'),
                ('truck_number', 'Truck Number'),
                ('customer_name', 'Customer Name'),
                ('scale_charge', 'Scale Charge'),
                ('price_per_kg', 'Price per Kg'),
                ('reduction_percent', 'Reduction %'),
                ('dust', 'Dust'),
                ('quantity', 'Quantity')
            ]
            
            missing_fields = []
            for field_key, field_name in mandatory_fields:
                if not form_data.get(field_key, ''):
                    missing_fields.append(field_name)
                    print(f"Missing field: {field_name}")
            
            if missing_fields:
                messagebox.showerror("Missing Fields", 
                                   "Please fill all mandatory fields:\n• " + "\n• ".join(missing_fields))
                return None
            
            # Check if we have weights
            if not self.app.first_weight_value and not self.app.second_weight_value:
                print("ERROR: No weights captured!")
                messagebox.showerror("No Weights", "Please capture at least one weight!")
                return None
            
            # Check if scale is locked
            if self.app.is_locked:
                print("ERROR: Scale is locked!")
                messagebox.showwarning("Locked", "This scale is completed and locked.")
                return None
            
            # ===== DIRECT DATA MANAGER SAVE (GUARANTEED TO WORK) =====
            from utils.file_handlers import DataManager
            from utils.date_utils import DateUtils
            data_manager = DataManager()
            current_time = DateUtils.get_current_datetime()
            
            # Calculate net weight
            if self.app.first_weight_value and self.app.second_weight_value:
                net_weight = abs(self.app.first_weight_value - self.app.second_weight_value)
            else:
                net_weight = 0
            
            # Prepare scale record
            scale_record = {
                'material_name': form_data['material_name'],
                'truck_number': form_data['truck_number'],
                'driver_name': form_data['driver_name'],
                'seller_name': form_data['seller_name'],
                'seller_address': form_data['seller_address'],
                'customer_name': form_data['customer_name'],
                'customer_address': form_data['customer_address'],
                'scale_charge': form_data['scale_charge'],
                'price_per_kg': form_data['price_per_kg'],
                'reduction_percent': form_data['reduction_percent'],
                'dust': form_data['dust'],
                'quantity': form_data['quantity'],
                'quantity_unit': form_data['quantity_unit'],
                'challan_no': form_data['challan_no'],
                'note': form_data['note'],
                'gross_weight': str(self.app.first_weight_value) if self.app.first_weight_value else '0',
                'tare_weight': str(self.app.second_weight_value) if self.app.second_weight_value else '0',
                'net_weight': str(net_weight),
                'load_time': current_time if self.app.first_weight_value else '',
                'unload_time': current_time if self.app.second_weight_value else '',
                'load_operator': self.app.current_user['full_name'] if hasattr(self.app, 'current_user') else '',
                'unload_operator': self.app.current_user['full_name'] if self.app.second_weight_value else '',
                'status': 'completed' if (self.app.first_weight_value and self.app.second_weight_value) else 'load'
            }
            
            # Load existing scales
            scales = data_manager.load_weighments()
            
            if self.app.current_scale_id:
                # UPDATE EXISTING SCALE
                print(f"DEBUG: Updating scale ID {self.app.current_scale_id}")
                scale_record['id'] = str(self.app.current_scale_id)
                scale_record['voucher_number'] = f"VCR-{self.app.current_scale_id}"
                
                # Find and update the scale
                found = False
                for i, scale in enumerate(scales):
                    if str(scale.get('id')) == str(self.app.current_scale_id):
                        scales[i] = scale_record
                        found = True
                        break
                
                if found:
                    if data_manager.save_weighments(scales):
                        scale_id = self.app.current_scale_id
                        print(f"DEBUG: Update successful! Scale ID: {scale_id}")
                        save_successful = True
                    else:
                        print("DEBUG: Update failed during save!")
                        messagebox.showerror("Error", "Failed to update scale data!")
                        return None
                else:
                    print(f"DEBUG: Scale ID {self.app.current_scale_id} not found!")
                    messagebox.showerror("Error", f"Scale ID {self.app.current_scale_id} not found!")
                    return None
            else:
                # CREATE NEW SCALE
                print("DEBUG: Creating new scale...")
                
                # Generate new ID
                if scales and len(scales) > 0:
                    # Get the highest ID and increment
                    max_id = 0
                    for scale in scales:
                        try:
                            scale_id_val = int(scale.get('id', 0))
                            if scale_id_val > max_id:
                                max_id = scale_id_val
                        except (ValueError, TypeError):
                            pass
                    new_id = max_id + 1
                else:
                    new_id = 1
                
                scale_record['id'] = str(new_id)
                scale_record['voucher_number'] = f"VCR-{new_id}"
                
                # Add to scales list
                scales.append(scale_record)
                
                # Save all scales
                if data_manager.save_weighments(scales):
                    scale_id = new_id
                    print(f"DEBUG: Save successful! New Scale ID: {scale_id}")
                    save_successful = True
                else:
                    print("DEBUG: Save failed!")
                    messagebox.showerror("Error", "Failed to save scale data!")
                    return None
            
            if save_successful:
                # Update app state
                self.app.current_scale_id = scale_id
                self.current_scale_var.set(f"Scale #{scale_id}")
                self.scale_id_label.configure(bg=self.colors['primary'])
                
                # Update mode based on weights
                if self.app.first_weight_value and self.app.second_weight_value:
                    self.app.current_mode = 'completed'
                    self.app.is_locked = True
                    self.status_var.set("🔒 Scale Completed & Locked!")
                    messagebox.showinfo("Success", "✅ Scale completed and locked!")
                else:
                    self.status_var.set(f"✅ Scale #{scale_id} saved successfully!")
                    messagebox.showinfo("Success", f"✅ Data saved successfully!\nScale ID: {scale_id}")
                
                # Refresh scale list
                self.load_saved_scales()
                
                # Update UI state after save
                self.update_ui_state()
                
                # ===== SEND EMAIL IF CONFIGURED =====
                try:
                    from utils.email_handler import EmailHandler
                    email_handler = EmailHandler()
                    config = email_handler.get_config()
                    
                    if config.get('enabled', False) and config.get('send_on_save', True):
                        print("DEBUG: Sending email...")
                        
                        # Create scale data for email
                        scale_data = {
                            'id': scale_id,
                            'voucher_number': f"VCR-{scale_id}",
                            'load_operator': self.app.current_user['full_name'] if hasattr(self.app, 'current_user') else '',
                            'load_time': current_time if self.app.first_weight_value else '',
                            'unload_time': current_time if self.app.second_weight_value else ''
                        }
                        
                        # Send email in background
                        import threading
                        def send_email():
                            try:
                                success, message = email_handler.send_scale_report(
                                    scale_data,
                                    self.app.first_weight_value,
                                    self.app.second_weight_value,
                                    form_data
                                )
                                
                                if success:
                                    print(f"✅ Email sent for Scale #{scale_id}")
                                else:
                                    print(f"⚠️ Email failed: {message}")
                            except Exception as e:
                                print(f"Email sending error: {e}")
                        
                        email_thread = threading.Thread(target=send_email, daemon=True)
                        email_thread.start()
                        
                except Exception as e:
                    print(f"Email configuration error (non-critical): {e}")
                
                return scale_id
            
            return None
            
        except Exception as e:
            print(f"ERROR in save_data(): {str(e)}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Save Error", f"Failed to save data:\n{str(e)}")
            return None
   
    def save_and_close(self):
        """Save data and close window"""
        if self.save_data():
            self.on_close()
    
    # ===== SCALE NAVIGATION METHODS =====
    
    def load_saved_scales(self):
        """Load all saved scale IDs for navigation"""
        try:
            self.data_manager = DataManager()
            self.all_scales = self.data_manager.load_weighments()
            
            # Sort scales by ID in descending order (newest first)
            if self.all_scales:
                try:
                    self.all_scales.sort(key=lambda x: int(x.get('id', 0)) if str(x.get('id', '')).isdigit() else 0, reverse=True)
                except:
                    self.all_scales.sort(key=lambda x: x.get('id', ''), reverse=True)
            
            # Get current scale index
            self.current_scale_index = -1  # -1 means "New Scale"
            
            # If we have a current scale ID, find its position
            if hasattr(self.app, 'current_scale_id') and self.app.current_scale_id:
                scale_id_str = str(self.app.current_scale_id)
                for i, scale in enumerate(self.all_scales):
                    if str(scale.get('id', '')) == scale_id_str:
                        self.current_scale_index = i
                        break
            
            # Update scale display
            self.update_scale_display()
            
        except Exception as e:
            print(f"Error loading scales: {e}")
            self.all_scales = []
            self.current_scale_index = -1
    
    def update_scale_display(self):
        """Update the scale ID display"""
        if self.current_scale_index == -1:
            self.current_scale_var.set("New Scale")
            self.scale_id_label.configure(bg=self.colors['primary_light'])
        elif 0 <= self.current_scale_index < len(self.all_scales):
            scale = self.all_scales[self.current_scale_index]
            scale_id = scale.get('id', 'Unknown')
            self.current_scale_var.set(f"Scale #{scale_id}")
            self.scale_id_label.configure(bg=self.colors['primary'])
        else:
            self.current_scale_var.set("No Scales")
            self.scale_id_label.configure(bg=self.colors['bg_card'])
    
    def load_previous_scale(self):
        """Load the previous scale in the list"""
        if not self.all_scales:
            messagebox.showinfo("No Scales", "No saved scales found!")
            return
        
        if self.current_scale_index < len(self.all_scales) - 1:
            self.current_scale_index += 1
            self.load_scale_data(self.current_scale_index)
            self.update_scale_display()
    
    def load_next_scale(self):
        """Load the next scale in the list"""
        if not self.all_scales:
            messagebox.showinfo("No Scales", "No saved scales found!")
            return
        
        if self.current_scale_index > 0:
            self.current_scale_index -= 1
            self.load_scale_data(self.current_scale_index)
            self.update_scale_display()
        elif self.current_scale_index == 0:
            # Go back to new scale mode
            self.current_scale_index = -1
            self.reset_form()
            self.update_scale_display()
    
    def load_scale_data(self, index):
        """Load scale data into form fields"""
        if index < 0 or index >= len(self.all_scales):
            return
        
        scale = self.all_scales[index]
        
        # Load data into form variables
        self.form_vars['material'].set(scale.get('material_name', ''))
        self.form_vars['truck'].set(scale.get('truck_number', ''))
        self.form_vars['driver'].set(scale.get('driver_name', ''))
        self.form_vars['seller'].set(scale.get('seller_name', ''))
        self.form_vars['seller_address'].set(scale.get('seller_address', ''))
        self.form_vars['customer'].set(scale.get('customer_name', ''))
        self.form_vars['customer_address'].set(scale.get('customer_address', ''))
        self.form_vars['scale_charge'].set(scale.get('scale_charge', '100.00'))
        self.form_vars['price'].set(scale.get('price_per_kg', '0.00'))
        self.form_vars['reduction'].set(scale.get('reduction_percent', '0.00'))
        self.form_vars['dust'].set(scale.get('dust', '0.00'))
        self.form_vars['quantity'].set(scale.get('quantity', '0.00'))
        self.form_vars['quantity_unit'].set(scale.get('quantity_unit', 'kg'))
        self.form_vars['challan'].set(scale.get('challan_no', ''))
        self.form_vars['note'].set(scale.get('note', 'N/A'))
        
        # Load weights into app
        gross_weight = scale.get('gross_weight', '')
        tare_weight = scale.get('tare_weight', '')
        
        # Reset weight values
        self.app.first_weight_value = None
        self.app.second_weight_value = None
        
        if gross_weight and str(gross_weight).strip() and str(gross_weight).strip() != '0':
            try:
                self.app.first_weight_value = float(gross_weight)
            except:
                self.app.first_weight_value = None
        
        if tare_weight and str(tare_weight).strip() and str(tare_weight).strip() != '0':
            try:
                self.app.second_weight_value = float(tare_weight)
            except:
                self.app.second_weight_value = None
        
        # Update weight displays
        self.update_weight_displays()
        
        # Update status
        scale_id = scale.get('id', '')
        self.status_var.set(f"✅ Loaded Scale #{scale_id}")
        
        # Set app's current scale ID
        if scale_id:
            self.app.current_scale_id = int(scale_id) if str(scale_id).isdigit() else scale_id
        
        # Update mode based on weights
        if self.app.first_weight_value is not None and self.app.second_weight_value is not None:
            self.app.current_mode = 'completed'
            self.app.is_locked = True
        elif self.app.first_weight_value is not None:
            self.app.current_mode = 'unload'
            self.app.is_locked = False
        else:
            self.app.current_mode = 'new'
            self.app.is_locked = False
        
        # Update UI state
        self.update_ui_state()
    
    # ===== FUNCTIONALITY METHODS =====
    
    def get_scale_data_for_print(self):
        """Get scale data from current form for printing"""
        try:
            # Collect current form data
            form_data = {
                'material_name': self.form_vars['material'].get(),
                'truck_number': self.form_vars['truck'].get(),
                'driver_name': self.form_vars['driver'].get(),
                'seller_name': self.form_vars['seller'].get(),
                'seller_address': self.form_vars['seller_address'].get(),
                'customer_name': self.form_vars['customer'].get(),
                'customer_address': self.form_vars['customer_address'].get(),
                'scale_charge': self.form_vars['scale_charge'].get(),
                'price_per_kg': self.form_vars['price'].get(),
                'reduction_percent': self.form_vars['reduction'].get(),
                'dust': self.form_vars['dust'].get(),
                'quantity': self.form_vars['quantity'].get(),
                'quantity_unit': self.form_vars['quantity_unit'].get(),
                'challan_no': self.form_vars['challan'].get(),
                'note': self.form_vars['note'].get(),
            }
            
            # Get current scale ID
            scale_id = self.app.current_scale_id
            
            if not scale_id:
                return None
            
            # Create scale data
            scale_data = {
                'id': scale_id,
                'voucher_number': f"VOUCHER-{scale_id}",
                'material_name': form_data['material_name'],
                'truck_number': form_data['truck_number'],
                'driver_name': form_data['driver_name'],
                'seller_name': form_data['seller_name'],
                'seller_address': form_data['seller_address'],
                'customer_name': form_data['customer_name'],
                'customer_address': form_data['customer_address'],
                'gross_weight': self.app.first_weight_value,
                'tare_weight': self.app.second_weight_value,
                'quantity': form_data['quantity'],
                'quantity_unit': form_data['quantity_unit'],
                'challan_no': form_data['challan_no'],
                'note': form_data['note'],
                'load_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S') if self.app.first_weight_value else '',
                'unload_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S') if self.app.second_weight_value else '',
                'load_operator': self.app.current_user['full_name'] if hasattr(self.app, 'current_user') else '',
                'unload_operator': self.app.current_user['full_name'] if hasattr(self.app, 'current_user') else '',
            }
            
            return scale_data
            
        except Exception as e:
            print(f"Error getting scale data for print: {e}")
            return None
    
    def reset_form(self):
        """Reset form fields"""
        for var in self.form_vars.values():
            if isinstance(var, tk.StringVar):
                if var.get() in ["100.00", "0.00", "kg", "N/A"]:
                    continue
                var.set("")
        
        # Reset weight displays
        self.first_weight_display_var.set("---")
        self.second_weight_display_var.set("---")
        self.net_weight_display_var.set("---")
        self.weight_var.set("0.00")
        
        # Reset weight values in app
        self.app.first_weight_value = None
        self.app.second_weight_value = None
        self.app.current_scale_id = None
        self.app.current_mode = 'new'
        self.app.is_locked = False
        
        # Reset button states
        self.first_weight_btn.configure(state='normal')
        self.second_weight_btn.configure(state='disabled')
        
        # Set to new scale mode
        self.current_scale_index = -1
        self.current_scale_var.set("New Scale")
        self.scale_id_label.configure(bg=self.colors['primary_light'])
        
        # Update status
        self.status_var.set("🔄 Form reset - Ready for 1st Weight")
        self.update_ui_state()
        
        messagebox.showinfo("Reset", "Form has been reset!")
    
    def load_template(self):
        """Load template data"""
        # Sample template data
        template = {
            'material': "Pipe Fittings & Door",
            'truck': "DM TA 13-0070",
            'driver': "Driver Name",
            'seller': "Mpril",
            'seller_address': "Shahpur, Madhabpur, Habiganj",
            'customer': "Customer Name",
            'customer_address': "Dhaka",
            'scale_charge': "100.00",
            'price': "50.00",
            'reduction': "2.00",
            'dust': "1.00",
            'quantity': "1000.00",
            'quantity_unit': "kg",
            'challan': "12345",
            'note': "Sample template data",
        }
        
        # Load into form
        for key, value in template.items():
            if key in self.form_vars:
                self.form_vars[key].set(value)
        
        self.status_var.set("📋 Template loaded - Ready for editing")
        messagebox.showinfo("Template", "Sample template loaded!")
    
    def calculate_totals(self):
        """Calculate total amounts"""
        try:
            quantity = float(self.form_vars['quantity'].get() or 0)
            price = float(self.form_vars['price'].get() or 0)
            reduction = float(self.form_vars['reduction'].get() or 0)
            
            # Calculate net price after reduction
            net_price = price * (1 - reduction/100)
            total_amount = quantity * net_price
            
            messagebox.showinfo(
                "Calculation Results",
                f"Quantity: {quantity} {self.form_vars['quantity_unit'].get()}\n"
                f"Price per unit: {price:.2f}\n"
                f"Reduction: {reduction}%\n"
                f"Net price: {net_price:.2f}\n"
                f"Total Amount: {total_amount:,.2f}"
            )
        except ValueError:
            messagebox.showerror("Calculation Error", "Please enter valid numbers for calculation")
    
    def email_report(self):
        """Send email report"""
        if not self.app.current_scale_id:
            messagebox.showinfo("Email", "Please save scale data first to email report!")
            return
        
        # Check if email is configured
        from utils.email_handler import EmailHandler
        email_handler = EmailHandler()
        config = email_handler.get_config()
        
        if not config.get('enabled', False):
            messagebox.showinfo("Email Not Configured", 
                              "Email sending is not configured. Please configure email settings from dashboard.")
            return
        
        # Collect form data for email
        form_data = {
            'material_name': self.form_vars['material'].get(),
            'truck_number': self.form_vars['truck'].get(),
            'driver_name': self.form_vars['driver'].get(),
            'seller_name': self.form_vars['seller'].get(),
            'customer_name': self.form_vars['customer'].get(),
            'scale_charge': self.form_vars['scale_charge'].get(),
            'price_per_kg': self.form_vars['price'].get(),
            'quantity': self.form_vars['quantity'].get(),
            'quantity_unit': self.form_vars['quantity_unit'].get(),
            'note': self.form_vars['note'].get(),
        }
        
        # Create scale data for email
        scale_data = {
            'id': self.app.current_scale_id,
            'voucher_number': f"VOUCHER-{self.app.current_scale_id}",
            'load_operator': self.app.current_user['full_name'],
            'load_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S') if self.app.first_weight_value else '',
            'unload_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S') if self.app.second_weight_value else ''
        }
        
        # Send email in background
        import threading
        def send_email():
            success, message = email_handler.send_scale_report(
                scale_data,
                self.app.first_weight_value,
                self.app.second_weight_value,
                form_data
            )
            
            if success:
                messagebox.showinfo("Email Sent", "✅ Scale report emailed successfully!")
            else:
                messagebox.showwarning("Email Failed", f"⚠️ {message}")
        
        email_thread = threading.Thread(target=send_email, daemon=True)
        email_thread.start()
        
        self.status_var.set("📧 Sending email report...")
    
    def update_weight_display(self, weight):
        """Update weight display"""
        try:
            # Format the weight with 2 decimal places
            formatted_weight = f"{float(weight):.2f}"
            self.weight_var.set(formatted_weight)
        except Exception as e:
            print(f"Error updating weight display: {e}")
    
    def update_connection_status(self, status_text):
        """Update connection status"""
        try:
            self.connection_var.set(status_text)
        except Exception as e:
            print(f"Error updating connection status: {e}")
    
    def print_slip(self):
        """Print slip"""
        if not self.app.current_scale_id:
            messagebox.showinfo("Print", "Please save scale data first!")
            return
        
        # Create scale data from current form data
        scale_data = self.get_scale_data_for_print()
        
        if not scale_data:
            messagebox.showwarning("Print Error", "No scale data available to print!")
            return
        
        from ui.print_slip import PrintSlipManager
        print_manager = PrintSlipManager(self.app)
        print_manager.show_print_preview(scale_data)
    
    def show_scale_dropdown(self):
        """Show scale selection dropdown"""
        try:
            # Load scales from data manager
            data_manager = DataManager()
            scales = data_manager.load_weighments()
        
            if not scales:
                messagebox.showinfo("No Scales", "No scale records found yet.")
                return
        
            # Create dropdown window
            dropdown = tk.Toplevel(self.window)
            dropdown.title("Select Scale ID - Search & Filter")
            dropdown.geometry("950x800")
            dropdown.configure(bg=self.colors['bg_main'])
            dropdown.transient(self.window)
            dropdown.grab_set()
        
            # Center the window
            dropdown.update_idletasks()
            x = (dropdown.winfo_screenwidth() // 2) - (950 // 2)
            y = (dropdown.winfo_screenheight() // 2) - (800 // 2)
            dropdown.geometry(f"950x800+{x}+{y}")
        
            main_frame = tk.Frame(dropdown, bg=self.colors['bg_main'])
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
            # Header
            header_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
            header_frame.pack(fill='x', pady=(0, 10))
        
            title = tk.Label(header_frame,
                           text="🔍 SELECT SCALE RECORD",
                           font=self.theme.get_font(3, bold=True),
                           bg=self.colors['bg_main'],
                           fg=self.colors['text_primary'])
            title.pack(pady=5)
        
            # Search Section
            search_frame = tk.LabelFrame(main_frame,
                                       text="Search & Filter",
                                       bg=self.colors['bg_card'],
                                       fg=self.colors['text_primary'],
                                       font=self.theme.get_font(1, bold=True))
            search_frame.pack(fill='x', pady=(0, 10))
        
            search_row1 = tk.Frame(search_frame, bg=self.colors['bg_card'])
            search_row1.pack(fill='x', pady=5, padx=10)
        
            tk.Label(search_row1,
                    text="Search Scale ID:",
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary'],
                    width=15,
                    font=self.theme.get_font()).pack(side='left')
            search_var = tk.StringVar()
            search_entry = tk.Entry(search_row1,
                                  textvariable=search_var,
                                  width=30,
                                  font=self.theme.get_font(),
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_primary'])
            search_entry.pack(side='left', padx=5)
            search_entry.focus()
        
            # Quick filter buttons
            filter_row = tk.Frame(search_frame, bg=self.colors['bg_card'])
            filter_row.pack(fill='x', pady=5, padx=10)

            tk.Label(filter_row,
                    text="Filter by Status:",
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary'],
                    width=15,
                    font=self.theme.get_font()).pack(side='left')

            status_var = tk.StringVar(value="All")
            status_filters = [
                ("All Records", "All"),
                ("🟢 New Scales", "New"),
                ("🟠 1st Weight Done", "Load"),
                ("🔴 Completed", "Completed")
            ]

            for text, value in status_filters:
                tk.Radiobutton(filter_row,
                             text=text,
                             variable=status_var,
                             value=value,
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_primary'],
                             selectcolor=self.colors['bg_light'],
                             activebackground=self.colors['bg_card'],
                             activeforeground=self.colors['text_primary'],
                             font=self.theme.get_font()).pack(side='left', padx=5)
        
            # Results count
            results_var = tk.StringVar(value=f"Total Records: {len(scales)}")
            results_label = tk.Label(search_frame,
                                   textvariable=results_var,
                                   bg=self.colors['bg_card'],
                                   fg=self.colors['text_secondary'],
                                   font=self.theme.get_font(-1))
            results_label.pack(pady=5)
        
            # List Section
            list_frame = tk.LabelFrame(main_frame,
                                     text="Scale Records",
                                     bg=self.colors['bg_card'],
                                     fg=self.colors['text_primary'],
                                     font=self.theme.get_font(1, bold=True))
            list_frame.pack(fill='both', expand=True, pady=(0, 10))
        
            # Create treeview with columns
            columns = ('ID', 'Truck', 'Material', 'Gross', 'Tare', 'Net', 'Status', 'Date')
            tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
            # Define headings
            column_widths = {
                'ID': 80, 'Truck': 100, 'Material': 120, 
                'Gross': 80, 'Tare': 80, 'Net': 80, 
                'Status': 100, 'Date': 100
            }
        
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=column_widths.get(col, 100))
        
            # Scrollbars
            v_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
            h_scrollbar = ttk.Scrollbar(list_frame, orient="horizontal", command=tree.xview)
            tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
            # Pack treeview and scrollbars
            tree.grid(row=0, column=0, sticky='nsew')
            v_scrollbar.grid(row=0, column=1, sticky='ns')
            h_scrollbar.grid(row=1, column=0, sticky='ew')
            list_frame.grid_rowconfigure(0, weight=1)
            list_frame.grid_columnconfigure(0, weight=1)
        
            def get_scale_status(scale):
                """Determine scale status"""
                gross_weight = scale.get('gross_weight', '')
                tare_weight = scale.get('tare_weight', '')
            
                try:
                    gross_val = float(gross_weight) if gross_weight and gross_weight != '' else 0
                    tare_val = float(tare_weight) if tare_weight and tare_weight != '' else 0
                except (ValueError, TypeError):
                    gross_val = 0
                    tare_val = 0
            
                if gross_val > 0 and tare_val > 0:
                    return "Completed", "🔴", gross_val - tare_val
                elif gross_val > 0:
                    return "Load", "🟠", gross_val
                else:
                    return "New", "🟢", 0
        
            def load_scale_data():
                """Load and filter scale data"""
                # Clear existing items
                for item in tree.get_children():
                    tree.delete(item)
            
                search_text = search_var.get().lower().strip()
                status_filter = status_var.get()
            
                filtered_scales = []
                for scale in scales:
                    scale_id = str(scale.get('id', '')).lower()
                    truck = scale.get('truck_number', '').lower()
                    material = scale.get('material_name', '').lower()
                    status, emoji, weight = get_scale_status(scale)
                
                    # Apply search filter
                    if search_text and (search_text not in scale_id and 
                                    search_text not in truck and 
                                    search_text not in material):
                        continue
                
                    # Apply status filter
                    if status_filter != "All" and status != status_filter:
                        continue
                
                    filtered_scales.append((scale, status, emoji, weight))
            
                # Sort by ID (newest first)
                filtered_scales.sort(key=lambda x: int(x[0].get('id', 0)) if str(x[0].get('id', '')).isdigit() else 0, reverse=True)
            
                # Add to treeview
                for scale, status, emoji, weight in filtered_scales:
                    scale_id = scale.get('id', 'N/A')
                    truck = scale.get('truck_number', 'No Truck')
                    material = scale.get('material_name', 'No Material')
                    gross = scale.get('gross_weight', '0')
                    tare = scale.get('tare_weight', '0')
                
                    # Format date
                    date_str = scale.get('load_time', '') or scale.get('unload_time', '') or 'N/A'
                    if date_str != 'N/A':
                        try:
                            # Try to parse and format date
                            if '-' in date_str and ':' in date_str:
                                date_obj = datetime.strptime(date_str.split(' ')[0], '%Y-%m-%d')
                                date_str = date_obj.strftime('%d/%m/%y')
                        except:
                            pass
                
                    tree.insert('', 'end', values=(
                        scale_id,
                        truck,
                        material,
                        f"{int(float(gross))}" if gross and gross != '' else '0',
                        f"{int(float(tare))}" if tare and tare != '' else '0',
                        f"{int(weight)}" if weight > 0 else '0',
                        f"{emoji} {status}",
                        date_str
                    ))
            
                # Update results count
                results_var.set(f"Showing: {len(filtered_scales)} of {len(scales)} records")
        
            def on_item_double_click(event):
                """Handle double click on item"""
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    scale_id = item['values'][0]
                    # Find the original scale data
                    for scale in scales:
                        if str(scale.get('id', '')) == str(scale_id):
                            self.load_scale_from_dropdown(scale)
                            dropdown.destroy()
                            break
        
            def load_selected():
                """Load selected scale"""
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    scale_id = item['values'][0]
                    for scale in scales:
                        if str(scale.get('id', '')) == str(scale_id):
                            self.load_scale_from_dropdown(scale)
                            dropdown.destroy()
                            break
                else:
                    messagebox.showinfo("Load", "Please select a scale record first!")
        
            def print_selected():
                """Print selected scale slip"""
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    scale_id = item['values'][0]
                    for scale in scales:
                        if str(scale.get('id', '')) == str(scale_id):
                            self.print_scale_slip(scale)
                            break
                else:
                    messagebox.showinfo("Print", "Please select a scale record first!")
        
            def delete_selected():
                """Delete selected scale"""
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    scale_id = item['values'][0]
                
                    if messagebox.askyesno("Confirm Delete", 
                                        f"Are you sure you want to delete Scale ID: {scale_id}?\n\nThis action cannot be undone!"):
                        for scale in scales:
                            if str(scale.get('id', '')) == str(scale_id):
                                if self.delete_scale_record(scale):
                                    messagebox.showinfo("Success", f"Scale ID {scale_id} deleted successfully!")
                                    load_scale_data()  # Refresh the list
                                else:
                                    messagebox.showerror("Error", "Failed to delete scale record!")
                                break
                else:
                    messagebox.showinfo("Delete", "Please select a scale record first!")
        
            # Bind events
            search_var.trace('w', lambda *args: load_scale_data())
            status_var.trace('w', lambda *args: load_scale_data())
            tree.bind('<Double-1>', on_item_double_click)
            tree.bind('<Return>', lambda e: load_selected())
        
            # Button Frame
            button_frame = tk.Frame(main_frame, bg=self.colors['bg_main'])
            button_frame.pack(fill='x', pady=10)
        
            # Action buttons
            load_btn = self.create_modern_button(
                button_frame,
                text="📥 Load Selected",
                bg_color=self.colors['success'],
                command=load_selected
            )
            load_btn.pack(side='left', padx=2)
            
            print_btn = self.create_modern_button(
                button_frame,
                text="🖨️ Print Slip",
                bg_color=self.colors['info'],
                command=print_selected
            )
            print_btn.pack(side='left', padx=2)
        
            # Only show delete button for admin users
            if hasattr(self.app, 'current_user') and self.app.current_user.get('role') == 'admin':
                delete_btn = self.create_modern_button(
                    button_frame,
                    text="🗑️ Delete",
                    bg_color=self.colors['error'],
                    command=delete_selected
                )
                delete_btn.pack(side='left', padx=2)
        
            close_btn = self.create_modern_button(
                button_frame,
                text="❌ Close",
                bg_color=self.colors['error'],
                command=dropdown.destroy
            )
            close_btn.pack(side='left', padx=2)
        
            # Load initial data
            load_scale_data()
        
            # Set focus to search box
            search_entry.focus()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error loading scale list: {str(e)}")
    
    def load_scale_from_dropdown(self, scale_data):
        """Load scale data from dropdown selection"""
        try:
            # Load data into form variables
            self.form_vars['material'].set(scale_data.get('material_name', ''))
            self.form_vars['truck'].set(scale_data.get('truck_number', ''))
            self.form_vars['driver'].set(scale_data.get('driver_name', ''))
            self.form_vars['seller'].set(scale_data.get('seller_name', ''))
            self.form_vars['seller_address'].set(scale_data.get('seller_address', ''))
            self.form_vars['customer'].set(scale_data.get('customer_name', ''))
            self.form_vars['customer_address'].set(scale_data.get('customer_address', ''))
            self.form_vars['scale_charge'].set(scale_data.get('scale_charge', '100.00'))
            self.form_vars['price'].set(scale_data.get('price_per_kg', '0.00'))
            self.form_vars['reduction'].set(scale_data.get('reduction_percent', '0.00'))
            self.form_vars['dust'].set(scale_data.get('dust', '0.00'))
            self.form_vars['quantity'].set(scale_data.get('quantity', '0.00'))
            self.form_vars['quantity_unit'].set(scale_data.get('quantity_unit', 'kg'))
            self.form_vars['challan'].set(scale_data.get('challan_no', ''))
            self.form_vars['note'].set(scale_data.get('note', 'N/A'))
            
            # Load weights into app
            gross_weight = scale_data.get('gross_weight', '')
            tare_weight = scale_data.get('tare_weight', '')
            
            # Reset weight values
            self.app.first_weight_value = None
            self.app.second_weight_value = None
            
            if gross_weight and gross_weight != '':
                try:
                    self.app.first_weight_value = float(gross_weight)
                except (ValueError, TypeError) as e:
                    print(f"Error converting gross weight: {e}")
                    self.app.first_weight_value = None
            
            if tare_weight and tare_weight != '':
                try:
                    self.app.second_weight_value = float(tare_weight)
                except (ValueError, TypeError) as e:
                    print(f"Error converting tare weight: {e}")
                    self.app.second_weight_value = None
            
            # Update weight displays
            self.update_weight_displays()
            
            # Set app's current scale ID
            if scale_data.get('id'):
                self.app.current_scale_id = scale_data['id']
                scale_id_str = str(scale_data['id'])
                self.current_scale_var.set(f"Scale #{scale_id_str}")
                self.scale_id_label.configure(bg=self.colors['primary'])
                
                # Find scale index for navigation
                self.load_saved_scales()
                
                # Update status
                self.status_var.set(f"✅ Loaded Scale #{scale_id_str}")
            
            # Update mode based on weights
            if self.app.first_weight_value is not None and self.app.second_weight_value is not None:
                self.app.current_mode = 'completed'
                self.app.is_locked = True
            elif self.app.first_weight_value is not None:
                self.app.current_mode = 'unload'
                self.app.is_locked = False
            else:
                self.app.current_mode = 'new'
                self.app.is_locked = False
            
            # Update UI state
            self.update_ui_state()
            
            messagebox.showinfo("Scale Loaded", f"Scale ID {scale_data.get('id', 'N/A')} loaded successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error loading scale data: {str(e)}")
    
    def delete_scale_record(self, scale_data):
        """Delete a scale record from database"""
        try:
            data_manager = DataManager()
            scales = data_manager.load_weighments()
            
            # Find and remove the scale record
            scale_id_to_delete = str(scale_data.get('id'))
            updated_scales = [scale for scale in scales if str(scale.get('id')) != scale_id_to_delete]
            
            # Save updated list
            return data_manager.save_weighments(updated_scales)
            
        except Exception as e:
            print(f"Error deleting scale record: {e}")
            return False
    
    def print_scale_slip(self, scale_data):
        """Print slip for specific scale"""
        from ui.print_slip import PrintSlipManager
        print_manager = PrintSlipManager(self.app)
        print_manager.show_print_preview(scale_data)