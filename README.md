# 🍽️ Twiggy Genie – AI-Powered Food Discovery & Ordering

> Discover food, explore restaurants, and get intelligent food recommendations with AI.

## 1. Project Overview

Twiggy Genie is an AI-powered food discovery and ordering web application. It helps users explore restaurants, browse food menus, receive AI-generated food suggestions, manage their cart, and place orders through an interactive web interface.

**Live Website:** https://twiggy-genie-xk1a.onrender.com

**GitHub Repository:** https://github.com/bhuvaneshwarim408-del/twiggy-genie

## 2. Key Features

- User registration and login.
- Restaurant discovery.
- Food menu browsing.
- AI-powered food assistant.
- Food recommendations using Groq AI.
- Food search.
- Shopping cart management.
- Order placement.
- Responsive web interface.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Build Tool | Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database Hosting | Neon |
| AI Integration | Groq API |
| Deployment | Render |
| Version Control | Git, GitHub |

## 4. Project Structure

```text
twiggy-genie/
│
├── app/
│   ├── main.py
│   ├── auth.py
│   ├── db.py
│   ├── models.py
│   ├── seed.py
│   └── ...
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── style.css
│   ├── package.json
│   └── vite.config.js
│
├── data/
│   └── Restaurant and food datasets
│
├── .env.example
├── .gitignore
├── requirements.txt
├── start.ps1
├── Dockerfile
├── README.md
└── ARCHITECTURE.md
```

## 5. Local Setup and Installation

### Prerequisites

- Python 3.10 or later.
- Node.js and npm.
- Git.
- A PostgreSQL database.
- A Groq API key for AI functionality.

### Step 1: Clone the repository

```bash
git clone https://github.com/bhuvaneshwarim408-del/twiggy-genie.git
cd twiggy-genie
```

### Step 2: Create a Python virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install backend dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

### Step 5: Configure environment variables

Create a local `.env` file using the committed `.env.example` template.

```powershell
Copy-Item .env.example .env
```

Add your own database connection string and Groq API key to `.env`.

### Step 6: Start the application

On Windows, use the project startup script:

```powershell
.\start.ps1
```

The application can then be opened using the local address configured by the project.

## 6. Environment Configuration

The following is the environment variable template. It contains placeholders only, not real credentials.

### `.env.example`

```env
DATABASE_URL=
GROQ_API_KEY=
```

**Configuration details:**

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL database connection |
| `GROQ_API_KEY` | Groq AI API authentication |

Obtain your own credentials for local development. Production environment variables are configured through Render.

**Security rules:**
- Never commit `.env` to GitHub.
- Never include real passwords or API keys in `.env.example`.
- Keep production credentials in Render environment settings.
- If a secret was previously committed, rotate it; deleting the current file does not remove it from Git history.

## 7. Test Login Details

The application supports user registration and login.

**Demo testing procedure:**

1. Open the live application.
2. Select Sign Up.
3. Register a new test account using your own test email and password.
4. Log in using the account you created.
5. Test restaurant browsing, the AI assistant, cart and order functionality.

**Preconfigured demo account:** No verified shared demo credentials are provided in this repository. Evaluators can register their own account.

Do not publish personal account credentials.

## 8. Feature Status

| Feature | Status |
|---|---|
| User Registration | Working |
| User Login | Working |
| Restaurant Discovery | Working |
| Food Menu | Working |
| Food Search | Working |
| AI Food Assistant | Working |
| Food Recommendations | Working |
| Shopping Cart | Working |
| Order Placement | Working |
| Cloud Deployment | Working |

*Status reflects the project's manual testing as of December 2026.*

## 9. AI Usage Log

### AI Service

**Provider:** Groq API

**Purpose:** Powering the Twiggy Genie AI Food Assistant.

### AI Usage

| AI Function | Description |
|---|---|
| Food Suggestions | Generates food recommendations based on user queries. |
| Food Discovery | Helps users explore food choices. |
| Conversational Assistant | Responds to food-related questions. |
| Recommendation Support | Provides suggestions based on the user's stated preferences. |

### AI Request Workflow

1. A user enters a message in the AI Food Assistant.
2. The React frontend sends the request to the backend.
3. FastAPI processes the request.
4. The backend communicates with the Groq API.
5. The AI-generated response is returned to the frontend.
6. The response is displayed to the user.

### AI Usage and Security

- AI requests are processed through the backend.
- The Groq API key is stored as an environment variable.
- API credentials are not exposed in frontend source code.
- AI-generated recommendations are suggestions and should be checked by users.

## 10. Deployment Architecture

| Service | Responsibility |
|---|---|
| GitHub | Source code hosting |
| Render | Application hosting |
| Neon | PostgreSQL database hosting |
| Groq | AI inference service |

**Live URL:** https://twiggy-genie-xk1a.onrender.com

## 11. Future Enhancements

- Personalized food recommendations.
- Improved restaurant filtering.
- Enhanced food discovery.
- Additional payment integrations.
- Improved order tracking.
- Expanded restaurant datasets.

## 12. Project Conclusion

Twiggy Genie combines web development, cloud database management, and generative AI to create an interactive food discovery and ordering platform.

The project demonstrates the integration of React, FastAPI, PostgreSQL, and Groq AI into a deployed full-stack application.

---

**Project:** Twiggy Genie  
**Category:** AI-Powered Web Application  
**Domain:** Artificial Intelligence and Food Technology  
**Repository:** https://github.com/bhuvaneshwarim408-del/twiggy-genie  
**Live Application:** https://twiggy-genie-xk1a.onrender.com
