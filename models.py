from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy()

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    role = db.Column(db.String(20), default="admin", nullable=False)

class Company(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(50),unique=True,nullable=False)
    password = db.Column(db.String(128), nullable=False)
    email=db.Column(db.String(100),unique=True,nullable=False)
    website=db.Column(db.String(100),unique=True,nullable=False)
    status=db.Column(db.String(20),nullable=False,default="active")  #active,blacklist
    approval_status=db.Column(db.String(20),nullable=False,default="pending")  #pending,approved,rejected
    role = db.Column(db.String(20), default="company", nullable=False)
    drives=db.relationship('PlacementDrive',backref='created_by')

class Student(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(50),unique=True,nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    college = db.Column(db.String(100), nullable=True)
    cgpa = db.Column(db.Float, nullable=True)
    resume = db.Column(db.String(200), nullable=True)  # File path to resume
    bio = db.Column(db.String(500), nullable=True)
    status=db.Column(db.String(20),nullable=False,default="active")   #active,blacklist
    role = db.Column(db.String(20), default="student", nullable=False)
    applications=db.relationship('Application',backref='student')

class PlacementDrive(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    jobTitle=db.Column(db.String(100),nullable=False)
    description=db.Column(db.String(500),nullable=False)
    eligibility=db.Column(db.String(500),nullable=False)
    deadline=db.Column(db.String(50),nullable=False)
    status=db.Column(db.String(20),nullable=False,default="pending")  #pending,approved,rejected
    compId=db.Column(db.Integer,db.ForeignKey('company.id'))
    salary = db.Column(db.String(50), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    applications=db.relationship('Application',backref='placement_drive')

class Application(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    date=db.Column(db.String(20),nullable=False)
    status=db.Column(db.String(20),default="applied")  #applied/shortlisted/rejected/placed
    stdId=db.Column(db.Integer,db.ForeignKey('student.id'))
    driveId=db.Column(db.Integer,db.ForeignKey('placement_drive.id'))
    compId=db.Column(db.Integer,db.ForeignKey('company.id'))