# E-Notes Sharing Platform

## Definition & Purpose
The **E-Notes Sharing Platform** is a centralized digital library designed for students and educators to collaborate and share academic resources. It solves the persistent problem of lost or scattered study materials by providing a secure, searchable, and easily accessible repository where users can upload, review, and download PDF or DOCX notes. 

To maintain quality control, the platform features a moderation workflow where admins review and approve notes before they are made public, as well as an integrated 5-star rating system and leaderboard.

## Tech Stack
- **Backend Framework**: Python, Flask, Werkzeug
- **Database Layer**: SQLite, Flask-SQLAlchemy
- **Authentication**: Flask-Login
- **Frontend Design**: HTML5, custom CSS, Bootstrap 5, FontAwesome, Google Fonts (Inter)

## Setup & Execute Instructions

1. **Navigate to the Project Directory**
   Ensure you have the project files locally and open your terminal within the root directory.

2. **Create a Virtual Environment**
   It is highly recommended to use a virtual environment to manage dependencies:
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment**
   - **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\activate
     ```
   - **Mac/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies**
   Install all necessary python packages using the included requirements file:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Application**
   Start the local Flask development server:
   ```bash
   python app.py
   ```

6. **Access the Platform**
   Open your web browser and navigate to: `http://127.0.0.1:5000/`

---

### Default Admin Credentials
Upon the very first execution of `app.py`, the SQLite database is automatically generated and seeded with a master administrator account. You can log in using:
- **Email:** `admin@gmail.com`
- **Username:** `admin`
- **Password:** `admin123`