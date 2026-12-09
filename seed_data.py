
SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS Client (
    ClientID INTEGER PRIMARY KEY AUTOINCREMENT,
    CompanyName TEXT NOT NULL,
    ContactName TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE,
    Phone TEXT NOT NULL,
    City TEXT NOT NULL,
    Country TEXT NOT NULL DEFAULT 'Sri Lanka',
    RegistrationDate TEXT NOT NULL DEFAULT CURRENT_DATE
);
CREATE TABLE IF NOT EXISTS Freelancer (
    FreelancerID INTEGER PRIMARY KEY AUTOINCREMENT,
    FullName TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE,
    Phone TEXT NOT NULL,
    Specialization TEXT NOT NULL,
    HourlyRate REAL NOT NULL CHECK (HourlyRate > 0),
    ExperienceYears INTEGER NOT NULL DEFAULT 0 CHECK (ExperienceYears >= 0),
    Rating REAL NOT NULL DEFAULT 0 CHECK (Rating >= 0 AND Rating <= 5),
    JoinDate TEXT NOT NULL DEFAULT CURRENT_DATE
);
CREATE TABLE IF NOT EXISTS AISkill (
    SkillID INTEGER PRIMARY KEY AUTOINCREMENT,
    SkillName TEXT NOT NULL UNIQUE,
    Category TEXT NOT NULL,
    Description TEXT
);
CREATE TABLE IF NOT EXISTS AIService (
    ServiceID INTEGER PRIMARY KEY AUTOINCREMENT,
    ServiceName TEXT NOT NULL,
    Category TEXT NOT NULL,
    Description TEXT,
    BasePrice REAL NOT NULL CHECK (BasePrice >= 0)
);
CREATE TABLE IF NOT EXISTS FreelancerSkill (
    FreelancerID INTEGER NOT NULL,
    SkillID INTEGER NOT NULL,
    PRIMARY KEY (FreelancerID, SkillID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (SkillID) REFERENCES AISkill(SkillID)
);
CREATE TABLE IF NOT EXISTS FreelancerService (
    FreelancerID INTEGER NOT NULL,
    ServiceID INTEGER NOT NULL,
    PRIMARY KEY (FreelancerID, ServiceID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (ServiceID) REFERENCES AIService(ServiceID)
);
CREATE TABLE IF NOT EXISTS Project (
    ProjectID INTEGER PRIMARY KEY AUTOINCREMENT,
    ClientID INTEGER NOT NULL,
    Title TEXT NOT NULL,
    Description TEXT NOT NULL,
    Category TEXT NOT NULL,
    Budget REAL NOT NULL CHECK (Budget > 0),
    Status TEXT NOT NULL DEFAULT 'Open',
    PostedDate TEXT NOT NULL DEFAULT CURRENT_DATE,
    Deadline TEXT NOT NULL,
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID)
);
CREATE TABLE IF NOT EXISTS ProjectRequirement (
    RequirementID INTEGER PRIMARY KEY AUTOINCREMENT,
    ProjectID INTEGER NOT NULL,
    RequirementText TEXT NOT NULL,
    Priority TEXT NOT NULL DEFAULT 'Medium',
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID)
);
CREATE TABLE IF NOT EXISTS Proposal (
    ProposalID INTEGER PRIMARY KEY AUTOINCREMENT,
    ProjectID INTEGER NOT NULL,
    FreelancerID INTEGER NOT NULL,
    CoverLetter TEXT NOT NULL,
    ProposedAmount REAL NOT NULL CHECK (ProposedAmount > 0),
    ProposedDurationDays INTEGER NOT NULL CHECK (ProposedDurationDays > 0),
    Status TEXT NOT NULL DEFAULT 'Pending',
    SubmittedDate TEXT NOT NULL DEFAULT CURRENT_DATE,
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID)
);
CREATE TABLE IF NOT EXISTS Assignment (
    AssignmentID INTEGER PRIMARY KEY AUTOINCREMENT,
    ProjectID INTEGER NOT NULL,
    ProposalID INTEGER NOT NULL,
    FreelancerID INTEGER NOT NULL,
    ClientID INTEGER NOT NULL,
    StartDate TEXT NOT NULL,
    EndDate TEXT,
    Status TEXT NOT NULL DEFAULT 'Assigned',
    AmountPaid REAL NOT NULL DEFAULT 0 CHECK (AmountPaid >= 0),
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID),
    FOREIGN KEY (ProposalID) REFERENCES Proposal(ProposalID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID)
);
CREATE TABLE IF NOT EXISTS Payment (
    PaymentID INTEGER PRIMARY KEY AUTOINCREMENT,
    AssignmentID INTEGER NOT NULL,
    ProjectID INTEGER NOT NULL,
    ClientID INTEGER NOT NULL,
    FreelancerID INTEGER NOT NULL,
    Amount REAL NOT NULL CHECK (Amount > 0),
    PaymentDate TEXT NOT NULL DEFAULT CURRENT_DATE,
    PaymentMethod TEXT NOT NULL,
    PaymentStatus TEXT NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (AssignmentID) REFERENCES Assignment(AssignmentID),
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID),
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID)
);
CREATE TABLE IF NOT EXISTS Review (
    ReviewID INTEGER PRIMARY KEY AUTOINCREMENT,
    ProjectID INTEGER NOT NULL,
    ReviewerType TEXT NOT NULL,
    ReviewerID INTEGER NOT NULL,
    RevieweeID INTEGER NOT NULL,
    Rating INTEGER NOT NULL CHECK (Rating >= 1 AND Rating <= 5),
    Comment TEXT,
    ReviewDate TEXT NOT NULL DEFAULT CURRENT_DATE,
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID)
);
CREATE TABLE IF NOT EXISTS AppUser (
    UserID INTEGER PRIMARY KEY AUTOINCREMENT,
    Email TEXT NOT NULL UNIQUE,
    PasswordHash TEXT NOT NULL,
    Role TEXT NOT NULL CHECK (Role IN ('Client', 'Freelancer', 'Admin')),
    ClientID INTEGER,
    FreelancerID INTEGER,
    CreatedAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID)
);
"""

CLIENTS = [
    ('Lanka Tea Exports (Pvt) Ltd', 'Kasun Fernando', 'kasun@lankatea.lk', '0771234567', 'Colombo', 'Sri Lanka', '2026-01-15'),
    ('Colombo Tech Solutions', 'Nadeesha Silva', 'nadeesha@colombotech.lk', '0712345678', 'Colombo', 'Sri Lanka', '2026-02-03'),
    ('Ceylon Fresh Foods', 'Ruwan Perera', 'ruwan@ceylonfresh.lk', '0763456789', 'Kandy', 'Sri Lanka', '2026-02-20'),
    ('Island Hotels Group', 'Tharushi Jayawardena', 'tharushi@islandhotels.lk', '0774567890', 'Galle', 'Sri Lanka', '2026-03-05'),
    ('Global Retail Ltd', 'Sarah Johnson', 'sarah@globalretail.com', '+441234567890', 'London', 'United Kingdom', '2026-03-12'),
    ('MediCare Lanka', 'Dr. Anura Wijesinghe', 'anura@medicare.lk', '0715678901', 'Colombo', 'Sri Lanka', '2026-04-01'),
    ('AgroTech Sri Lanka', 'Chamari Dissanayake', 'chamari@agrotech.lk', '0766789012', 'Anuradhapura', 'Sri Lanka', '2026-04-18'),
    ('FinTrust Bank', 'Michael Brown', 'michael@fintrust.com', '+61234567890', 'Sydney', 'Australia', '2026-05-02'),
    ('EduSmart Learning', 'Kavindi Rathnayake', 'kavindi@edusmart.lk', '0777890123', 'Colombo', 'Sri Lanka', '2026-05-20'),
    ('Travel Lanka Tours', 'Dinesh Kumar', 'dinesh@travellanka.lk', '0718901234', 'Negombo', 'Sri Lanka', '2026-06-08'),
]

FREELANCERS = [
    ('Nimal Perera', 'nimal.perera@gmail.com', '0771112222', 'Natural Language Processing', 4500.00, 4, 4.8, '2026-01-10'),
    ('Sanduni Wijeratne', 'sanduni.w@gmail.com', '0712223333', 'Computer Vision', 5000.00, 5, 4.9, '2026-01-22'),
    ('Hiruna Bandara', 'hiruna.b@gmail.com', '0763334444', 'Data Analytics', 3800.00, 3, 4.5, '2026-02-05'),
    ('Anushka Fernando', 'anushka.f@gmail.com', '0774445555', 'Generative AI', 6000.00, 4, 4.7, '2026-02-14'),
    ('Pasindu Herath', 'pasindu.h@gmail.com', '0715556666', 'Deep Learning', 5500.00, 6, 4.9, '2026-03-01'),
    ('Lakshani De Silva', 'lakshani.d@gmail.com', '0766667777', 'Machine Learning', 4200.00, 3, 4.6, '2026-03-15'),
    ('Ravindu Jayasuriya', 'ravindu.j@gmail.com', '0777778888', 'Generative AI', 5800.00, 5, 4.8, '2026-04-02'),
    ('Dilini Samarasinghe', 'dilini.s@gmail.com', '0718889999', 'Data Analytics', 4000.00, 2, 4.4, '2026-04-20'),
    ('Thilina Rathnayake', 'thilina.r@gmail.com', '0769990000', 'Computer Vision', 5200.00, 4, 4.7, '2026-05-06'),
    ('Methmi Gunawardena', 'methmi.g@gmail.com', '0770001111', 'Natural Language Processing', 4600.00, 3, 4.6, '2026-05-25'),
]

SKILLS = [
    ('Python for Machine Learning', 'Machine Learning', 'Building ML models with Python, scikit-learn and pandas'),
    ('TensorFlow', 'Deep Learning', 'Building and training deep neural networks with TensorFlow'),
    ('PyTorch', 'Deep Learning', 'Deep learning research and model development with PyTorch'),
    ('NLP with spaCy', 'Natural Language Processing', 'Text processing, named entity recognition and chatbots'),
    ('Computer Vision with OpenCV', 'Computer Vision', 'Image processing, object detection and classification'),
    ('LLM Fine-tuning', 'Generative AI', 'Fine-tuning large language models for a specific business'),
    ('Prompt Engineering', 'Generative AI', 'Designing effective prompts for ChatGPT and other LLMs'),
    ('Data Analysis with Pandas', 'Data Analytics', 'Cleaning, analysing and visualising data with Python'),
    ('Deep Learning - CNN', 'Deep Learning', 'Convolutional neural networks for image tasks'),
    ('RAG Systems', 'Generative AI', 'Retrieval-Augmented Generation over company documents'),
    ('Chatbot Development', 'Natural Language Processing', 'Building customer-service chatbots'),
    ('Predictive Analytics', 'Data Analytics', 'Forecasting sales, demand and trends from past data'),
]

SERVICES = [
    ('Custom Chatbot Development', 'Natural Language Processing', 'A chatbot for your website or online store', 120000.00),
    ('Image Classification Model', 'Computer Vision', 'Classify images, e.g. diseased tea leaves or products', 180000.00),
    ('Sales Forecasting Dashboard', 'Data Analytics', 'Predict future sales and show them in a dashboard', 95000.00),
    ('LLM Fine-tuning Service', 'Generative AI', 'Fine-tune an LLM on your own company data', 250000.00),
    ('Medical Image Analysis', 'Deep Learning', 'Detect problems in X-rays and medical scans', 300000.00),
    ('Sentiment Analysis Service', 'Natural Language Processing', 'Find out what customers think from reviews and social media', 80000.00),
    ('Product Recommendation Engine', 'Machine Learning', 'Recommend products to customers like Amazon does', 140000.00),
    ('Object Detection System', 'Computer Vision', 'Detect vehicles, people or objects in video', 200000.00),
    ('AI Voice Assistant', 'Generative AI', 'A voice assistant for bookings and customer questions', 160000.00),
    ('Fraud Detection Model', 'Machine Learning', 'Spot unusual or fraudulent transactions automatically', 220000.00),
]

FREELANCER_SKILLS = [
    (1, 4), (1, 11), (1, 7), (2, 5), (2, 9), (2, 2), (3, 8), (3, 12),
    (3, 1), (4, 6), (4, 7), (4, 10), (5, 2), (5, 3), (5, 9), (6, 1),
    (6, 12), (7, 6), (7, 10), (7, 7), (8, 8), (8, 12), (9, 5), (9, 9),
    (10, 4), (10, 11),
]

FREELANCER_SERVICES = [
    (1, 1), (1, 6), (2, 2), (2, 8), (3, 3), (4, 4), (4, 9), (5, 5),
    (5, 2), (6, 7), (6, 10), (7, 4), (7, 9), (8, 3), (9, 8),
]

PROJECTS = [
    (1, 'Chatbot for online store using NLP', 'Build a chatbot to answer customer questions about tea products and orders.', 'Natural Language Processing', 120000.00, 'Completed', '2026-06-10', '2026-08-10'),
    (1, 'Image classification for tea leaf disease', 'Classify photos of tea leaves as healthy or diseased using computer vision.', 'Computer Vision', 180000.00, 'Completed', '2026-06-15', '2026-09-15'),
    (2, 'Predictive sales forecasting dashboard', 'Forecast next quarter sales and show the results in a simple dashboard.', 'Data Analytics', 95000.00, 'In Progress', '2026-07-01', '2026-10-01'),
    (4, 'LLM fine-tuning for customer support', 'Fine-tune a language model on hotel FAQs so it can answer guest questions.', 'Generative AI', 250000.00, 'Assigned', '2026-07-10', '2026-11-10'),
    (6, 'Deep learning model for medical X-ray detection', 'Detect early signs of disease in chest X-rays with a CNN model.', 'Deep Learning', 300000.00, 'In Progress', '2026-07-20', '2026-12-20'),
    (3, 'Sentiment analysis for social media', 'Analyse customer comments on Facebook and Instagram to find unhappy customers.', 'Natural Language Processing', 80000.00, 'Completed', '2026-08-01', '2026-10-01'),
    (5, 'Recommendation system for e-commerce', 'Recommend products to shoppers based on what they viewed and bought before.', 'Machine Learning', 140000.00, 'Assigned', '2026-08-12', '2026-11-12'),
    (8, 'Object detection for traffic monitoring', 'Detect and count vehicles at busy junctions from CCTV video.', 'Computer Vision', 200000.00, 'Assigned', '2026-08-20', '2026-12-20'),
    (4, 'AI voice assistant for hotel bookings', 'A voice assistant that helps guests book rooms and ask about facilities.', 'Generative AI', 160000.00, 'Open', '2026-09-01', '2027-01-15'),
    (8, 'Fraud detection using machine learning', 'Flag unusual bank transactions that may be fraud, in real time.', 'Machine Learning', 220000.00, 'Open', '2026-09-10', '2027-02-10'),
    (7, 'Crop yield prediction with satellite images', 'Predict paddy yield from satellite images and weather data.', 'Data Analytics', 175000.00, 'Assigned', '2026-09-15', '2027-01-15'),
    (9, 'Resume screening AI for HR', 'Rank job applications automatically so HR can shortlist faster.', 'Natural Language Processing', 110000.00, 'Completed', '2026-09-20', '2026-12-01'),
]

REQUIREMENTS = [
    (1, 'Chatbot must reply in English and Sinhala', 'High'),
    (1, 'Chatbot must connect to the existing order system', 'Medium'),
    (2, 'Model accuracy must be at least 90 percent', 'High'),
    (2, 'Farmers must be able to upload a photo from a phone', 'High'),
    (3, 'Forecast must cover the next 3 months', 'High'),
    (3, 'Dashboard must be easy for non-technical staff to use', 'Medium'),
    (4, 'Model must be trained only on hotel data, not public data', 'High'),
    (4, 'Replies must be polite and under 100 words', 'Medium'),
    (5, 'Patient data must stay private and secure', 'High'),
    (5, 'Model must explain why it flagged an X-ray', 'Medium'),
    (6, 'Analyse comments in English and Sinhala', 'High'),
    (6, 'Weekly report by email to the marketing team', 'Low'),
    (7, 'Recommendations must update daily', 'High'),
    (7, 'System must handle at least 10000 products', 'Medium'),
    (8, 'Detect cars, buses, lorries and motorbikes', 'High'),
    (8, 'Work at night as well as in daylight', 'Medium'),
    (9, 'Understand Sri Lankan English accents', 'High'),
    (9, 'Support bookings, cancellations and questions', 'Medium'),
    (10, 'Flag fraud within 2 seconds of a transaction', 'High'),
    (10, 'False alarms must be under 5 percent', 'High'),
    (11, 'Use satellite images from the last 2 years', 'Medium'),
    (11, 'Report must be ready before the harvest season', 'High'),
    (12, 'Rank at least 500 CVs in under 1 hour', 'High'),
    (12, 'Do not use gender or age in the ranking', 'High'),
]

PROPOSALS = [
    (1, 1, 'I have built 3 chatbots for online stores and I speak Sinhala and English.', 110000.00, 30, 'Accepted', '2026-06-12'),
    (1, 2, 'I can build a chatbot, but my main skill is computer vision.', 130000.00, 45, 'Rejected', '2026-06-13'),
    (2, 3, 'I have 5 years of computer vision experience and a 94 percent accuracy model before.', 175000.00, 60, 'Accepted', '2026-06-18'),
    (2, 4, 'I can try an image model, but I am stronger in generative AI.', 190000.00, 70, 'Pending', '2026-06-19'),
    (3, 5, 'I have done sales forecasting for 2 retail companies using Python.', 90000.00, 40, 'Accepted', '2026-07-03'),
    (4, 6, 'I fine-tuned an LLM for a hotel chain last year and can reuse that experience.', 240000.00, 75, 'Accepted', '2026-07-12'),
    (5, 7, 'I built a CNN for medical images during my degree and internship.', 290000.00, 90, 'Accepted', '2026-07-22'),
    (6, 2, 'I built a sentiment tool for a food company and can add Sinhala support.', 75000.00, 25, 'Accepted', '2026-08-03'),
    (7, 8, 'I built a recommendation engine for an online shop with 8000 products.', 135000.00, 50, 'Accepted', '2026-08-14'),
    (8, 9, 'I have done object detection for traffic cameras in Colombo.', 195000.00, 60, 'Accepted', '2026-08-22'),
    (9, 1, 'I can build a voice assistant and have experience with hotel systems.', 155000.00, 55, 'Pending', '2026-09-03'),
    (10, 10, 'I can try a fraud model - I studied fraud detection and built a demo with 96 percent accuracy.', 210000.00, 65, 'Pending', '2026-09-12'),
    (11, 3, 'I have worked with satellite images and crop data for a university project.', 170000.00, 70, 'Accepted', '2026-09-17'),
    (12, 4, 'I built a CV screening tool for a recruitment company last year.', 105000.00, 35, 'Accepted', '2026-09-22'),
]

ASSIGNMENTS = [
    (1, 1, 1, 1, '2026-06-15', '2026-08-10', 'Completed', 0.00),
    (2, 3, 3, 1, '2026-06-20', '2026-09-15', 'Completed', 0.00),
    (3, 5, 5, 2, '2026-07-05', None, 'In Progress', 0.00),
    (4, 6, 6, 4, '2026-07-15', None, 'Assigned', 0.00),
    (5, 7, 7, 6, '2026-07-25', None, 'In Progress', 0.00),
    (6, 8, 2, 3, '2026-08-05', '2026-10-01', 'Completed', 0.00),
    (7, 9, 8, 5, '2026-08-16', None, 'Assigned', 0.00),
    (8, 10, 9, 8, '2026-08-25', None, 'Assigned', 0.00),
    (11, 13, 3, 7, '2026-09-20', None, 'Assigned', 0.00),
    (12, 14, 4, 9, '2026-09-25', '2026-12-01', 'Completed', 0.00),
]

PAYMENTS = [
    (1, 1, 1, 1, 55000.00, '2026-07-15', 'Bank Transfer', 'Paid'),
    (1, 1, 1, 1, 55000.00, '2026-08-10', 'Bank Transfer', 'Paid'),
    (2, 2, 1, 3, 175000.00, '2026-09-15', 'Online Payment', 'Paid'),
    (3, 3, 2, 5, 45000.00, '2026-08-05', 'Bank Transfer', 'Paid'),
    (5, 5, 6, 7, 145000.00, '2026-09-25', 'Card', 'Paid'),
    (6, 6, 3, 2, 75000.00, '2026-10-01', 'Online Payment', 'Paid'),
    (10, 12, 9, 4, 105000.00, '2026-12-01', 'Bank Transfer', 'Paid'),
    (3, 3, 2, 5, 50000.00, '2026-09-10', 'Bank Transfer', 'Pending'),
    (5, 5, 6, 7, 145000.00, '2026-10-20', 'Card', 'Pending'),
    (4, 4, 4, 6, 120000.00, '2026-10-05', 'Bank Transfer', 'Pending'),
    (7, 7, 5, 8, 67500.00, '2026-10-15', 'Online Payment', 'Pending'),
    (8, 8, 8, 9, 97500.00, '2026-10-25', 'Bank Transfer', 'Pending'),
]

REVIEWS = [
    (1, 'Client', 1, 1, 5, 'Excellent chatbot, customers love it and it works in Sinhala too.', '2026-08-12'),
    (2, 'Client', 1, 3, 5, 'Very accurate model, 94 percent accuracy as promised.', '2026-09-17'),
    (6, 'Client', 3, 2, 4, 'Good work, the report is clear and useful.', '2026-10-03'),
    (12, 'Client', 9, 4, 5, 'Fast delivery and the screening tool saves us hours every week.', '2026-12-03'),
    (3, 'Client', 2, 5, 4, 'Good progress so far, dashboard is easy to use.', '2026-09-01'),
    (5, 'Client', 6, 7, 5, 'Professional and explains the model clearly to doctors.', '2026-10-01'),
    (1, 'Freelancer', 1, 1, 5, 'Great client, clear requirements and paid on time.', '2026-08-12'),
    (2, 'Freelancer', 3, 1, 4, 'Good communication, but the photo data arrived late.', '2026-09-17'),
    (6, 'Freelancer', 2, 3, 5, 'Friendly team and quick feedback on every draft.', '2026-10-03'),
    (12, 'Freelancer', 4, 9, 5, 'Clear job description and payment was on time.', '2026-12-03'),
    (4, 'Client', 4, 6, 4, 'Good start, waiting for the first demo.', '2026-09-01'),
    (7, 'Client', 5, 8, 4, 'Helpful freelancer, good communication.', '2026-09-15'),
]


DEMO_USERS = [
    ("demo.client@example.com", "scrypt:32768:8:1$HxF7LDlFE9hooF64$635ae6cc37e7fd1a5178c958187b15f7d6965d528e1d57650a2590fb000f8571bda2667de4e8234c8b9b63342e030b068badd287e3d09dfeb3f890a94d464c53", "Client", 1, None),
    ("demo.freelancer@example.com", "scrypt:32768:8:1$bjaHegLaPs6jyojf$6835e27b72db6d8e94b6cac810b60aa66ece0a192268d97f72bea35832e43d906890f30194f8d69da1ec7cbaed7f331c043b6ef6f4f612f1e454834d7155ca3e", "Freelancer", None, 1),
    ("demo.admin@example.com", "scrypt:32768:8:1$HxF7LDlFE9hooF64$635ae6cc37e7fd1a5178c958187b15f7d6965d528e1d57650a2590fb000f8571bda2667de4e8234c8b9b63342e030b068badd287e3d09dfeb3f890a94d464c53", "Admin", None, None),
]

def _ensure_demo_users(conn):
    for email, password_hash, role, client_id, freelancer_id in DEMO_USERS:
        existing = conn.execute("SELECT COUNT(*) FROM AppUser WHERE Email = ?", (email,)).fetchone()[0]
        if existing == 0:
            conn.execute(
                "INSERT INTO AppUser (Email, PasswordHash, Role, ClientID, FreelancerID) VALUES (?, ?, ?, ?, ?)",
                (email, password_hash, role, client_id, freelancer_id))
    conn.commit()

def seed_sqlite(conn):

    conn.executescript(SQLITE_SCHEMA)
    count = conn.execute("SELECT COUNT(*) FROM Client").fetchone()[0]
    if count > 0:
        _ensure_demo_users(conn)
        return False

    conn.executemany(
        "INSERT INTO Client (CompanyName, ContactName, Email, Phone, City, Country, RegistrationDate) VALUES (?, ?, ?, ?, ?, ?, ?)",
        CLIENTS)
    conn.executemany(
        "INSERT INTO Freelancer (FullName, Email, Phone, Specialization, HourlyRate, ExperienceYears, Rating, JoinDate) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        FREELANCERS)
    conn.executemany(
        "INSERT INTO AISkill (SkillName, Category, Description) VALUES (?, ?, ?)",
        SKILLS)
    conn.executemany(
        "INSERT INTO AIService (ServiceName, Category, Description, BasePrice) VALUES (?, ?, ?, ?)",
        SERVICES)
    conn.executemany(
        "INSERT INTO FreelancerSkill (FreelancerID, SkillID) VALUES (?, ?)",
        FREELANCER_SKILLS)
    conn.executemany(
        "INSERT INTO FreelancerService (FreelancerID, ServiceID) VALUES (?, ?)",
        FREELANCER_SERVICES)
    conn.executemany(
        "INSERT INTO Project (ClientID, Title, Description, Category, Budget, Status, PostedDate, Deadline) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        PROJECTS)
    conn.executemany(
        "INSERT INTO ProjectRequirement (ProjectID, RequirementText, Priority) VALUES (?, ?, ?)",
        REQUIREMENTS)
    conn.executemany(
        "INSERT INTO Proposal (ProjectID, FreelancerID, CoverLetter, ProposedAmount, ProposedDurationDays, Status, SubmittedDate) VALUES (?, ?, ?, ?, ?, ?, ?)",
        PROPOSALS)
    conn.executemany(
        "INSERT INTO Assignment (ProjectID, ProposalID, FreelancerID, ClientID, StartDate, EndDate, Status, AmountPaid) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        ASSIGNMENTS)
    conn.executemany(
        "INSERT INTO Payment (AssignmentID, ProjectID, ClientID, FreelancerID, Amount, PaymentDate, PaymentMethod, PaymentStatus) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        PAYMENTS)
    conn.executemany(
        "INSERT INTO Review (ProjectID, ReviewerType, ReviewerID, RevieweeID, Rating, Comment, ReviewDate) VALUES (?, ?, ?, ?, ?, ?, ?)",
        REVIEWS)

    _ensure_demo_users(conn)
    conn.execute("""
        UPDATE Assignment SET AmountPaid = (
            SELECT COALESCE(SUM(Amount), 0) FROM Payment
            WHERE Payment.AssignmentID = Assignment.AssignmentID
              AND Payment.PaymentStatus = 'Paid'
        )
    """)
    conn.commit()
    return True
