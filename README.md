# Recipe Share Platform

A Flask-based web application for sharing, searching, and managing recipes with advanced features like ingredient-based search, image processing, and role-based access control.

## 📖 Project Overview

This platform enables users to:
- Upload and share recipes
- Search for recipes based on available ingredients
- Rate and review recipes
- Generate PDF versions of recipes
- Manage user roles and permissions (viewers, uploaders, admins)

## 🛠 Technology Stack

- **Backend:** Python with Flask framework
- **Database:** SQLite with SQLAlchemy ORM
- **Image Processing:** Pillow for automatic image variants
- **PDF Generation:** WeasyPrint and pypdf for document creation
- **Security:** Werkzeug for password hashing and custom decorators for access control

## 🚀 Getting Started

### Prerequisites

- Python 3.x installed on your system

### Installation

1. **Clone or download the project**

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install flask flask-sqlalchemy pillow weasyprint pypdf werkzeug requests
   ```

5. **Initialize the database with an admin user:**
   ```bash
   python make_admin.py
   ```
   This creates the database tables and sets up an admin account:
   - Email: `admin@test.com`
   - Password: `123`

6. **Run the application:**
   ```bash
   python run.py
   ```
   The application will be available at `http://127.0.0.1:5000`

## 📁 Project Structure

```
RecipeProjectNew/
├── run.py                 # Application entry point
├── make_admin.py          # Database initialization script
├── options.rsp            # Configuration file
├── app/
│   ├── __init__.py        # Flask app factory
│   ├── models.py          # Database models
│   ├── routes.py          # Application routes
│   ├── decorators.py      # Custom decorators (access control)
│   ├── extensions.py      # Flask extensions
│   ├── utils.py           # Utility functions
│   └── static/            # Static files and uploads
│       └── uploads/
│           └── recipes/   # Recipe images by ID
```

## 🔐 User Roles

- **Viewer:** Can browse and download recipes
- **Uploader:** Can create and manage own recipes; must request permission from admin
- **Admin:** Full system access; manages user permissions and content

## ✨ Key Features

- **Smart Recipe Search:** Find recipes by ingredients you have on hand
- **Automatic Image Processing:** Images are automatically processed and optimized
- **PDF Export:** Download recipes as formatted PDF documents
- **Access Control:** Role-based permission system with approval workflow
- **Request Management:** Track and manage uploader access requests

## 📝 Notes on Implementation

- The `requested_uploader_status` field tracks pending uploader requests separately from approved uploaders
- PDF generation balances automated conversion with manual styling for optimal results, particularly with Hebrew text support
- Various utility functions were added to support core functionality

## 🤝 Contributing

This is a personal project. Feel free to adapt and modify as needed for your use case.

## 📄 License

This project is provided as-is for personal use.
