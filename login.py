import tkinter as tk
from tkinter import messagebox
import os, sys, json, time, traceback
from pathlib import Path

# Optional: Pillow for logo
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# ---------------- CONFIG ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "Tailor@2025"
REMEMBER_FILE = "remember_me.json"
LOGO_FILE = "Great man_20251031_130447_0000.png"
WINDOW_SIZE = (540, 480)
BG_COLOR = "#F5F1E9"
ACCENT = "#1C3D5A"
SPLASH_TIME = 2500  # milliseconds (2.5 seconds)
# ----------------------------------------

def get_base_dir():
    """Return the correct base directory whether running as .py or .exe"""
    if getattr(sys, 'frozen', False):
        # Running as bundled exe — place/read files next to the exe
        return Path(sys.executable).resolve().parent
    # Running as script
    return Path(__file__).resolve().parent

BASE_DIR = get_base_dir()
# Ensure directory exists and set as current working directory so existing
# relative file reads/writes continue to work unchanged.
BASE_DIR.mkdir(parents=True, exist_ok=True)
os.chdir(str(BASE_DIR))


def center_window(win, width, height):
    win.update_idletasks()
    x = (win.winfo_screenwidth() // 2) - (width // 2)
    y = (win.winfo_screenheight() // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")


class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Great Man Tailor Shop - Login")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)
        center_window(self.root, *WINDOW_SIZE)

        # Load logo
        self.logo_img = None
        logo_path = BASE_DIR / LOGO_FILE
        if PIL_AVAILABLE and logo_path.exists():
            try:
                img = Image.open(logo_path).resize((120, 120))
                self.logo_img = ImageTk.PhotoImage(img)
            except Exception:
                self.logo_img = None

        self.build_ui()
        self.load_remembered()

    # ---------------- UI ----------------
    def build_ui(self):
        card = tk.Frame(self.root, bg="white", bd=1, relief="ridge")
        card.place(relx=0.5, rely=0.5, anchor="center", width=480, height=420)

        if self.logo_img:
            tk.Label(card, image=self.logo_img, bg="white").pack(pady=(12, 6))
        else:
            tk.Label(card, text="", bg="white", height=2).pack(pady=(12, 6))

        tk.Label(card, text="Great Man Tailor Shop", bg="white", fg=ACCENT,
                 font=("Georgia", 18, "bold")).pack()
        tk.Label(card, text="Admin Login", bg="white", fg="#555555",
                 font=("Cambria", 11)).pack(pady=(0, 10))

        form = tk.Frame(card, bg="white")
        form.pack(pady=8)

        tk.Label(form, text="Username:", bg="white", anchor="w",
                 font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", padx=14, pady=(6, 0))
        self.username_entry = tk.Entry(form, font=("Segoe UI", 11), width=30)
        self.username_entry.grid(row=0, column=1, padx=14, pady=(6, 0))

        tk.Label(form, text="Password:", bg="white", anchor="w",
                 font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", padx=14, pady=(6, 0))
        self.password_entry = tk.Entry(form, font=("Segoe UI", 11), width=30, show="*")
        self.password_entry.grid(row=1, column=1, padx=14, pady=(6, 0))

        self.show_var = tk.IntVar(value=0)
        tk.Checkbutton(form, text="Show Password", variable=self.show_var,
                       command=self.toggle_password, bg="white").grid(row=2, column=1, sticky="w", padx=14, pady=(4, 0))

        self.remember_var = tk.IntVar(value=0)
        tk.Checkbutton(form, text="Remember Username", variable=self.remember_var,
                       bg="white").grid(row=3, column=1, sticky="w", padx=14, pady=(4, 0))

        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=(14, 8))

        tk.Button(btn_frame, text="Login", bg=ACCENT, fg="white",
                  font=("Segoe UI", 11, "bold"), width=18, relief="flat",
                  command=self.perform_login).grid(row=0, column=0, padx=8, pady=6)
        tk.Button(btn_frame, text="Exit", bg="#b0a898", fg="white",
                  font=("Segoe UI", 10), width=8,
                  command=self.root.quit).grid(row=0, column=1, padx=6, pady=6)

        tk.Label(card, text="Powered by Great Man Tailor · v6",
                 bg="white", fg="#777777", font=("Cambria", 9)).pack(side="bottom", pady=8)

    # ---------------- CORE FUNCTIONS ----------------
    def toggle_password(self):
        self.password_entry.config(show="" if self.show_var.get() else "*")

    def load_remembered(self):
        remember_path = BASE_DIR / REMEMBER_FILE
        if remember_path.exists():
            try:
                with open(remember_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                saved_username = data.get("username", "")
                self.username_entry.insert(0, saved_username)
                self.remember_var.set(1 if saved_username else 0)
            except Exception:
                pass

    def save_remembered(self):
        remember_path = BASE_DIR / REMEMBER_FILE
        try:
            if self.remember_var.get() == 1:
                username = self.username_entry.get().strip()
                if username:
                    with open(remember_path, "w", encoding="utf-8") as f:
                        json.dump({"username": username}, f)
            elif remember_path.exists():
                remember_path.unlink()
        except Exception:
            pass

    def perform_login(self):
        user = self.username_entry.get().strip()
        pwd = self.password_entry.get().strip()

        if not user or not pwd:
            messagebox.showwarning("Missing Data", "Please enter both username and password.")
            return

        if user == ADMIN_USER and pwd == ADMIN_PASS:
            self.save_remembered()
            self.root.destroy()
            self.show_splash_and_launch()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    # ---------------- SPLASH + MAIN APP ----------------
    def show_splash_and_launch(self):
        splash = tk.Tk()
        splash.overrideredirect(True)
        splash.configure(bg=BG_COLOR)
        center_window(splash, 420, 300)

        splash_logo = None
        if PIL_AVAILABLE and (BASE_DIR / LOGO_FILE).exists():
            try:
                img = Image.open(BASE_DIR / LOGO_FILE).resize((100, 100))
                splash_logo = ImageTk.PhotoImage(img)
                tk.Label(splash, image=splash_logo, bg=BG_COLOR).pack(pady=(30, 10))
            except Exception:
                pass

        tk.Label(splash, text="Loading Great Man Tailor Manager...",
                 bg=BG_COLOR, fg=ACCENT, font=("Cambria", 13, "bold")).pack(pady=(10, 0))

        # After SPLASH_TIME milliseconds → destroy splash and open main app
        splash.after(SPLASH_TIME, lambda: self.open_main_app_and_close_splash(splash))
        splash.mainloop()

    def open_main_app_and_close_splash(self, splash):
        splash.destroy()
        self.open_main_app()

    def open_main_app(self):
        """Launch main Tailor Manager app"""
        try:
            import tailor_manager_v6
            root = tk.Tk()
            app = tailor_manager_v6.TailorApp(root)
            root.mainloop()
        except Exception as e:
            messagebox.showerror("App Launch Error",
                                 f"Could not open main app:\n{e}\n\n{traceback.format_exc()}")


if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()
