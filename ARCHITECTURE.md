# Twiggy Genie – System Architecture

## 1. Introduction

Twiggy Genie is an AI-powered food discovery and ordering web application that combines frontend development, backend APIs, cloud database services, and generative AI.

The system allows users to register, discover restaurants, explore food menus, receive AI-powered food recommendations, manage shopping carts, and place orders.

## 2. Technology Architecture

The application follows a client-server architecture with a separate frontend, backend, database, and AI service.

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React.js | User interface and interactions |
| Build Tool | Vite | Frontend development and build |
| Backend | Python FastAPI | API processing and business logic |
| Database | PostgreSQL (Neon) | Persistent application data |
| AI Service | Groq API | AI-powered food assistance |
| Hosting | Render | Application deployment |
| Version Control | GitHub | Source code management |

## 3. High-Level Architecture Diagram

```mermaid
flowchart TD
    U[User]
    F[React Frontend - Vite]
    B[FastAPI Backend]
    A[Authentication and Authorization]
    R[Restaurant and Food Services]
    C[Cart and Order Services]
    AI[AI Assistant Service]
    DB[(Neon PostgreSQL)]
    G[Groq API]

    U --> F
    F -->|HTTP API Requests| B
    B --> A
    B --> R
    B --> C
    B --> AI
    A --> DB
    R --> DB
    C --> DB
    AI --> G
    G --> AI
    B -->|API Responses| F
    F --> U
```

## 4. Component Architecture

### 4.1 Frontend Layer

**Technology:** React.js and Vite

Responsibilities:
- Display the application interface.
- Handle user registration and login.
- Display restaurant information and food menus.
- Collect food search queries.
- Provide the AI Food Assistant interface.
- Manage cart interactions and order requests.
- Communicate with the backend using HTTP requests.

### 4.2 Backend Layer

**Technology:** Python FastAPI

Responsibilities:
- Handle incoming API requests.
- Validate user authentication.
- Process restaurant and food searches.
- Manage cart and order operations.
- Communicate with the PostgreSQL database.
- Process AI assistant requests through Groq.
- Return responses to the frontend.

### 4.3 Database Layer

**Technology:** PostgreSQL hosted on Neon

The database provides persistent storage for application information.

Responsibilities:
- Store user information.
- Maintain restaurant records.
- Store food and menu information.
- Support cart and order-related operations.
- Provide structured data access to backend services.

### 4.4 AI Integration Layer

**Technology:** Groq API

The AI integration provides conversational food assistance.

Workflow:
1. The user enters a food-related query.
2. The frontend sends the query to the backend.
3. The backend processes the request.
4. The AI service communicates with Groq.
5. Groq generates a response.
6. The backend returns the response to the frontend.

The Groq API key is maintained as a backend environment variable.

## 5. Data Model

The following is the conceptual data model of Twiggy Genie.

### 5.1 Main Entities

| Entity | Purpose |
|---|---|
| User | Stores registered user information |
| Restaurant | Stores restaurant information |
| Dish | Stores food and menu information |
| Cart | Represents a user's shopping cart |
| Order | Stores order information |
| Order Item | Represents individual food items in an order |

### 5.2 Entity Relationships

```mermaid
erDiagram
    USER ||--o{ CART : owns
    USER ||--o{ ORDER : places
    RESTAURANT ||--o{ DISH : offers
    CART ||--o{ CART_ITEM : contains
    DISH ||--o{ CART_ITEM : selected
    ORDER ||--|{ ORDER_ITEM : contains
    DISH ||--o{ ORDER_ITEM : ordered

    USER {
        integer id PK
        string name
        string email
        string password
    }

    RESTAURANT {
        integer id PK
    }

    DISH {
        integer id PK
    }

    CART {
        integer id PK
    }

    CART_ITEM {
        integer id PK
    }

    ORDER {
        integer id PK
    }

    ORDER_ITEM {
        integer id PK
    }
```

**Note:** This is a conceptual relationship diagram based on the application's functionality. Exact table columns, foreign keys, and cardinalities should be verified against the SQLAlchemy models before treating it as the database's exact physical schema.

## 6. API Architecture

The frontend communicates with the FastAPI backend through HTTP endpoints.

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/signup` | POST | User registration |
| `/api/login` | POST | User authentication |
| `/api/me` | GET | Retrieve authenticated user information |
| `/api/restaurants` | GET | Retrieve restaurant information |
| `/api/chat` | POST | AI assistant interaction |
| `/api/cart` | GET | Retrieve cart information |
| `/api/orders` | GET | Retrieve order information |
| `/health` | GET | Application health check |

Other food search, cart, and order endpoints are implemented by the backend.

The exact endpoint methods and additional paths should be checked against the FastAPI route definitions.

## 7. Authentication and Security

The application uses token-based authentication.

Authentication workflow:

1. A user submits registration or login information.
2. The backend validates the submitted information.
3. The backend issues an authentication token after successful authentication.
4. The frontend uses the token for protected API requests.
5. The backend validates the token before allowing access to protected resources.

Security considerations:
- Passwords are handled using password hashing.
- Protected endpoints require authentication.
- Database credentials are maintained through environment variables.
- AI API credentials are kept on the backend.
- Sensitive configuration files must not be committed to GitHub.

## 8. Deployment Architecture

Twiggy Genie uses cloud-based deployment services.

```mermaid
flowchart TD
    GH[GitHub Repository]
    R[Render Hosting]
    N[Neon PostgreSQL]
    G[Groq AI API]
    U[Web Browser]

    GH -->|Deployment Source| R
    U -->|HTTPS| R
    R -->|Database Connection| N
    R -->|AI Requests| G
    R -->|Application Response| U
```

### Deployment Responsibilities

- **GitHub:** Stores the source code.
- **Render:** Builds and hosts the application.
- **Neon:** Provides managed PostgreSQL database hosting.
- **Groq:** Provides AI inference services.

Production credentials are configured through Render environment variables.

## 9. Architecture Trade-offs

| Technology / Decision | Advantages | Trade-offs |
|---|---|---|
| React.js | Reusable components and interactive UI | Requires frontend build and dependency management |
| FastAPI | Lightweight backend and automatic API documentation | Requires careful API validation and authentication |
| PostgreSQL | Structured relational data and SQL support | Requires database schema and migration management |
| Neon | Managed cloud PostgreSQL | Free-tier usage and storage limitations |
| Groq API | External AI inference without hosting an AI model | Depends on API availability, rate limits, and network connectivity |
| Render Free | Simple cloud deployment without initial hosting cost | Services can spin down after inactivity |
| Token authentication | Supports protected API access | Requires secure token handling and expiration management |

### Design Decisions

1. A separate frontend and backend make application components easier to maintain.
2. PostgreSQL provides structured storage for restaurant, user, and order information.
3. An external AI API avoids the need to host a large language model.
4. Cloud deployment makes the application accessible through a public URL.
5. Environment variables separate sensitive configuration from application source code.

## 10. Scalability and Future Improvements

Potential improvements include:
- Database indexing and query optimization.
- Improved API caching.
- More detailed order tracking.
- Enhanced restaurant filtering.
- AI recommendation personalization.
- Improved monitoring and error logging.
- Automated testing and deployment pipelines.
- Horizontal scaling with appropriate hosting plans.

## 11. Conclusion

Twiggy Genie integrates a modern frontend, Python backend, relational database, and generative AI service into a full-stack food discovery and ordering platform.

Its modular architecture separates user interaction, business logic, persistent data storage, and AI processing. This provides a foundation for future improvements, maintenance, and scalability.

---

**Project:** Twiggy Genie

**Category:** AI-Powered Full-Stack Web Application

**Frontend:** React.js

**Backend:** Python FastAPI

**Database:** Neon PostgreSQL

**AI:** Groq API

**Deployment:** Render

**Repository:** https://github.com/bhuvaneshwarim408-del/twiggy-genie

**Live Application:** https://twiggy-genie-xk1a.onrender.com
