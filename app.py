import os
from flask import Flask,render_template,request,redirect,url_for,session,flash
from models import db,Admin,Company,Student,PlacementDrive,Application
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import datetime
from functools import wraps

app=Flask(__name__, static_folder='static', static_url_path='/static')

# Secret key configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', '12346')

# Database configuration (PostgreSQL for Vercel/production or fallback SQLite)
database_url = os.environ.get('DATABASE_URL', 'sqlite:///placement.db')
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Decorators
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session.get('role') != 'admin':
            flash("You must be logged in as an admin to access this page", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session.get('role') != 'student':
            flash("You must be logged in as a student to access this page", "danger")
            return redirect(url_for('login'))
        # Check active/blacklist database status
        student_id = session.get('user_id')
        student = db.session.get(Student, student_id)
        if not student or student.status == 'blacklist':
            session.clear()
            flash("Your account is blacklisted or no longer exists.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def company_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session.get('role') != 'company':
            flash("You must be logged in as a company to access this page", "danger")
            return redirect(url_for('login'))
        # Check active/blacklist/approval status
        company_id = session.get('user_id')
        company = db.session.get(Company, company_id)
        if not company or company.status == 'blacklist':
            session.clear()
            flash("Your account has been blacklisted.", "danger")
            return redirect(url_for('login'))
        if company.approval_status != 'approved':
            session.clear()
            flash("Your account is pending admin approval.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Create tables and predefined admin credentials
def init_db():
    try:
        with app.app_context():
            db.create_all()
            admin = Admin.query.filter_by(username='admin').first()
            if not admin:
                hashed_pwd=generate_password_hash('123456',method='pbkdf2:sha256')
                admin = Admin(username='admin',password=hashed_pwd, email='shivam@gmail.com',role="admin") # type: ignore
                db.session.add(admin)
                db.session.commit()
    except Exception as e:
        print(f"Database initialization error: {e}")

# Run database initialization on startup so it executes in serverless environments
init_db()



@app.route('/')
def home():
    return render_template("home.html")

@app.route('/gateway')
def gateway():
    return render_template('gateway.html')


#1.Registration Route
@app.route('/register/student', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # Hash the password
        hashed_pwd = generate_password_hash(password, method='pbkdf2:sha256')

        # Check if username or email already exists
        existing_user = Student.query.filter((Student.name == username) | (Student.email == email)).first()

        if existing_user:
            flash("Username or email already registered", "danger")
            return redirect(url_for('student_register'))
        
        # optional fields
        phone = request.form.get("phone", '')
        college = request.form.get('college', '')
        bio = request.form.get('bio', '')
        cgpa = request.form.get('cgpa', '')
        
        
        # Cgpa conversuion
        cgpa_value = None
        if cgpa:
            try:
                cgpa_value = float(cgpa)
            except ValueError:
                flash("Invalid CGPA format", "warning")
        
        # Create the new student
        new_student = Student(
            name=username,
            email=email,
            password=hashed_pwd,
            phone=phone if phone else None,
            college=college if college else None,
            cgpa=cgpa_value,
            bio=bio if bio else None
        )  

        db.session.add(new_student)
        db.session.commit()

        flash("Student registration successful! Please log in.", "success")
        return redirect(url_for('login'))

    return render_template('student_register.html')


#2.Registration Route
@app.route('/register/company', methods=['GET', 'POST'])
def company_register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        website = request.form.get('website', '')

        # Hash the password
        hashed_pwd = generate_password_hash(password, method='pbkdf2:sha256')

        # Check if username or email already exists
        existing_user = Company.query.filter((Company.name == username) | (Company.email == email)).first()

        if existing_user:
            flash("Username or email already registered", "danger")
            return redirect(url_for('company_register'))

        # Create the new company
        new_company = Company(
            name=username,
            email=email,
            password=hashed_pwd,
            website=website
        ) 

        db.session.add(new_company)
        db.session.commit()

        flash("Company registration successful! Please log in.", "success")
        return redirect(url_for('login'))

    return render_template('company_register.html')
    

#login route
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        role=request.form['role']
        username=request.form['username']
        password=request.form['password']
        user=None

        #Get user
        if role=='admin':
            user=Admin.query.filter_by(username=username).first()

        elif role=='company':
            user=Company.query.filter_by(name=username).first()

        elif role=='student':
            user=Student.query.filter_by(name=username).first()


        #check password and login
        if user:
            if check_password_hash(user.password,password):
                if role == 'company' and user.status == 'blacklist':
                    flash("Your account has been blacklisted", "danger")
                    return redirect(url_for('login'))
                
                if role == 'company' and user.approval_status != 'approved':
                    flash("Your account is pending admin approval", "danger")
                    return redirect(url_for('login'))

                if role == 'student' and user.status == 'blacklist':
                    flash("Your account has been blacklisted", "danger")
                    return redirect(url_for('login'))
               
                session['user_id']=user.id
                session['role']=role
                flash(f"Logged in as {role}","success")
                
                # Redirect to respective dashboard
                if role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif role == 'company':
                    return redirect(url_for('company_dashboard'))
                elif role == 'student':
                    return redirect(url_for('student_dashboard'))


            else:
                flash("Incorrect password","danger")
                      

        else:
            flash(f'No {role} found with that username',"danger")

    
    return render_template('login.html')


# admin dashboard route
@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    search_query = request.args.get('search', '')
    
    # Fetch stats
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    pending_companies = Company.query.filter_by(approval_status='pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='pending').count()
    
    # Fetch all data
    if search_query:
        students = Student.query.filter(
            (Student.name.ilike(f"%{search_query}%")) |
            (Student.email.ilike(f"%{search_query}%"))
        ).all()
        
        companies = Company.query.filter(
            (Company.name.ilike(f"%{search_query}%")) |
            (Company.email.ilike(f"%{search_query}%"))
        ).all()
        
        placement_drives = PlacementDrive.query.filter(
            (PlacementDrive.jobTitle.ilike(f"%{search_query}%")) |
            (PlacementDrive.description.ilike(f"%{search_query}%"))
        ).all()
    else:
        students = Student.query.all()
        companies = Company.query.all()
        placement_drives = PlacementDrive.query.all()
    
    applications = Application.query.all()
    
    return render_template('admin_dashboard.html',
                         total_students=total_students,
                         total_companies=total_companies,
                         total_drives=total_drives,
                         pending_companies=pending_companies,
                         pending_drives=pending_drives,
                         students=students,
                         companies=companies,
                         placement_drives=placement_drives,
                         applications=applications,
                         search_query=search_query)





# Student Dashboard Route
@app.route('/student_dashboard')
@student_required
def student_dashboard():
    student_id = session.get('user_id')
    student = Student.query.get(student_id)
    
    # Get stats
    total_applications = Application.query.filter_by(stdId=student_id).count()
    approved_drives = PlacementDrive.query.filter_by(status='approved').count()
    
    # Get recent applications
    recent_applications = Application.query.filter_by(stdId=student_id).limit(5).all()
    
    return render_template('student_dashboard.html', 
                         student=student,
                         total_applications=total_applications,
                         approved_drives=approved_drives,
                         recent_applications=recent_applications)


# View all placement drives
@app.route('/placement_drives')
@student_required
def placement_drives():
    drives = PlacementDrive.query.filter_by(status='approved').all()
    
    student_id = session.get('user_id')
    applied_drive_ids = [app.driveId for app in Application.query.filter_by(stdId=student_id).all()]
    
    return render_template('placement_drives.html', 
                         drives=drives,
                         applied_drive_ids=applied_drive_ids)


# View student profile
@app.route('/student_profile')
@student_required
def student_profile():
    student_id = session.get('user_id')
    student = Student.query.get(student_id)
    return render_template('student_profile.html', student=student)


# Update student profile
@app.route('/update_profile', methods=['GET', 'POST'])
@student_required
def update_profile():
    student_id = session.get('user_id')
    student = db.session.get(Student, student_id)
    
    if request.method == 'POST':
        student.phone = request.form.get('phone', '')
        student.college = request.form.get('college', '')
        
        cgpa_str = request.form.get('cgpa')
        if cgpa_str:
            try:
                student.cgpa = float(cgpa_str)
            except ValueError:
                flash("Invalid CGPA format", "warning")
                return redirect(url_for('update_profile'))
        else:
            student.cgpa = None
            
        student.bio = request.form.get('bio', '')
        
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for('student_profile'))
    
    return render_template('update_profile.html', student=student)


# Apply for placement drive
@app.route('/apply_drive/<int:drive_id>', methods=['POST'])
@student_required
def apply_drive(drive_id):
    student_id = session.get('user_id')
    
    # Check if already applied
    existing_application = Application.query.filter_by(
        stdId=student_id,
        driveId=drive_id
    ).first()
    
    if existing_application:
        flash("You have already applied for this drive", "warning")
        return redirect(url_for('placement_drives'))
    
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        flash("Placement drive not found", "danger")
        return redirect(url_for('placement_drives'))
    
    # Create application
    new_application = Application(
        date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        status='applied',
        stdId=student_id,
        driveId=drive_id,
        compId=drive.compId
    )
    
    db.session.add(new_application)
    db.session.commit()
    
    flash(f"Successfully applied for {drive.jobTitle}!", "success")
    return redirect(url_for('placement_drives'))


# View application status
@app.route('/application_status')
@student_required
def application_status():
    student_id = session.get('user_id')
    applications = Application.query.filter_by(stdId=student_id).all()
    
    # Enrich applications with drive and company details
    app_details = []
    for app in applications:
        drive = PlacementDrive.query.get(app.driveId)
        company = Company.query.get(app.compId)
        app_details.append({
            'application': app,
            'drive': drive,
            'company': company
        })
    
    return render_template('application_status.html', app_details=app_details)


# View placement history
@app.route('/placement_history')
@student_required
def placement_history():
    student_id = session.get('user_id')
    
    # Get all placed applications
    placed_applications = Application.query.filter_by(
        stdId=student_id,
        status='placed'
    ).all()
    
    # Enrich with details
    history = []
    for app in placed_applications:
        drive = PlacementDrive.query.get(app.driveId)
        company = Company.query.get(app.compId)
        history.append({
            'application': app,
            'drive': drive,
            'company': company
        })
    
    return render_template('placement_history.html', history=history)

# Approve/Reject Company Registrations
@app.route('/admin/approve_companies')
@admin_required
def approve_companies():
    pending_companies = Company.query.filter_by(approval_status='pending').all()
    approved_companies = Company.query.filter_by(approval_status='approved').all()
    rejected_companies = Company.query.filter_by(approval_status='rejected').all()
    
    return render_template('approve_companies.html',
                          pending=pending_companies,
                          approved=approved_companies,
                          rejected=rejected_companies)


@app.route('/admin/approve_company/<int:company_id>', methods=['POST'])
@admin_required
def approve_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.approval_status = 'approved'
        db.session.commit()
        flash(f"Company {company.name} has been approved", "success")
    else:
        flash("Company not found", "danger")
    
    return redirect(url_for('approve_companies'))


@app.route('/admin/reject_company/<int:company_id>', methods=['POST'])
@admin_required
def reject_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.approval_status = 'rejected'
        db.session.commit()
        flash(f"Company {company.name} has been rejected", "danger")
    else:
        flash("Company not found", "danger")
    
    return redirect(url_for('approve_companies'))


# Approve/Reject Placement Drives
@app.route('/admin/approve_drives')
@admin_required
def approve_drives():
    pending_drives = PlacementDrive.query.filter_by(status='pending').all()
    approved_drives = PlacementDrive.query.filter_by(status='approved').all()
    rejected_drives = PlacementDrive.query.filter_by(status='rejected').all()
    
    # Enrich with company details
    pending_list = []
    approved_list = []
    rejected_list = []
    
    for drive in pending_drives:
        company = Company.query.get(drive.compId)
        pending_list.append({'drive': drive, 'company': company})
    
    for drive in approved_drives:
        company = Company.query.get(drive.compId)
        approved_list.append({'drive': drive, 'company': company})
    
    for drive in rejected_drives:
        company = Company.query.get(drive.compId)
        rejected_list.append({'drive': drive, 'company': company})
    
    return render_template('approve_drives.html',
                          pending=pending_list,
                          approved=approved_list,
                          rejected=rejected_list)


@app.route('/admin/approve_drive/<int:drive_id>', methods=['POST'])
@admin_required
def approve_drive(drive_id):
    drive = PlacementDrive.query.get(drive_id)
    if drive:
        drive.status = 'approved'
        db.session.commit()
        flash(f"Placement drive {drive.jobTitle} has been approved", "success")
    else:
        flash("Placement drive not found", "danger")
    
    return redirect(url_for('approve_drives'))


@app.route('/admin/reject_drive/<int:drive_id>', methods=['POST'])
@admin_required
def reject_drive(drive_id):
    drive = PlacementDrive.query.get(drive_id)
    if drive:
        drive.status = 'rejected'
        db.session.commit()
        flash(f"Placement drive {drive.jobTitle} has been rejected", "danger")
    else:
        flash("Placement drive not found", "danger")
    
    return redirect(url_for('approve_drives'))


# Manage Students
@app.route('/admin/manage_students')
@admin_required
def manage_students():
    search_query = request.args.get('search', '')
    
    if search_query:
        # Try to convert to ID if it's numeric
        try:
            student_id = int(search_query)
            students = Student.query.filter(
                (Student.id == student_id) |
                (Student.name.ilike(f"%{search_query}%")) |
                (Student.email.ilike(f"%{search_query}%"))
            ).all()
        except ValueError:
            # Not numeric, search by name or email only
            students = Student.query.filter(
                (Student.name.ilike(f"%{search_query}%")) |
                (Student.email.ilike(f"%{search_query}%"))
            ).all()
    else:
        students = Student.query.all()
    
    return render_template('manage_students.html', students=students, search_query=search_query)


@app.route('/admin/blacklist_student/<int:student_id>', methods=['POST'])
@admin_required
def blacklist_student(student_id):
    student = Student.query.get(student_id)
    if student:
        student.status = 'blacklist'
        db.session.commit()
        flash(f"Student {student.name} has been blacklisted", "warning")
    else:
        flash("Student not found", "danger")
    
    return redirect(url_for('manage_students'))


@app.route('/admin/unblacklist_student/<int:student_id>', methods=['POST'])
@admin_required
def unblacklist_student(student_id):
    student = Student.query.get(student_id)
    if student:
        student.status = 'active'
        db.session.commit()
        flash(f"Student {student.name} has been unblacklisted", "success")
    else:
        flash("Student not found", "danger")
    
    return redirect(url_for('manage_students'))


@app.route('/admin/delete_student/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):
    student = db.session.get(Student, student_id)
    if student:
        # Delete student's applications first
        Application.query.filter_by(stdId=student_id).delete()
        student_name = student.name
        db.session.delete(student)
        db.session.commit()
        flash(f"Student {student_name} has been deleted", "success")
    else:
        flash("Student not found", "danger")
    
    return redirect(url_for('manage_students'))


# Manage Companies
@app.route('/admin/manage_companies')
@admin_required
def manage_companies():
    search_query = request.args.get('search', '')
    
    if search_query:
        # Try to convert to ID if it's numeric
        try:
            company_id = int(search_query)
            companies = Company.query.filter(
                (Company.id == company_id) |
                (Company.name.ilike(f"%{search_query}%")) |
                (Company.email.ilike(f"%{search_query}%"))
            ).all()
        except ValueError:
            # Not numeric, search by name or email only
            companies = Company.query.filter(
                (Company.name.ilike(f"%{search_query}%")) |
                (Company.email.ilike(f"%{search_query}%"))
            ).all()
    else:
        companies = Company.query.all()
    
    return render_template('manage_companies.html', companies=companies, search_query=search_query)


@app.route('/admin/blacklist_company/<int:company_id>', methods=['POST'])
@admin_required
def blacklist_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.status = 'blacklist'
        db.session.commit()
        flash(f"Company {company.name} has been blacklisted", "warning")
    else:
        flash("Company not found", "danger")
    
    return redirect(url_for('manage_companies'))


@app.route('/admin/unblacklist_company/<int:company_id>', methods=['POST'])
@admin_required
def unblacklist_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.status = 'active'
        db.session.commit()
        flash(f"Company {company.name} has been unblacklisted", "success")
    else:
        flash("Company not found", "danger")
    
    return redirect(url_for('manage_companies'))


@app.route('/admin/delete_company/<int:company_id>', methods=['POST'])
@admin_required
def delete_company(company_id):
    company = db.session.get(Company, company_id)
    if company:
        # Delete company's drives and applications first
        drives = PlacementDrive.query.filter_by(compId=company_id).all()
        for drive in drives:
            Application.query.filter_by(driveId=drive.id).delete()
            db.session.delete(drive)
        
        company_name = company.name
        db.session.delete(company)
        db.session.commit()
        flash(f"Company {company_name} and its drives have been deleted", "success")
    else:
        flash("Company not found", "danger")
    
    return redirect(url_for('manage_companies'))


@app.route('/admin/edit_student/<int:student_id>', methods=['GET', 'POST'])
@admin_required
def edit_student(student_id):
    student = db.session.get(Student, student_id)
    
    if not student:
        flash("Student not found", "danger")
        return redirect(url_for('manage_students'))
    
    if request.method == 'POST':
        student.email = request.form.get('email', student.email)
        student.phone = request.form.get('phone', student.phone)
        student.college = request.form.get('college', student.college)
        
        cgpa_str = request.form.get('cgpa')
        if cgpa_str:
            try:
                student.cgpa = float(cgpa_str)
            except ValueError:
                flash("Invalid CGPA format", "warning")
                return redirect(url_for('edit_student', student_id=student_id))
        else:
            student.cgpa = None
            
        student.bio = request.form.get('bio', student.bio)
        
        db.session.commit()
        flash("Student updated successfully", "success")
        return redirect(url_for('manage_students'))
    
    return render_template('edit_student.html', student=student)


@app.route('/admin/edit_company/<int:company_id>', methods=['GET', 'POST'])
@admin_required
def edit_company(company_id):
    company = Company.query.get(company_id)
    
    if not company:
        flash("Company not found", "danger")
        return redirect(url_for('manage_companies'))
    
    if request.method == 'POST':
        company.email = request.form.get('email', company.email)
        company.website = request.form.get('website', company.website)
        
        db.session.commit()
        flash("Company updated successfully", "success")
        return redirect(url_for('manage_companies'))
    
    return render_template('edit_company.html', company=company)


# ==================== COMPANY ROUTES ====================

# Company Dashboard
@app.route('/company_dashboard')
@company_required
def company_dashboard():
    company_id = session.get('user_id')
    company = Company.query.get(company_id)
    
    # Get stats
    total_drives = PlacementDrive.query.filter_by(compId=company_id).count()
    approved_drives = PlacementDrive.query.filter_by(compId=company_id, status='approved').count()
    total_applications = Application.query.filter_by(compId=company_id).count()
    
    return render_template('company_dashboard.html',
                         company=company,
                         total_drives=total_drives,
                         approved_drives=approved_drives,
                         total_applications=total_applications)


# Create Placement Drive
@app.route('/company/create_drive', methods=['GET', 'POST'])
@company_required
def create_drive():
    if request.method == 'POST':
        company_id = session.get('user_id')
        
        new_drive = PlacementDrive(
            jobTitle=request.form.get('jobTitle'),
            description=request.form.get('description'),
            eligibility=request.form.get('eligibility'),
            deadline=request.form.get('deadline'),
            salary=request.form.get('salary'),
            location=request.form.get('location'),
            compId=company_id,
            status='pending'
        )
        
        db.session.add(new_drive)
        db.session.commit()
        
        flash("Placement drive created successfully! ", "success")
        return redirect(url_for('company_drives'))
    
    return render_template('create_drive.html')


# View Company's Drives
@app.route('/company/drives')
@company_required
def company_drives():
    company_id = session.get('user_id')
    drives = PlacementDrive.query.filter_by(compId=company_id).all()
    
    drive_list = []
    for drive in drives:
        app_count = Application.query.filter_by(driveId=drive.id).count()
        drive_list.append({'drive': drive, 'application_count': app_count})
    
    return render_template('company_drives.html', drives=drive_list)


# View Applications for a Drive
@app.route('/company/drive/<int:drive_id>/applications')
@company_required
def drive_applications(drive_id):
    drive = PlacementDrive.query.get(drive_id)
    
    if not drive or drive.compId != session.get('user_id'):
        flash("You don't have access to this drive", "danger")
        return redirect(url_for('company_drives'))
    
    applications = Application.query.filter_by(driveId=drive_id).all()
    
    app_details = []
    for app in applications:
        student = Student.query.get(app.stdId)
        app_details.append({'application': app, 'student': student})
    
    return render_template('drive_applications.html', drive=drive, app_details=app_details)


# Shortlist/Reject Student
@app.route('/company/application/<int:app_id>/shortlist', methods=['POST'])
@company_required
def shortlist_application(app_id):
    app = Application.query.get(app_id)
    
    if not app or app.compId != session.get('user_id'):
        flash("You don't have access to this application", "danger")
        return redirect(url_for('company_drives'))
    
    app.status = 'shortlisted'
    db.session.commit()
    flash("Student has been shortlisted", "success")
    
    return redirect(request.referrer or url_for('company_drives'))


@app.route('/company/application/<int:app_id>/reject', methods=['POST'])
@company_required
def reject_application(app_id):
    app = Application.query.get(app_id)
    
    if not app or app.compId != session.get('user_id'):
        flash("You don't have access to this application", "danger")
        return redirect(url_for('company_drives'))
    
    app.status = 'rejected'
    db.session.commit()
    flash("Student application has been rejected", "danger")
    
    return redirect(request.referrer or url_for('company_drives'))


@app.route('/company/application/<int:app_id>/place', methods=['POST'])
@company_required
def place_student(app_id):
    app = Application.query.get(app_id)
    
    if not app or app.compId != session.get('user_id'):
        flash("You don't have access to this application", "danger")
        return redirect(url_for('company_drives'))
    
    app.status = 'placed'
    db.session.commit()
    flash("Student has been placed", "success")
    
    return redirect(request.referrer or url_for('company_drives'))


# View Applications for Company 
@app.route('/company/applications')
@company_required
def company_applications():
    company_id = session.get('user_id')
    status_filter = request.args.get('status', 'all')
    
    # Get all applications
    if status_filter == 'all':
        applications = Application.query.filter_by(compId=company_id).all()
    else:
        applications = Application.query.filter_by(compId=company_id, status=status_filter).all()
    
    # Enrich applications with student and drive details
    app_details = []
    for app in applications:
        student = Student.query.get(app.stdId)
        drive = PlacementDrive.query.get(app.driveId)
        app_details.append({
            'application': app,
            'student': student,
            'drive': drive
        })
    
    # Get statistics by status
    total_applications = Application.query.filter_by(compId=company_id).count()
    applied_count = Application.query.filter_by(compId=company_id, status='applied').count()
    shortlisted_count = Application.query.filter_by(compId=company_id, status='shortlisted').count()
    rejected_count = Application.query.filter_by(compId=company_id, status='rejected').count()
    placed_count = Application.query.filter_by(compId=company_id, status='placed').count()
    
    return render_template('company_applications.html', 
                         app_details=app_details,
                         status_filter=status_filter,
                         total_applications=total_applications,
                         applied_count=applied_count,
                         shortlisted_count=shortlisted_count,
                         rejected_count=rejected_count,
                         placed_count=placed_count)


@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out", "success")
    return redirect(url_for('home'))

       
if __name__=="__main__":
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting local server at http://127.0.0.1:{port}")
    app.run(debug=True, port=port)