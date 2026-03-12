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
    role = db.Column(db.String(20), default="company", nullable=False)
    drives=db.relationship('PlacementDrive',backref='created_by')

class Student(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(50),unique=True,nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    status=db.Column(db.String(20),nullable=False,default="active")   #active,blacklist
    role = db.Column(db.String(20), default="student", nullable=False)

class PlacementDrive(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    jobTitle=db.Column(db.String(100),nullable=False)
    description=db.Column(db.String(500),nullable=False)
    eligibility=db.Column(db.String(500),nullable=False)
    deadline=db.Column(db.String(50),nullable=False)
    status=db.Column(db.String(20),nullable=False)  #approval by admin
    compId=db.Column(db.Integer,db.ForeignKey('company.id'))

class Application(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    date=db.Column(db.String(20),nullable=False)
    status=db.Column(db.String(20),default="applied")  #applied/shortlisted/rejected
    stdId=db.Column(db.Integer,db.ForeignKey('student.id'))
    compId=db.Column(db.Integer,db.ForeignKey('company.id'))