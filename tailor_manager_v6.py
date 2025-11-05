import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import csv, re, os, sys
from datetime import datetime
from pathlib import Path

# Optional: Pillow for logo support
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

def get_base_dir():
    """Return correct directory for .exe or .py mode"""
    if getattr(sys, 'frozen', False):
        # Running as bundled exe — use exe folder for data
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

BASE_DIR = get_base_dir()
# Make sure it exists and set working dir so relative paths behave unchanged
BASE_DIR.mkdir(parents=True, exist_ok=True)
os.chdir(str(BASE_DIR))

LOGO_FILE = "Great man_20251031_130447_0000.png"  # same logo as login screen

class TailorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tailor Management System")
        self.root.geometry("1100x650")
        self.root.minsize(950, 600)
        self.root.resizable(True, True)

        # Theme colors — Classic Tailor Look
        self.colors = {
            "bg": "#f4f1ea",
            "card": "#ffffff",
            "accent": "#2f3e46",
            "button": "#3a5a40",
            "button_hover": "#588157",
            "text": "#1e1e1e",
            "table_alt": "#f7f5f2"
        }

        self.columns = ("Serial", "Name", "Contact", "Address", "Date")
        self.make_style()
        self.make_ui()
        self.refresh_table()

        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

    # ------------------ STYLE ------------------
    def make_style(self):
        c = self.colors
        style = ttk.Style()
        style.theme_use("clam")

        self.root.configure(bg=c["bg"])
        style.configure("TLabel", background=c["bg"], foreground=c["text"], font=("Cambria", 11))
        style.configure("TButton", font=("Cambria", 10, "bold"), padding=6)
        style.configure("Treeview", font=("Cambria", 10), background=c["card"],
                        fieldbackground=c["card"], foreground=c["text"])
        style.configure("Treeview.Heading", font=("Cambria", 11, "bold"),
                        background=c["accent"], foreground="white")

        # ✅ Hover + pressed effects for table headers
        style.map("Treeview.Heading",
                  background=[("active", "white"), ("pressed", c["button_hover"])],
                  foreground=[("active", "#1C3D5A"), ("pressed", "white")])

        # Selection highlight color inside the table
        style.map("Treeview", background=[("selected", c["button_hover"])])

    # ------------------ BUTTON HOVER EFFECT ------------------
    def set_hover_effects(self, button, base_bg=None):
        """Apply consistent hover behavior: white background + dark text."""
        base_bg = base_bg or self.colors["button"]
        def on_enter(e):
            button.config(bg="white", fg="#1C3D5A")  # white bg, dark text
        def on_leave(e):
            button.config(bg=base_bg, fg="white")   # revert to normal
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    # ------------------ UI ------------------
    def make_ui(self):
        c = self.colors

        # Header
        header = tk.Label(
            self.root, text="👔 Great Man Tailors ",
            bg=c["accent"], fg="white", font=("Cambria", 16, "bold"), pady=10
        )
        header.pack(fill="x")

        # --- Dashboard Summary Panel ---
        self.dashboard = tk.Frame(self.root, bg=c["bg"])
        self.dashboard.pack(pady=10, fill="x")

        self.total_var = tk.StringVar()
        self.today_var = tk.StringVar()
        self.last_update_var = tk.StringVar()

        def dash_label(icon, text_var, label):
            frame = tk.Frame(self.dashboard, bg=c["card"], bd=2, relief="ridge")
            frame.pack(side="left", padx=15, ipadx=10, ipady=10, fill="x", expand=True)
            tk.Label(frame, text=icon, font=("Arial", 16), bg=c["card"]).pack()
            tk.Label(frame, textvariable=text_var, font=("Cambria", 14, "bold"), bg=c["card"], fg=c["button"]).pack()
            tk.Label(frame, text=label, font=("Cambria", 10), bg=c["card"]).pack()

        dash_label("👥", self.total_var, "Total Customers")
        dash_label("🗓️", self.today_var, "Today's Entries")
        dash_label("🕒", self.last_update_var, "Last Update")

        # --- Form Section ---
        form_frame = tk.Frame(self.root, bg=c["card"], bd=2, relief="groove")
        form_frame.pack(padx=15, pady=10, fill="x")

        inner_frame = tk.Frame(form_frame, bg=c["card"])
        inner_frame.pack(fill="x", padx=10, pady=10)

        form_left = tk.Frame(inner_frame, bg=c["card"])
        form_left.pack(side="left", fill="x", expand=True)

        labels = ["Serial No:", "Name:", "Contact No:", "Address:", "Date:"]
        self.entries = {}

        for i, label in enumerate(labels):
            tk.Label(form_left, text=label, bg=c["card"], font=("Cambria", 11)).grid(row=i, column=0, padx=10, pady=6, sticky="w")
            if label == "Date:":
                entry = DateEntry(form_left, width=20, date_pattern="yyyy-mm-dd")
            else:
                entry = ttk.Entry(form_left, width=30)
            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label] = entry

        # --- Buttons ---
        btn_frame = tk.Frame(form_left, bg=c["card"])
        btn_frame.grid(row=0, column=2, rowspan=5, padx=(20, 10), pady=5, sticky="n")

        def make_btn(text, command):
            btn = tk.Button(
                btn_frame, text=text, command=command,
                bg=c["button"], fg="white", font=("Cambria", 10, "bold"),
                relief="raised", bd=2, width=16, pady=5, cursor="hand2"
            )
            btn.pack(pady=4)
            self.set_hover_effects(btn)  # ✅ apply consistent hover
            return btn

        self.add_btn = make_btn("💾 Add", self.add_entry)
        self.update_btn = make_btn("✏️ Update", self.update_entry)
        self.delete_btn = make_btn("🗑 Delete", self.delete_entry)
        self.import_btn = make_btn("📥 Import CSV", self.import_csv)
        self.export_btn = make_btn("📤 Export CSV", self.export_csv)

        # --- Right Side Logo ---
        logo_frame = tk.Frame(inner_frame, bg=c["card"])
        logo_frame.pack(side="right", fill="y", padx=(10, 0), anchor="e")

        self.logo_label = tk.Label(logo_frame, bg=c["card"])
        self.logo_label.pack(anchor="e", padx=(0, 15))

        self.logo_img = None
        self.load_logo()
        self.root.bind("<Configure>", self.resize_logo)

        # --- Search Bar ---
        search_frame = tk.Frame(self.root, bg=c["bg"])
        search_frame.pack(padx=15, pady=5, fill="x")

        tk.Label(search_frame, text="🔍 Search:", bg=c["bg"], font=("Cambria", 11)).pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh_table())

        # View All Customers button
        view_all_btn = tk.Button(
            search_frame, text="👁️ View All Customers",
            bg=c["button"], fg="white", font=("Cambria", 10, "bold"),
            relief="raised", bd=2, cursor="hand2",
            command=self.open_all_customers_window
        )
        view_all_btn.pack(side="right", padx=10)
        self.set_hover_effects(view_all_btn)

        # --- Table Section ---
        table_frame = tk.Frame(self.root, bg=c["card"], bd=2, relief="groove")
        table_frame.pack(padx=15, pady=10, fill="both", expand=True)

        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings")
        for col in self.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<ButtonRelease-1>", self.select_row)

        self.tree.tag_configure("odd", background=c["card"])
        self.tree.tag_configure("even", background=c["table_alt"])

        self.status = tk.Label(self.root, text="Ready", bg=c["accent"], fg="white", anchor="w", font=("Cambria", 10))
        self.status.pack(fill="x", side="bottom", ipady=4)

    # ------------------ LOGO HANDLING ------------------
    def load_logo(self):
        logo_path = BASE_DIR / LOGO_FILE
        if PIL_AVAILABLE and logo_path.exists():
            try:
                img = Image.open(logo_path)
                self.original_logo = img.copy()
                self.update_logo_image(180)
            except Exception:
                self.logo_label.config(text="Error loading logo", font=("Cambria", 11, "bold"), fg="red")
        else:
            self.logo_label.config(text="Logo not found", font=("Cambria", 11), fg="gray")

    def update_logo_image(self, size):
        if not PIL_AVAILABLE or not hasattr(self, "original_logo"):
            return
        img = self.original_logo.copy()
        img.thumbnail((size, size))
        self.logo_img = ImageTk.PhotoImage(img)
        self.logo_label.config(image=self.logo_img)

    def resize_logo(self, event):
        if hasattr(self, "original_logo"):
            new_size = max(120, min(event.width // 8, 220))
            self.update_logo_image(new_size)

    # ------------------ CRUD + VALIDATION ------------------
    def validate_fields(self, serial, name, contact):
        if not name.strip():
            messagebox.showwarning("Validation Error", "Name is required.")
            return False
        if not re.match(r"^[A-Za-z ]+$", name.strip()):
            messagebox.showerror("Invalid Name", "Name should contain only letters and spaces.")
            return False
        if serial.strip() and not re.match(r"^[A-Za-z0-9]+$", serial.strip()):
            messagebox.showerror("Invalid Serial", "Serial No should contain only letters and digits.")
            return False
        if not contact.strip():
            messagebox.showwarning("Validation Error", "Contact number is required.")
            return False
        if not contact.isdigit():
            messagebox.showerror("Invalid Contact", "Contact number must contain only digits.")
            return False
        if len(contact) != 11:
            messagebox.showerror("Invalid Contact", "Contact number must be exactly 11 digits.")
            return False
        return True

    def add_entry(self):
        serial = self.entries["Serial No:"].get()
        name = self.entries["Name:"].get()
        contact = self.entries["Contact No:"].get()
        address = self.entries["Address:"].get()
        date = self.entries["Date:"].get()

        if not self.validate_fields(serial, name, contact):
            return

        for item in self.tree.get_children():
            row = self.tree.item(item)["values"]
            if serial == row[0] or contact == row[2]:
                messagebox.showerror("Duplicate Entry", "Serial No or Contact already exists.")
                return

        self.tree.insert("", "end", values=(serial, name, contact, address, date),
                         tags=("even" if len(self.tree.get_children()) % 2 == 0 else "odd",))
        self.clear_fields()
        self.update_dashboard()
        self.status.config(text="Record added successfully ✅")

    def update_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a record to update.")
            return

        serial = self.entries["Serial No:"].get()
        name = self.entries["Name:"].get()
        contact = self.entries["Contact No:"].get()
        address = self.entries["Address:"].get()
        date = self.entries["Date:"].get()

        if not self.validate_fields(serial, name, contact):
            return

        self.tree.item(selected, values=(serial, name, contact, address, date))
        self.clear_fields()
        self.update_dashboard()
        self.status.config(text="Record updated ✏️")

    def delete_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a record to delete.")
            return
        self.tree.delete(selected)
        self.update_dashboard()
        self.status.config(text="Record deleted 🗑️")

    def clear_fields(self):
        for entry in self.entries.values():
            if isinstance(entry, DateEntry):
                entry.set_date(datetime.now())
            else:
                entry.delete(0, tk.END)

    def select_row(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected)["values"]
        if values:
            for (label, entry), value in zip(self.entries.items(), values):
                if isinstance(entry, DateEntry):
                    entry.set_date(value)
                else:
                    entry.delete(0, tk.END)
                    entry.insert(0, value)

    # ------------------ CSV HANDLING ------------------
    def refresh_table(self):
        search_text = self.search_var.get().lower()
        for i in self.tree.get_children():
            self.tree.delete(i)

        if os.path.exists("tailor_data.csv"):
            with open("tailor_data.csv", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)
                for i, row in enumerate(reader):
                    if not search_text or any(search_text in str(cell).lower() for cell in row):
                        self.tree.insert("", "end", values=row,
                                         tags=("even" if i % 2 == 0 else "odd",))
        self.update_dashboard()

    def import_csv(self):
        file = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not file:
            return
        with open(file, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)
            for i, row in enumerate(reader):
                self.tree.insert("", "end", values=row,
                                 tags=("even" if i % 2 == 0 else "odd",))
        self.update_dashboard()
        self.status.config(text=f"Imported from {os.path.basename(file)} 📥")

    def export_csv(self):
        file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not file:
            return
        visible_data = [self.tree.item(child)["values"] for child in self.tree.get_children()]
        with open(file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.columns)
            writer.writerows(visible_data)
        self.status.config(text=f"Filtered data exported to {os.path.basename(file)} 📤")

    # ------------------ DASHBOARD + EXIT ------------------
    def update_dashboard(self):
        total = len(self.tree.get_children())
        today = 0
        today_str = datetime.now().strftime("%Y-%m-%d")
        for child in self.tree.get_children():
            row = self.tree.item(child)["values"]
            if len(row) >= 5 and row[4] == today_str:
                today += 1
        self.total_var.set(str(total))
        self.today_var.set(str(today))
        self.last_update_var.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def on_exit(self):
        # Ensure backup folder exists
        if not os.path.exists("backups"):
            os.makedirs("backups")

        # Save current records
        data = [self.tree.item(child)["values"] for child in self.tree.get_children()]

        # Always save main file
        with open("tailor_data.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.columns)
            writer.writerows(data)

        # ✅ Create one backup per day (overwrite if exists)
        today_str = datetime.now().strftime("%Y-%m-%d")
        backup_file = f"backups/backup_{today_str}.csv"

        with open(backup_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.columns)
            writer.writerows(data)

        # Optional: confirmation in terminal (or comment out)
        print(f"Backup saved: {backup_file}")

        # Exit app
        self.root.destroy()

    # ------------------ VIEW ALL CUSTOMERS WINDOW ------------------
    def open_all_customers_window(self):
        window = tk.Toplevel(self.root)
        window.title("All Customers - Great Man Tailors")
        window.geometry("900x580")
        window.configure(bg=self.colors["bg"])

        tk.Label(window, text="All Customer Records", bg=self.colors["accent"], fg="white",
                 font=("Cambria", 14, "bold"), pady=8).pack(fill="x")

        top_bar = tk.Frame(window, bg=self.colors["bg"])
        top_bar.pack(fill="x", padx=10, pady=8)

        tk.Label(top_bar, text="🔍 Search:", bg=self.colors["bg"], font=("Cambria", 11)).pack(side="left", padx=5)

        search_var = tk.StringVar()
        search_entry = ttk.Entry(top_bar, textvariable=search_var, width=40)
        search_entry.pack(side="left", padx=5)

        def clear_search():
            search_var.set("")
            refresh_filtered_table()

        clear_btn = tk.Button(top_bar, text="Clear", bg=self.colors["button"], fg="white",
                              font=("Cambria", 10, "bold"), relief="raised", bd=2,
                              width=10, cursor="hand2", command=clear_search)
        clear_btn.pack(side="left", padx=5)
        self.set_hover_effects(clear_btn)

        def export_visible_data():
            visible_data = [tree.item(child)["values"] for child in tree.get_children()]
            if not visible_data:
                messagebox.showinfo("No Data", "There are no records to export.")
                return
            file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
            if not file:
                return
            with open(file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(visible_data)
            messagebox.showinfo("Export Successful", f"Exported {len(visible_data)} records to:\n{os.path.basename(file)}")

        export_btn = tk.Button(top_bar, text="📤 Export to CSV", bg=self.colors["button"], fg="white",
                               font=("Cambria", 10, "bold"), relief="raised", bd=2,
                               width=15, cursor="hand2", command=export_visible_data)
        export_btn.pack(side="right", padx=10)
        self.set_hover_effects(export_btn)

        frame = tk.Frame(window, bg=self.colors["card"], bd=2, relief="groove")
        frame.pack(padx=15, pady=10, fill="both", expand=True)

        columns = self.columns
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor="center")
        tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)

        all_rows = [self.tree.item(child)["values"] for child in self.tree.get_children()]
        sort_states = {col: False for col in columns}
        last_sorted_col = [None]

        def update_heading_icons(active_col=None, descending=False):
            for col in columns:
                arrow = ""
                if col == active_col:
                    arrow = " 🔼" if not descending else " 🔽"
                tree.heading(col, text=f"{col}{arrow}", command=lambda c=col: sort_by_column(c))

        def sort_by_column(col):
            sort_states[col] = not sort_states[col]
            descending = sort_states[col]
            data = [tree.item(item)["values"] for item in tree.get_children()]

            def safe_key(x):
                val = x[columns.index(col)]
                try:
                    return float(val)
                except:
                    return str(val).lower()

            data.sort(key=safe_key, reverse=descending)
            tree.delete(*tree.get_children())
            for i, row in enumerate(data):
                tree.insert("", "end", values=row, tags=("even" if i % 2 == 0 else "odd",))
            last_sorted_col[0] = col
            update_heading_icons(active_col=col, descending=descending)

        for col in columns:
            tree.heading(col, text=col, command=lambda c=col: sort_by_column(c))

        def refresh_filtered_table(*args):
            search_text = search_var.get().lower()
            tree.delete(*tree.get_children())

            filtered_rows = [
                row for row in all_rows
                if not search_text or any(search_text in str(cell).lower() for cell in row)
            ]

            if filtered_rows:
                for i, row in enumerate(filtered_rows):
                    tree.insert("", "end", values=row,
                                tags=("even" if i % 2 == 0 else "odd",))
            else:
                tree.insert("", "end", values=("No", "matching", "records", "", ""))

            if last_sorted_col[0]:
                sort_by_column(last_sorted_col[0])

        refresh_filtered_table()
        search_var.trace_add("write", refresh_filtered_table)

        close_btn = tk.Button(window, text="Close", bg=self.colors["button"], fg="white",
                              font=("Cambria", 10, "bold"), relief="raised",
                              width=12, command=window.destroy)
        close_btn.pack(pady=10)
        self.set_hover_effects(close_btn)


if __name__ == "__main__":
    root = tk.Tk()
    app = TailorApp(root)
    root.mainloop()
