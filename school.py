

from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for
from datetime import datetime
from functools import wraps
from markupsafe import Markup
import json
import os
import requests

app = Flask(__name__)
app.secret_key = 'school_platform_secret_2026'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database (using JSON files for simplicity)
DATA_DIR = 'school_data'
os.makedirs(DATA_DIR, exist_ok=True)

def load_data(filename):
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return {}

def save_data(filename, data):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# Default users
users_db = {
    'admin@school.com': {'password': 'admin123', 'role': 'Admin', 'name': 'Admin User', 'picture': ''},
    'teacher@school.com': {'password': 'teacher123', 'role': 'Teacher', 'name': 'John Teacher', 'picture': ''},
    'student@school.com': {'password': 'student123', 'role': 'Student', 'name': 'Alice Student', 'picture': ''},
    'recover@school.com': {'password': 'recover123', 'role': 'Recover', 'name': 'Recover User', 'picture': ''},
    'secretary@school.com': {'password': 'secretary123', 'role': 'Secretary', 'name': 'Jane Secretary', 'picture': ''},
    'accountant@school.com': {'password': 'accountant123', 'role': 'Accountant', 'name': 'Mike Accountant', 'picture': ''},
    'parent@school.com': {'password': 'parent123', 'role': 'Parent', 'name': 'John Doe', 'picture': ''}
}

students = [
    {'id': 1, 'name': 'Alice Johnson', 'email': 'alice@school.com', 'class': '10-A'},
    {'id': 2, 'name': 'Bob Smith', 'email': 'bob@school.com', 'class': '10-A'},
    {'id': 3, 'name': 'Charlie Brown', 'email': 'charlie@school.com', 'class': '10-B'},
]

teachers = [
    {'id': 1, 'name': 'John Teacher', 'email': 'teacher@school.com', 'subject': 'Mathematics'},
    {'id': 2, 'name': 'Sarah Williams', 'email': 'sarah@school.com', 'subject': 'English'},
]

parents = [
    {'id': 1, 'name': 'John Doe', 'email': 'john@school.com', 'child': 'Alice Johnson'},
    {'id': 2, 'name': 'Jane Smith', 'email': 'jane@school.com', 'child': 'Bob Smith'}
]

teachers = [
    {'id': 1, 'name': 'John Teacher', 'email': 'teacher@school.com', 'subject': 'Mathematics'},
    {'id': 2, 'name': 'Sarah Williams', 'email': 'sarah@school.com', 'subject': 'English'},
    {'id': 3, 'name': 'Mike Johnson', 'email': 'mike@school.com', 'subject': 'Science'}
]

accountant = [
    {'id': 1, 'name': 'Mike Accountant', 'email': 'accountant@school.com', 'department': 'Finance'}
]
assignments = []
platforms = ['Google Classroom', 'Zoom', 'Canvas', 'Moodle', 'Microsoft Teams', 'Edmodo', 'Schoology', 'Blackboard', 'Khan Academy', 'Coursera']
classes = ['10-A', '10-B', '11-A', '11-B', '12-A', '12-B']
messages = []
grades = []

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') != 'Admin':
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Teacher', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Student', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def parent_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Parent', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def secretary_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Secretary', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def accountant_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Accountant', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def recover_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or users_db.get(session['user'], {}).get('role') not in ['Recover', 'Admin']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_user_picture(email):
    user = users_db.get(email)
    if user and user.get('picture'):
        return user['picture']
    return None

def get_user_name(email):
    user = users_db.get(email)
    if user:
        return user['name']
    return None
def get_user_role(email):
    user = users_db.get(email)
    if user:
        return user['role']
    return None

def get_user_info(email):
        user = users_db.get(email)
        if user:
            return {
                'name': user.get('name'),
                'role': user.get('role'),
                'picture': user.get('picture')
            }
        return None

def get_nav_buttons(role):
    nav_buttons = ""
    if role == 'Admin':
        nav_buttons = """

    
        <div class="nav-section">
            <div class="nav-section-label">Management</div>
            <a href="#" class="nav-item active" onclick="showSection('overview')">
                Overview
            </a>
            <a href="#" class="nav-item" onclick="showSection('students')">
                Students
            </a>
            <a href="#" class="nav-item" onclick="showSection('teachers')">
                Teachers
            </a>
            <a href="#" class="nav-item" onclick="showSection('classes')">
                Classes
            </a>
            <a href="#" class="nav-item" onclick="showSection('platforms')">
                Platforms
            </a>
        </div>
        
        <div class="nav-section">
            <div class="nav-section-label">Account</div>
            <a href="/profile" class="nav-item">
                Profile
            </a>
            <a href="/logout" class="nav-item">
                Logout
            </a>
        </div>
        """
    return nav_buttons
HTML_TEMPLATE = """
<!DOCTYPE html> 
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>School Management Platform</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f5f5;
            min-height: 100vh;
            display: flex;
        }
        
        .sidebar {
            width: 280px;
            background: linear-gradient(135deg, #1a1f3a 0%, #16213e 100%);
            color: white;
            padding: 2rem 1rem;
            overflow-y: auto;
            position: fixed;
            height: 100vh;
            left: 0;
            top: 0;
        }
        
        .sidebar-header {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 2rem;
            padding-bottom: 1.5rem;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        
        .sidebar-logo {
            width: 50px;
            height: 50px;
            background: #00d4ff;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.3rem;
        }
        
        .sidebar-title h1 {
            font-size: 1rem;
            font-weight: bold;
        }
        
        .sidebar-title p {
            font-size: 0.7rem;
            color: #00d4ff;
            text-transform: uppercase;
        }
        
        .search-box {
            margin-bottom: 2rem;
            position: relative;
        }
        
        .search-box input {
            width: 100%;
            padding: 0.7rem;
            background: rgba(255,255,255,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 5px;
            color: white;
            font-size: 0.9rem;
        }
        
        .search-box input::placeholder {
            color: rgba(255,255,255,0.5);
        }
        
        .nav-section {
            margin-bottom: 2rem;
        }
        
        .nav-section-label {
            font-size: 0.8rem;
            color: #00d4ff;
            text-transform: uppercase;
            font-weight: bold;
            padding: 1rem 0.5rem 0.5rem;
            letter-spacing: 1px;
        }
        
        .nav-item {
            display: flex;
            align-items: center;
            padding: 0.8rem 1rem;
            margin: 0.3rem 0;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s;
            color: rgba(255,255,255,0.7);
            text-decoration: none;
            font-size: 0.95rem;
            border: 2px solid transparent;
        }
        
        .nav-item:hover {
            background: rgba(0,212,255,0.1);
            color: white;
        }
        
        .nav-item.active {
            background: rgba(0,212,255,0.2);
            border-color: #00d4ff;
            color: #00d4ff;
        }
        
        .nav-item-icon {
            font-size: 1.3rem;
            margin-right: 1rem;
            min-width: 30px;
        }
        
        .nav-item-arrow {
            margin-left: auto;
            font-size: 1.2rem;
        }
        
        .main-content {
            margin-left: 280px;
            width: calc(100% - 280px);
            padding: 2rem;
        }
        
        .header {
            background: white;
            color: #333;
            padding: 1.5rem 2rem;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2rem;
        }
        
        .header h1 {
            font-size: 1.8rem;
            color: #1a1f3a;
        }
        
        .user-info {
            display: flex;
            gap: 2rem;
            align-items: center;
        }
        
        .user-info a {
            color: #00d4ff;
            text-decoration: none;
            font-weight: bold;
        }
        
        .content-section {
            background: white;
            border-radius: 10px;
            padding: 2rem;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: none;
            animation: fadeIn 0.5s ease-in;
        }
        
        .content-section.active {
            display: block;
        }
        
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        h2 {
            color: #1a1f3a;
            margin-bottom: 1.5rem;
            font-size: 2rem;
            border-bottom: 3px solid #00d4ff;
            padding-bottom: 0.5rem;
        }
        
        .form-group {
            margin-bottom: 1rem;
        }
        
        label {
            display: block;
            margin-bottom: 0.5rem;
            color: #333;
            font-weight: bold;
        }
        
        input, textarea, select {
            width: 100%;
            padding: 0.8rem;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-family: inherit;
            font-size: 1rem;
        }
        
        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: #00d4ff;
            box-shadow: 0 0 5px rgba(0,212,255,0.3);
        }
        
        .btn {
            background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
            color: white;
            padding: 0.8rem 2rem;
            border: none;
            border-radius: 5px;
            font-weight: bold;
            cursor: pointer;
            transition: 0.3s;
        }
        
        .btn:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(0,212,255,0.4);
        }
        
        .btn-danger {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        
        .btn-success {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 1.5rem;
        }
        
        table thead {
            background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
            color: white;
        }
        
        table th, table td {
            padding: 1rem;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        table tr:hover {
            background: #f5f5f5;
        }
        
        .card-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin: 2rem 0;
        }
        
        .card {
            background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            transition: 0.3s;
        }
        
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        }
        
        .card h3 {
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }
        
        .card p {
            font-size: 2rem;
            font-weight: bold;
        }
        
        .badge {
            display: inline-block;
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: bold;
            margin-right: 0.5rem;
        }
        
        .badge-danger {
            background: #f8d7da;
            color: #842029;
        }
        
        .assignment-card {
            background: #f8f9fa;
            padding: 1.5rem;
            border-left: 4px solid #00d4ff;
            margin-bottom: 1rem;
            border-radius: 5px;
        }
        
        .assignment-card h4 {
            color: #00d4ff;
            margin-bottom: 0.5rem;
        }
        
        @media (max-width: 768px) {
            .sidebar {
                width: 200px;
            }
            .main-content {
                margin-left: 200px;
                width: calc(100% - 200px);
            }
        }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-header">
            <div class="sidebar-logo">
                {% if user_picture %}
                    <img src="/{{ user_picture }}" style="width:100%;height:100%;border-radius:50%;object-fit:cover;" alt="Profile">
                {% else %}
                    <span style="font-size:1.5rem;">Profile</span>
                {% endif %}
            </div>
            <div class="sidebar-title">
                <h1>{{ user_name }}</h1>
                <p>{{ user_role }}</p>
            </div>
        </div>
        
        <div class="search-box">
            <input type="text" placeholder="Search menus...">
        </div>
        
        {{ nav_buttons }}
    </div>
    
    <div class="main-content">
        <div class="header">
            <h1>Dashboard</h1>
            <div class="user-info">
                <span>Welcome, <strong>{{ user_name }}</strong> ({{ user_role }})</span>
                <a href="/logout">Logout</a>
            </div>
        </div>
        
        {{ content }}
    </div>
</body>
</html>
"""

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>School Management Platform - Login</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        .login-container {
            background: white;
            padding: 3rem;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 450px;
            width: 100%;
        }
        
        .login-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .login-header h1 {
            color: #667eea;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
        
        .login-header p {
            color: #999;
        }
        
        .form-group {
            margin-bottom: 1.5rem;
        }
        
        label {
            display: block;
            margin-bottom: 0.5rem;
            color: #333;
            font-weight: bold;
        }
        
        input {
            width: 100%;
            padding: 0.8rem;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-size: 1rem;
            transition: 0.3s;
        }
        
        input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        button {
            width: 100%;
            padding: 0.8rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 5px;
            font-weight: bold;
            font-size: 1rem;
            cursor: pointer;
            transition: 0.3s;
        }
        
        button:hover {
            transform: scale(1.02);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .credentials {
            display: none; /* Hide demo credentials */
        }
        
        .credentials strong {
            display: block;
            margin-bottom: 0.8rem;
        }
        
        .credentials p {
            margin-bottom: 0.3rem;
        }
        
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 1rem;
            border-radius: 5px;
            margin-bottom: 1rem;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="login-header">
            <h1>School Platform</h1>
            <p>Comprehensive School Management System</p>
        </div>
        
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
        
        <form method="POST">
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" required placeholder="Enter your email">
            </div>
            
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required placeholder="Enter your password">
            </div>
            
            <button type="submit">Sign In</button>
        </form>
        
        <div class="credentials">
            <strong>Demo Credentials:</strong>
            <p>👨‍💼 <strong>Admin:</strong> admin@school.com / admin123</p>
            <p>👨‍🏫 <strong>Teacher:</strong> teacher@school.com / teacher123</p>
            <p>👨‍🎓 <strong>Student:</strong> student@school.com / student123</p>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if email in users_db and users_db[email]['password'] == password:
            session['user'] = email
            session['user_name'] = users_db[email]['name']
            session['user_role'] = users_db[email]['role']
            return redirect(url_for('dashboard'))
        else:
            return render_template_string(LOGIN_TEMPLATE, error='Invalid email or password')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/dashboard')
@login_required
def dashboard():
    user_role = users_db.get(session['user'], {}).get('role')
    
    if user_role == 'Admin':
        return redirect(url_for('admin_dashboard'))
    elif user_role == 'Teacher':
        return redirect(url_for('teacher_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route('/admin')
@admin_required
def admin_dashboard():
    nav_buttons = """
    <div class="nav-section">
        <div class="nav-section-label">Management</div>
        <a href="#" class="nav-item active" onclick="showSection('overview')">
            Overview
        </a>
        <a href="#" class="nav-item" onclick="showSection('students')">
            Students
        </a>
        <a href="#" class="nav-item" onclick="showSection('teachers')">
            Teachers
        </a>
        <a href="#" class="nav-item" onclick="showSection('classes')">
            Classes
        </a>
        <a href="#" class="nav-item" onclick="showSection('platforms')">
            Platforms
        </a>
    </div>
    
    <div class="nav-section">
        <div class="nav-section-label">Account</div>
        <a href="/profile" class="nav-item">
            Profile
        </a>
        <a href="/logout" class="nav-item">
            Logout
        </a>
    </div>
    """
    
    content = f"""
    <div id="overview" class="content-section active">
        <h2>📊 Dashboard Overview</h2>
        <div class="card-grid">
            <div class="card">
                <h3>👨‍🎓 Total Students</h3>
                <p>{len(students)}</p>
            </div>
            <div class="card">
                <h3>👨‍🏫 Total Teachers</h3>
                <p>{len(teachers)}</p>
            </div>
            <div class="card">
                <h3>📝 Assignments</h3>
                <p>{len(assignments)}</p>
            </div>
            <div class="card">
                <h3>🌐 Platforms</h3>
                <p>{len(platforms)}</p>
            </div>
            <div class="card">
                <h3>📚 Classes</h3>
                <p>{len(classes)}</p>
            </div>
        </div>
    </div>
    
    <div id="students" class="content-section">
        <h2>👨‍🎓 Student Management</h2>
        <div style="margin-bottom: 2rem;">
            <h3>Add New Student</h3>
            <form method="POST" action="/admin/add-student">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                        <label>Student Name</label>
                        <input type="text" name="name" required>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label>Class</label>
                        <select name="class" required>
                            {''.join([f'<option value="{c}">{c}</option>' for c in classes])}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" name="password" required>
                    </div>
                </div>
                <button type="submit" class="btn">Add Student</button>
            </form>
        </div>
        
        <h3>Student List</h3>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Class</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {''.join([f'<tr><td>{s["name"]}</td><td>{s["email"]}</td><td>{s["class"]}</td>'
                          f"<td><form method='POST' action='/admin/delete-student' style='display:inline;'>"
                          f"<input type='hidden' name='email' value='{s['email']}'>"
                          f"<button class='btn btn-danger' style='padding: 0.4rem 0.8rem; font-size: 0.9rem;'>Delete</button>"
                          f"</form></td></tr>" for s in students])}
            </tbody>
        </table>
    </div>
    
    <div id="teachers" class="content-section">
        <h2>👨‍🏫 Teacher Management</h2>
        <div style="margin-bottom: 2rem;">
            <h3>Add New Teacher</h3>
            <form method="POST" action="/admin/add-teacher">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                  <label>Teacher Name</label>
                        <input type="text" name="name" required>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label>Subject</label>
                        <input type="text" name="subject" required>
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" name="password" required>
                    </div>
                </div>
                <button type="submit" class="btn">Add Teacher</button>
            </form>
        </div>
        
        <h3>Teacher List</h3>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Subject</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {''.join([f'<tr><td>{t["name"]}</td><td>{t["email"]}</td><td>{t["subject"]}</td>'
                          f"<td><form method='POST' action='/admin/delete-teacher' style='display:inline;'>"
                          f"<input type='hidden' name='email' value='{t['email']}'>"
                          f"<button class='btn btn-danger' style='padding: 0.4rem 0.8rem; font-size: 0.9rem;'>Delete</button>"
                          f"</form></td></tr>" for t in teachers])}
            </tbody>
        </table>
    </div>
    
    <div id="classes" class="content-section">
        <h2>📚 Class Management</h2>
        <div style="margin-bottom: 2rem;">
            <h3>Add New Class</h3>
            <form method="POST" action="/admin/add-class">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                     <label>Class Name</label>
                        <input type="text" name="class_name" required placeholder="e.g., 10-A">
                    </div>
                    <div class="form-group">
                        <label>Grade Level</label>
                        <input type="text" name="grade_level" required placeholder="e.g., 10th Grade">
                    </div>
                </div>
                <button type="submit" class="btn">Add Class</button>
            </form>
        </div>
        
        <h3>Class List</h3>
        <div class="card-grid">
            {''.join([f'<div class="card" style="padding: 2rem; text-align: center;">'
                         f"<h4>{c}</h4>"
                         f"<form method='POST' action='/admin/delete-class'>"
                         f"<input type='hidden' name='class_name' value='{c}'>"
                         f"<button class='btn btn-danger' style='margin-top: 1rem;'>Remove</button>"
                         f"</form></div>" for c in classes])}
        </div>
    </div>
    
    <div id="platforms" class="content-section">
        <h2>🌐 Platform Management</h2>
        <div style="margin-bottom: 2rem;">
            <h3>Add Platform</h3>
            <form method="POST" action="/admin/add-platform">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                     <label>Platform Name</label>
                        <input type="text" name="platform_name" required>
                    </div>
                    <div class="form-group">
                        <label>URL (Optional)</label>
                        <input type="text" name="platform_url" placeholder="e.g., https://example.com">
                    </div>
                </div>
                <button type="submit" class="btn">Add Platform</button>
            </form>
        </div>
        
        <h3>Available Platforms</h3>
        <div class="card-grid">
            {''.join([f'<div class="card" style="padding: 2rem; text-align: center;">'
                         f"<h4>{p}</h4>"
                         f"<form method='POST' action='/admin/delete-platform'>"
                         f"<input type='hidden' name='platform_name' value='{p}'>"
                         f"<button class='btn btn-danger' style='margin-top: 1rem;'>Remove</button>"
                         f"</form></div>" for p in platforms])}
        </div>
    </div>
    
    <script>
        function showSection(id) {{
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(s => s.classList.remove('active'));
            document.getElementById(id).classList.add('active');
            
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => item.classList.remove('active'));
            if (event && event.target) {{
                const navItem = event.target.closest('.nav-item');
                if (navItem) navItem.classList.add('active');
            }}
        }}
    </script>
    """
    
    return render_template_string(
        HTML_TEMPLATE,
        user_name=session.get('user_name'),
        user_role=session.get('user_role'),
        user_picture=users_db.get(session.get('user'), {}).get('picture', ''),
        nav_buttons=Markup(nav_buttons),
        content=Markup(content)
    )

@app.route('/teacher')
@teacher_required
def teacher_dashboard():
    nav_buttons = """
    <div class="nav-section">
        <div class="nav-section-label">Teaching</div>
        <a href="#" class="nav-item active" onclick="showSection('assignments')">
            Create Assignment
        </a>
        <a href="#" class="nav-item" onclick="showSection('assessments')">
            Enter Assessments
        </a>
        <a href="#" class="nav-item" onclick="showSection('ai-help')">
            AI Assistant
        </a>
        <a href="#" class="nav-item" onclick="showSection('dictionary')">
            Dictionary
        </a>
        <a href="#" class="nav-item" onclick="showSection('platforms')">
            Platforms
        </a>
    </div>
    
    <div class="nav-section">
        <div class="nav-section-label">Account</div>
        <a href="/profile" class="nav-item">
            Profile
        </a>
        <a href="/logout" class="nav-item">
            Logout
        </a>
    </div>
    """

    assignment_class_options = ''.join([f'<option value="{c}">{c}</option>' for c in classes])
    assignment_select_options = ''.join([f'<option value="{a["id"]}">{a["title"]} - {a["class"]}</option>' for a in assignments if a.get('teacher') == session.get('user_name')])

    content = """
    <div id="assignments" class="content-section active">
        <h2>📝 Create Assignment</h2>
        <div style="margin-bottom: 2rem;">
            <form method="POST" action="/teacher/create-assignment">
                <div class="form-group">
                    <label>Title</label>
                    <input type="text" name="title" required>
                </div>
                <div class="form-group">
                    <label>Class</label>
                    <select name="class" required>
    """ + assignment_class_options + """
                    </select>
                </div>
                <div class="form-group">
                    <label>Description</label>
                    <textarea name="description" rows="4" required></textarea>
                </div>
                <div class="form-group">
                    <label>Due Date</label>
                    <input type="date" name="due_date" required>
                </div>
                <button type="submit" class="btn">Create Assignment</button>
            </form>
        </div>
    </div>

    <div id="assessments" class="content-section">
        <h2>Enter School-Based Assessments</h2>
        <div style="margin-bottom: 2rem;">
            <form method="POST" action="/teacher/enter-grades">
                <div class="form-group">
                    <label>Select Assignment</label>
                    <select name="assignment_id" required onchange="loadStudents(this.value)">
                        <option value="">Choose an assignment</option>
    """ + assignment_select_options + """
                    </select>
                </div>
                <div id="assessments-status" class="form-group" style="display:none; color:#b91c1c; font-weight:bold;"></div>
                <div id="students-grades" style="display: none;">
                    <h3>Enter Grades for Students</h3>
                    <div id="students-list"></div>
                    <button type="submit" class="btn">Save Grades</button>
                </div>
            </form>
        </div>
    </div>

    <div id="ai-help" class="content-section">
        <h2>AI Assignment Generator</h2>
        <p style="margin-bottom: 1.5rem;">Generate assignments using AI technology</p>
        <div style="margin-bottom: 2rem;">
            <form method="POST" action="/teacher/generate-assignment">
                <div class="form-group">
                    <label>Topic</label>
                    <input type="text" name="topic" placeholder="e.g., Quadratic Equations" required>
                </div>
                <div class="form-group">
                    <label>Difficulty Level</label>
                    <select name="difficulty">
                        <option>Easy</option>
                        <option>Medium</option>
                        <option>Hard</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Number of Questions</label>
                    <input type="number" name="questions" min="1" max="20" value="5">
                </div>
                <button type="submit" class="btn btn-success">Generate with AI</button>
            </form>
        </div>
        <div id="ai-result" style="display: none; background: #f8f9fa; padding: 1.5rem; border-radius: 5px;">
            <h3>Generated Assignment</h3>
            <p id="ai-content"></p>
        </div>
    </div>

    <div id="dictionary" class="content-section">
        <h2>Dictionary</h2>
        <div class="form-group">
            <label>Search Word</label>
            <input type="text" id="search-word" placeholder="Enter a word to search">
            <button class="btn" style="margin-top: 0.5rem;" type="button" onclick="searchDictionary()">Search</button>
        </div>
        <div id="dictionary-result" style="margin-top: 1.5rem; display: none;">
            <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 5px;">
                <h3 id="word-title"></h3>
                <p id="word-meaning"></p>
                <p><strong>Example:</strong> <em id="word-example"></em></p>
            </div>
        </div>
    </div>

    <div id="platforms" class="content-section">
        <h2>🌐 Learning Platforms</h2>
        <p>Access the learning platforms to support your teaching. Click on any platform to visit it.</p>
        <div class="card-grid" style="margin-top: 2rem;">
    """ + ''.join([
        f'<div class="card" style="text-align: center; cursor: pointer; transition: 0.3s;" onmouseover="this.style.transform=\'translateY(-8px)\'" onmouseout="this.style.transform=\'translateY(0)\';">'
        f'<h4 style="margin-bottom: 1rem;">{p}</h4>'
        f'<p style="font-size: 2rem; margin-bottom: 1rem;">🔗</p>'
        f'<a href="https://{p.lower().replace(" ", "")}.com" target="_blank" class="btn" style="display: inline-block; width: auto;">Visit Platform</a>'
        f'</div>'
        for p in platforms
    ]) + """
        </div>
    </div>

    <script>
        function showSection(id) {
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(s => s.classList.remove('active'));
            document.getElementById(id).classList.add('active');
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => item.classList.remove('active'));
            if (event && event.target) {
                const navItem = event.target.closest('.nav-item');
                if (navItem) navItem.classList.add('active');
            }
        }

        function loadStudents(assignmentId) {
            const status = document.getElementById('assessments-status');
            status.style.display = 'none';
            status.textContent = '';
            if (assignmentId) {
                fetch(`/teacher/get-students/${assignmentId}`)
                    .then(r => {
                        if (!r.ok) {
                            throw new Error('Failed to load students');
                        }
                        return r.json();
                    })
                    .then(data => {
                        let html = '';
                        if (!data.students || data.students.length === 0) {
                            html = '<p>No students found for this class.</p>';
                        } else {
                            data.students.forEach(s => {
                                html += `<div class="form-group" style="display: grid; grid-template-columns: 2fr 1fr; gap: 1rem; align-items: center;">
                                    <label>${s.name} (${s.email})</label>
                                    <input type="number" name="grade_${s.id}" min="0" max="100" placeholder="Grade" required>
                                </div>`;
                            });
                        }
                        document.getElementById('students-list').innerHTML = html;
                        document.getElementById('students-grades').style.display = 'block';
                    })
                    .catch(() => {
                        status.textContent = 'Unable to load students for the selected assignment.';
                        status.style.display = 'block';
                        document.getElementById('students-grades').style.display = 'none';
                    });
            } else {
                document.getElementById('students-grades').style.display = 'none';
            }
        }

        function searchDictionary() {
            const word = document.getElementById('search-word').value;
            if (word) {
                fetch(`/api/dictionary/${encodeURIComponent(word)}`)
                    .then(r => {
                        if (!r.ok) {
                            throw new Error('Word not found');
                        }
                        return r.json();
                    })
                    .then(data => {
                        document.getElementById('word-title').textContent = data.word || word;
                        document.getElementById('word-meaning').textContent = data.meaning || 'No definition found';
                        document.getElementById('word-example').textContent = data.example || '';
                        document.getElementById('dictionary-result').style.display = 'block';
                    })
                    .catch(() => {
                        document.getElementById('word-title').textContent = word;
                        document.getElementById('word-meaning').textContent = 'No definition found';
                        document.getElementById('word-example').textContent = '';
                        document.getElementById('dictionary-result').style.display = 'block';
                    });
            }
        }
    </script>
    """
    
    return render_template_string(
        HTML_TEMPLATE,
        user_name=session.get('user_name'),
        user_role=session.get('user_role'),
        user_picture=users_db.get(session.get('user'), {}).get('picture', ''),
        nav_buttons=Markup(nav_buttons),
        content=Markup(content)
    )

@app.route('/student')
@login_required
def student_dashboard():
    student = next((s for s in students if s['email'] == session.get('user')), None)
    student_id = student['id'] if student else None
    student_name = student['name'] if student else 'Student'
    student_grades = [g for g in grades if g['student_id'] == student_id]
    grades_html = ''.join([
        "<tr><td>{subject}</td><td>{letter}</td><td>{score}%</td></tr>".format(
            subject=g['subject'],
            letter='A' if g['grade'] >= 90 else 'B' if g['grade'] >= 80 else 'C' if g['grade'] >= 70 else 'D' if g['grade'] >= 60 else 'F',
            score=g['grade']
        )
        for g in student_grades
    ]) if student_grades else '<tr><td colspan="3">No grades available yet</td></tr>'

    assignments_rows = ''.join([
        '<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>'.format(
            a.get('title', 'Untitled'),
            a.get('subject', 'N/A'),
            a.get('teacher', 'N/A'),
            a.get('created_at', '-')
        )
        for a in assignments
    ]) or '<tr><td colspan="4">No assignments available</td></tr>'

    nav_buttons = """
    <div class="nav-section">
        <div class="nav-section-label">Student Dashboard</div>
        <a href="#" class="nav-item active" onclick="showSection('assignments')">
            <span class="nav-item-icon">📝</span>
            Assignments
        </a>
        <a href="#" class="nav-item" onclick="showSection('grades')">
            <span class="nav-item-icon">📊</span>
            Grades
        </a>
        <a href="#" class="nav-item" onclick="showSection('dictionary')">
            <span class="nav-item-icon">📚</span>
            Dictionary
        </a>
        <a href="#" class="nav-item" onclick="showSection('platforms')">
            <span class="nav-item-icon">🌐</span>
            Platforms
        </a>
    </div>
    <div class="nav-section">
        <div class="nav-section-label">Account</div>
        <a href="/profile" class="nav-item">
            Profile
        </a>
        <a href="/logout" class="nav-item">
            Logout
        </a>
    </div>
    """

    content = """
    <div id="assignments" class="content-section active">
        <h2>📝 Your Assignments</h2>
        <p>Welcome back, """ + student_name + """.</p>
        <table>
            <thead>
                <tr>
                    <th>Title</th>
                    <th>Subject</th>
                    <th>Teacher</th>
                    <th>Date</th>
                </tr>
            </thead>
            <tbody>
    """ + assignments_rows + """
            </tbody>
        </table>
    </div>

    <div id="grades" class="content-section">
        <h2>📊 Your Grades</h2>
        <table>
            <thead>
                <tr>
                    <th>Subject</th>
                    <th>Grade</th>
                    <th>Score</th>
                </tr>
            </thead>
            <tbody>
    """ + grades_html + """
            </tbody>
        </table>
    </div>

    <div id="dictionary" class="content-section">
        <h2>Dictionary</h2>
        <div class="form-group">
            <label>Search Word</label>
            <input type="text" id="search-word" placeholder="Enter a word to search">
            <button class="btn" style="margin-top: 0.5rem;" type="button" onclick="searchDictionary()">Search</button>
        </div>
        <div id="dictionary-result" style="margin-top: 1.5rem; display: none;">
            <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 5px;">
                <h3 id="word-title"></h3>
                <p id="word-meaning"></p>
                <p><strong>Example:</strong> <em id="word-example"></em></p>
            </div>
        </div>
    </div>

    <div id="platforms" class="content-section">
        <h2>🌐 Learning Platforms</h2>
        <p>Access the learning platforms to support your studies. Click on any platform to visit it.</p>
        <div class="card-grid" style="margin-top: 2rem;">
    """ + ''.join([
        f'<div class="card" style="text-align: center; cursor: pointer; transition: 0.3s;" onmouseover="this.style.transform=\'translateY(-8px)\'" onmouseout="this.style.transform=\'translateY(0)\';">'
        f'<h4 style="margin-bottom: 1rem;">{p}</h4>'
        f'<p style="font-size: 2rem; margin-bottom: 1rem;">🔗</p>'
        f'<a href="https://{p.lower().replace(" ", "")}.com" target="_blank" class="btn" style="display: inline-block; width: auto;">Visit Platform</a>'
        f'</div>'
        for p in platforms
    ]) + """
        </div>
    </div>

    <script>
        function showSection(id) {
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(s => s.classList.remove('active'));
            document.getElementById(id).classList.add('active');
        }
        function searchDictionary() {
            const word = document.getElementById('search-word').value;
            if (word) {
                fetch('/api/dictionary/' + encodeURIComponent(word))
                    .then(r => {
                        if (!r.ok) {
                            throw new Error('Word not found');
                        }
                        return r.json();
                    })
                    .then(data => {
                        document.getElementById('word-title').textContent = data.word || word;
                        document.getElementById('word-meaning').textContent = data.meaning || 'No definition found';
                        document.getElementById('word-example').textContent = data.example || '';
                        document.getElementById('dictionary-result').style.display = 'block';
                    })
                    .catch(() => {
                        document.getElementById('word-title').textContent = word;
                        document.getElementById('word-meaning').textContent = 'No definition found';
                        document.getElementById('word-example').textContent = '';
                        document.getElementById('dictionary-result').style.display = 'block';
                    });
            }
        }
    </script>
    """

    return render_template_string(
        HTML_TEMPLATE,
        user_name=session.get('user_name'),
        user_role=session.get('user_role'),
        user_picture=users_db.get(session.get('user'), {}).get('picture', ''),
        nav_buttons=Markup(nav_buttons),
        content=Markup(content)
    )

@app.route('/admin/add-student', methods=['POST'])
@admin_required
def add_student():
    data = request.form
    new_id = max([s['id'] for s in students] or [0]) + 1
    students.append({
        'id': new_id,
        'name': data.get('name'),
        'email': data.get('email'),
        'class': data.get('class')
    })
    users_db[data.get('email')] = {
        'password': data.get('password'),
        'role': 'Student',
        'name': data.get('name')
    }
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add-teacher', methods=['POST'])
@admin_required
def add_teacher():
    data = request.form
    new_id = max([t['id'] for t in teachers] or [0]) + 1
    teachers.append({
        'id': new_id,
        'name': data.get('name'),
        'email': data.get('email'),
        'subject': data.get('subject')
    })
    users_db[data.get('email')] = {
        'password': data.get('password'),
        'role': 'Teacher',
        'name': data.get('name')
    }
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add-platform', methods=['POST'])
@admin_required
def add_platform():
    platform = request.form.get('platform_name')
    if platform:
        platforms.append(platform)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add-class', methods=['POST'])
@admin_required
def add_class():
    class_name = request.form.get('class_name')
    if class_name and class_name not in classes:
        classes.append(class_name)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-student', methods=['POST'])
@admin_required
def delete_student():
    email = request.form.get('email')
    global students
    students = [s for s in students if s.get('email') != email]
    if email in users_db:
        users_db.pop(email, None)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-teacher', methods=['POST'])
@admin_required
def delete_teacher():
    email = request.form.get('email')
    global teachers
    teachers = [t for t in teachers if t.get('email') != email]
    if email in users_db:
        users_db.pop(email, None)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-class', methods=['POST'])
@admin_required
def delete_class():
    class_name = request.form.get('class_name')
    if class_name in classes:
        classes.remove(class_name)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-platform', methods=['POST'])
@admin_required
def delete_platform():
    platform = request.form.get('platform_name')
    if platform in platforms:
        platforms.remove(platform)
    return redirect(url_for('admin_dashboard'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_email = session.get('user')
    user = users_db.get(user_email, {})
    message = ''
    if request.method == 'POST':
        if 'password' in request.form and request.form.get('password'):
            users_db[user_email]['password'] = request.form.get('password')
            message = 'Password updated.'
        file = request.files.get('picture')
        if file and file.filename:
            filename = f"{user_email.replace('@','_')}_{file.filename}"
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            users_db[user_email]['picture'] = path
            message += ' Profile picture updated.'
    pic_html = ''
    if user.get('picture'):
        pic_html = f"<img src='/{user['picture']}' style='max-width:150px;border-radius:50%;'><br>"
    profile_nav = """
    <div class="nav-section">
        <div class="nav-section-label">Account</div>
        <a href="/profile" class="nav-item active">
            Profile
        </a>
        <a href="/logout" class="nav-item">
            Logout
        </a>
    </div>
    """
    return render_template_string(HTML_TEMPLATE, user_name=session.get('user_name'),
                                  user_role=session.get('user_role'), nav_buttons=Markup(profile_nav),
                                  content=Markup(f"<h2>👤 My Profile</h2>{pic_html}" +
                                                 "<form method='POST' enctype='multipart/form-data'>" +
                                                 "<div class='form-group'><label>New Password</label>" +
                                                 "<input type='password' name='password'></div>" +
                                                 "<div class='form-group'><label>Profile Picture</label>" +
                                                 "<input type='file' name='picture' accept='image/*'></div>" +
                                                 "<button class='btn' type='submit'>Save Changes</button></form>" +
                                                 (f"<p>{message}</p>" if message else "")))

@app.route('/teacher/create-assignment', methods=['POST'])
@teacher_required
def create_assignment():
    data = request.form
    teacher_subject = next((t['subject'] for t in teachers if t['email'] == session.get('user')), 'General')
    new_id = max([a.get('id', 0) for a in assignments] or [0]) + 1
    assignments.append({
        'id': new_id,
        'title': data.get('title'),
        'description': data.get('description'),
        'class': data.get('class'),
        'due_date': data.get('due_date'),
        'subject': teacher_subject,
        'teacher': session.get('user_name'),
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    return redirect(url_for('teacher_dashboard'))

@app.route('/teacher/get-students/<int:assignment_id>')
@teacher_required
def get_students_for_assignment(assignment_id):
    assignment = next((a for a in assignments if a['id'] == assignment_id and a.get('teacher') == session.get('user_name')), None)
    if not assignment:
        return jsonify({'error': 'Assignment not found'}), 404
    class_name = assignment['class']
    class_students = [s for s in students if s['class'] == class_name]
    return jsonify({'students': class_students})

@app.route('/teacher/enter-grades', methods=['POST'])
@teacher_required
def enter_grades():
    assignment_id_value = request.form.get('assignment_id', '')
    if not assignment_id_value.isdigit():
        return redirect(url_for('teacher_dashboard'))
    assignment_id = int(assignment_id_value)
    assignment = next((a for a in assignments if a['id'] == assignment_id and a.get('teacher') == session.get('user_name')), None)
    if not assignment:
        return redirect(url_for('teacher_dashboard'))
    class_name = assignment['class']
    class_students = [s for s in students if s['class'] == class_name]
    for s in class_students:
        grade_key = f'grade_{s["id"]}'
        grade = request.form.get(grade_key)
        if grade:
            try:
                grade_val = int(float(grade))
            except ValueError:
                continue
            existing = next((g for g in grades if g['student_id'] == s['id'] and g['assignment_id'] == assignment_id), None)
            if existing:
                existing['grade'] = grade_val
            else:
                grades.append({
                    'student_id': s['id'],
                    'assignment_id': assignment_id,
                    'grade': grade_val,
                    'subject': assignment.get('subject', ''),
                    'date': datetime.now().strftime('%Y-%m-%d')
                })
    return redirect(url_for('teacher_dashboard'))



@app.route('/api/dictionary/<word>')
def dictionary(word):
    sample_dict = {
        'python': {
            'meaning': 'A high-level programming language known for simplicity and readability',
            'example': 'Python is widely used in web development and data science'
        },
        'database': {
            'meaning': 'An organized collection of structured data stored and accessed electronically',
            'example': 'The student database contains all enrollment records'
        },
        'algorithm': {
            'meaning': 'A step-by-step procedure for solving a problem or completing a task',
            'example': 'Sorting algorithms are essential in computer science'
        }
    }
    
    word_lower = word.lower()
    if word_lower in sample_dict:
        return jsonify({
            'word': word,
            'meaning': sample_dict[word_lower]['meaning'],
            'example': sample_dict[word_lower]['example']
        })
    
    wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{word}"
    try:
        resp = requests.get(wiki_url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return jsonify({
                'word': word,
                'meaning': data.get('extract', 'No summary available'),
                'example': ''
            })
    except Exception:
        pass
    return jsonify({'error': 'Word not found'}), 404

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    print("🎓 Starting School Management Platform...")
    print("📍 Visit: http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")
    app.run(host='0.0.0.0', debug=True, port=5000)