# Currency Price Notification Bot

![Python](https://img.shields.io/badge/Python-3-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Database](https://img.shields.io/badge/Database-SQL_Server-red)
![Version](https://img.shields.io/badge/Version-0.1.0-orange)

## Overview

A Python desktop application for monitoring currency,
gold, coin and Forex prices, sending scheduled
notifications through Bale Messenger, and storing
historical prices in Microsoft SQL Server.

## Features

- 21 selectable financial market items
- Currency, gold and coin price monitoring
- Forex cross rates
- Automatic scheduled Bale notifications
- TGJU market data extraction
- Alternative exchange rate API
- SQL Server integration
- Windows and SQL authentication
- Database table creation
- Manual historical price storage
- Persian graphical interface

## Requirements

- Windows
- Python 3 with Tkinter
- Git
- Internet connection
- Bale Bot Token and Chat ID
- SQL Server (optional)
- ODBC Driver 17 for SQL Server (for database features)

## Installation

```bash
git clone https://github.com/kordi64kordi64-pixel/Currency-Price-Notification-Bot.git
cd Currency-Price-Notification-Bot
python -m pip install -r requirements.txt
```

## Run

```bash
python currency_bot.py
```

## Bot Configuration

1. Create a bot in Bale Messenger.
2. Obtain your bot token.
3. Obtain the destination Chat ID.
4. Enter the token and Chat ID in the application.
5. Set the notification interval in minutes.
6. Select the desired market items.
7. Test message delivery.
8. Click Start.

Keep the application running for scheduled notifications.

## SQL Server Configuration

1. Install Microsoft SQL Server.
2. Install ODBC Driver 17 for SQL Server.
3. Create a database named CurrencyDB.
4. Open the database tab.
5. Enter the server and database names.
6. Select the authentication method.
7. Connect to SQL Server.
8. Create or select a compatible table.
9. Click Fetch and Save.

Database storage is currently manual.

---

# راهنمای فارسی

## معرفی برنامه

ربات جامع دریافت نرخ ارز، طلا، سکه و نرخ برابری
ارزها با قابلیت ارسال خودکار به پیام‌رسان بله
و ذخیره اطلاعات در SQL Server.

## امکانات

- دریافت قیمت دلار، یورو، پوند و سایر ارزها
- دریافت قیمت طلا و سکه
- دریافت قیمت جهانی طلا و نقره
- دریافت نرخ برابری ارزها
- ارسال زمان‌بندی‌شده به پیام‌رسان بله
- انتخاب ۲۱ آیتم مالی
- اتصال به SQL Server
- ساخت جدول و ذخیره تاریخچه قیمت‌ها
- رابط گرافیکی فارسی

## نصب و راه‌اندازی

ابتدا پایتون را نصب کنید:

https://www.python.org/downloads/

سپس دستورات زیر را اجرا کنید:

```bash
git clone https://github.com/kordi64kordi64-pixel/Currency-Price-Notification-Bot.git
cd Currency-Price-Notification-Bot
python -m pip install -r requirements.txt
python currency_bot.py
```

## تنظیم ربات بله

1. در پیام‌رسان بله یک ربات بسازید.
2. توکن ربات را دریافت کنید.
3. شناسه چت مقصد را مشخص کنید.
4. توکن و شناسه چت را در برنامه وارد کنید.
5. فاصله زمانی ارسال را تعیین کنید.
6. ارزها و قیمت‌های موردنظر را انتخاب کنید.
7. ارسال آزمایشی را انجام دهید.
8. روی دکمه شروع کلیک کنید.

برای ارسال خودکار، برنامه باید باز بماند.

## تنظیم دیتابیس

برای استفاده از امکانات دیتابیس باید SQL Server
و ODBC Driver 17 نصب شده باشد.

یک دیتابیس با نام CurrencyDB ایجاد کنید.
در تب دیتابیس اطلاعات اتصال را وارد کنید.
پس از اتصال، جدول جدید بسازید یا یک جدول سازگار
را انتخاب کنید و روی دریافت و ذخیره کلیک کنید.

## منابع اطلاعات

- https://www.tgju.org
- https://www.exchangerate-api.com
- https://bale.ai

## Security and Limitations

- Never publish your bot token or database password.
- Credentials are entered at runtime.
- Market data extraction may fail if websites change.
- Database table names require additional validation.
- Database storage is manual.
- This software is experimental.
- Market prices are not guaranteed to be accurate.

## Author

GitHub: kordi64kordi64-pixel

## Contributions

Issues, suggestions and pull requests are welcome.
