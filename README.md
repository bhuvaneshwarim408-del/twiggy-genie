# 🍽️ Twiggy Genie – AI-Powered Food Discovery & Ordering

**Discover food. Explore restaurants. Get smarter food recommendations with AI!**

## 🌟 About the Project

Twiggy Genie is an AI-powered food discovery and ordering web application designed to make finding food easier and more interactive.

Users can explore restaurants, browse food menus, receive AI-powered food recommendations, manage their shopping cart, and place orders through a user-friendly interface.

## ✨ Features

- **User Authentication:** User registration and login.
- **Restaurant Discovery:** Explore available restaurants.
- **Food Menu:** Browse food items and menu details.
- **AI Food Assistant:** Get food suggestions and interact with an AI assistant.
- **Smart Recommendations:** Discover food based on user queries.
- **Shopping Cart:** Add and manage food items.
- **Order Management:** Place and manage orders.
- **Responsive Interface:** Access the application through a web browser.

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Build Tool | Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database Hosting | Neon |
| AI Integration | Groq API |
| Deployment | Render |
| Version Control | Git, GitHub |

## 🏗️ Project Architecture

Twiggy Genie follows a client-server architecture.

1. **Frontend:** React provides the user interface and communicates with backend APIs.
2. **Backend:** FastAPI handles authentication, restaurant information, food searches, cart operations, and orders.
3. **Database:** Neon PostgreSQL stores application data.
4. **AI Service:** Groq API powers the AI Food Assistant.
5. **Deployment:** Render hosts the deployed application.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture.

## 🔄 Application Workflow

```text
             USER
               |
               v
        REACT FRONTEND
               |
               v
        FASTAPI BACKEND
               |
        +------+------+
        |             |
        v             v
   NEON DATABASE   GROQ AI
        |             |
        +------+------+
               |
               v
        USER RESPONSE
```

## 🚀 Live Application

**Try Twiggy Genie here:**

https://twiggy-genie-xk1a.onrender.com

## ⚙️ Run Locally

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/bhuvaneshwarim408-del/twiggy-genie.git
cd twiggy-genie
```

### 2. Create a Virtual Environment

```bash
py -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 5. Configure Environment Variables

Configure the following environment variables in your deployment environment or local environment configuration:

```env
DATABASE_URL=your_postgresql_connection_string
GROQ_API_KEY=your_groq_api_key
```

Never upload real API keys, passwords, or database credentials to GitHub.

### 6. Start the Application

Use the project's configured startup script:

```powershell
.\start.ps1
```

## ☁️ Deployment

Twiggy Genie is deployed using:

- **GitHub:** Source code repository.
- **Render:** Web application hosting.
- **Neon:** PostgreSQL database hosting.
- **Groq:** AI service integration.

Environment variables are configured securely through Render.

## 🔐 Security

- Token-based authentication.
- Protected backend API endpoints.
- Environment-based secret configuration.
- Database credentials are not included in source code.

## 🔮 Future Enhancements

- Personalized food recommendations.
- Improved restaurant filtering.
- Enhanced AI-based food discovery.
- Additional payment integration.
- Improved order tracking.
- More restaurant and food datasets.

## 👩‍💻 Project Information

**Project Name:** Twiggy Genie

**Category:** AI-Powered Web Application

**Domain:** Artificial Intelligence and Food Technology

**Repository:** https://github.com/bhuvaneshwarim408-del/twiggy-genie

## ❤️ Conclusion

Twiggy Genie brings together artificial intelligence, food discovery, and online ordering in one platform. It aims to provide users with a simple, interactive, and intelligent food discovery experience.
