# Placement Portal Application

A web-based placement management system for students to apply for placement drives, track applications, and manage their placements.

## Overview

This application connects students, companies, and administrators to streamline the placement process. Students can browse placement drives, apply for positions, and track their application status. Companies can post placement drives and manage applications. Admins oversee the entire system.

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, Bootstrap
- **Database**: SQLAlchemy with SQLite

## Key Features

- **Student**: Register, create profile, browse drives, apply for positions, track applications, view placement history
- **Company**: Register, create placement drives, manage applications, shortlist/reject/place candidates
- **Admin**: Approve companies/drives, manage users, blacklist accounts, view dashboard

## Database

- **Student**: Name, email, phone, college, CGPA, resume, bio
- **Company**: Name, email, website, status, approval status
- **PlacementDrive**: Job title, description, eligibility, deadline, salary, location
- **Application**: Date, status, student/company/drive references
