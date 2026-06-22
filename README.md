# Hospital Management System API

## Project Overview

A Hospital Management System REST API built using Django REST Framework (DRF). The system provides user management, doctor and patient management, appointment scheduling, prescription handling, medicine management, and billing functionalities with JWT authentication and role-based access control.

---

## Technologies Used

* Python 3
* Django
* Django REST Framework (DRF)
* JWT Authentication (SimpleJWT)
* SQLite / PostgreSQL
* Django Filter
* Swagger Documentation (drf-yasg)

---

## Setup Instructions

### 1. Clone Repository

```bash
git clone <repository-url>
cd hospital_management
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Start Development Server

```bash
python manage.py runserver
```

Server URL:

```text
http://127.0.0.1:8000/
```

---

## Authentication

### Obtain JWT Token

```http
POST /api/token/
```

### Refresh Token

```http
POST /api/token/refresh/
```

### Register User

```http
POST /api/users/register/
```

Supported Roles:

* Admin
* Doctor
* Patient
* Receptionist

---

## API Endpoints

### Users

* GET /api/users/
* POST /api/users/register/

### Departments

* GET /api/departments/
* POST /api/departments/

### Doctors

* GET /api/doctors/
* POST /api/doctors/
* GET /api/doctors/available/

### Patients

* GET /api/patients/
* POST /api/patients/

### Appointments

* GET /api/appointments/
* POST /api/appointments/
* PATCH /api/appointments/{id}/cancel/

### Medicines

* GET /api/medicines/
* POST /api/medicines/
* GET /api/medicines/?search=paracetamol

### Prescriptions

* GET /api/prescriptions/
* POST /api/prescriptions/create_with_medicines/

### Bills

* GET /api/bills/
* POST /api/bills/
* POST /api/bills/{id}/mark_paid/

---

## Features Implemented

* Custom User Model
* Role-Based Access Control
* JWT Authentication
* Doctor CRUD Operations
* Patient CRUD Operations
* Appointment Booking & Cancellation
* Doctor Availability API
* Prescription Management
* Multiple Medicines per Prescription
* Billing Management
* Filtering & Search
* Pagination
* Swagger Documentation
* ReDoc Documentation

---

## API Documentation

Swagger UI

```text
http://127.0.0.1:8000/swagger/
```

ReDoc

```text
http://127.0.0.1:8000/redoc/
```

---

## Running Tests

```bash
python manage.py test
```

---

## Project Structure

```text
hospital_management/
│
├── api/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│
├── hospital_management/
│   ├── settings.py
│   ├── urls.py
│
├── manage.py
├── requirements.txt
└── README.md
```
# git-remote-add-origin-https-github.com-your-username-hospital_management_project
