# AI Projects and Services Freelancing Platform

A Flask web application with a SQL Server database.

A simple platform that connects **clients** who need AI work with
**freelancers** who offer AI skills and services.

- Clients post AI projects (Machine Learning, Deep Learning, Natural Language Processing, Computer Vision, Generative AI, Data Analytics) and list their requirements.
- Freelancers create a profile, list their AI skills and services, and submit proposals for projects.
- Clients review proposals, assign a freelancer, track the project, record payments, and leave reviews.
- Managers can see reports: projects by status/category, revenue by category, top freelancers, and project payment summaries.

Amounts are in LKR (Sri Lankan Rupees).

## Host it (share it with the team)

The app is ready to deploy on Render's free plan. It needs no SQL Server
online: without one it falls back to the built-in SQLite demo database,
which is created and seeded automatically on first start.

1. Push this folder to a **public** GitHub repository. The brief needs a
   public repo link in the report anyway, so this does two jobs at once.
   Do not commit `freelancing.db`, `venv/`, or `__pycache__/` (they are
   already in `.gitignore` if present; otherwise delete them first).
2. Go to [Render](https://render.com), sign up or log in, then
   **New +** -> **Web Service** -> connect the GitHub repository.
   Render reads `render.yaml` in this folder and fills in everything:
   Python, `pip install -r requirements.txt`, and
   `gunicorn app:app --bind 0.0.0.0:$PORT`. Leave the plan on **Free**.
3. Click **Create Web Service** and wait a few minutes for the first
   deploy. Your link looks like
   `https://ai-freelancing-platform.onrender.com`. Share that link.
4. Log in on the live site with the demo accounts:
   Client `demo.client@example.com`, Freelancer
   `demo.freelancer@example.com`, Admin `demo.admin@example.com`,
   all with password `demo1234`.

Two things to know about the free plan: the site sleeps after about 15
minutes with no visitors, so the first visit after a while takes around
a minute to wake up; and the demo database lives on the server's
temporary disk, so anything the team adds (a new project, a proposal)
disappears if Render restarts or redeploys the service. That is fine
for sharing and demoing. For the marked submission, the real database
is still the SQL Server script in `database/`.

## Other free hosts

Free plans change often, so check the current limits on the host's own
pricing page before you commit. For this Flask app, the realistic
alternatives are:

- **PythonAnywhere (free Beginner account)** — made for Flask, and the
  best alternative here. One web app at
  `https://<your-username>.pythonanywhere.com`, and unlike Render it
  does not sleep. Setup is manual: upload this folder (or clone your
  repo), create a virtualenv, `pip install -r requirements.txt`, then
  point the web app's WSGI file at `wsgi.py` in this folder (the file
  itself explains the steps) and reload. Limits: small disk and CPU
  allowance, and one web app only.
- **Replit** — import the GitHub repo and it runs with almost no setup,
  and the link is easy to share. But like Render it sleeps when nobody
  visits, and the free tier is limited.
- **Railway** — very good platform, and the easiest deploy of the lot
  after Render: connect the GitHub repo and it auto-detects the Python
  app (this folder has a `railway.json` that pins the start command to
  `gunicorn app:app --bind 0.0.0.0:$PORT`). It does **not** sleep, and
  the link is a clean `*.up.railway.app` address. The catch: Railway
  has no proper free plan any more. New accounts get a one-off $5
  trial credit, and when that runs out the service stops until you pay
  (the Hobby plan is $5 a month). For a one-week coursework demo the
  $5 credit is plenty, but it is not a permanent free host the way
  Render and PythonAnywhere are.
- **Fly.io** — a real free usage allowance that can run this app in a
  small container without sleeping, but it needs a Dockerfile and the
  `flyctl` command-line tool, so it is more setup than the two above.
- **Cloud Run (Google)** — generous free tier and no sleeping problem,
  but also needs a Docker container and a Google Cloud account, so it
  is the most technical option here.
- **Sharing from your own laptop (ngrok / Cloudflare Tunnel)** — not
  hosting at all, but the fastest way to show the group tonight: run
  the app on your laptop and share a temporary public link. It dies
  when your laptop sleeps or closes.

Not suitable: GitHub Pages and Netlify (static sites only, they cannot
run a Flask app), and Heroku (no free plan any more).

To run it on your own computer instead, see "Run it locally" below.

To run it on your own computer instead, see "Run it locally" below.

## Design

**Version 7 (9 Dec 2026): tighter, fuller, with a workspace.** One compact
header row (logo, Home / Projects / Freelancers / Reports / Dashboard when
logged in, search icon, theme toggle, Post a Project), no tagline row, no
header search box. The hero search stays. Home adds Featured Projects (3
real projects with illustrated thumbs), a dark ink stats band (12 projects,
10 freelancers, 14 proposals, Rs. 655,000.00 paid), and illustrated thumbs
on all 8 service tiles and on project cards, all original geometric inline
SVG in blue, ink and paper tones only. All money uses one Jinja filter,
`lkr`, so every amount reads like Rs. 97,500.00, and every status is a
coloured pill (Paid green, Pending amber, Open blue, In Progress amber,
Completed green, Rejected red, Accepted green). New `/dashboard` route
(login required): "Welcome back, {first name}." with your own projects or
proposals, assignments, paid total and average rating, plus recent projects
or proposals and recent payments, all from the real database; empty lists
say "Nothing here yet." instead of crashing. Log in now lands on the
dashboard. The login page has the two demo accounts in a side panel with
"Use this demo" buttons that fill the form, and the register page has a
matching side panel. Section spacing is tighter throughout. Kept: blue
`#2F6BFF`, serif headings, no em dashes, no Space Grotesk, no gradients,
no fake testimonials, no emojis, slow 0.45s hover, dark mode toggle, mobile
stacking and sticky mobile CTA, and the 10-second hero video exactly as
supplied. See `DESIGN-NOTES.md` for the full write-up of what was borrowed and what
is new. Headings are serif (Georgia / Times New Roman, system fonts
only, no Google Fonts, no CDN, works offline), body copy is system
sans. Warm paper `#F8F4EB` page, white cards, ink `#161513` text, and
ONE loud accent, blue `#2F6BFF`. The hero is a feature spread: the
headline runs full width at the top, then a text column and a framed
panel with Shiran's own 10-second video and a printed caption. Home
sections are numbered 01 to 05 with serif numbers and hairline rules.
Service tiles are white with a thin blue ring icon. The proof band is
a single ink-black panel. Dark mode still works with the sliding
toggle. No em dashes, no Space Grotesk, no gradients, no fake
testimonials, no emojis.

The UI follows the rule Shiran taught Muse from human-made designs:
**two quiet colours, one loud colour with a job.** It went through
four versions. The first was calm cream and cornflower blue in a
narrow column, too empty on the sides. The second was full-width
and energetic, but with scarlet red, electric lime, floating circles
and a dark hero, Shiran said the circles looked like a child had
drawn them in MS Paint, and the red felt too bold, not calming, and
like generic AI design. The third was calm and editorial in the
BOROUGH palette (soft sand, mocha olive green, watermelon pink),
an improvement, but Shiran did not like the olive colour, and the
design had no graphics at all. So on 7 Dec 2026 it was redesigned
again, in simple colours, with graphics:

- Full width, kept: header, hero and main content use max-width
  1440px with 40px side padding (20px on mobile). The hero is
  full-bleed, edge to edge, no large empty margins on the sides,
  and no narrow 1080px centred column.
- Simple palette only: White `#FFFFFF` for cards and the page,
  Ink Black `#111111` for headings and text, Light Grey `#F4F6F8`
  for soft sections, and ONE accent, Electric Blue `#2F6BFF`
  (from the Volta palette) for primary buttons, links, prices and
  active states. No olive, no sand, no pink, no red, no lime.
  Clean sans-serif everywhere, the serif editorial look is gone.
- Graphics: the home hero has a large inline SVG illustration,
  drawn in the simple palette, a freelancer at a laptop (waving,
  with a blinking laptop screen and typing dots) and a client
  holding a phone, with chat bubbles and a floating "Chatbot
  project, Hired" card between them. Small line icons (briefcase,
  people, building, chat, payment) sit on the stat cards and on
  project/freelancer cards, and a "How it works" strip explains
  the flow in three steps. All graphics are inline SVG/CSS,
  no external images, no videos, no copyrighted images.
- Animations: the freelancer bobs and waves, chat bubbles pop,
  typing dots blink, the laptop screen blinks, and the hired
  card floats up and down (CSS keyframes). On scroll, cards
  fade/slide up (IntersectionObserver, class `reveal` /
  `visible`), the home stats count up when they come into view,
  and the hero illustration moves gently on scroll and mouse
  move (small parallax in `base.html`). Hover: cards lift 4px
  with a blue top border, buttons darken. Content stays visible
  if JavaScript is off, and reduced-motion preferences turn the
  animations off.
- Corners stay mostly sharp (6px), no big pills or circles for
  UI elements; the illustrated characters themselves are drawn
  naturally.
- Polish, 7 Dec 2026: the blue highlights were made much more
  subtle, category tags and Open status are now a very light
  low-opacity blue (rgba(47,107,255,0.07)) with darker blue text
  (#1E4FD8 / #1F54D6), and the tag is a small inline label, not a
  full-width bar. Prices use the darker blue too; main buttons
  stay Electric Blue #2F6BFF. The hero characters were redrawn
  more human-like (Undraw/Humaaans style): realistic heads with
  distinct hair, eyebrows, nose and smile, skin-tone faces and
  hands (#F2C9A0), proper shoulders, elbows, hands with fingers,
  knees, trousers and shoes, with the same gentle fluid animations.
- Hero redraw, 7 Dec 2026, from Shiran's reference illustration:
  the two characters were redrawn in the detailed cartoon style of
  that image, expressive faces with big eyes, eyebrows, noses and
  open smiles, spiky dark hair, warm skin with shading and blush,
  the freelancer in a blue sweater with a white collar seated in
  an office chair with a headrest, waving with an open hand, the
  client standing in a dark jacket with white panels over a dark
  teal shirt and jeans, holding a smartphone. Same composition:
  freelancer left, client right, laptop and desk at the bottom
  centre, blue "I can build it!" bubble top-left, white "Hi! I
  need a chatbot for my online store." bubble top-right with its
  first line on a subtle light-blue highlight, and the floating
  white "Chatbot project, Hired, Rs. 120,000" card in the
  centre-bottom. Shading is limited to a few tones (darker blue
  on the sweater, dark grey on the jacket, teal shirt), no
  rainbow. Fluid animations are unchanged.

Layout ideas are borrowed from Fiverr and Upwork (layout only, no
copied text or logos): a sticky top nav with logo, links, search box
and a Post a Project button; a home hero with a big headline, a
search box and category links for the 6 AI categories; project cards
(title, category tag, budget, status badge, client, deadline) and
freelancer profile cards (square monogram, name, specialisation,
star rating, hourly rate); and clean stat cards on the home page
and Reports.

## Folder structure

```
ai-freelancing-platform/
├── app.py                  # Flask web app - all routes, in plain Python
├── config.py               # SQL Server + SQLite settings (change SERVER here)
├── seed_data.py            # Same sample data as the SQL script, for SQLite
├── requirements.txt        # Flask only (pyodbc is optional - see below)
├── .gitignore
├── database/
│   └── AI_Freelancing_Platform.sql   # THE database - T-SQL for SQL Server / SSMS
├── templates/              # HTML pages (base, home, projects, freelancers, login, register, ...)
└── static/
    ├── style.css           # Simple CSS, no framework
    ├── hero.jpg            # Poster image for the hero video
    └── hero.mp4            # Hero video (autoplay, muted, loops)
```

## 1. Run the database in SSMS (the real database)

This is the database the markers will check. Do this first.

1. Open **SQL Server Management Studio (SSMS)**.
2. Open `database/AI_Freelancing_Platform.sql`.
3. Press **Execute (F5)** and run the whole script in order.
4. Check the messages: you should see 10 clients, 10 freelancers, 12 skills, 10 services, 12 projects, 14 proposals, 10 assignments, 12 payments, 12 reviews, and 2 AppUser accounts.
5. At the end of the script there are test queries, they show the views, functions and stored procedures working.

What the script contains (for the report, Section 3):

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

## Login and sign-up

The platform has a simple login / sign-up system, added 7 Dec 2026.

- **New table: `AppUser`**, the 13th table (12 original + `AppUser`). It has `UserID`, `Email` (unique), `PasswordHash`, `Role` (`Client` or `Freelancer`), `ClientID` (FK to Client, only for clients), `FreelancerID` (FK to Freelancer, only for freelancers), and `CreatedAt`. A CHECK constraint makes sure a Client account links to a Client row and a Freelancer account links to a Freelancer row, never both.
- **Passwords are hashed, never stored in plain text.** The app uses Werkzeug's `generate_password_hash` / `check_password_hash` (Werkzeug ships with Flask, so no new package is needed). The demo accounts in the SQL script store the same hashes, so they log in with the same passwords.
- **How it works:** `POST /register` creates the matching Client or Freelancer row first, then the `AppUser` row linked to it, and logs the new user in straight away. `POST /login` looks up the email, checks the password hash, and stores `user_id`, `email`, `role` and `name` in the Flask session, then sends the user to `/dashboard`. `/logout` clears the session. The header shows the logged-in name and role, with a Logout link; otherwise it shows Login and Sign up.
- **Demo accounts** (password for both is `demo1234`):
  - Client: `demo.client@example.com`, linked to ClientID 1 (Lanka Tea Exports)
  - Freelancer: `demo.freelancer@example.com`, linked to FreelancerID 1 (Nimal Perera)
  These are shown on the login page, so anyone demoing the site can log in without registering.
- **What needs a login:**
  - Posting a project (`/projects/new`), must be logged in as a **Client**. The client is taken from the logged-in account, so a client cannot post as someone else.
  - Submitting a proposal (`/proposals/new`), must be logged in as a **Freelancer**. The freelancer is taken from the logged-in account.
  - Everything else (browsing projects and freelancers, assign, payments, reviews, reports) stays open, so the demo still works without logging in.
- **Register rules:** choose Client or Freelancer, give your name and email, and a password of at least 6 characters. An email that already has an account is rejected with a clear message. New clients get City `Colombo` and a placeholder phone number; new freelancers get an hourly rate of Rs. 1000 and 0 years of experience, change these on the freelancer/client pages later if needed.

## 2. Run the Flask web app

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

## 3. How to demo each feature for the video (15 minutes)

Record your screen and your face, and click through in this order:

1. **Home**, show the dashboard counts (12 projects, 10 freelancers, paid revenue).
2. **Projects**, filter by Category = `Computer Vision`, then search for `chatbot`. Open Project 1, *Chatbot for online store using NLP*, show requirements, proposals, assignment, payments and reviews.
3. **Log in and Post a Project**, log in first as the demo client (`demo.client@example.com` / `demo1234`), then fill in the Post a Project form and submit; show the new project in the list. Your name appears in the header while you are logged in.
4. **Freelancers**, filter by skill `NLP`, open Nimal Perera, show skills, services, assignments and reviews.
5. **Submit a Proposal**, log out, log in as the demo freelancer (`demo.freelancer@example.com` / `demo1234`), then use *Proposals → Submit a proposal* from a project page. If you try it while logged out, the site sends you to the login page first.
6. **Assign**, assign an Accepted proposal; show the project status change to `Assigned` (Trigger 1).
7. **Payments**, record a Paid payment; show the assignment Amount Paid go up (Trigger 2).
8. **Reviews**, add a 5-star review.
9. **Reports**, show projects by status, revenue by category, top freelancers, and the payment summary (the views).
10. **In SSMS**, run the test queries at the end of the `.sql` file to show the triggers, functions, views and procedures working.

## Production checklist, applied 8 Dec 2026 (video version only)

From Shiran's "production-ready" and "looks vibecoded" videos. Applied to this video version:

- **Custom 404 page**, Flask `errorhandler(404)` + `templates/404.html`, with a link back home.
- **Meta title + description per page**, every template sets its own title and description; `base.html` adds Open Graph tags (`og:title`, `og:description`, `og:type`, `og:image` = the hero poster).
- **Favicon**, `static/favicon.svg`, a blue `#2F6BFF` rounded square with white "AI", linked in `base.html`.
- **robots.txt and sitemap.xml**, Flask routes `/robots.txt` and `/sitemap.xml` listing `/`, `/projects`, `/freelancers`, `/login`, `/register`, `/privacy`, `/terms`.
- **Alt text**, the only `<img>` in the templates (the hero poster fallback) already has a meaningful alt. All other graphics are `aria-hidden` inline SVGs.
- **Mobile**, header, hero, v5 cards and masonry stack at 1100px / 720px; tables scroll sideways on phones. A sticky mobile-only CTA bar (Post a Project + Login) appears under 720px and is hidden on desktop.
- **Loading states**, on POST forms the submit button is disabled and shows "Please wait…".
- **Form error states**, `.flash.error` is now light red (`#FDECEC`) with dark red text (`#7A1F1A`); login, register, post-project and proposal forms flash a clear error on bad input, and the main fields have `required` / `minlength`.
- **Thank-you page**, `/thank-you`, linked from the success flash after posting a project or submitting a proposal. The existing redirects are unchanged.
- **Privacy Policy and Terms**, `/privacy` and `/terms`, plainly written for a demo site (no fake company, no fake legal claims), linked in the footer.
- **Cookie banner**, small dismissible banner, remembered in `localStorage`. Text: this demo uses only a session cookie for login, no tracking cookies.
- **Contact info**, footer now says "AI Freelancing Platform. Amounts in LKR." with the demo address `hello@ai-freelancing.demo`. No real phone number or address.
- **Compressed images**, `hero.jpg` was already 1200px wide; re-encoded at JPEG quality 80, from 436K to about 104K. `hero.mp4` is kept as it is (4.9 MB, already compressed).
- **Colour contrast**, white-on-dark headings were fixed earlier; this time the lighter service tiles were darkened so white text passes 4.5:1 (Analytics `#A83F12`, Text `#2F5D85`, Voice `#7E3460`). Blue-on-white text (`#1F54D6` / `#1E4FD8`) is about 6:1.
- **Broken links**, every `url_for` in the templates was checked against the routes in `app.py`; no dead links found.
- **One clear CTA**, "+ Post a Project" stays the primary CTA; no competing loud buttons were added.

Deliberately skipped, and why:

- **Analytics**, no Google Analytics or tracking ID. A demo site should not track visitors.
- **Force HTTPS in the app**, not added, because it would break local testing at `http://127.0.0.1:5000`. HTTPS is a deployment setting, not an app setting.
- **Real contact details**, no real phone number or address; only the clearly-marked demo email above.
- **Removing the 3 feature cards, checkmark bullets, inline SVG icons, hover animations, masonry grid or soft corners**, not done. Shiran explicitly asked for those, and the "looks vibecoded" list is a warning about generic AI sites, not a task list for this demo site.
- **Fake testimonials, emojis, harsh gradients, "it's not x, it's y" copy**, not added.
- **Spam protection / CAPTCHA**, not added, so it cannot break registration or login.

## Note on AI use, read this before submitting

This project was built with **Assisted** AI help (planning, structure, code review and debugging support, uses A1-A6, A8, A9 in the brief).

- Declare the AI use in your report and include the signed Generative AI Declaration as an appendix.
- **Every group member must read, run and understand the code** before submitting. Be able to explain, in your own words, how a route works, what a trigger does, and why a table has a particular foreign key. Do not submit code you cannot explain.
- Test everything yourself: run the SQL script in SSMS, run the Flask app, and click every form before you record the video.
