"""
src/app.py
BudgetBasketApp – Tkinter GUI controller.
Screens: Login → SignUp | Home → Inventory | Add/Update/Delete Product
         | Price Tracker | Notifications | About
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_manager import (
    initialize_db, login_user, register_user,
    get_all_products, get_product_by_id,
    add_product, update_product, delete_product,
    record_price, get_price_history, get_notifications,
    update_current_price,
)
from src.scraper import compare_prices
from src.notifier import check_and_notify

# ── Colour palette ────────────────────────────────────────────────────────────
C_PRIMARY  = "#e53935"
C_DARK     = "#b71c1c"
C_BG       = "#f5f5f5"
C_WHITE    = "#ffffff"
C_TEXT     = "#212121"
C_MUTED    = "#757575"
C_SUCCESS  = "#43a047"
C_INFO     = "#1e88e5"
C_SIDEBAR  = "#263238"
C_SB_TEXT  = "#eceff1"
FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_HEAD  = ("Segoe UI", 13, "bold")
FONT_BODY  = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)


def _lbl(parent, text, font=FONT_BODY, fg=C_TEXT, bg=C_WHITE, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)


def _btn(parent, text, cmd, bg=C_PRIMARY, fg=C_WHITE, w=14, **kw):
    b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                  font=("Segoe UI", 10, "bold"), relief="flat",
                  activebackground=C_DARK, activeforeground=C_WHITE,
                  cursor="hand2", width=w, **kw)
    return b


def _entry(parent, textvariable=None, show=None, width=28):
    e = tk.Entry(parent, textvariable=textvariable, show=show, width=width,
                 font=FONT_BODY, relief="solid", bd=1,
                 highlightthickness=1, highlightcolor=C_PRIMARY)
    return e


# ─────────────────────────────────────────────────────────────────────────────
class BudgetBasketApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg=C_BG)
        initialize_db()

        self.current_user = None          # dict with user info after login
        self._frames: dict = {}
        self._setup_root()
        self.show_frame("Login")

    # ── Root layout ──────────────────────────────────────────────────────────
    def _setup_root(self):
        self.container = tk.Frame(self.root, bg=C_BG)
        self.container.pack(fill="both", expand=True)

        for FrameClass in (LoginFrame, SignUpFrame, HomeFrame, InventoryFrame,
                           AddProductFrame, UpdateProductFrame, PriceTrackerFrame,
                           NotificationsFrame, AboutFrame):
            frame = FrameClass(self.container, self)
            self._frames[FrameClass.__name__.replace("Frame", "")] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def show_frame(self, name: str):
        frame = self._frames[name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def logout(self):
        self.current_user = None
        self.show_frame("Login")


# ─────────────────────────────────────────────────────────────────────────────
#  LOGIN
# ─────────────────────────────────────────────────────────────────────────────
class LoginFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_PRIMARY)
        self.app = app
        self._build()

    def _build(self):
        # Left splash
        left = tk.Frame(self, bg=C_PRIMARY)
        left.place(relx=0, rely=0, relwidth=0.55, relheight=1)

        tk.Label(left, text="BUDGET", font=("Segoe UI", 46, "bold"),
                 fg=C_WHITE, bg=C_PRIMARY).place(relx=0.5, rely=0.38, anchor="center")
        tk.Label(left, text="basket", font=("Segoe UI", 36, "italic"),
                 fg="#ffcdd2", bg=C_PRIMARY).place(relx=0.5, rely=0.50, anchor="center")
        tk.Label(left, text="Smart Price Comparison & Tracker",
                 font=("Segoe UI", 11), fg="#ef9a9a",
                 bg=C_PRIMARY).place(relx=0.5, rely=0.60, anchor="center")

        # Right panel
        right = tk.Frame(self, bg=C_WHITE, bd=0)
        right.place(relx=0.55, rely=0, relwidth=0.45, relheight=1)

        tk.Label(right, text="Sign In", font=("Segoe UI", 20, "bold"),
                 fg=C_TEXT, bg=C_WHITE).place(relx=0.5, rely=0.28, anchor="center")

        self.var_user = tk.StringVar()
        self.var_pass = tk.StringVar()

        for text, var, show, rely in [("UserID", self.var_user, None, 0.40),
                                       ("Password", self.var_pass, "●", 0.52)]:
            tk.Label(right, text=text, font=FONT_SMALL, fg=C_MUTED,
                     bg=C_WHITE).place(relx=0.15, rely=rely - 0.04, anchor="w")
            e = _entry(right, textvariable=var, show=show, width=26)
            e.place(relx=0.5, rely=rely, anchor="center")

        _btn(right, "Log In", self._login, w=20).place(relx=0.5, rely=0.63, anchor="center")

        tk.Label(right, text="Don't have an account?", font=FONT_SMALL,
                 fg=C_MUTED, bg=C_WHITE).place(relx=0.35, rely=0.73, anchor="center")
        tk.Button(right, text="Sign up", font=("Segoe UI", 9, "underline"),
                  fg=C_INFO, bg=C_WHITE, bd=0, cursor="hand2",
                  command=lambda: self.app.show_frame("SignUp")).place(relx=0.69, rely=0.73, anchor="center")

    def _login(self):
        u, p = self.var_user.get().strip(), self.var_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Missing", "Please enter both username and password.")
            return
        result = login_user(u, p)
        if result["success"]:
            self.app.current_user = result["user"]
            self.app.show_frame("Home")
        else:
            messagebox.showerror("Login Failed", result["message"])


# ─────────────────────────────────────────────────────────────────────────────
#  SIGN UP
# ─────────────────────────────────────────────────────────────────────────────
class SignUpFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_PRIMARY)
        self.app = app
        self._build()

    def _build(self):
        left = tk.Frame(self, bg=C_PRIMARY)
        left.place(relx=0, rely=0, relwidth=0.55, relheight=1)
        tk.Label(left, text="BUDGET", font=("Segoe UI", 46, "bold"),
                 fg=C_WHITE, bg=C_PRIMARY).place(relx=0.5, rely=0.38, anchor="center")
        tk.Label(left, text="basket", font=("Segoe UI", 36, "italic"),
                 fg="#ffcdd2", bg=C_PRIMARY).place(relx=0.5, rely=0.50, anchor="center")

        right = tk.Frame(self, bg=C_WHITE)
        right.place(relx=0.55, rely=0, relwidth=0.45, relheight=1)

        tk.Label(right, text="Sign up", font=("Segoe UI", 20, "bold"),
                 fg=C_TEXT, bg=C_WHITE).place(relx=0.5, rely=0.12, anchor="center")

        fields = [
            ("Enter email",     "var_email",  None),
            ("Pick Username",   "var_uname",  None),
            ("Enter First Name","var_fname",  None),
            ("Enter Last Name", "var_lname",  None),
            ("Enter Password",  "var_pass1",  "●"),
            ("Re-enter Password","var_pass2", "●"),
        ]
        starts = [0.22, 0.32, 0.42, 0.52, 0.62, 0.72]
        for (ph, attr, show), rely in zip(fields, starts):
            setattr(self, attr, tk.StringVar())
            tk.Label(right, text=ph, font=FONT_SMALL, fg=C_MUTED,
                     bg=C_WHITE).place(relx=0.15, rely=rely - 0.03, anchor="w")
            _entry(right, textvariable=getattr(self, attr), show=show,
                   width=26).place(relx=0.5, rely=rely, anchor="center")

        _btn(right, "Sign Up", self._signup, w=20).place(relx=0.5, rely=0.84, anchor="center")
        tk.Button(right, text="← Back to Login", font=FONT_SMALL, fg=C_INFO,
                  bg=C_WHITE, bd=0, cursor="hand2",
                  command=lambda: self.app.show_frame("Login")).place(
                  relx=0.5, rely=0.91, anchor="center")

    def _signup(self):
        vals = {
            "email":  self.var_email.get().strip(),
            "uname":  self.var_uname.get().strip(),
            "fname":  self.var_fname.get().strip(),
            "lname":  self.var_lname.get().strip(),
            "pass1":  self.var_pass1.get(),
            "pass2":  self.var_pass2.get(),
        }
        if any(not v for v in vals.values()):
            messagebox.showwarning("Incomplete", "Please fill in all fields.")
            return
        if vals["pass1"] != vals["pass2"]:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return
        result = register_user(vals["uname"], vals["email"],
                               vals["fname"], vals["lname"], vals["pass1"])
        if result["success"]:
            messagebox.showinfo("Success", "Account created! Please log in.")
            self.app.show_frame("Login")
        else:
            messagebox.showerror("Error", result["message"])


# ─────────────────────────────────────────────────────────────────────────────
#  HOME  (Dashboard)
# ─────────────────────────────────────────────────────────────────────────────
class HomeFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        # Header bar
        header = tk.Frame(self, bg=C_PRIMARY, height=56)
        header.pack(fill="x")
        tk.Label(header, text="BUDGET basket", font=("Segoe UI", 18, "bold"),
                 fg=C_WHITE, bg=C_PRIMARY).pack(side="left", padx=20, pady=10)
        _btn(header, "Logout", self.app.logout, bg=C_DARK, w=8).pack(side="right", padx=12, pady=10)
        self.lbl_user = tk.Label(header, text="", font=FONT_BODY,
                                  fg=C_WHITE, bg=C_PRIMARY)
        self.lbl_user.pack(side="right", padx=4)

        # Card grid
        cards = [
            ("🗂  Inventory",        "Inventory",       C_PRIMARY),
            ("🔍  Product Scanner",  "PriceTracker",    "#1e88e5"),
            ("🔔  Notifications",    "Notifications",   "#43a047"),
            ("ℹ  About",            "About",            "#7b1fa2"),
        ]
        grid = tk.Frame(self, bg=C_BG)
        grid.pack(expand=True)
        for i, (label, target, color) in enumerate(cards):
            card = tk.Frame(grid, bg=color, width=200, height=160, cursor="hand2")
            card.grid(row=0, column=i, padx=20, pady=40)
            card.pack_propagate(False)
            tk.Label(card, text=label, font=("Segoe UI", 13, "bold"),
                     fg=C_WHITE, bg=color, wraplength=160).pack(expand=True)
            card.bind("<Button-1>", lambda e, t=target: self.app.show_frame(t))
            for child in card.winfo_children():
                child.bind("<Button-1>", lambda e, t=target: self.app.show_frame(t))

    def on_show(self):
        u = self.app.current_user
        if u:
            self.lbl_user.config(text=f"👤 {u['first_name']} {u['last_name']}")


# ─────────────────────────────────────────────────────────────────────────────
#  INVENTORY
# ─────────────────────────────────────────────────────────────────────────────
class InventoryFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        # Sidebar
        sb = tk.Frame(self, bg=C_SIDEBAR, width=190)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        tk.Label(sb, text="👤 ADMIN", font=FONT_HEAD, fg=C_SB_TEXT, bg=C_SIDEBAR).pack(pady=(20, 4))
        _btn(sb, "Logout", self.app.logout, bg=C_DARK, w=12).pack(pady=4)

        tk.Label(sb, text="─── Menu ───", font=FONT_SMALL, fg="#90a4ae",
                 bg=C_SIDEBAR).pack(pady=(16, 4))
        tk.Label(sb, text="Product ID", font=FONT_SMALL, fg=C_SB_TEXT,
                 bg=C_SIDEBAR).pack(anchor="w", padx=14, pady=(10, 0))
        self.search_var = tk.StringVar()
        e = _entry(sb, textvariable=self.search_var, width=18)
        e.pack(padx=14, pady=4)
        _btn(sb, "Search", self._search, w=12).pack(pady=4)

        tk.Label(sb, text="─── Options ───", font=FONT_SMALL, fg="#90a4ae",
                 bg=C_SIDEBAR).pack(pady=(16, 4))
        for lbl, target in [("ADD PRODUCT", "AddProduct"),
                              ("UPDATE PRODUCT", "UpdateProduct"),
                              ("DELETE PRODUCT", "Inventory")]:
            b = _btn(sb, lbl, lambda t=target: self.app.show_frame(t), w=16)
            if "DELETE" in lbl:
                b.config(bg="#d32f2f",
                         command=self._confirm_delete)
            b.pack(pady=4, padx=8)

        _btn(sb, "EXIT", self.app.root.quit, bg=C_MUTED, w=12).pack(side="bottom", pady=16)

        # Main content
        main = tk.Frame(self, bg=C_BG)
        main.pack(fill="both", expand=True)

        tk.Label(main, text="Inventory Management", font=FONT_TITLE,
                 fg=C_TEXT, bg=C_BG).pack(pady=(20, 8), padx=20, anchor="w")

        cols = ("Product ID", "Name", "Product URL", "Cost C1", "Cost C2",
                "Current Price", "Target", "Email", "Phone No.")
        self.tree = ttk.Treeview(main, columns=cols, show="headings", height=18)
        for c in cols:
            w = 80 if c not in ("Name", "Product URL", "Email") else (140 if c == "Name" else 200)
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center")

        style = ttk.Style()
        style.configure("Treeview", rowheight=24, font=FONT_SMALL)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        sb_y = ttk.Scrollbar(main, orient="vertical", command=self.tree.yview)
        sb_x = ttk.Scrollbar(main, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=8)
        sb_y.pack(side="right", fill="y", pady=8)

    def on_show(self):
        self._load_products(get_all_products())

    def _load_products(self, products):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for p in products:
            self.tree.insert("", "end", values=(
                p["product_id"], p["name"], p.get("product_url", ""),
                p.get("cost_class1", ""), p.get("cost_class2", ""),
                p.get("current_price", ""), p.get("target_price", ""),
                p.get("notify_email", ""), p.get("notify_phone", "")
            ))

    def _search(self):
        pid = self.search_var.get().strip()
        if pid:
            p = get_product_by_id(pid)
            self._load_products([p] if p else [])
        else:
            self._load_products(get_all_products())

    def _confirm_delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a product row to delete.")
            return
        pid = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete product {pid}?"):
            result = delete_product(str(pid))
            messagebox.showinfo("Done", result["message"])
            self.on_show()


# ─────────────────────────────────────────────────────────────────────────────
#  ADD PRODUCT
# ─────────────────────────────────────────────────────────────────────────────
class AddProductFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        tk.Label(self, text="Add Product", font=FONT_TITLE,
                 fg=C_TEXT, bg=C_BG).pack(pady=(28, 16))

        form = tk.Frame(self, bg=C_WHITE, bd=1, relief="solid", padx=30, pady=24)
        form.pack(ipadx=10)

        fields = [
            ("Product URL",               "var_url",    None),
            ("Name",                       "var_name",   None),
            ("Product ID",                "var_pid",    None),
            ("Cost Class 1 (e.g. Flipkart)","var_c1",   None),
            ("Cost Class 2 (e.g. Amazon)", "var_c2",    None),
            ("Target Price",               "var_tp",    None),
            ("Notification Email / Phone", "var_email", None),
        ]
        grid = [
            (0, 0), (1, 0), (1, 2),
            (2, 0), (2, 2),
            (3, 0), (3, 2),
        ]
        for (lbl_text, attr, _), (row, col) in zip(fields, grid):
            setattr(self, attr, tk.StringVar())
            tk.Label(form, text=lbl_text, font=FONT_SMALL, fg=C_MUTED,
                     bg=C_WHITE).grid(row=row*2, column=col, sticky="w", pady=(6, 0))
            _entry(form, textvariable=getattr(self, attr)).grid(
                row=row*2+1, column=col, columnspan=2 if col == 0 and row == 0 else 1,
                sticky="ew", padx=(0, 16))

        btn_row = tk.Frame(form, bg=C_WHITE)
        btn_row.grid(row=9, column=0, columnspan=4, pady=18)
        _btn(btn_row, "ADD", self._add, w=10).pack(side="left", padx=8)
        _btn(btn_row, "CLEAR", self._clear, bg=C_MUTED, w=10).pack(side="left", padx=8)
        _btn(btn_row, "← Back", lambda: self.app.show_frame("Inventory"),
             bg=C_INFO, w=10).pack(side="left", padx=8)

    def _add(self):
        pid   = self.var_pid.get().strip()
        name  = self.var_name.get().strip()
        url   = self.var_url.get().strip()
        c1    = self.var_c1.get().strip()
        c2    = self.var_c2.get().strip()
        tp    = self.var_tp.get().strip()
        email = self.var_email.get().strip()

        if not all([pid, name, tp]):
            messagebox.showwarning("Incomplete", "Product ID, Name and Target Price are required.")
            return
        try:
            float(tp)
        except ValueError:
            messagebox.showerror("Invalid", "Target Price must be a number.")
            return

        user = self.app.current_user
        result = add_product(pid, name, url, c1, c2, tp, email, "", user["username"] if user else "admin")
        if result["success"]:
            messagebox.showinfo("Success", result["message"])
            self._clear()
        else:
            messagebox.showerror("Error", result["message"])

    def _clear(self):
        for attr in ("var_url", "var_name", "var_pid", "var_c1", "var_c2", "var_tp", "var_email"):
            getattr(self, attr).set("")


# ─────────────────────────────────────────────────────────────────────────────
#  UPDATE PRODUCT
# ─────────────────────────────────────────────────────────────────────────────
class UpdateProductFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        tk.Label(self, text="Update Product", font=FONT_TITLE,
                 fg=C_TEXT, bg=C_BG).pack(pady=(28, 16))

        top = tk.Frame(self, bg=C_BG)
        top.pack()
        tk.Label(top, text="Product ID:", font=FONT_BODY, bg=C_BG).pack(side="left")
        self.var_search = tk.StringVar()
        _entry(top, textvariable=self.var_search, width=20).pack(side="left", padx=8)
        _btn(top, "Load", self._load, w=8).pack(side="left")

        form = tk.Frame(self, bg=C_WHITE, bd=1, relief="solid", padx=30, pady=24)
        form.pack(ipadx=10, pady=12)

        fields = [
            ("Product URL",           "var_url"),
            ("Name",                  "var_name"),
            ("Cost Class 1",          "var_c1"),
            ("Cost Class 2",          "var_c2"),
            ("Target Price",          "var_tp"),
            ("Notification Email",    "var_email"),
        ]
        for i, (lbl_text, attr) in enumerate(fields):
            setattr(self, attr, tk.StringVar())
            r, c = divmod(i, 2)
            tk.Label(form, text=lbl_text, font=FONT_SMALL, fg=C_MUTED,
                     bg=C_WHITE).grid(row=r*2, column=c*2, sticky="w", pady=(6, 0), padx=(0, 16))
            _entry(form, textvariable=getattr(self, attr)).grid(
                row=r*2+1, column=c*2, sticky="ew", padx=(0, 16))

        btn_row = tk.Frame(form, bg=C_WHITE)
        btn_row.grid(row=7, column=0, columnspan=4, pady=18)
        _btn(btn_row, "UPDATE", self._update, w=10).pack(side="left", padx=8)
        _btn(btn_row, "CLEAR", self._clear, bg=C_MUTED, w=10).pack(side="left", padx=8)
        _btn(btn_row, "← Back", lambda: self.app.show_frame("Inventory"),
             bg=C_INFO, w=10).pack(side="left", padx=8)

    def _load(self):
        pid = self.var_search.get().strip()
        p = get_product_by_id(pid)
        if not p:
            messagebox.showerror("Not Found", f"No product with ID: {pid}")
            return
        self.var_url.set(p.get("product_url", ""))
        self.var_name.set(p.get("name", ""))
        self.var_c1.set(p.get("cost_class1", ""))
        self.var_c2.set(p.get("cost_class2", ""))
        self.var_tp.set(p.get("target_price", ""))
        self.var_email.set(p.get("notify_email", ""))
        self._pid = pid

    def _update(self):
        if not hasattr(self, "_pid"):
            messagebox.showwarning("Load First", "Please load a product first.")
            return
        result = update_product(
            self._pid,
            self.var_name.get().strip(),
            self.var_url.get().strip(),
            self.var_c1.get().strip(),
            self.var_c2.get().strip(),
            self.var_tp.get().strip(),
            self.var_email.get().strip(),
            ""
        )
        messagebox.showinfo("Done", result["message"])

    def _clear(self):
        for attr in ("var_url", "var_name", "var_c1", "var_c2", "var_tp", "var_email"):
            getattr(self, attr).set("")
        self.var_search.set("")


# ─────────────────────────────────────────────────────────────────────────────
#  PRICE TRACKER
# ─────────────────────────────────────────────────────────────────────────────
class PriceTrackerFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        header = tk.Frame(self, bg=C_SIDEBAR, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Price Tracking Portal", font=FONT_HEAD,
                 fg=C_SB_TEXT, bg=C_SIDEBAR).pack(side="left", padx=20, pady=10)
        _btn(header, "← Home", lambda: self.app.show_frame("Home"),
             bg=C_INFO, w=8).pack(side="right", padx=12, pady=8)

        # URL inputs
        inp = tk.Frame(self, bg=C_BG, pady=12)
        inp.pack(fill="x", padx=20)
        tk.Label(inp, text="Enter product URLs (one per platform):",
                 font=FONT_BODY, bg=C_BG).pack(anchor="w")

        self.url_vars = []
        for lbl in ["Flipkart URL", "Amazon URL", "Croma URL"]:
            row = tk.Frame(inp, bg=C_BG)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl, font=FONT_SMALL, fg=C_MUTED,
                     bg=C_BG, width=14, anchor="w").pack(side="left")
            var = tk.StringVar()
            self.url_vars.append(var)
            tk.Entry(row, textvariable=var, font=FONT_BODY, width=60,
                     relief="solid", bd=1).pack(side="left", padx=6)

        btn_row = tk.Frame(inp, bg=C_BG)
        btn_row.pack(pady=8)
        _btn(btn_row, "🔍 Compare Prices", self._start_compare, w=18).pack(side="left", padx=8)
        _btn(btn_row, "🔔 Run All Alerts", self._run_alerts, bg=C_SUCCESS, w=18).pack(side="left", padx=8)

        self.lbl_status = tk.Label(inp, text="", font=FONT_SMALL, fg=C_MUTED, bg=C_BG)
        self.lbl_status.pack()

        # Results table
        cols = ("Platform", "Product Name", "Price (₹)", "URL")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c, w in zip(cols, [100, 320, 100, 380]):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=20, pady=(4, 8))

        # Tags for best price highlight
        self.tree.tag_configure("best", background="#e8f5e9", font=("Segoe UI", 9, "bold"))

    def _start_compare(self):
        urls = [v.get().strip() for v in self.url_vars if v.get().strip()]
        if not urls:
            messagebox.showwarning("No URLs", "Please enter at least one product URL.")
            return
        self.lbl_status.config(text="⏳ Fetching prices... please wait.", fg=C_PRIMARY)
        self.update_idletasks()
        t = threading.Thread(target=self._compare_thread, args=(urls,), daemon=True)
        t.start()

    def _compare_thread(self, urls):
        results = compare_prices(urls)
        self.after(0, self._show_results, results)

    def _show_results(self, results):
        for row in self.tree.get_children():
            self.tree.delete(row)

        prices = [r.get("price", 0) for r in results if r.get("price", 0) > 0]
        best = min(prices) if prices else None

        for r in results:
            tag = "best" if r.get("price") == best else ""
            price_str = f"₹{r['price']:,.2f}" if r.get("price") else "N/A"
            self.tree.insert("", "end", values=(
                r.get("platform", "?"),
                r.get("name", "N/A"),
                price_str,
                r.get("url", "")
            ), tags=(tag,))

        self.lbl_status.config(
            text=f"✅ Done. {len(results)} result(s) fetched. Best price highlighted in green.",
            fg=C_SUCCESS
        )

    def _run_alerts(self):
        products = get_all_products()
        alerted = check_and_notify(products)
        if alerted:
            messagebox.showinfo("Alerts Sent", f"Alerts sent for: {', '.join(alerted)}")
        else:
            messagebox.showinfo("No Alerts", "No products have reached their target price yet.")


# ─────────────────────────────────────────────────────────────────────────────
#  NOTIFICATIONS
# ─────────────────────────────────────────────────────────────────────────────
class NotificationsFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        header = tk.Frame(self, bg=C_SUCCESS, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🔔 Notifications", font=FONT_HEAD,
                 fg=C_WHITE, bg=C_SUCCESS).pack(side="left", padx=20, pady=10)
        _btn(header, "← Home", lambda: self.app.show_frame("Home"),
             bg="#2e7d32", w=8).pack(side="right", padx=12, pady=8)

        cols = ("Notification ID", "Email", "Product", "Target ₹", "Current ₹", "Status", "Date")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=20)
        for c, w in zip(cols, [110, 180, 200, 90, 100, 90, 160]):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=20, pady=16)

    def on_show(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        u = self.app.current_user
        if not u:
            return
        rows = get_notifications(u["email"])
        for r in rows:
            self.tree.insert("", "end", values=(
                r["notif_id"], r["user_email"], r["product_name"],
                f"₹{r['target_price']:,.0f}", f"₹{r['current_price']:,.0f}",
                r["status"], r["sent_at"]
            ))


# ─────────────────────────────────────────────────────────────────────────────
#  ABOUT
# ─────────────────────────────────────────────────────────────────────────────
class AboutFrame(tk.Frame):
    def __init__(self, parent, app: BudgetBasketApp):
        super().__init__(parent, bg=C_BG)
        self.app = app
        self._build()

    def _build(self):
        header = tk.Frame(self, bg="#7b1fa2", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="ℹ About Budget Basket", font=FONT_HEAD,
                 fg=C_WHITE, bg="#7b1fa2").pack(side="left", padx=20, pady=10)
        _btn(header, "← Home", lambda: self.app.show_frame("Home"),
             bg="#6a1b9a", w=8).pack(side="right", padx=12, pady=8)

        content = tk.Frame(self, bg=C_WHITE, padx=40, pady=30)
        content.pack(expand=True, fill="both", padx=60, pady=30)

        tk.Label(content, text="Budget Basket", font=("Segoe UI", 26, "bold"),
                 fg=C_PRIMARY, bg=C_WHITE).pack(anchor="w")
        tk.Label(content, text="Version 1.0  |  B.Tech Final Year Project  |  Parul University  2024",
                 font=FONT_SMALL, fg=C_MUTED, bg=C_WHITE).pack(anchor="w", pady=(4, 16))

        desc = (
            "Budget Basket is an AI-powered desktop application designed to help online shoppers "
            "compare product prices across multiple e-commerce platforms — Flipkart, Amazon, and Croma — "
            "in real time.\n\n"
            "The application allows users to define a budget, track specific products, and receive "
            "automatic email alerts when the price drops to or below their target. "
            "A rich inventory dashboard lets administrators manage products, view historical price "
            "trends, and monitor notification logs.\n\n"
            "Built with Python (Tkinter, BeautifulSoup4, Selenium, SQLite), "
            "the project bridges the gap between scattered online prices and the cost-conscious consumer."
        )
        tk.Label(content, text=desc, font=FONT_BODY, fg=C_TEXT, bg=C_WHITE,
                 wraplength=700, justify="left").pack(anchor="w")

        tk.Label(content, text="\nDevelopers", font=FONT_HEAD, fg=C_TEXT, bg=C_WHITE).pack(anchor="w")
        for name, roll in [
            ("M. Harshavardhan", "210304124095"),
            ("M. Sireesha",      "210304124029"),
            ("M. Hemanth",       "210304124023"),
            ("M. Thirupathi",    "210304124052"),
        ]:
            tk.Label(content, text=f"  •  {name}  —  {roll}", font=FONT_BODY,
                     fg=C_MUTED, bg=C_WHITE).pack(anchor="w")

        tk.Label(content, text="\nGuide: Prof. Patel Tanvi Bhargav  |  CSE Dept., PIET",
                 font=FONT_BODY, fg=C_INFO, bg=C_WHITE).pack(anchor="w", pady=(8, 0))
