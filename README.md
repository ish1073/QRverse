# QRVerse - QR-based Event Attendance Management System

A cloud-ready Django web application for managing college events and tracking attendance using QR codes.

## Features

- **User Authentication & Roles**: Admin, Organizer, and Participant roles
- **Event Management**: Create, update, delete, and view events
- **QR Code Generation**: Automatic QR code generation for each event
- **Participant Registration**: Users can register for events
- **QR-based Attendance**: Scan QR codes or enter event codes to mark attendance
- **Duplicate Prevention**: System prevents duplicate attendance marking
- **Admin Dashboard**: Overview and statistics for organizers
- **Leaderboard**: Attendance-based ranking system
- **Analytics**: Event performance metrics

## Tech Stack

- **Backend**: Django 4.2+
- **Frontend**: Django Templates, Bootstrap 5, Font Awesome
- **Database**: SQLite (development) / MySQL (production)
- **QR Code**: qrcode Python library
- **Authentication**: Django built-in auth

## Installation

### 1. Clone/Download the Project

```bash
cd QRVerse
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Migrations

```bash
python manage.py makemigrations accounts
python manage.py makemigrations events
python manage.py makemigrations attendance
python manage.py migrate
```

### 5. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

### 6. Run Development Server

```bash
python manage.py runserver
```

### 7. Access the Application

- **Main App**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## Project Structure

```
QRVerse/
├── manage.py
├── requirements.txt
├── README.md
├── qrverse/                 # Project configuration
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                # User authentication app
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── events/                  # Event management app
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── attendance/              # Attendance tracking app
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates/               # HTML templates
│   ├── base.html
│   ├── accounts/
│   ├── events/
│   └── attendance/
├── static/                  # Static files
│   ├── css/
│   └── js/
└── media/                   # Uploaded files (QR codes)
    └── qrcodes/
```

## User Roles

| Role | Permissions |
|------|-------------|
| **Admin** | Full access, manage all events, view all analytics |
| **Organizer** | Create/manage own events, view registrations and attendance |
| **Participant** | Browse events, register, mark attendance |

## Usage

### For Organizers:
1. Register/Login with Organizer role
2. Create events from the Dashboard
3. Share the generated QR code with participants
4. View attendance list and analytics

### For Participants:
1. Register/Login with Participant role
2. Browse available events
3. Register for events
4. Scan QR code or enter event code at the event to mark attendance

## Database Models

### UserProfile
- Extends Django User with role field
- Roles: admin, organizer, participant

### Event
- Title, description, date, time, venue
- Organizer (Foreign Key to User)
- Auto-generated unique code and QR code
- Status: upcoming, ongoing, completed, cancelled

### Registration
- Links Users to Events
- Unique constraint on user + event

### Attendance
- Records attendance with timestamp
- Unique constraint prevents duplicates

## Cloud Deployment

The application is cloud-ready for:
- **AWS**: Elastic Beanstalk, EC2
- **Azure**: App Service
- **GCP**: App Engine, Cloud Run

For production:
1. Set `DEBUG = False` in settings.py
2. Configure MySQL database
3. Set a secure `SECRET_KEY`
4. Configure `ALLOWED_HOSTS`
5. Use WhiteNoise for static files

## License

This project is for educational purposes.

## Author

QRVerse - College Event Attendance Management System
