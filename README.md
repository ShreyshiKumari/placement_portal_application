# Placement Portal Application

A Flask-based placement portal that connects students, companies, and administrators for placement drive management, applications, and tracking.

## Overview

This application supports three user roles:
- **Students**: Register, build a profile, browse approved placement drives, apply, and track application status.
- **Companies**: Register, create placement drives, view applications, shortlist/reject candidates, and mark placed students.
- **Administrators**: Approve or reject new companies and placement drives, manage users, blacklist accounts, and monitor system statistics.

## Technology Stack

- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML/CSS
- Bootstrap (via templates)

## Project Structure

```
placement_portal_application/
├── app.py
├── models.py
├── requirements.txt
├── README.md
├── instance/                # SQLite database and instance files
├── screenshots/             # Project screenshots
├── static/
│   ├── css/
│   │   ├── admindashboard.css
│   │   ├── application_status.css
│   │   ├── company_dashboard.css
│   │   ├── company_registration.css
│   │   ├── gateway.css
│   │   ├── home.css
│   │   ├── login.css
│   │   ├── placement_drives.css
│   │   ├── placement_history.css
│   │   ├── student_dashboard.css
│   │   ├── student_profile.css
│   │   ├── student_registration.css
│   │   ├── update_drive.css
│   │   ├── update_profile.css
│   │   └── company_registration.css
│   ├── images/
│   └── resumes/
└── templates/
    ├── admin_dashboard.html
    ├── application_status.html
    ├── approve_companies.html
    ├── approve_drives.html
    ├── base.html
    ├── company_applications.html
    ├── company_dashboard.html
    ├── company_drives.html
    ├── company_register.html
    ├── create_drive.html
    ├── drive_applications.html
    ├── edit_company.html
    ├── edit_student.html
    ├── gateway.html
    ├── home.html
    ├── login.html
    ├── manage_companies.html
    ├── manage_students.html
    ├── placement_drives.html
    ├── placement_history.html
    ├── student_dashboard.html
    ├── student_profile.html
    ├── student_register.html
    └── update_profile.html
```

## Models and Database Schema

- **Admin**: `id`, `username`, `password`, `email`, `role`
- **Company**: `id`, `name`, `email`, `password`, `website`, `status`, `approval_status`, `role`
- **Student**: `id`, `name`, `email`, `password`, `phone`, `college`, `cgpa`, `resume`, `bio`, `status`, `role`
- **PlacementDrive**: `id`, `jobTitle`, `description`, `eligibility`, `deadline`, `salary`, `location`, `status`, `compId`
- **Application**: `id`, `date`, `status`, `stdId`, `driveId`, `compId`

## Key Features

- Student registration and login
- Company registration and login
- Admin login with company and drive approval workflows
- Student profile view and edit
- Creation and approval of placement drives
- Student application tracking and history
- Company application review, shortlist/reject/place actions
- Admin user management and blacklist support

## Setup and Installation

1. Clone the repository or download the project files.
2. Create and activate a Python virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python3 app.py
   ```
5. Open the browser at `http://127.0.0.1:5000`

## Usage

- Visit the home page and choose a role from the gateway.
- Register as a student or company.
- Log in with the selected role.
- Admins can approve pending companies and drives, manage users, and monitor stats.
- Companies can create drives and manage applications.
- Students can browse drives, apply, and view application status.

## Notes

- The application uses SQLite via `SQLALCHEMY_DATABASE_URI='sqlite:///placement.db'`.
- Passwords are hashed using Werkzeug security.
- An initial admin user is created automatically on first startup if one does not exist.
- The default `SECRET_KEY` is hard-coded and should be updated for production.
- Uploaded resumes are stored in `static/resumes/` if resume upload functionality is used in templates.

## Requirements

See `requirements.txt` for package versions.

