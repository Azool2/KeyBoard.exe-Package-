import tkinter as tk
from tkinter import ttk

class EditTasteWindow:
    def __init__(self, parent_window, key_labels, selected_radio, callback):
        """
        Initialisiert das Bearbeitungsfenster
        
        Args:
            parent_window: Das Hauptfenster
            key_labels: Dictionary mit den aktuellen Tastenbeschriftungen
            selected_radio: Die aktuell ausgewählte Radio-Gruppe
            callback: Funktion die aufgerufen wird wenn Änderungen gespeichert werden
        """
        self.parent_window = parent_window
        # Normalisiere die key_labels (konvertiere String-Keys zu Integer-Keys)
        self.key_labels = self.normalize_key_labels(key_labels)
        self.selected_radio = selected_radio
        self.callback = callback
        self.entry_fields = []
        
        self.create_edit_window()
    
    def normalize_key_labels(self, key_labels):
        """Konvertiert String-Keys zu Integer-Keys und stellt sicher dass alle Gruppen vorhanden sind"""
        normalized = {}
        
        # Kopiere und normalisiere die Daten
        for key, value in key_labels.items():
            # Konvertiere Key zu Integer falls es ein String ist
            int_key = int(key) if isinstance(key, str) else key
            normalized[int_key] = value.copy() if isinstance(value, list) else value
        
        # Stelle sicher dass alle 3 Gruppen existieren
        for group in range(1, 4):
            if group not in normalized:
                normalized[group] = ["", "", "", "", "", "", "", "", "", "", "", ""]
            else:
                # Stelle sicher dass jede Gruppe 12 Einträge hat
                while len(normalized[group]) < 12:
                    normalized[group].append("")
        
        return normalized
        
    def create_edit_window(self):
        """Erstellt das Bearbeitungsfenster mit Gruppenauswahl und Tastenbeschriftungen"""
        self.edit_window = tk.Toplevel(self.parent_window)
        self.edit_window.title("Tasten bearbeiten - Alle Gruppen")
        self.edit_window.geometry("1100x850+100+30")  # Größer für Symbol-Panel
        self.edit_window.configure(bg='#2b2b2b')
        self.edit_window.attributes('-topmost', True)
        self.edit_window.resizable(True, True)
        
        # Haupttitel
        title_label = tk.Label(
            self.edit_window,
            text="Tasten-Beschriftungen bearbeiten",
            font=("Arial", 18, "bold"),
            bg='#2b2b2b',
            fg='white'
        )
        title_label.pack(pady=15)
        
        # Gruppenauswahl Frame
        group_frame = tk.Frame(self.edit_window, bg='#2b2b2b')
        group_frame.pack(pady=10)
        
        group_label = tk.Label(
            group_frame,
            text="Gruppe auswählen:",
            font=("Arial", 14, "bold"),
            bg='#2b2b2b',
            fg='#00ff00'
        )
        group_label.pack(side='left', padx=(0, 15))
        
        # Radio Buttons für Gruppenauswahl
        self.group_var = tk.IntVar(value=self.selected_radio)
        for i in range(1, 4):
            rb = tk.Radiobutton(
                group_frame,
                text=f"Gruppe {i}",
                variable=self.group_var,
                value=i,
                font=("Arial", 12, "bold"),
                bg='#2b2b2b',
                fg='white',
                selectcolor='#4b4b4b',
                activebackground='#2b2b2b',
                activeforeground='white',
                command=self.on_group_change
            )
            rb.pack(side='left', padx=10)
        
        # Hauptframe für Inhalt
        main_frame = tk.Frame(self.edit_window, bg='#2b2b2b')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Scrollable Frame für Tasten
        canvas = tk.Canvas(main_frame, bg='#2b2b2b', highlightthickness=0)
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#2b2b2b')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mausrad-Scrolling für Canvas aktivieren
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        # Speichere Canvas und Scroll-Funktion für Entry-Felder
        self.canvas = canvas
        self.on_mousewheel = on_mousewheel
        
        # Bind mousewheel events für das Canvas und das scrollable_frame
        canvas.bind("<MouseWheel>", on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        
        # Für Linux/Unix Systeme
        canvas.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        self.scrollable_frame.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        self.scrollable_frame.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        
        # Symbol-Panel erstellen (links)
        self.create_symbol_panel(main_frame)
        
        # Entry-Felder für Tasten erstellen
        self.create_key_entries()
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Button-Frame
        self.create_buttons()
        
        # Fenster fokussieren
        self.edit_window.focus_set()
    
    def create_symbol_panel(self, parent):
        """Erstellt das Symbol-Panel mit Drag & Drop Funktionalität"""
        # Symbol-Frame (links)
        symbol_frame = tk.Frame(parent, bg='#1b1b1b', relief='ridge', bd=2, width=220)
        symbol_frame.pack(side='left', fill='both', padx=(0, 10), pady=5)
        symbol_frame.pack_propagate(False)  # Feste Breite beibehalten
        
        # Symbol-Panel Titel
        symbol_title = tk.Label(
            symbol_frame,
            text="🎯 SYMBOLE",
            font=("Arial", 14, "bold"),
            bg='#1b1b1b',
            fg='#00ff00'
        )
        symbol_title.pack(pady=10)
        
        # Symbol-Kategorien
        symbol_categories = {
            "🎬 Media": {
                "▶️": "Play",
                "⏸️": "Pause", 
                "⏹️": "Stop",
                "⏭️": "Next",
                "⏮️": "Previous",
                "⏺️": "Record",
                "🔊": "Volume",
                "🔇": "Mute"
            },
            "📁 Files": {
                "💾": "Save",
                "📂": "Open",
                "📋": "Copy",
                "✂️": "Cut",
                "📌": "Pin",
                "🗑️": "Delete",
                "📄": "New",
                "📤": "Export"
            },
            "⬅️ Navigation": {
                "⬆️": "Up",
                "⬇️": "Down", 
                "⬅️": "Left",
                "➡️": "Right",
                "🏠": "Home",
                "⬅️": "Back",
                "➡️": "Forward",
                "🔄": "Refresh"
            },
            "⚙️ Tools": {
                "🔧": "Settings",
                "🔍": "Search",
                "📏": "Measure",
                "🎨": "Color",
                "✏️": "Edit",
                "🖊️": "Draw",
                "📐": "Ruler",
                "🔗": "Link"
            },
            "🎯 Quality": {
                "HD": "HD Quality",
                "4K": "4K Quality",
                "FHD": "Full HD",
                "UHD": "Ultra HD",
                "60": "60fps",
                "120": "120fps",
                "RAW": "RAW Format",
                "PNG": "PNG Format"
            },
            "🎛️ Mix/Merge": {
                "🎛️": "Mix Console",
                "🔀": "Merge/Shuffle",
                "⚡": "Blend",
                "🔗": "Connect",
                "⚖️": "Balance",
                "🌀": "Swirl Mix",
                "🔄": "Loop Mix",
                "📊": "Level Mix",
                "🎚️": "Fader",
                "🔉": "Audio Mix",
                "🎬": "Video Mix",
                "🎭": "Layer Mix",
                "⭐": "Master Mix",
                "🎪": "Multi Mix",
                "🔀": "Cross Fade",
                "⚗️": "Composite"
            }
        }
        
        # Scrollbarer Bereich für Symbole
        symbol_canvas = tk.Canvas(symbol_frame, bg='#1b1b1b', highlightthickness=0, height=600)
        symbol_scrollbar = tk.Scrollbar(symbol_frame, orient="vertical", command=symbol_canvas.yview)
        symbol_content = tk.Frame(symbol_canvas, bg='#1b1b1b')
        
        symbol_content.bind(
            "<Configure>",
            lambda e: symbol_canvas.configure(scrollregion=symbol_canvas.bbox("all"))
        )
        
        symbol_canvas.create_window((0, 0), window=symbol_content, anchor="nw")
        symbol_canvas.configure(yscrollcommand=symbol_scrollbar.set)
        
        # Mausrad für Symbol-Canvas - VERBESSERT
        def symbol_mousewheel(event):
            # Prüfe ob das Event vom Symbol-Bereich kommt
            if event.widget == symbol_canvas or event.widget in [symbol_content] + list(symbol_content.winfo_children()):
                symbol_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
                return "break"  # Verhindere weitere Event-Propagation
        
        # Bind Mausrad zu allen relevanten Widgets
        def bind_mousewheel_recursive(widget):
            widget.bind("<MouseWheel>", symbol_mousewheel)
            for child in widget.winfo_children():
                bind_mousewheel_recursive(child)
        
        bind_mousewheel_recursive(symbol_content)
        symbol_canvas.bind("<MouseWheel>", symbol_mousewheel)
        
        # Linux/Unix Support
        symbol_canvas.bind("<Button-4>", lambda e: symbol_canvas.yview_scroll(-1, "units"))
        symbol_canvas.bind("<Button-5>", lambda e: symbol_canvas.yview_scroll(1, "units"))
        
        # Symbole hinzufügen
        for category, symbols in symbol_categories.items():
            # Kategorie-Label
            cat_label = tk.Label(
                symbol_content,
                text=category,
                font=("Arial", 11, "bold"),
                bg='#1b1b1b',
                fg='#ffaa00'
            )
            cat_label.pack(pady=(10, 5), anchor='w')
            
            # Symbol-Grid für diese Kategorie
            symbol_grid = tk.Frame(symbol_content, bg='#1b1b1b')
            symbol_grid.pack(fill='x', padx=5)
            
            row, col = 0, 0
            for symbol, description in symbols.items():
                symbol_btn = tk.Button(
                    symbol_grid,
                    text=symbol,
                    font=("Arial", 16),
                    bg='#3b3b3b',
                    fg='white',
                    relief='raised',
                    bd=2,
                    width=3,
                    height=1,
                    cursor="hand2"
                )
                symbol_btn.grid(row=row, column=col, padx=2, pady=2, sticky='ew')
                
                # Drag & Drop Event hinzufügen
                self.make_draggable(symbol_btn, symbol)
                
                # Tooltip hinzufügen
                self.create_tooltip(symbol_btn, description)
                
                # Mausrad-Binding für jeden Button
                symbol_btn.bind("<MouseWheel>", symbol_mousewheel)
                
                col += 1
                if col >= 2:  # 2 Spalten pro Reihe
                    col = 0
                    row += 1
            
            # Mausrad auch für die Kategorie-Labels und Grids
            cat_label.bind("<MouseWheel>", symbol_mousewheel)
            symbol_grid.bind("<MouseWheel>", symbol_mousewheel)
        
        symbol_canvas.pack(side="left", fill="both", expand=True)
        symbol_scrollbar.pack(side="right", fill="y")
        
        # Anleitung hinzufügen
        instruction = tk.Label(
            symbol_frame,
            text="💡 Ziehe Symbole auf\ndie Eingabefelder!",
            font=("Arial", 9),
            bg='#1b1b1b',
            fg='#888888',
            justify='center'
        )
        instruction.pack(side='bottom', pady=10)

    def make_draggable(self, widget, symbol):
        """Macht ein Widget draggable"""
        def start_drag(event):
            widget.config(relief='sunken')
            
        def end_drag(event):
            widget.config(relief='raised')
            # Finde das Widget unter der Maus
            x, y = event.x_root, event.y_root
            target = event.widget.winfo_containing(x, y)
            
            # Prüfe ob es ein Entry-Feld ist
            if target and isinstance(target, tk.Entry):
                # Symbol zum Entry-Feld hinzufügen
                current_text = target.get()
                if current_text:
                    target.delete(0, tk.END)
                    target.insert(0, f"{symbol} {current_text}")
                else:
                    target.insert(0, symbol)
        
        widget.bind("<ButtonPress-1>", start_drag)
        widget.bind("<ButtonRelease-1>", end_drag)

    def create_tooltip(self, widget, text):
        """Erstellt einen Tooltip für ein Widget"""
        def show_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            tooltip.configure(bg='#333333')
            
            label = tk.Label(
                tooltip, 
                text=text,
                font=("Arial", 9),
                bg='#333333',
                fg='white',
                relief='solid',
                bd=1,
                padx=5,
                pady=2
            )
            label.pack()
            
            # Tooltip nach 2 Sekunden ausblenden
            tooltip.after(2000, tooltip.destroy)
        
        widget.bind("<Enter>", show_tooltip)

    def on_group_change(self):
        """Wird aufgerufen wenn eine andere Gruppe ausgewählt wird"""
        self.selected_radio = self.group_var.get()
        # Aktualisiere die Entry-Felder mit den Werten der neuen Gruppe
        self.update_entry_fields()
    
    def update_entry_fields(self):
        """Aktualisiert die Entry-Felder mit den Werten der aktuell ausgewählten Gruppe"""
        # Aktualisiere das Gruppenlabel
        if hasattr(self, 'current_group_label'):
            self.current_group_label.config(text=f"Beschriftungen für Gruppe {self.selected_radio}:")
        
        # Aktualisiere die Entry-Felder
        for i, entry in enumerate(self.entry_fields):
            entry.delete(0, tk.END)
            try:
                if self.selected_radio in self.key_labels:
                    if i < len(self.key_labels[self.selected_radio]):
                        current_value = self.key_labels[self.selected_radio][i]
                        entry.insert(0, current_value)
            except (KeyError, IndexError, TypeError):
                pass  # Feld bleibt leer
        
    def create_key_entries(self):
        """Erstellt die Eingabefelder für alle Tasten"""
        self.entry_fields = []
        
        # Aktueller Gruppentitel - als Instanzvariable speichern für Updates
        self.current_group_label = tk.Label(
            self.scrollable_frame,
            text=f"Beschriftungen für Gruppe {self.selected_radio}:",
            font=("Arial", 14, "bold"),
            bg='#2b2b2b',
            fg='#ffaa00'
        )
        self.current_group_label.pack(pady=(0, 10))
        
        # Positionen definieren - Reihenfolge: links->rechts, oben->unten
        positions = [
            "Oben Links", "Oben Mitte", "Oben Rechts",           # Reihe 1: 0,1,2
            "Zweite Links", "Zweite Mitte", "Zweite Rechts",     # Reihe 2: 3,4,5
            "Dritte Links", "Dritte Mitte", "Dritte Rechts",     # Reihe 3: 6,7,8
            "Unten Links", "Unten Mitte", "Unten Rechts"        # Reihe 4: 9,10,11
        ]
        
        for i in range(12):
            row = i // 3 + 1  # Reihe (1-4)
            col = i % 3 + 1   # Spalte (1-3)
            
            # Frame für jede Taste
            key_frame = tk.Frame(self.scrollable_frame, bg='#3b3b3b', relief='ridge', bd=2)
            key_frame.pack(fill='x', padx=15, pady=6)
            
            # Mausrad-Scrolling für key_frame
            key_frame.bind("<MouseWheel>", self.on_mousewheel)
            key_frame.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            key_frame.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            # Header mit Tastenposition
            header_frame = tk.Frame(key_frame, bg='#3b3b3b')
            header_frame.pack(fill='x', padx=10, pady=6)
            
            # Mausrad-Scrolling für header_frame
            header_frame.bind("<MouseWheel>", self.on_mousewheel)
            header_frame.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            header_frame.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            # Label für Tastenposition
            pos_label = tk.Label(
                header_frame,
                text=f"Taste {i+1} - {positions[i]}",
                font=("Arial", 12, "bold"),
                bg='#3b3b3b',
                fg='#00ff00',
                anchor='w'
            )
            pos_label.pack(side='left')
            
            # Mausrad-Scrolling für pos_label
            pos_label.bind("<MouseWheel>", self.on_mousewheel)
            pos_label.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            pos_label.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            # Position Info (Reihe/Spalte)
            pos_info = tk.Label(
                header_frame,
                text=f"(Reihe {row}, Spalte {col})",
                font=("Arial", 9),
                bg='#3b3b3b',
                fg='#cccccc',
                anchor='w'
            )
            pos_info.pack(side='left', padx=(10, 0))
            
            # Mausrad-Scrolling für pos_info
            pos_info.bind("<MouseWheel>", self.on_mousewheel)
            pos_info.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            pos_info.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            # Entry-Feld für Beschriftung
            entry_frame = tk.Frame(key_frame, bg='#3b3b3b')
            entry_frame.pack(fill='x', padx=10, pady=(0, 8))
            
            # Mausrad-Scrolling für entry_frame
            entry_frame.bind("<MouseWheel>", self.on_mousewheel)
            entry_frame.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            entry_frame.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            entry = tk.Entry(
                entry_frame,
                font=("Arial", 12),
                bg='#505050',
                fg='white',
                insertbackground='white',
                width=50,
                relief='flat',
                bd=5
            )
            entry.pack(fill='x')
            
            # Mausrad-Scrolling auch für Entry-Felder aktivieren
            entry.bind("<MouseWheel>", self.on_mousewheel)
            entry.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
            entry.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
            
            # Aktuellen Wert einfügen mit Fehlerbehandlung
            try:
                current_value = ""
                if self.selected_radio in self.key_labels:
                    if i < len(self.key_labels[self.selected_radio]):
                        current_value = self.key_labels[self.selected_radio][i]
                entry.insert(0, current_value)
            except (KeyError, IndexError, TypeError) as e:
                print(f"Fehler beim Laden von Taste {i}: {e}")
                entry.insert(0, "")  # Fallback: leerer String
            
            self.entry_fields.append(entry)
            
            # Enter-Taste bindet zum nächsten Feld springen
            if i < 11:
                entry.bind('<Return>', lambda e, next_i=i+1: self.entry_fields[next_i].focus_set())
                
        # Hinweis-Text
        hint_label = tk.Label(
            self.scrollable_frame,
            text="💡 Wählen Sie oben eine Gruppe aus und bearbeiten Sie die Beschriftungen\n🖱️ Die Positionen entsprechen der 3×4 Anordnung im Hauptfenster",
            font=("Arial", 10),
            bg='#2b2b2b',
            fg='#ffaa00',
            justify='center'
        )
        hint_label.pack(pady=15)
                
    def create_buttons(self):
        """Erstellt die Aktions-Buttons"""
        button_frame = tk.Frame(self.edit_window, bg='#2b2b2b')
        button_frame.pack(fill='x', pady=20, padx=20)  # Mehr Padding
        
        # Speichern Button
        save_btn = tk.Button(
            button_frame,
            text="✓ Speichern",
            command=self.save_key_labels,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 14, "bold"),  # Größere Schrift
            padx=35,  # Größere Buttons
            pady=12,
            relief='flat',
            cursor='hand2'
        )
        save_btn.pack(side='left', padx=8)
        
        # Alle löschen Button
        clear_btn = tk.Button(
            button_frame,
            text="🗑 Alle löschen",
            command=self.clear_all_entries,
            bg='#ff9800',
            fg='white',
            font=("Arial", 12, "bold"),  # Größere Schrift
            padx=25,
            pady=12,
            relief='flat',
            cursor='hand2'
        )
        clear_btn.pack(side='left', padx=8)
        
        # Aktuelle Gruppe speichern Button (ohne Fenster zu schließen)
        save_group_btn = tk.Button(
            button_frame,
            text="💾 Gruppe speichern",
            command=self.save_current_group,
            bg='#9C27B0',
            fg='white',
            font=("Arial", 12, "bold"),
            padx=25,
            pady=12,
            relief='flat',
            cursor='hand2'
        )
        save_group_btn.pack(side='left', padx=8)
        
        # Vorlagen Button
        template_btn = tk.Button(
            button_frame,
            text="📋 Vorlagen",
            command=self.show_templates,
            bg='#2196F3',
            fg='white',
            font=("Arial", 12, "bold"),  # Größere Schrift
            padx=25,
            pady=12,
            relief='flat',
            cursor='hand2'
        )
        template_btn.pack(side='left', padx=8)
        
        # Abbrechen Button
        cancel_btn = tk.Button(
            button_frame,
            text="✕ Abbrechen",
            command=self.edit_window.destroy,
            bg='#f44336',
            fg='white',
            font=("Arial", 14, "bold"),  # Größere Schrift
            padx=35,
            pady=12,
            relief='flat',
            cursor='hand2'
        )
        cancel_btn.pack(side='right', padx=8)
        
    def save_key_labels(self):
        """Speichert die Tastenbeschriftungen der aktuell ausgewählten Gruppe"""
        # Aktualisiere die Labels für die aktuelle Gruppe
        for i, entry in enumerate(self.entry_fields):
            self.key_labels[self.selected_radio][i] = entry.get().strip()
        
        # Callback aufrufen um Hauptfenster zu aktualisieren
        if self.callback:
            self.callback(self.key_labels)
            
        self.edit_window.destroy()
    
    def save_current_group(self):
        """Speichert nur die aktuelle Gruppe ohne das Fenster zu schließen"""
        # Aktualisiere die Labels für die aktuelle Gruppe
        for i, entry in enumerate(self.entry_fields):
            self.key_labels[self.selected_radio][i] = entry.get().strip()
        
        print(f"Gruppe {self.selected_radio} gespeichert!")
        
        # Kurze Bestätigungsmeldung anzeigen
        self.show_save_confirmation()
        
    def clear_all_entries(self):
        """Löscht alle Einträge in den Entry-Feldern"""
        for entry in self.entry_fields:
            entry.delete(0, tk.END)
            
    def show_templates(self):
        """Zeigt ein Fenster mit Vorlagen an"""
        template_window = tk.Toplevel(self.edit_window)
        template_window.title("Vorlagen")
        template_window.geometry("350x400+400+150")
        template_window.configure(bg='#2b2b2b')
        template_window.attributes('-topmost', True)
        
        # Titel
        title_label = tk.Label(
            template_window,
            text="Tastatur-Vorlagen",
            font=("Arial", 14, "bold"),
            bg='#2b2b2b',
            fg='white'
        )
        title_label.pack(pady=10)
        
        # Vorlagen definieren
        templates = {
            "After Effects": ["Timeline", "Preview", "Render", "Effects", "Keyframe", "Mask", "Track", "Color", "Export", "Import", "Save", "Undo"],
            "Nuke": ["Viewer", "Merge", "Grade", "Blur", "Roto", "Track", "Render", "Write", "Read", "Crop", "Transform", "ColorCorrect"],
            "Unreal Engine": ["Play", "Build", "Compile", "Blueprint", "Material", "Level", "Actor", "Light", "Camera", "Physics", "Package", "Debug"],
            "3ds Max": ["Select", "Move", "Rotate", "Scale", "Extrude", "Bevel", "Material", "Render", "Viewport", "Modifier", "Save", "Mirror"]
        }
        
        # Scrollable Frame für Vorlagen
        canvas = tk.Canvas(template_window, bg='#2b2b2b', highlightthickness=0)
        scrollbar = tk.Scrollbar(template_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2b2b2b')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Vorlage Buttons erstellen
        for template_name, template_keys in templates.items():
            template_frame = tk.Frame(scrollable_frame, bg='#3b3b3b', relief='ridge', bd=1)
            template_frame.pack(fill='x', padx=10, pady=5)
            
            # Vorlage Name
            name_label = tk.Label(
                template_frame,
                text=template_name,
                font=("Arial", 12, "bold"),
                bg='#3b3b3b',
                fg='white'
            )
            name_label.pack(pady=5)
            
            # Vorlage anwenden Button
            apply_btn = tk.Button(
                template_frame,
                text="Anwenden",
                command=lambda keys=template_keys: self.apply_template(keys, template_window),
                bg='#4CAF50',
                fg='white',
                font=("Arial", 10),
                cursor='hand2'
            )
            apply_btn.pack(pady=5)
            
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def apply_template(self, template_keys, template_window):
        """Wendet eine Vorlage auf die Entry-Felder an"""
        for i, entry in enumerate(self.entry_fields):
            if i < len(template_keys):
                entry.delete(0, tk.END)
                entry.insert(0, template_keys[i])
        
        template_window.destroy()
    
    def show_save_confirmation(self):
        """Zeigt eine kurze Bestätigungsmeldung"""
        # Temporäres Label für Bestätigung
        confirm_label = tk.Label(
            self.edit_window,
            text=f"✓ Gruppe {self.selected_radio} gespeichert!",
            font=("Arial", 12, "bold"),
            bg='#4CAF50',
            fg='white',
            relief='raised',
            bd=2
        )
        confirm_label.place(relx=0.5, rely=0.1, anchor='center')
        
        # Nach 2 Sekunden wieder entfernen
        self.edit_window.after(2000, confirm_label.destroy)

# Funktion zum Öffnen des Edit-Fensters (wird von außen aufgerufen)
def open_edit_window(parent_window, key_labels, selected_radio, callback):
    """
    Öffnet das Bearbeitungsfenster
    
    Args:
        parent_window: Das Hauptfenster
        key_labels: Dictionary mit den aktuellen Tastenbeschriftungen
        selected_radio: Die aktuell ausgewählte Radio-Gruppe
        callback: Funktion die aufgerufen wird wenn Änderungen gespeichert werden
    """
    EditTasteWindow(parent_window, key_labels, selected_radio, callback)

# Test-Funktion wenn die Datei direkt ausgeführt wird
if __name__ == "__main__":
    import json
    import os
    
    # Datei für Tastenkonfiguration
    config_file = "keyboard_config.json"
    
    # Lade gespeicherte Konfiguration oder verwende Standard
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            # Normalisiere die geladenen Daten (String-Keys zu Integer-Keys)
            saved_labels = {}
            for key, value in loaded_data.items():
                int_key = int(key) if isinstance(key, str) else key
                saved_labels[int_key] = value
                
            print(f"Geladene Labels: {saved_labels}")  # Debug
        except Exception as e:
            print(f"Fehler beim Laden der JSON-Datei: {e}")
            saved_labels = {
                1: ["", "", "", "", "", "", "", "", "", "", "", ""],
                2: ["", "", "", "", "", "", "", "", "", "", "", ""],
                3: ["", "", "", "", "", "", "", "", "", "", "", ""]
            }
    else:
        saved_labels = {
            1: ["", "", "", "", "", "", "", "", "", "", "", ""],
            2: ["", "", "", "", "", "", "", "", "", "", "", ""],
            3: ["", "", "", "", "", "", "", "", "", "", "", ""]
        }
    
    def save_callback(updated_labels):
        """Speichert die Konfiguration in eine Datei"""
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(updated_labels, f, ensure_ascii=False, indent=2)
            print("Tastenkonfiguration gespeichert!")
            
            # Versuche das Hauptfenster zu aktualisieren wenn es läuft
            try:
                import subprocess
                # Starte das Hauptprogramm neu (optional)
                # subprocess.Popen(["python", "KeyBoard.py"])
                print("Hinweis: Starten Sie KeyBoard.py neu, um die Änderungen zu sehen.")
            except:
                pass
                
        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
    
    # Gruppe auswählen - vereinfacht, da jetzt alles in einem Fenster ist
    def open_editor():
        """Öffnet den Editor direkt"""
        edit_root = tk.Tk()
        edit_root.withdraw()  # Verstecke das Root-Fenster
        open_edit_window(edit_root, saved_labels, 1, save_callback)  # Starte mit Gruppe 1
        edit_root.mainloop()
    
    # Starte Editor direkt
    open_editor()
