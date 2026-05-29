# 🛒 Budget Basket — Smart E-Commerce Price Tracker

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

> A desktop application that compares product prices across **Flipkart**, **Amazon India**, and **Croma** in real time — and alerts you by email when your target price is reached.

---

## 📸 Screenshots

| Login | Home Dashboard | Inventory |
|-------|---------------|-----------|
| Sign in with your account | Quick-access card grid | Manage all tracked products |

| Add Product | Price Tracker | Notifications |
|-------------|--------------|---------------|
| Add product URLs & set target | Compare live prices | View alert history |

---

## ✨ Features

- 🔐 **User Authentication** — Secure sign-up / login with SHA-256 hashed passwords
- 🗂 **Inventory Management** — Add, update, delete and search products
- 🕷 **Web Scraping Engine** — Extracts live prices from Flipkart, Amazon & Croma using BeautifulSoup4
- 📊 **Price Comparison** — Side-by-side price table with best deal highlighted in green
- 🔔 **Email Alerts** — Gmail SMTP notification when current price ≤ target price
- 📈 **Price History** — SQLite-backed historical price logging per product
- 🖥 **Clean Tkinter GUI** — Responsive desktop interface, no browser needed

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| GUI | Python Tkinter |
| Web Scraping | BeautifulSoup4, Requests, Selenium |
| Database | SQLite (via `sqlite3`) |
| Notifications | Gmail SMTP (`smtplib`) |
| Testing | `unittest` / `pytest` |

---

## 📁 Project Structure

```
budget_basket/
│
├── main.py                  # Entry point
│
├── src/
│   ├── __init__.py
│   ├── app.py               # All Tkinter screens (Login, Home, Inventory …)
│   ├── scraper.py           # BeautifulSoup4 price scraper per platform
│   └── notifier.py          # Gmail SMTP alert engine
│
├── database/
│   ├── __init__.py
│   └── db_manager.py        # SQLite CRUD operations (users, products, history)
│
├── tests/
│   └── test_budget_basket.py
│
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1 — Clone the repository
```bash
git clone https://github.com/<your-username>/budget-basket.git
cd budget-basket
```

### 2 — Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** Tkinter and sqlite3 are bundled with Python — no extra install needed.

### 3 — Configure email alerts *(optional)*
Set environment variables so the notifier can send Gmail alerts:
```bash
# Linux / macOS
export BB_EMAIL="your_gmail@gmail.com"
export BB_PASS="your_gmail_app_password"

# Windows PowerShell
$env:BB_EMAIL = "your_gmail@gmail.com"
$env:BB_PASS  = "your_gmail_app_password"
```
> Generate an App Password at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).  
> Skip this step if you only want to use the price comparison features.

### 4 — Run the app
```bash
python main.py
```

### 5 — Run tests
```bash
python -m pytest tests/ -v
```

---

## 🗄 Database Schema

| Table | Key Columns |
|-------|-------------|
| `users` | user_id, username, email, password (hashed) |
| `products` | product_id, name, url, target_price, notify_email |
| `price_history` | product_id, platform, price, recorded_at |
| `notifications` | user_email, product_name, target_price, current_price |

---

## 🔭 Roadmap / Future Work

- [ ] Integrate ML-based price trend prediction (ARIMA / LSTM)
- [ ] Expand to Meesho, JioMart, Reliance Digital
- [ ] Mobile companion app (Flutter/React Native)
- [ ] Personalised recommendation engine based on user history
- [ ] International price comparison across global markets
- [ ] In-app direct purchase with integrated payment gateway

---

## 👥 Team

| Name | Roll No |
|------|---------|
| M. Harshavardhan | 210304124095 |
| M. Sireesha | 210304124029 |
| M. Hemanth | 210304124023 |
| M. Thirupathi | 210304124052 |

**Guide:** Prof. Patel Tanvi Bhargav — Assistant Professor, CSE Dept., PIET  
**Institution:** Parul University, Vadodara — Academic Year 2023–2024

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

---

*Built with ❤️ and Python*
