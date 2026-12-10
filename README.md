# Nexora

A Flask web application with a SQL Server database.

A simple platform that connects **clients** who need AI work with
**freelancers** who offer AI skills and services.

- Clients post AI projects (Machine Learning, Deep Learning, Natural Language Processing, Computer Vision, Generative AI, Data Analytics) and list their requirements.
- Freelancers create a profile, list their AI skills and services, and submit proposals for projects.
- Clients review proposals, assign a freelancer, track the project, record payments, and leave reviews.
- Admins can see reports: projects by status/category, revenue by category, top freelancers, and project payment summaries. Clients see only their own payments, and freelancers see only their own earnings.

Amounts are in LKR (Sri Lankan Rupees).

## Folder structure

```
├── app.py                  # Flask web app - all routes
├── config.py               # SQL Server + SQLite settings
├── seed_data.py            # Same sample data as the SQL script, for SQLite
├── requirements.txt        # Flask, gunicorn (pyodbc is optional)
├── railway.json            # Railway deploy settings
├── render.yaml             # Render deploy settings
├── Procfile
├── wsgi.py
├── .gitignore
├── database/
│   └── AI_Freelancing_Platform.sql   # THE database - T-SQL for SQL Server / SSMS
├── templates/              # HTML pages
└── static/
    ├── style.css
    ├── hero.jpg            # Poster image for the hero video
    └── hero.mp4            # Hero video (autoplay, muted, loops)
```

## 1. Run the database in SSMS (the real database)

1. Open SQL Server Management Studio (SSMS).
2. Open `database/AI_Freelancing_Platform.sql`.
3. Press Execute (F5) and run the whole script in order.
4. Check the row counts: 10 clients, 10 freelancers, 12 skills, 10 services, 12 projects, 14 proposals, 10 assignments, 12 payments, 12 reviews, 26 freelancer skills, 15 freelancer services, 24 project requirements, and 11 AppUser accounts.
5. At the end of the script there are test queries that show the views, functions and stored procedures working.

What the script contains:

- **2 Triggers**
  - `trg_Assignment_Insert_UpdateProjectStatus`, after an Assignment is inserted, the Project Status becomes `Assigned`.
  - `trg_Payment_Insert_UpdateAmountPaid`, after a Paid Payment is inserted, the Assignment `AmountPaid` total goes up.
- **2 User-Defined Functions**
  - `fn_CalculateProjectFee(@ProjectID)`, Budget + 10% platform fee.
  - `fn_GetFreelancerAverageRating(@FreelancerID)`, average Client rating for a freelancer.
- **3 Views**
  - `vw_FreelancerProjectSummary`, `vw_ClientProjectSummary`, `vw_ProjectPaymentSummary`
- **3 Stored Procedures**
  - `sp_RegisterProject`, `sp_GetFreelancersBySkill`, `sp_GeneratePaymentReport`

## 2. Login and sign-up

- **New table: `AppUser`**, the 13th table. It has `UserID`, `Email` (unique), `PasswordHash`, `Role` (`Client`, `Freelancer` or `Admin`), `ClientID` (only for clients), `FreelancerID` (only for freelancers), and `CreatedAt`. A CHECK constraint makes sure a Client account links to a Client row, a Freelancer account links to a Freelancer row, and an Admin account links to neither.
- **Passwords are hashed, never stored in plain text.** The app uses Werkzeug's `generate_password_hash` / `check_password_hash` (Werkzeug ships with Flask, so no new package is needed). The demo accounts in the SQL script store the same hashes, so they log in with the same passwords.
- **How it works:** `POST /register` creates the matching Client or Freelancer row first, then the `AppUser` row linked to it, and logs the new user in straight away. `POST /login` looks up the email, checks the password hash, and stores `user_id`, `email`, `role` and `name` in the Flask session, then sends the user to `/dashboard`. `/logout` clears the session. The header shows the logged-in name and role, with a Logout link; otherwise it shows Login and Sign up.
- **Demo accounts** (password for all three is `demo1234`):
  - Client: `demo.client@example.com`, linked to ClientID 1 (Lanka Tea Exports)
  - Freelancer: `demo.freelancer@example.com`, linked to FreelancerID 1 (Nimal Perera)
  - Admin: `demo.admin@example.com`
  These are shown on the login page, so anyone demoing the site can log in without registering.
- **What needs a login:**
  - Posting a project (`/projects/new`), must be logged in as a **Client**. The client is taken from the logged-in account, so a client cannot post as someone else.
  - Submitting a proposal (`/proposals/new`), must be logged in as a **Freelancer**. The freelancer is taken from the logged-in account.
  - Everything else (browsing projects and freelancers, assign, payments, reviews, reports) stays open, so the demo still works without logging in.
- **Register rules:** choose Client or Freelancer, give your name and email, and a password of at least 6 characters. An email that already has an account is rejected with a clear message.

## 3. Run the Flask web app

You need Python 3.10 or newer.

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate  # macOS / Linux

pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

### Which database does the app use?

- **If SQL Server is running and the database above exists**, and `pyodbc` is installed, the app connects to SQL Server with a trusted connection (no password in the code). To use this, uncomment the `pyodbc` line in `requirements.txt` and install it, then run the app.
- **Otherwise, the app automatically uses SQLite** (`freelancing.db`, created on first run from `seed_data.py`). This is only for the portable demo, it has the same tables and the same sample data, so you can demo the website on any laptop without SQL Server. The T-SQL script is still the authoritative database for marking.

If the app says "Using SQLite demo database", that is normal on a laptop without SQL Server.

To start the demo data again from scratch, delete `freelancing.db` and run `python app.py` again.

## 4. Host it

The live demo runs on Railway: connect this public repo, Railway reads `railway.json` and runs `gunicorn app:app --bind 0.0.0.0:$PORT`. It does not sleep. New Railway accounts get a one-off $5 trial credit, which is plenty for a demo.

It can also run on Render's free plan (`render.yaml` is included). The site sleeps after about 15 minutes with no visitors, so the first visit after a while takes around a minute to wake up, and the demo database lives on the server's temporary disk, so anything the team adds disappears if Render restarts or redeploys. For the marked submission, the real database is still the SQL Server script in `database/`.

## Design

Warm paper background (`#F8F4EB`), white cards, ink text (`#161513`), and one loud accent, blue `#2F6BFF`. Serif headings (Georgia / Times New Roman, system fonts only, no Google Fonts, no CDN, works offline) and system sans body copy. Numbered home sections, a dark stats band with real numbers (12 projects, 10 freelancers, 14 proposals, Rs. 655,000.00 paid), illustrated service and project thumbnails, coloured status pills, and money formatted as Rs. 97,500.00. Dark mode with a sliding toggle that remembers the choice, and a mobile layout (grids stack, tables scroll sideways, sticky Post a Project bar on phones). The hero is a magazine-style feature spread with a 10-second video in a framed panel. No em dashes, no fake testimonials, no emojis.
