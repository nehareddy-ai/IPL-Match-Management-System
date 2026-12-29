
# 🏏 IPL Match Management System

A web-based IPL Match Management System developed using Python, FastAPI, MySQL, SQLAlchemy and Jinja2.

This project helps users manage IPL teams, players, matches, match scores and points tables through a user-friendly web interface.

## 🚀 Features

- User Registration and Login
- IPL Team Management
- Add and View IPL Teams
- Player Management
- Team-wise Player Listing
- IPL Match Management
- Add and View Matches
- Update Match Results
- Manage Match Scores
- Innings and Overs Details
- IPL Points Table

## 🛠️ Technologies Used

- Python
- FastAPI
- MySQL
- SQLAlchemy
- HTML
- CSS
- JavaScript
- Jinja2 Templates
- Uvicorn

## 📁 Project Structure

```text
IPL-Match-Management-System/
│
├── main.py
├── database.py
├── models.py
├── requirements.txt
│
├── routers/
│   ├── auth.py
│   ├── teams.py
│   ├── players.py
│   ├── matches.py
│   ├── points_table.py
│   └── scores.py
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── teams.html
│   ├── players.html
│   ├── matches.html
│   ├── points_table.html
│   └── match_scores.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nehareddy-ai/IPL-Match-Management-System.git
```

### 2. Open the project folder

```bash
cd IPL-Match-Management-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL database

Create a MySQL database and configure your database connection using the `.env` file.

Do not upload your actual database password or secret keys to GitHub.

### 7. Run the application

```bash
uvicorn main:app --reload
```

### 8. Open in browser

```text
http://127.0.0.1:8000/
```

## 🎯 Project Objective

The objective of this project is to develop a web-based application for managing IPL cricket teams, players, matches, scores and points tables efficiently.

## 👩‍💻 Developer

**Neha Reddy**

GitHub: https://github.com/nehareddy-ai

---

⭐ If you find this project useful, feel free to explore the repository!
