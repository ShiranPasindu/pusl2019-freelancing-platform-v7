
import os
import sqlite3

from flask import Flask, Response, flash, redirect, render_template, request, session, url_for

from functools import wraps

from werkzeug.security import check_password_hash, generate_password_hash

import config
from seed_data import seed_sqlite

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

def _login_user(user, name):
    session["user_id"] = user["UserID"]
    session["email"] = user["Email"]
    session["role"] = user["Role"]
    session["name"] = name
    session["client_id"] = user.get("ClientID")
    session["freelancer_id"] = user.get("FreelancerID")

def _current_user():
    if "user_id" not in session:
        return None
    return {
        "user_id": session.get("user_id"),
        "email": session.get("email"),
        "role": session.get("role"),
        "name": session.get("name"),
        "client_id": session.get("client_id"),
        "freelancer_id": session.get("freelancer_id"),
    }

@app.context_processor
def _inject_user():
    return {"current_user": _current_user()}

def _login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = _current_user()
            if user is None:
                flash("Please log in first.", "error")
                return redirect(url_for("login"))
            if role is not None and user["role"] != role:
                flash("Please log in as a %s to do that." % role.lower(), "error")
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped
    return decorator

def _lkr(value):
    try:
        return "Rs. {:,.2f}".format(float(value or 0))
    except (TypeError, ValueError):
        return "Rs. 0.00"

app.jinja_env.filters["lkr"] = _lkr

def _display_name_for(user):
    if user.get("Role") == "Admin":
        return "Admin"
    if user.get("ClientID"):
        row = fetch_one(
            "SELECT ContactName AS name FROM Client WHERE ClientID = ?",
            (user["ClientID"],))
        if row:
            return row["name"]
    if user.get("FreelancerID"):
        row = fetch_one(
            "SELECT FullName AS name FROM Freelancer WHERE FreelancerID = ?",
            (user["FreelancerID"],))
        if row:
            return row["name"]
    return user["Email"]


CATEGORIES = [
    "Machine Learning", "Deep Learning",
    "Natural Language Processing", "Computer Vision",
    "Generative AI", "Data Analytics",
]
PROJECT_STATUSES = ["Open", "Assigned", "In Progress", "Completed", "Cancelled"]
PAYMENT_METHODS = ["Bank Transfer", "Card", "Online Payment", "Cash"]

try:
    import pyodbc
except ImportError:
    pyodbc = None

_db_mode = None

def _detect_db_mode():

    global _db_mode
    if _db_mode is not None:
        return _db_mode

    if config.TRY_SQL_SERVER and pyodbc is not None:
        try:
            conn = pyodbc.connect(
                "DRIVER={%s};SERVER=%s;DATABASE=%s;"
                "Trusted_Connection=yes;Timeout=3;"
                % (config.SQL_DRIVER, config.SQL_SERVER, config.SQL_DATABASE)
            )

            conn.execute("SELECT COUNT(*) FROM Project").fetchone()
            conn.close()
            _db_mode = "sqlserver"
            print("Using SQL Server database:", config.SQL_DATABASE)
            return _db_mode
        except Exception as exc:
            print("SQL Server not available (%s) - using SQLite demo database." % exc)

    _db_mode = "sqlite"
    print("Using SQLite demo database:", config.SQLITE_DB)
    return _db_mode

def _sqlite_path():

    return os.path.join(os.path.dirname(os.path.abspath(__file__)), config.SQLITE_DB)

def _init_sqlite():

    conn = sqlite3.connect(_sqlite_path())
    try:
        seed_sqlite(conn)
    finally:
        conn.close()

def get_connection():

    if _detect_db_mode() == "sqlserver":
        return pyodbc.connect(
            "DRIVER={%s};SERVER=%s;DATABASE=%s;"
            "Trusted_Connection=yes;Timeout=3;"
            % (config.SQL_DRIVER, config.SQL_SERVER, config.SQL_DATABASE)
        )
    conn = sqlite3.connect(_sqlite_path())
    conn.row_factory = sqlite3.Row
    return conn

def fetch_all(sql, params=()):

    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    finally:
        conn.close()

def fetch_one(sql, params=()):

    rows = fetch_all(sql, params)
    return rows[0] if rows else None

def execute(sql, params=()):

    conn = get_connection()
    try:
        conn.execute(sql, params)
        conn.commit()
    finally:
        conn.close()

_detect_db_mode()
if _db_mode == "sqlite":
    _init_sqlite()

def project_fee(budget):

    return round(float(budget or 0) * 1.10, 2)

@app.route("/")
def home():

    counts = {
        "projects": fetch_one("SELECT COUNT(*) AS c FROM Project")["c"],
        "freelancers": fetch_one("SELECT COUNT(*) AS c FROM Freelancer")["c"],
        "clients": fetch_one("SELECT COUNT(*) AS c FROM Client")["c"],
        "proposals": fetch_one("SELECT COUNT(*) AS c FROM Proposal")["c"],
        "revenue": fetch_one(
            "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment WHERE PaymentStatus = 'Paid'"
        )["c"],
    }
    recent = fetch_all(
        "SELECT p.ProjectID, p.Title, p.Category, p.Status, p.Budget, p.Deadline, "
        "c.CompanyName FROM Project p "
        "JOIN Client c ON p.ClientID = c.ClientID "
        "ORDER BY p.ProjectID DESC"
    )[:5]
    featured = fetch_all(
        "SELECT FreelancerID, FullName, Specialization, Rating "
        "FROM Freelancer WHERE FreelancerID IN (1, 2, 3) "
        "ORDER BY FreelancerID"
    )
    for f in featured:
        parts = f["FullName"].split()
        f["initials"] = "".join(p[0] for p in parts[:2]).upper()
    featured_projects = fetch_all(
        "SELECT p.ProjectID, p.Title, p.Category, p.Status, p.Budget, p.Deadline, "
        "c.CompanyName FROM Project p "
        "JOIN Client c ON p.ClientID = c.ClientID "
        "ORDER BY p.ProjectID ASC LIMIT 3"
    )
    return render_template("index.html", counts=counts, recent=recent,
                           featured=featured, featured_projects=featured_projects)

@app.route("/dashboard")
@_login_required()
def dashboard():
    user = _current_user()
    first_name = (user["name"] or user["email"]).split()[0]
    client_id = user.get("client_id")
    freelancer_id = user.get("freelancer_id")
    role = user.get("role")
    my_projects = []
    my_proposals = []
    my_assignments = []
    my_payments = []
    payments_total = 0
    avg_rating = None
    platform_stats = None
    recent_projects = []
    recent_payments = []
    try:
        if role == "Admin":
            row = fetch_one("SELECT COUNT(*) AS c FROM Project")
            total_projects = row["c"] if row else 0
            row = fetch_one("SELECT COUNT(*) AS c FROM Proposal")
            total_proposals = row["c"] if row else 0
            row = fetch_one(
                "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment "
                "WHERE PaymentStatus = 'Paid'")
            total_paid = row["c"] if row else 0
            row = fetch_one("SELECT COUNT(*) AS c FROM AppUser")
            total_users = row["c"] if row else 0
            platform_stats = {
                "projects": total_projects, "proposals": total_proposals,
                "paid_total": total_paid, "users": total_users}
            recent_projects = fetch_all(
                "SELECT p.ProjectID, p.Title, p.Category, p.Status, p.Budget, p.Deadline "
                "FROM Project p ORDER BY p.ProjectID DESC LIMIT 5")
            recent_payments = fetch_all(
                "SELECT pay.*, p.Title FROM Payment pay "
                "JOIN Project p ON pay.ProjectID = p.ProjectID "
                "ORDER BY pay.PaymentID DESC LIMIT 5")
        elif role == "Client" and client_id:
            my_projects = fetch_all(
                "SELECT p.ProjectID, p.Title, p.Category, p.Status, p.Budget, p.Deadline "
                "FROM Project p WHERE p.ClientID = ? ORDER BY p.ProjectID DESC LIMIT 5",
                (client_id,))
            my_assignments = fetch_all(
                "SELECT a.*, p.Title FROM Assignment a "
                "JOIN Project p ON a.ProjectID = p.ProjectID "
                "WHERE a.ClientID = ? ORDER BY a.AssignmentID DESC LIMIT 5",
                (client_id,))
            my_payments = fetch_all(
                "SELECT pay.*, p.Title FROM Payment pay "
                "JOIN Project p ON pay.ProjectID = p.ProjectID "
                "WHERE pay.ClientID = ? ORDER BY pay.PaymentID DESC LIMIT 5",
                (client_id,))
            row = fetch_one(
                "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment "
                "WHERE ClientID = ? AND PaymentStatus = 'Paid'", (client_id,))
            payments_total = row["c"] if row else 0
        elif role == "Freelancer" and freelancer_id:
            my_proposals = fetch_all(
                "SELECT pr.*, p.Title FROM Proposal pr "
                "JOIN Project p ON pr.ProjectID = p.ProjectID "
                "WHERE pr.FreelancerID = ? ORDER BY pr.ProposalID DESC LIMIT 5",
                (freelancer_id,))
            my_assignments = fetch_all(
                "SELECT a.*, p.Title FROM Assignment a "
                "JOIN Project p ON a.ProjectID = p.ProjectID "
                "WHERE a.FreelancerID = ? ORDER BY a.AssignmentID DESC LIMIT 5",
                (freelancer_id,))
            my_payments = fetch_all(
                "SELECT pay.*, p.Title FROM Payment pay "
                "JOIN Project p ON pay.ProjectID = p.ProjectID "
                "WHERE pay.FreelancerID = ? ORDER BY pay.PaymentID DESC LIMIT 5",
                (freelancer_id,))
            row = fetch_one(
                "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment "
                "WHERE FreelancerID = ? AND PaymentStatus = 'Paid'", (freelancer_id,))
            payments_total = row["c"] if row else 0
            row = fetch_one(
                "SELECT COALESCE(AVG(CAST(Rating AS REAL)), 0) AS avg_rating "
                "FROM Review WHERE RevieweeID = ? AND ReviewerType = 'Client'",
                (freelancer_id,))
            avg_rating = round(float(row["avg_rating"]), 2) if row else 0
    except Exception:
        my_projects = my_projects or []
        my_proposals = my_proposals or []
        my_assignments = my_assignments or []
        my_payments = my_payments or []
    return render_template(
        "dashboard.html", first_name=first_name, role=role,
        my_projects=my_projects, my_proposals=my_proposals,
        my_assignments=my_assignments, my_payments=my_payments,
        payments_total=payments_total, avg_rating=avg_rating,
        platform_stats=platform_stats, recent_projects=recent_projects,
        recent_payments=recent_payments)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form.get("role", "")
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        specialization = request.form.get("specialization", "Machine Learning")
        if (role not in ("Client", "Freelancer") or not name
                or not email or len(password) < 6):
            flash("Please fill in your name and email, choose Client or Freelancer, and use a password of at least 6 characters.", "error")
            return render_template("register.html", categories=CATEGORIES)
        if fetch_one("SELECT * FROM AppUser WHERE Email = ?", (email,)) is not None:
            flash("That email already has an account. Please log in instead.", "error")
            return render_template("register.html", categories=CATEGORIES)
        if role == "Client":
            if fetch_one("SELECT * FROM Client WHERE Email = ?", (email,)) is not None:
                flash("That email already has an account. Please log in instead.", "error")
                return render_template("register.html", categories=CATEGORIES)
            execute(
                "INSERT INTO Client (CompanyName, ContactName, Email, Phone, City, Country) "
                "VALUES (?, ?, ?, '0770000000', 'Colombo', 'Sri Lanka')",
                (name, name, email))
            row = fetch_one("SELECT ClientID FROM Client WHERE Email = ?", (email,))
            client_id, freelancer_id = row["ClientID"], None
        else:
            if fetch_one("SELECT * FROM Freelancer WHERE Email = ?", (email,)) is not None:
                flash("That email already has an account. Please log in instead.", "error")
                return render_template("register.html", categories=CATEGORIES)
            execute(
                "INSERT INTO Freelancer (FullName, Email, Phone, Specialization, HourlyRate, ExperienceYears, Rating) "
                "VALUES (?, ?, '0770000000', ?, 1000, 0, 0)",
                (name, email, specialization))
            row = fetch_one("SELECT FreelancerID FROM Freelancer WHERE Email = ?", (email,))
            client_id, freelancer_id = None, row["FreelancerID"]
        execute(
            "INSERT INTO AppUser (Email, PasswordHash, Role, ClientID, FreelancerID) "
            "VALUES (?, ?, ?, ?, ?)",
            (email, generate_password_hash(password), role, client_id, freelancer_id))
        user = fetch_one("SELECT * FROM AppUser WHERE Email = ?", (email,))
        _login_user(user, name)
        flash("Welcome, %s! Your account was created." % name, "success")
        return redirect(url_for("home"))
    return render_template("register.html", categories=CATEGORIES)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = fetch_one("SELECT * FROM AppUser WHERE Email = ?", (email,))
        if user is None or not check_password_hash(user["PasswordHash"], password):
            flash("Wrong email or password. Please try again.", "error")
            return render_template("login.html")
        _login_user(user, _display_name_for(user))
        flash("Welcome back, %s!" % session["name"], "success")
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))

@app.route("/projects")
def projects():

    category = request.args.get("category", "")
    status = request.args.get("status", "")
    search = request.args.get("q", "").strip()

    sql = ("SELECT p.*, c.CompanyName FROM Project p "
           "JOIN Client c ON p.ClientID = c.ClientID WHERE 1=1")
    params = []
    if category:
        sql += " AND p.Category = ?"
        params.append(category)
    if status:
        sql += " AND p.Status = ?"
        params.append(status)
    if search:
        sql += " AND (p.Title LIKE ? OR p.Description LIKE ?)"
        params.extend(["%" + search + "%", "%" + search + "%"])
    sql += " ORDER BY p.ProjectID DESC"

    return render_template(
        "projects.html", projects=fetch_all(sql, params),
        categories=CATEGORIES, statuses=PROJECT_STATUSES,
        selected_category=category, selected_status=status, search=search,
    )

@app.route("/projects/<int:project_id>")
def project_detail(project_id):

    project = fetch_one(
        "SELECT p.*, c.CompanyName, c.ContactName, c.Email AS ClientEmail "
        "FROM Project p JOIN Client c ON p.ClientID = c.ClientID "
        "WHERE p.ProjectID = ?", (project_id,))
    if project is None:
        flash("Project not found.", "error")
        return redirect(url_for("projects"))

    requirements = fetch_all(
        "SELECT * FROM ProjectRequirement WHERE ProjectID = ? ORDER BY RequirementID",
        (project_id,))
    proposals = fetch_all(
        "SELECT pr.*, f.FullName FROM Proposal pr "
        "JOIN Freelancer f ON pr.FreelancerID = f.FreelancerID "
        "WHERE pr.ProjectID = ? ORDER BY pr.ProposalID", (project_id,))
    assignment = fetch_one(
        "SELECT a.*, f.FullName FROM Assignment a "
        "JOIN Freelancer f ON a.FreelancerID = f.FreelancerID "
        "WHERE a.ProjectID = ?", (project_id,))
    payments = fetch_all(
        "SELECT pay.*, f.FullName FROM Payment pay "
        "JOIN Freelancer f ON pay.FreelancerID = f.FreelancerID "
        "WHERE pay.ProjectID = ? ORDER BY pay.PaymentID", (project_id,))
    reviews = fetch_all(
        "SELECT * FROM Review WHERE ProjectID = ? ORDER BY ReviewID", (project_id,))
    return render_template(
        "project_detail.html", project=project, requirements=requirements,
        proposals=proposals, assignment=assignment, payments=payments,
        reviews=reviews, fee=project_fee(project["Budget"]),
    )

@app.route("/projects/new", methods=["GET", "POST"])
@_login_required("Client")
def project_new():

    clients = fetch_all("SELECT * FROM Client ORDER BY CompanyName")
    user = _current_user()
    if request.method == "POST":
        client_id = user["client_id"] or int(request.form["client_id"])
        execute(
            "INSERT INTO Project (ClientID, Title, Description, Category, "
            "Budget, Status, Deadline) VALUES (?, ?, ?, ?, ?, 'Open', ?)",
            (client_id, request.form["title"],
             request.form["description"], request.form["category"],
             float(request.form["budget"]), request.form["deadline"]),
        )
        flash("Project posted successfully. <a href='/thank-you'>See the thank-you page</a>.", "success")
        return redirect(url_for("projects"))
    return render_template(
        "project_new.html", clients=clients, categories=CATEGORIES,
        selected_client_id=user["client_id"])

@app.route("/freelancers")
def freelancers():

    skill = request.args.get("skill", "").strip()
    if skill:
        rows = fetch_all(
            "SELECT DISTINCT f.* FROM Freelancer f "
            "JOIN FreelancerSkill fs ON f.FreelancerID = fs.FreelancerID "
            "JOIN AISkill s ON fs.SkillID = s.SkillID "
            "WHERE s.SkillName LIKE ? ORDER BY f.Rating DESC",
            ("%" + skill + "%",))
    else:
        rows = fetch_all("SELECT * FROM Freelancer ORDER BY Rating DESC")
    skills = fetch_all("SELECT * FROM AISkill ORDER BY SkillName")
    return render_template(
        "freelancers.html", freelancers=rows, skills=skills, skill=skill)

@app.route("/freelancers/<int:freelancer_id>")
def freelancer_detail(freelancer_id):

    freelancer = fetch_one(
        "SELECT * FROM Freelancer WHERE FreelancerID = ?", (freelancer_id,))
    if freelancer is None:
        flash("Freelancer not found.", "error")
        return redirect(url_for("freelancers"))

    skills = fetch_all(
        "SELECT s.* FROM AISkill s JOIN FreelancerSkill fs "
        "ON s.SkillID = fs.SkillID WHERE fs.FreelancerID = ?",
        (freelancer_id,))
    services = fetch_all(
        "SELECT s.* FROM AIService s JOIN FreelancerService fs "
        "ON s.ServiceID = fs.ServiceID WHERE fs.FreelancerID = ?",
        (freelancer_id,))
    assignments = fetch_all(
        "SELECT a.*, p.Title FROM Assignment a "
        "JOIN Project p ON a.ProjectID = p.ProjectID "
        "WHERE a.FreelancerID = ? ORDER BY a.AssignmentID",
        (freelancer_id,))

    avg = fetch_one(
        "SELECT COALESCE(AVG(CAST(Rating AS REAL)), 0) AS avg_rating "
        "FROM Review WHERE RevieweeID = ? AND ReviewerType = 'Client'",
        (freelancer_id,))
    reviews = fetch_all(
        "SELECT * FROM Review WHERE RevieweeID = ? AND ReviewerType = 'Client'",
        (freelancer_id,))
    return render_template(
        "freelancer_detail.html", freelancer=freelancer, skills=skills,
        services=services, assignments=assignments,
        avg_rating=round(float(avg["avg_rating"]), 2), reviews=reviews,
    )

@app.route("/proposals/new", methods=["GET", "POST"])
@_login_required("Freelancer")
def proposal_new():

    projects = fetch_all("SELECT * FROM Project ORDER BY ProjectID DESC")
    freelancers_list = fetch_all("SELECT * FROM Freelancer ORDER BY FullName")
    user = _current_user()
    if request.method == "POST":
        project_id = int(request.form["project_id"])
        freelancer_id = user["freelancer_id"] or int(request.form["freelancer_id"])
        execute(
            "INSERT INTO Proposal (ProjectID, FreelancerID, CoverLetter, "
            "ProposedAmount, ProposedDurationDays, Status) "
            "VALUES (?, ?, ?, ?, ?, 'Pending')",
            (project_id, freelancer_id,
             request.form["cover_letter"], float(request.form["proposed_amount"]),
             int(request.form["duration_days"])),
        )
        flash("Proposal submitted successfully. <a href='/thank-you'>See the thank-you page</a>.", "success")
        return redirect(url_for("project_detail", project_id=project_id))

    selected = request.args.get("project_id", type=int)
    return render_template(
        "proposal_new.html", projects=projects,
        freelancers_list=freelancers_list, selected=selected,
        selected_freelancer_id=user["freelancer_id"])

@app.route("/assign", methods=["GET", "POST"])
def assign():

    projects = fetch_all(
        "SELECT * FROM Project WHERE Status IN ('Open', 'Assigned', 'In Progress') "
        "ORDER BY ProjectID")
    proposals = fetch_all(
        "SELECT pr.*, p.Title, f.FullName FROM Proposal pr "
        "JOIN Project p ON pr.ProjectID = p.ProjectID "
        "JOIN Freelancer f ON pr.FreelancerID = f.FreelancerID "
        "WHERE pr.Status = 'Accepted' ORDER BY pr.ProposalID")
    if request.method == "POST":
        project_id = int(request.form["project_id"])
        proposal_id = int(request.form["proposal_id"])
        proposal = fetch_one(
            "SELECT * FROM Proposal WHERE ProposalID = ?", (proposal_id,))
        if proposal is None:
            flash("Please choose a valid proposal.", "error")
            return redirect(url_for("assign"))

        project = fetch_one(
            "SELECT * FROM Project WHERE ProjectID = ?", (project_id,))
        execute(
            "INSERT INTO Assignment (ProjectID, ProposalID, FreelancerID, "
            "ClientID, StartDate, Status, AmountPaid) "
            "VALUES (?, ?, ?, ?, ?, 'Assigned', 0)",
            (project_id, proposal_id, proposal["FreelancerID"],
             project["ClientID"], request.form["start_date"]),
        )

        execute(
            "UPDATE Project SET Status = 'Assigned' WHERE ProjectID = ?",
            (project_id,))
        flash("Freelancer assigned - project status is now Assigned.", "success")
        return redirect(url_for("project_detail", project_id=project_id))
    return render_template("assign.html", projects=projects, proposals=proposals)

@app.route("/payments", methods=["GET", "POST"])
def payments():

    if request.method == "POST":
        assignment_id = int(request.form["assignment_id"])
        assignment = fetch_one(
            "SELECT * FROM Assignment WHERE AssignmentID = ?", (assignment_id,))
        if assignment is None:
            flash("Please choose a valid assignment.", "error")
            return redirect(url_for("payments"))
        amount = float(request.form["amount"])
        status = request.form["payment_status"]
        execute(
            "INSERT INTO Payment (AssignmentID, ProjectID, ClientID, "
            "FreelancerID, Amount, PaymentMethod, PaymentStatus) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (assignment_id, assignment["ProjectID"], assignment["ClientID"],
             assignment["FreelancerID"], amount,
             request.form["payment_method"], status),
        )
        if status == "Paid":
            execute(
                "UPDATE Assignment SET AmountPaid = AmountPaid + ? "
                "WHERE AssignmentID = ?", (amount, assignment_id))
        flash("Payment recorded successfully.", "success")
        return redirect(url_for("payments"))

    rows = fetch_all(
        "SELECT pay.*, p.Title, c.CompanyName, f.FullName FROM Payment pay "
        "JOIN Project p ON pay.ProjectID = p.ProjectID "
        "JOIN Client c ON pay.ClientID = c.ClientID "
        "JOIN Freelancer f ON pay.FreelancerID = f.FreelancerID "
        "ORDER BY pay.PaymentID DESC")
    assignments = fetch_all(
        "SELECT a.*, p.Title, f.FullName FROM Assignment a "
        "JOIN Project p ON a.ProjectID = p.ProjectID "
        "JOIN Freelancer f ON a.FreelancerID = f.FreelancerID "
        "ORDER BY a.AssignmentID")
    return render_template(
        "payments.html", payments=rows, assignments=assignments,
        methods=PAYMENT_METHODS)

@app.route("/reviews", methods=["GET", "POST"])
def reviews():

    if request.method == "POST":
        execute(
            "INSERT INTO Review (ProjectID, ReviewerType, ReviewerID, "
            "RevieweeID, Rating, Comment) VALUES (?, ?, ?, ?, ?, ?)",
            (int(request.form["project_id"]), request.form["reviewer_type"],
             int(request.form["reviewer_id"]), int(request.form["reviewee_id"]),
             int(request.form["rating"]), request.form["comment"]),
        )
        flash("Review added successfully.", "success")
        return redirect(url_for("reviews"))

    rows = fetch_all(
        "SELECT r.*, p.Title FROM Review r "
        "JOIN Project p ON r.ProjectID = p.ProjectID ORDER BY r.ReviewID DESC")
    projects = fetch_all("SELECT * FROM Project ORDER BY ProjectID")
    return render_template("reviews.html", reviews=rows, projects=projects)

@app.route("/reports")
def reports():
    tab = request.args.get("tab", "overview")
    if tab not in ("overview", "money"):
        tab = "overview"
    user = _current_user()
    role = user["role"] if user else None

    # Overview tab: public, safe aggregates only. No money here.
    by_status = fetch_all(
        "SELECT Status, COUNT(*) AS Total FROM Project GROUP BY Status")
    by_category = fetch_all(
        "SELECT Category, COUNT(*) AS Total FROM Project GROUP BY Category")
    top_freelancers = fetch_all(
        "SELECT f.FreelancerID, f.FullName, f.Rating, "
        "COUNT(a.AssignmentID) AS TotalProjects "
        "FROM Freelancer f "
        "LEFT JOIN Assignment a ON f.FreelancerID = a.FreelancerID "
        "GROUP BY f.FreelancerID, f.FullName, f.Rating "
        "ORDER BY f.Rating DESC, TotalProjects DESC")[:5]

    # Money tab: strictly role-scoped, following least privilege.
    # Admin sees everything, clients see only what they paid,
    # freelancers see only what they earned, logged-out users see
    # a login prompt instead of any money.
    revenue_by_category = []
    payment_summary = []
    my_payment_summary = []
    my_total_paid = 0
    my_earnings = []
    my_total_earned = 0
    if role == "Admin":
        revenue_by_category = fetch_all(
            "SELECT p.Category, COALESCE(SUM(pay.Amount), 0) AS TotalRevenue "
            "FROM Project p LEFT JOIN Payment pay "
            "ON p.ProjectID = pay.ProjectID AND pay.PaymentStatus = 'Paid' "
            "GROUP BY p.Category")
        payment_summary = fetch_all(
            "SELECT p.ProjectID, p.Title, p.Budget, "
            "COALESCE(SUM(pay.Amount), 0) AS TotalPaid, "
            "COUNT(pay.PaymentID) AS PaymentCount "
            "FROM Project p LEFT JOIN Payment pay "
            "ON p.ProjectID = pay.ProjectID AND pay.PaymentStatus = 'Paid' "
            "GROUP BY p.ProjectID, p.Title, p.Budget ORDER BY p.ProjectID")
    elif role == "Client" and user.get("client_id"):
        my_payment_summary = fetch_all(
            "SELECT p.ProjectID, p.Title, p.Budget, "
            "COALESCE(SUM(pay.Amount), 0) AS TotalPaid, "
            "COUNT(pay.PaymentID) AS PaymentCount "
            "FROM Project p LEFT JOIN Payment pay "
            "ON p.ProjectID = pay.ProjectID AND pay.PaymentStatus = 'Paid' "
            "WHERE p.ClientID = ? "
            "GROUP BY p.ProjectID, p.Title, p.Budget ORDER BY p.ProjectID",
            (user["client_id"],))
        row = fetch_one(
            "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment "
            "WHERE ClientID = ? AND PaymentStatus = 'Paid'",
            (user["client_id"],))
        my_total_paid = row["c"] if row else 0
    elif role == "Freelancer" and user.get("freelancer_id"):
        my_earnings = fetch_all(
            "SELECT p.Title, a.AssignmentID, "
            "COALESCE(SUM(pay.Amount), 0) AS Earned, "
            "COUNT(pay.PaymentID) AS PaymentCount "
            "FROM Assignment a JOIN Project p ON a.ProjectID = p.ProjectID "
            "LEFT JOIN Payment pay "
            "ON pay.AssignmentID = a.AssignmentID AND pay.PaymentStatus = 'Paid' "
            "WHERE a.FreelancerID = ? "
            "GROUP BY a.AssignmentID, p.Title ORDER BY a.AssignmentID",
            (user["freelancer_id"],))
        row = fetch_one(
            "SELECT COALESCE(SUM(Amount), 0) AS c FROM Payment "
            "WHERE FreelancerID = ? AND PaymentStatus = 'Paid'",
            (user["freelancer_id"],))
        my_total_earned = row["c"] if row else 0
    return render_template(
        "reports.html", tab=tab, role=role, by_status=by_status,
        by_category=by_category, top_freelancers=top_freelancers,
        revenue_by_category=revenue_by_category,
        payment_summary=payment_summary,
        my_payment_summary=my_payment_summary, my_total_paid=my_total_paid,
        my_earnings=my_earnings, my_total_earned=my_total_earned)

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

@app.route("/robots.txt")
def robots():
    return Response(
        "User-agent: *\nAllow: /\nSitemap: " + request.url_root + "sitemap.xml\n",
        mimetype="text/plain")

@app.route("/sitemap.xml")
def sitemap():
    pages = ["", "projects", "freelancers", "login", "register", "privacy", "terms"]
    urls = "".join(
        "  <url><loc>" + request.url_root + page + "</loc></url>\n" for page in pages)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + urls + "</urlset>\n")
    return Response(xml, mimetype="application/xml")

@app.route("/privacy")
def privacy():
    return render_template("privacy.html")

@app.route("/terms")
def terms():
    return render_template("terms.html")

@app.route("/thank-you")
def thank_you():
    return render_template("thank-you.html")


if __name__ == "__main__":

    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
