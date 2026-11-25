# 🎓 Classroomly

<p align="center">
  <strong>SETUP & INSTALLATION GUIDE</strong>
</p>

---

## 📋 Prerequisites

Before setting up the project, make sure you have installed the following:

| Technology | Requirement |
|---|---|
| Python | Installed |
| Node.js | LTS Version |
| npm | Included with Node.js |
| Git | Installed |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate to the project directory:

```bash
cd Classroomly
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 3. Install Python Dependencies

Install all required Python packages using `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

Install Tailwind CSS and other Node.js packages:

```bash
npm install
```

### 5. Build Tailwind CSS

Generate the compiled CSS files:

```bash
npm run build
```

For development, you can use watch mode to automatically rebuild CSS when changes are detected:

```bash
npm run watch
```

### 6. Configure the Database

Apply Django database migrations:

```bash
python manage.py migrate
```

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the instructions in your terminal to set up your administrator credentials.

### 8. Launch Classroomly

Start the Django development server:

```bash
python manage.py runserver
```

Open your browser and visit:

**http://127.0.0.1:8000/**

---

## 📦 Dependency Management

Classroomly uses separate dependency managers for its backend and frontend.

| File | Description |
|---|---|
| `requirements.txt` | Python and Django packages |
| `package.json` | Node.js dependencies and scripts |
| `package-lock.json` | Exact npm dependency versions |

### Quick Installation

After cloning the repository, you can install the dependencies and build the frontend using:

```bash
pip install -r requirements.txt
npm install
npm run build
```

---

## 📁 Project Structure

```text
Classroomly/
│
├── apps/                   # Django applications
├── config/                 # Project configuration
├── templates/              # HTML templates
├── static/                 # Static assets
│   ├── css/
│   ├── js/
│   ├── images/
│   └── src/
│       └── input.css
│
├── manage.py
├── requirements.txt
├── package.json
├── package-lock.json
└── .gitignore
```

---

## 🔐 Git & Repository Notes

For a clean and organized repository, make sure the following are included in your `.gitignore`:

```gitignore
# Python
venv/
env/
__pycache__/
*.py[cod]

# Node.js
node_modules/

# Environment Variables
.env

# IDE
.vscode/
.idea/
```

**Important:**
- Never upload your virtual environment or `node_modules`.
- Keep `requirements.txt`, `package.json`, and `package-lock.json` in the repository.
- Keep secret keys and sensitive credentials out of GitHub.
- Ensure the compiled Tailwind CSS output is included in the deployment or generated during setup.

---

<p align="center">
  <strong>CLASSROOMLY</strong><br/>
  <sub>Setup and Installation Documentation</sub>
</p>