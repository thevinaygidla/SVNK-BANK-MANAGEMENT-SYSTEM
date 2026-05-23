# SVNK Bank — Online Banking Management System

A full-featured online banking web application built with Django. SVNK Bank enables users to create accounts, log in securely, deposit/withdraw funds, view transaction statements, and contact support — all through a modern, premium interface.

---

## Features

- **User Registration & Authentication** — Secure sign-up with email verification, login, and logout
- **Banking Operations** — Deposit and withdraw money with real-time balance updates
- **Transaction History** — Filterable statement view with month/year/date-range filters and CSV export
- **Contact & Support** — Built-in contact form with database storage
- **Email Notifications** — Automated welcome emails on account creation
- **Premium UI/UX** — Modern card-based design with animations, glass-morphism header, and responsive layout
- **Admin Panel** — Django admin interface for managing users, contacts, and transactions

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.2, Python 3.x |
| Database | SQLite (development) |
| Frontend | HTML5, CSS3 (vanilla, no frameworks) |
| Fonts | Plus Jakarta Sans, Inter (Google Fonts) |
| Email | SMTP (Gmail) |
| Auth | Django built-in authentication |

---

## Project Structure

```
BANK_MANAGEMENT_PROJECT/
├── .env                         # Environment variables (email credentials)
├── manage.py                    # Django management script
├── db.sqlite3                   # SQLite database (pre-populated)
├── static/
│   └── images/                  # Logo, hero illustration
├── templates/
│   ├── base.html                # Base layout (header, hero, design system)
│   └── email/
│       ├── welcome_email.html   # HTML email template
│       └── welcome_email.txt    # Plain-text email template
├── BANK_MANAGEMENT_PROJECT/     # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── views.py                 # Home page view
└── WELCOME_PAGE/                # Main app
    ├── admin.py
    ├── forms.py                 # Deposit, Withdraw, StatementFilter forms
    ├── models.py                # Contact, UserProfile, Transaction models
    ├── urls.py                  # All app URL routes
    ├── views.py                 # All business logic views
    └── templates/
        ├── login.html
        ├── register.html
        ├── welcome.html         # Dashboard
        ├── deposit.html
        ├── withdraw.html
        ├── statement.html
        ├── success.html
        └── contactus.html
```

---

## Setup Instructions

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git (optional)

### Step 1 — Clone or Navigate to the Project

```bash
cd "Bank Management system/CODE/BANK_MANAGEMENT_PROJECT"
```

### Step 2 — Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### Step 3 — Install Dependencies

```bash
pip install django python-decouple
```

> **Note:** `python-decouple` is required for loading the `.env` file. If you encounter issues with email, you can comment out the decouple lines in `settings.py` and hardcode the values temporarily.

### Step 4 — Configure Environment Variables

The `.env` file is already provided with pre-filled credentials. If you want to use your own Gmail SMTP:

Edit `.env`:

```env
EMAIL_HOST_USER="your-email@gmail.com"
EMAIL_HOST_PASSWORD="your-app-password"
DEFAULT_FROM_EMAIL="SVNK Bank <your-email@gmail.com>"
```

> **Gmail App Password:** You need to generate a 16-digit app password from your Google Account settings (Security > 2-Step Verification > App Passwords). Your regular Gmail password will NOT work.

### Step 5 — Run Database Migrations

```bash
python manage.py migrate
```

This creates all required tables (`UserProfile`, `Transaction`, `Contact`, etc.) in the SQLite database.

### Step 6 — Create a Superuser (for Admin Panel)

```bash
python manage.py createsuperuser
```

Follow the prompts to set an email and password.

### Step 7 — Verify Static Files

Static files (images) are already in place. If they don't load, collect them:

```bash
python manage.py collectstatic
```

---

## Running the Application

```bash
python manage.py runserver
```

Open your browser and go to:

- **Home page:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Admin panel:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- **Login:** [http://127.0.0.1:8000/Mylogin/](http://127.0.0.1:8000/Mylogin/)
- **Register:** [http://127.0.0.1:8000/register/](http://127.0.0.1:8000/register/)
- **Contact:** [http://127.0.0.1:8000/contactus/](http://127.0.0.1:8000/contactus/)

---

## Usage Guide

### 1. Home Page
The landing page features the SVNK Bank branding with a hero section. Click **Open an Account** to register or **Sign In** to log in.

### 2. Registration
Fill in your personal details (name, email, account type, gender, DOB, password, address, phone). A 12-digit account number is auto-generated. A welcome email is sent upon successful registration.

### 3. Login
Sign in using your registered email and password.

### 4. Dashboard
After login, you see:
- **Account Card** — Displays your name, avatar initial, available balance, and account status
- **Quick Actions** — Deposit, Withdraw, Statement buttons with icons
- **Info Cards** — Member since date and account number

### 5. Deposit
Enter an amount and optional description. Funds are credited instantly and the balance updates in real time.

### 6. Withdraw
Enter an amount and optional description. The system checks for sufficient balance before processing. Uses `select_for_update` to prevent race conditions.

### 7. Transaction Statement
View your transaction history with filters:
- **Period** (Month, Year, Date Range, All)
- **Month / Year** selectors
- **From / To** date pickers
- **Download CSV** — Exports filtered results
The table shows date, type (with colored badges), amount (+/-), balance after, and description.

### 8. Contact Us
Fill in the contact form. Submissions are stored in the database and viewable in the admin panel.

### 9. Admin Panel
Access `/admin/` to manage:
- **Contacts** — View and resolve contact submissions
- **UserProfiles** — View/edit user account details and balances
- **Transactions** — View all deposits and withdrawals

---

## What Problem This Solves

### Problem
Traditional banking requires visiting a physical branch or using complex banking portals. Small businesses, educational projects, and individuals often need a simple, clean, and functional banking interface to:
- Manage user accounts and balances
- Perform basic deposit/withdraw operations
- Track financial transactions
- Communicate with support

### Solution
SVNK Bank provides a **complete, ready-to-use online banking system** that:

1. **Eliminates Paperwork** — Digital registration, account creation, and transaction logging
2. **Provides Real-Time Balance Tracking** — Every deposit and withdrawal reflects immediately
3. **Ensures Data Integrity** — Uses atomic transactions and row-level locks to prevent race conditions during withdrawals
4. **Offers Full Audit Trail** — Every transaction is recorded with timestamps, amounts, and running balances
5. **Delivers Modern UX** — Premium card-based UI with animations, responsive design, and intuitive navigation
6. **Enables Communication** — Built-in contact form for user support inquiries
7. **Automates Notifications** — Welcome emails sent automatically on registration

### Ideal Use Cases
- **Educational projects** — Learn Django by examining a real, functional banking system
- **Small business tooling** — Internal account management for micro-transactions
- **Banking UI prototyping** — Production-ready frontend for banking concepts
- **Hackathon / MVP** — Quickly deployable banking demo

---

## Email Configuration (Details)

The app uses Gmail SMTP for sending welcome emails. The pre-configured `.env` includes:

```
EMAIL_HOST_USER="hietechsolutions@gmail.com"
EMAIL_HOST_PASSWORD="sbzyuldrzlbjquls"
```

To use your own Gmail account:
1. Enable **2-Step Verification** on your Google Account
2. Generate an **App Password** at https://myaccount.google.com/apppasswords
3. Update `.env` with your email and the app password
4. Restart the server

If you don't need email functionality, the app will still work — it catches and logs email errors gracefully.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'decouple'` | Run `pip install python-decouple` |
| Email not sending | Check `.env` credentials; use a Gmail App Password, not your regular password |
| Images not loading | Run `python manage.py collectstatic` |
| Login fails | Ensure you registered first; check admin panel for user existence |
| Database errors | Run `python manage.py migrate` to create/update tables |
| Port 8000 in use | Run `python manage.py runserver 0.0.0.0:8001` for a different port |

---

## License

This project is for educational and demonstration purposes.
