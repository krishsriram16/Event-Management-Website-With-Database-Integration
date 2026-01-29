# Event Management Website

A full-stack web application for managing event bookings and requests. The system allows customers to browse event types, submit booking requests, and provides administrators with a dashboard to manage and track all event inquiries.

## Overview

This event management system provides a complete solution for handling event booking requests. Customers can explore different event categories, submit booking forms with their details, and administrators can view, update status, and manage all incoming requests through a dedicated admin panel. The application uses a Python Flask backend with MySQL database for persistent storage of booking data.

## Features

- **Event Browsing**: Browse nine different event types including weddings, birthdays, concerts, conferences, exhibitions, gaming events, parties, sports events, and webinars
- **Booking Submission**: Submit booking requests with customer details, event type, date, and additional messages
- **Admin Dashboard**: Administrative interface to view all booking requests
- **Request Management**: Update request status (pending, confirmed, cancelled) and delete requests
- **Admin Authentication**: Secure admin login system for accessing the management panel
- **Database Persistence**: All booking data is stored in MySQL database
- **Responsive Design**: Modern, responsive user interface with event-specific pages

## Tech Stack

**Frontend:**
- HTML5
- CSS3
- JavaScript (Vanilla)

**Backend:**
- Python 3
- Flask (web framework)
- MySQL Connector (database driver)

**Database:**
- MySQL

## Project Structure

```
pro/
├── server.py              # Flask backend server
├── public/               # Frontend files
│   ├── event.html/       # Event-specific pages
│   │   ├── landing.html # Main landing page
│   │   ├── admin.html   # Admin dashboard
│   │   ├── wedding.html
│   │   ├── birthday.html
│   │   ├── concert.html
│   │   ├── conference.html
│   │   ├── exhibition1.html
│   │   ├── gaming.html
│   │   ├── party.html
│   │   ├── sports.html
│   │   ├── webinar.html
│   │   └── pictures/    # Event images
│   ├── css/             # Stylesheets
│   ├── js/              # JavaScript files
│   └── register/        # Registration and booking pages
└── admin-styles.css      # Admin panel styles
```

## How It Works

The application follows a standard three-tier architecture:

1. **Frontend**: HTML pages with JavaScript handle user interactions. Users browse events, fill out booking forms, and submit requests via AJAX calls to the backend API.

2. **Backend**: Flask server receives HTTP requests, validates data, and interacts with the MySQL database. The server provides RESTful API endpoints for booking submission, request retrieval, status updates, and deletion.

3. **Database**: MySQL database stores all booking requests in a `requests` table with fields for customer information, event details, status, and timestamps.

When a user submits a booking form, the frontend sends a POST request to `/submit_booking`. The Flask server validates the data, maps the event type, and inserts the record into the database. Administrators can access the admin panel to view all requests, update their status, or delete entries.

## Running the Project

### Prerequisites

- Python 3.x
- MySQL Server
- MySQL user with database creation privileges

### Installation

1. Install Python dependencies:
```bash
pip install flask mysql-connector-python
```

2. Configure database credentials in `pro/server.py`:
   - Update `DB_HOST`, `DB_USER`, `DB_PASSWORD` as needed
   - The default database name is `event_management`

3. Ensure MySQL server is running and accessible

### Running the Server

Navigate to the `pro` directory and run:

```bash
python server.py
```

The server will:
- Initialize the MySQL database and create the `requests` table if they don't exist
- Start the Flask development server on the default port (typically `http://localhost:5000`)
- Serve static files from the `public` directory

### Accessing the Application

- **Main Site**: `http://localhost:5000/`
- **Admin Panel**: `http://localhost:5000/admin`
  - Default credentials: username `admin`, password `admin123`

## API Endpoints

- `POST /submit_booking` - Submit a new booking request
- `GET /get_requests` - Retrieve all booking requests (admin)
- `POST /update_request_status` - Update request status (admin)
- `POST /delete_request` - Delete a booking request (admin)
- `POST /admin_login` - Authenticate admin user

## Notes

- The server automatically initializes the database and creates a test entry on startup. This behavior can be modified in the `init_db()` function.
- Admin credentials are hardcoded in the server. For production use, implement proper authentication and password hashing.
- The application runs in debug mode by default. Disable debug mode for production deployments.
- Database connection settings are configured in `server.py`. Ensure MySQL credentials match your local setup.
- The server serves static files from both the `public` directory and the root directory, with `public` taking precedence.
