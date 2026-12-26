import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, Checkbutton, BooleanVar, simpledialog
import threading
import time
import requests
import re
import json
from datetime import datetime
import pyodbc

class CurrencyBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ربات جامع نرخ ارز، طلا، سکه و برابری")
        self.root.geometry("780x800")
        self.root.resizable(False, False)

        self.running = False
        self.thread = None
        self.connection = None

        # ---------- فهرست کلیه آیتم‌ها ----------
        self.items = [
            # ارز (نام در سایت, نماد, نوع, تقسیم‌کننده)
            ("دلار",           "💵 دلار",         "toman", 10),
            ("یورو",           "💶 یورو",         "toman", 10),
            ("پوند انگلیس",    "💷 پوند",         "toman", 10),
            ("درهم امارات",    "🇦🇪 درهم",       "toman", 10),
            ("لیر ترکیه",      "🇹🇷 لیر",        "toman", 10),
            ("یوان چین",       "🇨🇳 یوان",       "toman", 10),
            ("ین ژاپن",        "🇯🇵 100 ین",    "toman", 10),
            ("دینار عراق",     "🇮🇶 دینار عراق", "toman", 10),
            ("دینار کویت",     "🇰🇼 دینار کویت", "toman", 10),
            ("دینار بحرین",    "🇧🇭 دینار بحرین","toman", 10),
            # طلا و سکه
            ("طلای 18 عیار",   "🥇 طلای 18 عیار","toman", 10),
            ("سکه امامی",      "🪙 سکه امامی",   "toman", 10),
            ("مثقال طلا",      "⚖️ مثقال طلا",   "toman", 10),
            # انس جهانی
            ("انس طلا",        "🌍 انس طلا",     "dollar", 1),
            ("انس نقره",       "🥈 انس نقره",    "dollar", 1),
            # نرخ‌های برابری (Cross Rates)
            ("EUR/USD",        "💶💵 EUR/USD",   "ratio", None),
            ("GBP/USD",        "💷💵 GBP/USD",   "ratio", None),
            ("USD/JPY",        "💵💴 USD/JPY",   "ratio", None),
            ("USD/CHF",        "💵🇨🇭 USD/CHF",   "ratio", None),
            ("USD/CAD",        "💵🇨🇦 USD/CAD",   "ratio", None),
            ("AUD/USD",        "🇦🇺💵 AUD/USD",   "ratio", None),
        ]
        self.selection_vars = {item[0]: BooleanVar(value=True) for item in self.items}

        # ---------- رابط کاربری ----------
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.create_bot_tab()
        self.create_db_tab()

    # ================== تب ربات ==================
    def create_bot_tab(self):
        bot_frame = ttk.Frame(self.notebook)
        self.notebook.add(bot_frame, text="🤖 ربات و نرخ‌ها")

        frame = ttk.LabelFrame(bot_frame, text="⚙️ تنظیمات ربات", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="🔑 توکن ربات بله:").grid(row=0, column=0, sticky="w")
        self.token_entry = ttk.Entry(frame, width=50, show="*")
        self.token_entry.grid(row=0, column=1, padx=5)

        ttk.Label(frame, text="🆔 شناسه چت:").grid(row=1, column=0, sticky="w")
        self.chatid_entry = ttk.Entry(frame, width=50)
        self.chatid_entry.grid(row=1, column=1, padx=5)

        ttk.Label(frame, text="⏱️ بازه (دقیقه):").grid(row=2, column=0, sticky="w")
        self.interval_entry = ttk.Entry(frame, width=10)
        self.interval_entry.grid(row=2, column=1, sticky="w", padx=5)
        self.interval_entry.insert(0, "60")

        btn_frame = ttk.Frame(bot_frame)
        btn_frame.pack(pady=5)
        self.start_btn = ttk.Button(btn_frame, text="▶ شروع", command=self.start_bot)
        self.start_btn.pack(side="left", padx=5)
        self.stop_btn = ttk.Button(btn_frame, text="⏹ توقف", command=self.stop_bot, state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        self.test_btn = ttk.Button(btn_frame, text="🔄 تست ارسال به بله", command=self.test_send)
        self.test_btn.pack(side="left", padx=5)

        self.status_var = tk.StringVar(value="⏸ آماده")
        ttk.Label(bot_frame, textvariable=self.status_var, font=("Tahoma", 9, "italic")).pack()

        sel_frame = ttk.LabelFrame(bot_frame, text="✅ انتخاب آیتم‌ها", padding=5)
        sel_frame.pack(fill="x", padx=10, pady=5)

        canvas = tk.Canvas(sel_frame, height=180)
        scrollbar = ttk.Scrollbar(sel_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        row, col = 0, 0
        for persian, symbol, _, _ in self.items:
            cb = Checkbutton(scrollable_frame, text=symbol, variable=self.selection_vars[persian])
            cb.grid(row=row, column=col, sticky="w", padx=5, pady=2)
            col += 1
            if col >= 4:
                col = 0
                row += 1

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        log_frame = ttk.LabelFrame(bot_frame, text="📋 گزارش", padding=5)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_area = scrolledtext.ScrolledText(log_frame, height=10, state="disabled")
        self.log_area.pack(fill="both", expand=True)

    # ================== تب دیتابیس ==================
    def create_db_tab(self):
        db_frame = ttk.Frame(self.notebook)
        self.notebook.add(db_frame, text="🗄️ دیتابیس")

        conn_frame = ttk.LabelFrame(db_frame, text="🔌 اتصال به SQL Server", padding=10)
        conn_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(conn_frame, text="Server:").grid(row=0, column=0, sticky="w")
        self.server_entry = ttk.Entry(conn_frame, width=30)
        self.server_entry.grid(row=0, column=1, padx=5)
        self.server_entry.insert(0, "localhost")

        ttk.Label(conn_frame, text="Database:").grid(row=1, column=0, sticky="w")
        self.db_entry = ttk.Entry(conn_frame, width=30)
        self.db_entry.grid(row=1, column=1, padx=5)
        self.db_entry.insert(0, "CurrencyDB")

        ttk.Label(conn_frame, text="Auth:").grid(row=2, column=0, sticky="w")
        self.auth_var = tk.StringVar(value="windows")
        ttk.Radiobutton(conn_frame, text="Windows", variable=self.auth_var, value="windows").grid(row=2, column=1, sticky="w")
        ttk.Radiobutton(conn_frame, text="SQL Server", variable=self.auth_var, value="sql").grid(row=2, column=2, sticky="w")

        ttk.Label(conn_frame, text="User:").grid(row=3, column=0, sticky="w")
        self.user_entry = ttk.Entry(conn_frame, width=30)
        self.user_entry.grid(row=3, column=1, padx=5)
        ttk.Label(conn_frame, text="Pass:").grid(row=3, column=2, sticky="w")
        self.pass_entry = ttk.Entry(conn_frame, width=30, show="*")
        self.pass_entry.grid(row=3, column=3, padx=5)

        ttk.Button(conn_frame, text="اتصال", command=self.connect_db).grid(row=4, column=1, pady=10)

        table_frame = ttk.LabelFrame(db_frame, text="📋 جداول موجود", padding=5)
        table_frame.pack(fill="x", padx=10, pady=5)
        self.table_listbox = tk.Listbox(table_frame, height=5)
        self.table_listbox.pack(side="left", fill="both", expand=True)
        ttk.Scrollbar(table_frame, orient="vertical", command=self.table_listbox.yview).pack(side="right", fill="y")
        self.table_listbox.config(yscrollcommand=ttk.Scrollbar)

        btn_frame = ttk.Frame(db_frame)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="🔄 بروزرسانی لیست", command=self.load_tables).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="➕ ایجاد جدول جدید", command=self.create_new_table).pack(side="left", padx=5)

        save_frame = ttk.LabelFrame(db_frame, text="💾 ذخیره نرخ‌ها در جدول انتخاب‌شده", padding=10)
        save_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(save_frame, text="📥 دریافت و ذخیره", command=self.fetch_and_save).pack(pady=5)

        self.db_log = scrolledtext.ScrolledText(db_frame, height=8, state="disabled")
        self.db_log.pack(fill="both", expand=True, padx=10, pady=5)

    # ================== توابع لاگ ==================
    def log(self, widget, msg):
        widget.config(state="normal")
        widget.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
        widget.see(tk.END)
        widget.config(state="disabled")
        self.root.update()

    def log_bot(self, msg): self.log(self.log_area, msg)
    def log_db(self, msg): self.log(self.db_log, msg)

    # ================== عملیات دیتابیس ==================
    def connect_db(self):
        server = self.server_entry.get()
        db = self.db_entry.get()
        auth = self.auth_var.get()
        try:
            if auth == "windows":
                conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={db};Trusted_Connection=yes;"
            else:
                user = self.user_entry.get()
                pwd = self.pass_entry.get()
                conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={db};UID={user};PWD={pwd};"
            self.connection = pyodbc.connect(conn_str)
            self.log_db("✅ اتصال موفقیت‌آمیز بود.")
            self.load_tables()
        except Exception as e:
            self.log_db(f"❌ خطا در اتصال: {e}")

    def load_tables(self):
        if not self.connection:
            self.log_db("⚠️ ابتدا به دیتابیس متصل شوید.")
            return
        try:
            cursor = self.connection.cursor()
            tables = [row.table_name for row in cursor.tables(tableType="TABLE")]
            self.table_listbox.delete(0, tk.END)
            for t in tables:
                self.table_listbox.insert(tk.END, t)
            self.log_db(f"📊 {len(tables)} جدول یافت شد.")
        except Exception as e:
            self.log_db(f"❌ خطا در بارگذاری جداول: {e}")

    def create_new_table(self):
        table_name = simpledialog.askstring("جدول جدید", "نام جدول را وارد کنید:")
        if not table_name: return
        if not self.connection:
            messagebox.showerror("خطا", "ابتدا به دیتابیس متصل شوید.")
            return
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"""
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='{table_name}' AND xtype='U')
                CREATE TABLE {table_name} (
                    ID INT IDENTITY(1,1) PRIMARY KEY,
                    RecordDate DATETIME DEFAULT GETDATE(),
                    ItemName NVARCHAR(50),
                    PriceToman NVARCHAR(50)
                )
            """)
            self.connection.commit()
            self.log_db(f"✅ جدول '{table_name}' ایجاد شد.")
            self.load_tables()
        except Exception as e:
            self.log_db(f"❌ خطا در ایجاد جدول: {e}")

    def fetch_and_save(self):
        selected_table = self.table_listbox.get(tk.ACTIVE)
        if not selected_table:
            messagebox.showerror("خطا", "لطفاً یک جدول را انتخاب کنید.")
            return
        rates = self.fetch_selected_rates()
        if not rates:
            messagebox.showerror("خطا", "نرخ‌ها دریافت نشد.")
            return
        try:
            cursor = self.connection.cursor()
            for symbol, price in rates.items():
                item_name = symbol.split(" ", 1)[1] if " " in symbol else symbol
                cursor.execute(f"INSERT INTO {selected_table} (ItemName, PriceToman) VALUES (?, ?)",
                               (item_name, price))
            self.connection.commit()
            self.log_db(f"✅ {len(rates)} ردیف در جدول '{selected_table}' ذخیره شد.")
        except Exception as e:
            self.log_db(f"❌ خطا در ذخیره: {e}")

    # ================== دریافت نرخ‌ها (نسخه نهایی) ==================
    def fetch_selected_rates(self):
        """دریافت نرخ تمام آیتم‌های تیک‌خورده"""
        try:
            url = "https://www.tgju.org"
            headers = {"User-Agent": "Mozilla/5.0"}
            resp = requests.get(url, headers=headers, timeout=15)
            html = resp.text

            rates = {}

            # ---------- بخش ۱: استخراج نرخ‌های برابری از سایت ----------
            cross_rates = {}
            cross_pattern = r'<td[^>]*>\s*([A-Z]{3}/[A-Z]{3})\s*</td>\s*<td[^>]*>\s*([\d,]+\.?\d*)\s*</td>'
            found_cross = re.findall(cross_pattern, html)
            for pair, val in found_cross:
                cross_rates[pair] = val

            if not cross_rates:
                self.log_bot("⚠️ برابری‌ها در سایت یافت نشد، از API جایگزین استفاده می‌شود.")
                try:
                    api_resp = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=10)
                    api_data = api_resp.json()
                    usd_rates = api_data["rates"]
                    for pair in ["EUR/USD", "GBP/USD", "USD/JPY", "USD/CHF", "USD/CAD", "AUD/USD"]:
                        base, target = pair.split('/')
                        if base in usd_rates and target in usd_rates:
                            cross_rates[pair] = f"{usd_rates[target] / usd_rates[base]:.4f}"
                except Exception as e:
                    self.log_bot(f"❌ API جایگزین هم پاسخ نداد: {e}")

            # ---------- بخش ۲: پردازش تک‌تک آیتم‌ها ----------
            for persian, symbol, value_type, divisor in self.items:
                if not self.selection_vars[persian].get():
                    continue

                if value_type == "dollar":
                    # الگوی اصلاح‌شده (بدون عقب‌گرد) برای انس جهانی
                    pattern = r'<td[^>]*>\s*' + re.escape(persian) + r'\s*</td>\s*<td[^>]*>\s*([\d,]+\.?\d*)\s*</td>'
                    match = re.search(pattern, html)
                    if match:
                        rates[symbol] = f"{match.group(1)} دلار"
                    else:
                        self.log_bot(f"⚠️ '{persian}' پیدا نشد.")

                elif value_type == "ratio":
                    if persian in cross_rates:
                        rates[symbol] = cross_rates[persian]
                    else:
                        self.log_bot(f"⚠️ '{persian}' پیدا نشد.")

                else:  # toman
                    pattern = r'<td[^>]*>.*?' + re.escape(persian) + r'.*?</td>\s*<td[^>]*>\s*([\d,]+)\s*</td>'
                    match = re.search(pattern, html, re.DOTALL)
                    if match:
                        price_rial = int(match.group(1).replace(",", ""))
                        price_toman = price_rial // divisor
                        rates[symbol] = f"{price_toman:,} تومان"
                    else:
                        self.log_bot(f"⚠️ '{persian}' پیدا نشد.")

            return rates if rates else None

        except Exception as e:
            self.log_bot(f"❌ خطا: {e}")
            return None

    # ================== ارسال به بله ==================
    def send_to_bale(self, token, chat_id, message):
        url = f"https://tapi.bale.ai/bot{token}/sendMessage"
        try:
            resp = requests.post(url, json={"chat_id": chat_id, "text": message}, timeout=10)
            return resp.status_code == 200
        except:
            return False

    def validate_inputs(self):
        token = self.token_entry.get().strip()
        chat_id = self.chatid_entry.get().strip()
        interval_str = self.interval_entry.get().strip()
        if not token or not chat_id:
            messagebox.showerror("خطا", "توکن و شناسه چت الزامی هستند.")
            return None
        try:
            interval_min = int(interval_str)
            if interval_min < 1: raise ValueError
        except:
            messagebox.showerror("خطا", "بازه زمانی نامعتبر.")
            return None
        return token, chat_id, interval_min * 60

    def start_bot(self):
        if self.running: return
        validated = self.validate_inputs()
        if not validated: return
        self.token, self.chat_id, self.interval_sec = validated
        self.running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_var.set("🟢 در حال اجرا...")
        self.log_bot("🚀 ربات شروع به کار کرد.")
        self.send_update(initial=True)
        self.thread = threading.Thread(target=self.background_task, daemon=True)
        self.thread.start()

    def background_task(self):
        while self.running:
            time.sleep(self.interval_sec)
            if self.running:
                self.send_update()

    def send_update(self, initial=False):
        self.log_bot("⏳ دریافت نرخ...")
        rates = self.fetch_selected_rates()
        if rates:
            lines = ["📊 *نرخ ارز (زنده)*\n"]
            for sym, val in rates.items():
                lines.append(f"{sym}: {val}")
            msg = "\n".join(lines)
            if self.send_to_bale(self.token, self.chat_id, msg):
                self.log_bot("✅ پیام ارسال شد.")
            else:
                self.log_bot("⚠️ خطا در ارسال.")
        else:
            self.log_bot("❌ نرخی دریافت نشد.")

    def stop_bot(self):
        self.running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("⏸ متوقف شده")
        self.log_bot("🛑 ربات متوقف شد.")

    def test_send(self):
        validated = self.validate_inputs()
        if not validated: return
        token, chat_id, _ = validated
        rates = self.fetch_selected_rates()
        if rates:
            lines = ["🧪 تست نرخ‌ها\n"]
            for sym, val in rates.items():
                lines.append(f"{sym}: {val}")
            msg = "\n".join(lines)
            if self.send_to_bale(token, chat_id, msg):
                self.log_bot("✅ تست موفق.")
            else:
                self.log_bot("⚠️ خطا در تست.")
        else:
            self.log_bot("❌ دریافت نرخ ناموفق.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyBotApp(root)
    root.mainloop()