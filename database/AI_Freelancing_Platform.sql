

IF DB_ID('AI_Freelancing_Platform') IS NOT NULL
BEGIN
    ALTER DATABASE AI_Freelancing_Platform SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE AI_Freelancing_Platform;
END
GO

CREATE DATABASE AI_Freelancing_Platform;
GO

USE AI_Freelancing_Platform;
GO

CREATE TABLE Client (
    ClientID        INT IDENTITY(1,1) PRIMARY KEY,
    CompanyName     VARCHAR(100) NOT NULL,
    ContactName     VARCHAR(100) NOT NULL,
    Email           VARCHAR(100) NOT NULL UNIQUE,
    Phone           VARCHAR(20)  NOT NULL,
    City            VARCHAR(50)  NOT NULL,
    Country         VARCHAR(50)  NOT NULL DEFAULT 'Sri Lanka',
    RegistrationDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE)
);
GO

CREATE TABLE Freelancer (
    FreelancerID    INT IDENTITY(1,1) PRIMARY KEY,
    FullName        VARCHAR(100) NOT NULL,
    Email           VARCHAR(100) NOT NULL UNIQUE,
    Phone           VARCHAR(20)  NOT NULL,
    Specialization  VARCHAR(100) NOT NULL,
    HourlyRate      DECIMAL(10,2) NOT NULL CHECK (HourlyRate > 0),
    ExperienceYears INT NOT NULL DEFAULT 0 CHECK (ExperienceYears >= 0),
    Rating          DECIMAL(3,2) NOT NULL DEFAULT 0 CHECK (Rating >= 0 AND Rating <= 5),
    JoinDate        DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE)
);
GO

CREATE TABLE AISkill (
    SkillID     INT IDENTITY(1,1) PRIMARY KEY,
    SkillName   VARCHAR(100) NOT NULL UNIQUE,
    Category    VARCHAR(50) NOT NULL CHECK (Category IN (
                    'Machine Learning', 'Deep Learning',
                    'Natural Language Processing', 'Computer Vision',
                    'Generative AI', 'Data Analytics')),
    Description VARCHAR(255)
);
GO

CREATE TABLE AIService (
    ServiceID   INT IDENTITY(1,1) PRIMARY KEY,
    ServiceName VARCHAR(100) NOT NULL,
    Category    VARCHAR(50) NOT NULL CHECK (Category IN (
                    'Machine Learning', 'Deep Learning',
                    'Natural Language Processing', 'Computer Vision',
                    'Generative AI', 'Data Analytics')),
    Description VARCHAR(255),
    BasePrice   DECIMAL(10,2) NOT NULL CHECK (BasePrice >= 0)
);
GO

CREATE TABLE FreelancerSkill (
    FreelancerID INT NOT NULL,
    SkillID      INT NOT NULL,
    PRIMARY KEY (FreelancerID, SkillID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (SkillID)      REFERENCES AISkill(SkillID)
);
GO

CREATE TABLE FreelancerService (
    FreelancerID INT NOT NULL,
    ServiceID    INT NOT NULL,
    PRIMARY KEY (FreelancerID, ServiceID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (ServiceID)    REFERENCES AIService(ServiceID)
);
GO

CREATE TABLE Project (
    ProjectID   INT IDENTITY(1,1) PRIMARY KEY,
    ClientID    INT NOT NULL,
    Title       VARCHAR(150) NOT NULL,
    Description VARCHAR(500) NOT NULL,
    Category    VARCHAR(50) NOT NULL CHECK (Category IN (
                    'Machine Learning', 'Deep Learning',
                    'Natural Language Processing', 'Computer Vision',
                    'Generative AI', 'Data Analytics')),
    Budget      DECIMAL(10,2) NOT NULL CHECK (Budget > 0),
    Status      VARCHAR(20) NOT NULL DEFAULT 'Open' CHECK (Status IN (
                    'Open', 'Assigned', 'In Progress', 'Completed', 'Cancelled')),
    PostedDate  DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    Deadline    DATE NOT NULL,
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID)
);
GO

CREATE TABLE ProjectRequirement (
    RequirementID   INT IDENTITY(1,1) PRIMARY KEY,
    ProjectID       INT NOT NULL,
    RequirementText VARCHAR(255) NOT NULL,
    Priority        VARCHAR(20) NOT NULL DEFAULT 'Medium'
                        CHECK (Priority IN ('Low', 'Medium', 'High')),
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID)
);
GO

CREATE TABLE Proposal (
    ProposalID           INT IDENTITY(1,1) PRIMARY KEY,
    ProjectID            INT NOT NULL,
    FreelancerID         INT NOT NULL,
    CoverLetter          VARCHAR(500) NOT NULL,
    ProposedAmount       DECIMAL(10,2) NOT NULL CHECK (ProposedAmount > 0),
    ProposedDurationDays INT NOT NULL CHECK (ProposedDurationDays > 0),
    Status               VARCHAR(20) NOT NULL DEFAULT 'Pending'
                             CHECK (Status IN ('Pending', 'Accepted', 'Rejected')),
    SubmittedDate        DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    FOREIGN KEY (ProjectID)    REFERENCES Project(ProjectID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID)
);
GO

CREATE TABLE Assignment (
    AssignmentID INT IDENTITY(1,1) PRIMARY KEY,
    ProjectID    INT NOT NULL,
    ProposalID   INT NOT NULL,
    FreelancerID INT NOT NULL,
    ClientID     INT NOT NULL,
    StartDate    DATE NOT NULL,
    EndDate      DATE,
    Status       VARCHAR(20) NOT NULL DEFAULT 'Assigned'
                    CHECK (Status IN ('Assigned', 'In Progress', 'Completed', 'Cancelled')),
    AmountPaid   DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (AmountPaid >= 0),
    FOREIGN KEY (ProjectID)    REFERENCES Project(ProjectID),
    FOREIGN KEY (ProposalID)   REFERENCES Proposal(ProposalID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    FOREIGN KEY (ClientID)     REFERENCES Client(ClientID)
);
GO

CREATE TABLE Payment (
    PaymentID     INT IDENTITY(1,1) PRIMARY KEY,
    AssignmentID  INT NOT NULL,
    ProjectID     INT NOT NULL,
    ClientID      INT NOT NULL,
    FreelancerID  INT NOT NULL,
    Amount        DECIMAL(10,2) NOT NULL CHECK (Amount > 0),
    PaymentDate   DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    PaymentMethod VARCHAR(30) NOT NULL CHECK (PaymentMethod IN (
                      'Bank Transfer', 'Card', 'Online Payment', 'Cash')),
    PaymentStatus VARCHAR(20) NOT NULL DEFAULT 'Pending'
                      CHECK (PaymentStatus IN ('Pending', 'Paid', 'Failed')),
    FOREIGN KEY (AssignmentID) REFERENCES Assignment(AssignmentID),
    FOREIGN KEY (ProjectID)    REFERENCES Project(ProjectID),
    FOREIGN KEY (ClientID)     REFERENCES Client(ClientID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID)
);
GO

CREATE TABLE Review (
    ReviewID     INT IDENTITY(1,1) PRIMARY KEY,
    ProjectID    INT NOT NULL,
    ReviewerType VARCHAR(20) NOT NULL CHECK (ReviewerType IN ('Client', 'Freelancer')),
    ReviewerID   INT NOT NULL,
    RevieweeID   INT NOT NULL,
    Rating       INT NOT NULL CHECK (Rating >= 1 AND Rating <= 5),
    Comment      VARCHAR(500),
    ReviewDate   DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID)
);
GO

CREATE TABLE AppUser (
    UserID       INT IDENTITY(1,1) PRIMARY KEY,
    Email        NVARCHAR(150) NOT NULL UNIQUE,
    PasswordHash NVARCHAR(255) NOT NULL,
    Role         NVARCHAR(20) NOT NULL CHECK (Role IN ('Client', 'Freelancer', 'Admin')),
    ClientID     INT NULL,
    FreelancerID INT NULL,
    CreatedAt    DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (ClientID) REFERENCES Client(ClientID),
    FOREIGN KEY (FreelancerID) REFERENCES Freelancer(FreelancerID),
    CHECK (
        (Role = 'Client' AND ClientID IS NOT NULL AND FreelancerID IS NULL)
        OR (Role = 'Freelancer' AND FreelancerID IS NOT NULL AND ClientID IS NULL)
        OR (Role = 'Admin' AND ClientID IS NULL AND FreelancerID IS NULL)
    )
);
GO

INSERT INTO Client (CompanyName, ContactName, Email, Phone, City, Country, RegistrationDate) VALUES
('Lanka Tea Exports (Pvt) Ltd', 'Kasun Fernando', 'kasun@lankatea.lk', '0771234567', 'Colombo', 'Sri Lanka', '2026-01-15'),
('Colombo Tech Solutions', 'Nadeesha Silva', 'nadeesha@colombotech.lk', '0712345678', 'Colombo', 'Sri Lanka', '2026-02-03'),
('Ceylon Fresh Foods', 'Ruwan Perera', 'ruwan@ceylonfresh.lk', '0763456789', 'Kandy', 'Sri Lanka', '2026-02-20'),
('Island Hotels Group', 'Tharushi Jayawardena', 'tharushi@islandhotels.lk', '0774567890', 'Galle', 'Sri Lanka', '2026-03-05'),
('Global Retail Ltd', 'Sarah Johnson', 'sarah@globalretail.com', '+441234567890', 'London', 'United Kingdom', '2026-03-12'),
('MediCare Lanka', 'Dr. Anura Wijesinghe', 'anura@medicare.lk', '0715678901', 'Colombo', 'Sri Lanka', '2026-04-01'),
('AgroTech Sri Lanka', 'Chamari Dissanayake', 'chamari@agrotech.lk', '0766789012', 'Anuradhapura', 'Sri Lanka', '2026-04-18'),
('FinTrust Bank', 'Michael Brown', 'michael@fintrust.com', '+61234567890', 'Sydney', 'Australia', '2026-05-02'),
('EduSmart Learning', 'Kavindi Rathnayake', 'kavindi@edusmart.lk', '0777890123', 'Colombo', 'Sri Lanka', '2026-05-20'),
('Travel Lanka Tours', 'Dinesh Kumar', 'dinesh@travellanka.lk', '0718901234', 'Negombo', 'Sri Lanka', '2026-06-08');
GO

INSERT INTO Freelancer (FullName, Email, Phone, Specialization, HourlyRate, ExperienceYears, Rating, JoinDate) VALUES
('Nimal Perera', 'nimal.perera@gmail.com', '0771112222', 'Natural Language Processing', 4500.00, 4, 4.8, '2026-01-10'),
('Sanduni Wijeratne', 'sanduni.w@gmail.com', '0712223333', 'Computer Vision', 5000.00, 5, 4.9, '2026-01-22'),
('Hiruna Bandara', 'hiruna.b@gmail.com', '0763334444', 'Data Analytics', 3800.00, 3, 4.5, '2026-02-05'),
('Anushka Fernando', 'anushka.f@gmail.com', '0774445555', 'Generative AI', 6000.00, 4, 4.7, '2026-02-14'),
('Pasindu Herath', 'pasindu.h@gmail.com', '0715556666', 'Deep Learning', 5500.00, 6, 4.9, '2026-03-01'),
('Lakshani De Silva', 'lakshani.d@gmail.com', '0766667777', 'Machine Learning', 4200.00, 3, 4.6, '2026-03-15'),
('Ravindu Jayasuriya', 'ravindu.j@gmail.com', '0777778888', 'Generative AI', 5800.00, 5, 4.8, '2026-04-02'),
('Dilini Samarasinghe', 'dilini.s@gmail.com', '0718889999', 'Data Analytics', 4000.00, 2, 4.4, '2026-04-20'),
('Thilina Rathnayake', 'thilina.r@gmail.com', '0769990000', 'Computer Vision', 5200.00, 4, 4.7, '2026-05-06'),
('Methmi Gunawardena', 'methmi.g@gmail.com', '0770001111', 'Natural Language Processing', 4600.00, 3, 4.6, '2026-05-25');
GO

INSERT INTO AppUser (Email, PasswordHash, Role, ClientID, FreelancerID) VALUES
('demo.client@example.com', 'scrypt:32768:8:1$HxF7LDlFE9hooF64$635ae6cc37e7fd1a5178c958187b15f7d6965d528e1d57650a2590fb000f8571bda2667de4e8234c8b9b63342e030b068badd287e3d09dfeb3f890a94d464c53', 'Client', 1, NULL),
('demo.freelancer@example.com', 'scrypt:32768:8:1$bjaHegLaPs6jyojf$6835e27b72db6d8e94b6cac810b60aa66ece0a192268d97f72bea35832e43d906890f30194f8d69da1ec7cbaed7f331c043b6ef6f4f612f1e454834d7155ca3e', 'Freelancer', NULL, 1),
('nadeesha@colombotech.lk', 'scrypt:32768:8:1$1HbDD5BI8UE96622$b4b6fcb9e84765c66c26fcefebd31f19b132be5faf25bc147dc03f47c43286b159488bd620dd54ddcb37f20f29114e18ad5330ba4e2ec64bc599d0eb52668c3b', 'Client', 2, NULL),
('ruwan@ceylonfresh.lk', 'scrypt:32768:8:1$3Wz4aDN2YTCdXXfd$d32e04cacdfe5b63d40b3ac42189fb9048fcaba071ee7264a6745523ee43eea8dead3f6388aa589eeef88976d2824f9b866a1b370ddb0b6204b8dde51956d3d8', 'Client', 3, NULL),
('tharushi@islandhotels.lk', 'scrypt:32768:8:1$RemHxN3DizWDRiZn$b5f6e44c2f6e39d859075af4b6462bfaf62919b7d87a6e74827f4755de2afb98b8dbe9fe4974f3711e840996e7614eed8b10dcd1bee785852469b1b98373f9ae', 'Client', 4, NULL),
('sarah@globalretail.com', 'scrypt:32768:8:1$yLNiQyq8r0Iej3pS$60dcf69e392b4c85ee8c7783414d3339f70d0dfc753ecce90e2f984562991a444cd7ea5a41b9fd064690eb131d8fe47c618460fedf7ec0d9fb0c6dd38564f342', 'Client', 5, NULL),
('sanduni.w@gmail.com', 'scrypt:32768:8:1$ZEiQ6SOuHXTxfPYW$80363f5f25d957db0e81b79ff26b2242a08e92755286a9cec73326f29bd1a31d958b33d62f61903f7051d9ed3bf63c2f5029ddd07aa47f5fcba682f4f7ba0630', 'Freelancer', NULL, 2),
('hiruna.b@gmail.com', 'scrypt:32768:8:1$XmUC5RxxHwwT62fI$8a392c74d0378de0998a5981aabc2f7e55ea4c7516e1e6b34308041f1e09eb4045f9606c32c4b4591ba7d344f23413075a9b9d557b7f55b74a100b2ef6e3a9d7', 'Freelancer', NULL, 3),
('anushka.f@gmail.com', 'scrypt:32768:8:1$xdduoUB4AHTS9Zal$0fbedd1967f23b8a25b7f63abe7a6ca6ce5629a24956ea24d7176acf2e519ce54629bb90dc08c0bf6725b920232671d53f6215eaeb4c998880d5670b2a646059', 'Freelancer', NULL, 4),
('pasindu.h@gmail.com', 'scrypt:32768:8:1$Ketqy9l6qANFZSp4$eb3779f0a1dda17b642e3ece9d15eff85b5fa1259b8eacdb0f80cea10295fba42a3582b681984860f8530084522a6c7145a7081a53058161d7253714695b24a4', 'Freelancer', NULL, 5),
('demo.admin@example.com', 'scrypt:32768:8:1$HxF7LDlFE9hooF64$635ae6cc37e7fd1a5178c958187b15f7d6965d528e1d57650a2590fb000f8571bda2667de4e8234c8b9b63342e030b068badd287e3d09dfeb3f890a94d464c53', 'Admin', NULL, NULL);
GO

INSERT INTO AISkill (SkillName, Category, Description) VALUES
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
('Predictive Analytics', 'Data Analytics', 'Forecasting sales, demand and trends from past data');
GO

INSERT INTO AIService (ServiceName, Category, Description, BasePrice) VALUES
('Custom Chatbot Development', 'Natural Language Processing', 'A chatbot for your website or online store', 120000.00),
('Image Classification Model', 'Computer Vision', 'Classify images, e.g. diseased tea leaves or products', 180000.00),
('Sales Forecasting Dashboard', 'Data Analytics', 'Predict future sales and show them in a dashboard', 95000.00),
('LLM Fine-tuning Service', 'Generative AI', 'Fine-tune an LLM on your own company data', 250000.00),
('Medical Image Analysis', 'Deep Learning', 'Detect problems in X-rays and medical scans', 300000.00),
('Sentiment Analysis Service', 'Natural Language Processing', 'Find out what customers think from reviews and social media', 80000.00),
('Product Recommendation Engine', 'Machine Learning', 'Recommend products to customers like Amazon does', 140000.00),
('Object Detection System', 'Computer Vision', 'Detect vehicles, people or objects in video', 200000.00),
('AI Voice Assistant', 'Generative AI', 'A voice assistant for bookings and customer questions', 160000.00),
('Fraud Detection Model', 'Machine Learning', 'Spot unusual or fraudulent transactions automatically', 220000.00);
GO

INSERT INTO FreelancerSkill (FreelancerID, SkillID) VALUES
(1, 4), (1, 11), (1, 7),
(2, 5), (2, 9), (2, 2),
(3, 8), (3, 12), (3, 1),
(4, 6), (4, 7), (4, 10),
(5, 2), (5, 3), (5, 9),
(6, 1), (6, 12),
(7, 6), (7, 10), (7, 7),
(8, 8), (8, 12),
(9, 5), (9, 9),
(10, 4), (10, 11);
GO

INSERT INTO FreelancerService (FreelancerID, ServiceID) VALUES
(1, 1), (1, 6),
(2, 2), (2, 8),
(3, 3),
(4, 4), (4, 9),
(5, 5), (5, 2),
(6, 7), (6, 10),
(7, 4), (7, 9),
(8, 3),
(9, 8);
GO

INSERT INTO Project (ClientID, Title, Description, Category, Budget, Status, PostedDate, Deadline) VALUES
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
(9, 'Resume screening AI for HR', 'Rank job applications automatically so HR can shortlist faster.', 'Natural Language Processing', 110000.00, 'Completed', '2026-09-20', '2026-12-01');
GO

INSERT INTO ProjectRequirement (ProjectID, RequirementText, Priority) VALUES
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
(12, 'Do not use gender or age in the ranking', 'High');
GO

INSERT INTO Proposal (ProjectID, FreelancerID, CoverLetter, ProposedAmount, ProposedDurationDays, Status, SubmittedDate) VALUES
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
(10, 10, 'I studied fraud detection and built a demo model with 96 percent accuracy.', 210000.00, 65, 'Pending', '2026-09-12'),
(11, 3, 'I have worked with satellite images and crop data for a university project.', 170000.00, 70, 'Accepted', '2026-09-17'),
(12, 4, 'I built a CV screening tool for a recruitment company last year.', 105000.00, 35, 'Accepted', '2026-09-22');
GO

INSERT INTO Assignment (ProjectID, ProposalID, FreelancerID, ClientID, StartDate, EndDate, Status, AmountPaid) VALUES
(1, 1, 1, 1, '2026-06-15', '2026-08-10', 'Completed', 0.00),
(2, 3, 3, 1, '2026-06-20', '2026-09-15', 'Completed', 0.00),
(3, 5, 5, 2, '2026-07-05', NULL, 'In Progress', 0.00),
(4, 6, 6, 4, '2026-07-15', NULL, 'Assigned', 0.00),
(5, 7, 7, 6, '2026-07-25', NULL, 'In Progress', 0.00),
(6, 8, 2, 3, '2026-08-05', '2026-10-01', 'Completed', 0.00),
(7, 9, 8, 5, '2026-08-16', NULL, 'Assigned', 0.00),
(8, 10, 9, 8, '2026-08-25', NULL, 'Assigned', 0.00),
(11, 13, 3, 7, '2026-09-20', NULL, 'Assigned', 0.00),
(12, 14, 4, 9, '2026-09-25', '2026-12-01', 'Completed', 0.00);
GO

INSERT INTO Payment (AssignmentID, ProjectID, ClientID, FreelancerID, Amount, PaymentDate, PaymentMethod, PaymentStatus) VALUES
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
(8, 8, 8, 9, 97500.00, '2026-10-25', 'Bank Transfer', 'Pending');
GO

INSERT INTO Review (ProjectID, ReviewerType, ReviewerID, RevieweeID, Rating, Comment, ReviewDate) VALUES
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
(7, 'Client', 5, 8, 4, 'Helpful freelancer, good communication.', '2026-09-15');
GO

UPDATE Project SET Status = 'Completed'   WHERE ProjectID IN (1, 2, 6, 12);
UPDATE Project SET Status = 'In Progress' WHERE ProjectID IN (3, 5);
UPDATE Project SET Status = 'Assigned'    WHERE ProjectID IN (4, 7, 8, 11);
UPDATE Project SET Status = 'Open'        WHERE ProjectID IN (9, 10);
GO

CREATE TRIGGER trg_Assignment_Insert_UpdateProjectStatus
ON Assignment
AFTER INSERT
AS
BEGIN
    UPDATE Project
    SET Status = 'Assigned'
    WHERE ProjectID IN (SELECT ProjectID FROM inserted);
END;
GO

CREATE TRIGGER trg_Payment_Insert_UpdateAmountPaid
ON Payment
AFTER INSERT
AS
BEGIN
    UPDATE Assignment
    SET AmountPaid = Assignment.AmountPaid + inserted.Amount
    FROM Assignment
    INNER JOIN inserted ON Assignment.AssignmentID = inserted.AssignmentID
    WHERE inserted.PaymentStatus = 'Paid';
END;
GO

CREATE FUNCTION fn_CalculateProjectFee (@ProjectID INT)
RETURNS DECIMAL(10,2)
AS
BEGIN
    DECLARE @Fee DECIMAL(10,2);
    SELECT @Fee = Budget * 1.10 FROM Project WHERE ProjectID = @ProjectID;
    IF @Fee IS NULL
        SET @Fee = 0;
    RETURN @Fee;
END;
GO

CREATE FUNCTION fn_GetFreelancerAverageRating (@FreelancerID INT)
RETURNS DECIMAL(3,2)
AS
BEGIN
    DECLARE @AvgRating DECIMAL(3,2);
    SELECT @AvgRating = AVG(CAST(Rating AS DECIMAL(3,2)))
    FROM Review
    WHERE RevieweeID = @FreelancerID AND ReviewerType = 'Client';
    IF @AvgRating IS NULL
        SET @AvgRating = 0;
    RETURN @AvgRating;
END;
GO

CREATE VIEW vw_FreelancerProjectSummary AS
SELECT
    f.FreelancerID,
    f.FullName,
    f.Specialization,
    f.Rating AS CurrentRating,
    COUNT(a.AssignmentID) AS TotalProjects,
    SUM(CASE WHEN a.Status = 'Completed' THEN 1 ELSE 0 END) AS CompletedProjects,
    ISNULL(SUM(p.Amount), 0) AS TotalEarnings
FROM Freelancer f
LEFT JOIN Assignment a ON f.FreelancerID = a.FreelancerID
LEFT JOIN Payment p ON a.AssignmentID = p.AssignmentID AND p.PaymentStatus = 'Paid'
GROUP BY f.FreelancerID, f.FullName, f.Specialization, f.Rating;
GO

CREATE VIEW vw_ClientProjectSummary AS
SELECT
    c.ClientID,
    c.CompanyName,
    COUNT(pr.ProjectID) AS TotalProjects,
    SUM(CASE WHEN pr.Status = 'Open' THEN 1 ELSE 0 END) AS OpenProjects,
    SUM(CASE WHEN pr.Status = 'Completed' THEN 1 ELSE 0 END) AS CompletedProjects,
    ISNULL(SUM(p.Amount), 0) AS TotalSpent
FROM Client c
LEFT JOIN Project pr ON c.ClientID = pr.ClientID
LEFT JOIN Payment p ON pr.ProjectID = p.ProjectID AND p.PaymentStatus = 'Paid'
GROUP BY c.ClientID, c.CompanyName;
GO

CREATE VIEW vw_ProjectPaymentSummary AS
SELECT
    pr.ProjectID,
    pr.Title,
    pr.Category,
    pr.Budget,
    ISNULL(SUM(p.Amount), 0) AS TotalPaid,
    COUNT(p.PaymentID) AS PaymentCount,
    pr.Budget - ISNULL(SUM(p.Amount), 0) AS OutstandingAmount
FROM Project pr
LEFT JOIN Payment p ON pr.ProjectID = p.ProjectID AND p.PaymentStatus = 'Paid'
GROUP BY pr.ProjectID, pr.Title, pr.Category, pr.Budget;
GO

CREATE PROCEDURE sp_RegisterProject
    @ClientID INT,
    @Title VARCHAR(150),
    @Description VARCHAR(500),
    @Category VARCHAR(50),
    @Budget DECIMAL(10,2),
    @Deadline DATE
AS
BEGIN
    INSERT INTO Project (ClientID, Title, Description, Category, Budget, Status, PostedDate, Deadline)
    VALUES (@ClientID, @Title, @Description, @Category, @Budget, 'Open', CAST(GETDATE() AS DATE), @Deadline);

    SELECT SCOPE_IDENTITY() AS NewProjectID;
END;
GO

CREATE PROCEDURE sp_GetFreelancersBySkill
    @SkillName VARCHAR(100)
AS
BEGIN
    SELECT f.FreelancerID, f.FullName, f.Email, f.Specialization,
           f.HourlyRate, f.ExperienceYears, f.Rating, s.SkillName
    FROM Freelancer f
    INNER JOIN FreelancerSkill fs ON f.FreelancerID = fs.FreelancerID
    INNER JOIN AISkill s ON fs.SkillID = s.SkillID
    WHERE s.SkillName LIKE '%' + @SkillName + '%'
    ORDER BY f.Rating DESC;
END;
GO

CREATE PROCEDURE sp_GeneratePaymentReport
    @StartDate DATE,
    @EndDate DATE
AS
BEGIN
    SELECT
        p.PaymentID,
        pr.Title AS ProjectTitle,
        c.CompanyName AS ClientName,
        f.FullName AS FreelancerName,
        p.Amount,
        p.PaymentDate,
        p.PaymentMethod,
        p.PaymentStatus
    FROM Payment p
    INNER JOIN Project pr ON p.ProjectID = pr.ProjectID
    INNER JOIN Client c ON p.ClientID = c.ClientID
    INNER JOIN Freelancer f ON p.FreelancerID = f.FreelancerID
    WHERE p.PaymentDate BETWEEN @StartDate AND @EndDate
    ORDER BY p.PaymentDate;

    SELECT SUM(Amount) AS TotalRevenue
    FROM Payment
    WHERE PaymentDate BETWEEN @StartDate AND @EndDate
      AND PaymentStatus = 'Paid';
END;
GO

SELECT 'Client' AS TableName, COUNT(*) AS TotalRows FROM Client
UNION ALL SELECT 'Freelancer', COUNT(*) FROM Freelancer
UNION ALL SELECT 'AISkill', COUNT(*) FROM AISkill
UNION ALL SELECT 'AIService', COUNT(*) FROM AIService
UNION ALL SELECT 'Project', COUNT(*) FROM Project
UNION ALL SELECT 'Proposal', COUNT(*) FROM Proposal
UNION ALL SELECT 'Assignment', COUNT(*) FROM Assignment
UNION ALL SELECT 'Payment', COUNT(*) FROM Payment
UNION ALL SELECT 'Review', COUNT(*) FROM Review
UNION ALL SELECT 'FreelancerSkill', COUNT(*) FROM FreelancerSkill
UNION ALL SELECT 'FreelancerService', COUNT(*) FROM FreelancerService
UNION ALL SELECT 'ProjectRequirement', COUNT(*) FROM ProjectRequirement
UNION ALL SELECT 'AppUser', COUNT(*) FROM AppUser;
GO

SELECT * FROM vw_FreelancerProjectSummary ORDER BY TotalEarnings DESC;
SELECT * FROM vw_ClientProjectSummary ORDER BY TotalSpent DESC;
SELECT * FROM vw_ProjectPaymentSummary ORDER BY OutstandingAmount DESC;
GO

SELECT ProjectID, Title, Budget,
       dbo.fn_CalculateProjectFee(ProjectID) AS TotalFeeWith10Percent
FROM Project WHERE ProjectID IN (1, 2);
SELECT FreelancerID, FullName,
       dbo.fn_GetFreelancerAverageRating(FreelancerID) AS AverageRating
FROM Freelancer;
GO

EXEC sp_GetFreelancersBySkill @SkillName = 'NLP';
EXEC sp_GeneratePaymentReport @StartDate = '2026-07-01', @EndDate = '2026-12-31';
GO

EXEC sp_RegisterProject
    @ClientID = 2,
    @Title = 'Test project - AI data entry automation',
    @Description = 'Test row created by the test query at the end of the script.',
    @Category = 'Data Analytics',
    @Budget = 50000.00,
    @Deadline = '2027-03-01';
SELECT * FROM Project WHERE Title LIKE 'Test project%';

DELETE FROM Project WHERE Title LIKE 'Test project%';
GO
