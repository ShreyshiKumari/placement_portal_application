from flask import Flask,render_template,request,redirect,url_for,session,flash
from models import db,Admin,Company,Student,PlacementDrive,Application
from werkzeug.security import generate_password_hash,check_password_hash

app=Flask(__name__)

app.config['SECRET_KEY']='12346'
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///placement.db'


db.init_app(app)

#create predefined admin credentials
def create_admin():
    with app.app_context():
        db.create_all()
        admin = Admin.query.filter_by(username='admin').first()
        if not admin:
            hashed_pwd=generate_password_hash('123456',method='pbkdf2:sha256')
            admin = Admin(username='admin',password=hashed_pwd, email='shivam@gmail.com',role="admin") # type: ignore
            db.session.add(admin)
            db.session.commit()



@app.route('/')
def home():
    return render_template("home.html")


#register route
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']
        email=request.form['email']
        password=request.form['password']
        role=request.form['role']


        #hash the password
        hashed_pwd=generate_password_hash(password,method='pbkdf2:sha256')

        #chek if useername already exists
        if role=='student':
            existing_user=Student.query.filter((Student.name==username) | (Student.email==email)).first()

            if existing_user:
                flash("Username or email already registered","danger")
                return(redirect(url_for('register')))
            
            #creating the new student
            new_stdnt=Student(name=username,email=email,password=hashed_pwd) # type: ignore

            db.session.add(new_stdnt)
            db.session.commit()
            

        
        if role=='company':
            existing_user=Company.query.filter((Company.name==username) | (Company.email==email)).first()

            if existing_user:
                flash("Username or email already registered","danger")
                return(redirect(url_for('register')))

            #creating the new company
            new_comp=Company(name=username,email=email,password=hashed_pwd) # type: ignore

            db.session.add(new_comp)
            db.session.commit()

        flash("Registration successful,Please log in","success")
        return redirect(url_for('login'))

    return render_template('register.html')
    

#login route
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        role=request.form['role']
        username=request.form['username']
        password=request.form['password']
        user=None

        #Get user based on the role
        if role=='admin':
            user=Admin.query.filter_by(username=username).first()

        elif role=='company':
            user=Company.query.filter_by(name=username).first()

        elif role=='student':
            user=Student.query.filter_by(name=username).first()


        #check password and lohin
        if user:
            if check_password_hash(user.password,password):
                if role == 'company' and user.status == 'blocked':
                    flash("Your account has been blocked", "danger")
                    return redirect(url_for('login'))
               
                session['user_id']=user.id
                session['role']=role
                flash(f"Logged in as {role}","success")
                
                # Redirect to respective dashboard
                if role == 'admin':
                    return redirect(url_for('admin_dashboard'))


            else:
                flash("Incorrect password","danger")
                      

        else:
            flash(f'No {role} found with that username',"danger")

    
    return render_template('login.html')


# admin dashboard route
@app.route('/admin_dashboard')
def admin_dashboard():
    # if 'role' not in session or session.get('role') != 'admin':
    #     flash("You are not authorized to access this page", "danger")
    #     return redirect(url_for('login'))
    
    # Fetch data
    students = Student.query.all()
    companies = Company.query.all()
    placement_drives = PlacementDrive.query.all()
    applications = Application.query.all()
    
    return render_template('admin_dashboard.html', 
                         students=students,
                         companies=companies,
                         placement_drives=placement_drives,
                         applications=applications)

       
if __name__=="__main__":
    create_admin()
    app.run(debug=True)