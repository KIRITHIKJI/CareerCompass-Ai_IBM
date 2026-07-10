# CareerCompass AI Codebase Analysis Report

This document provides a comprehensive technical overview and diagnostic report of the **CareerCompass AI** codebase.

---

## 1. App Overview
**CareerCompass AI** is a web-based, AI-driven career counseling companion designed for students and early-career professionals. Built on Python Flask and powered by IBM Watsonx.ai (using `meta-llama/llama-3-3-70b-instruct` with fallbacks), the application generates tailored career pathways, skill gap assessments, labor market trends, and actionable roadmap milestones. By combining structured AI analysis with a real-time chat interface and MongoDB persistent storage, it tracks user readiness scores and milestone progress over time to help users navigate their professional growth systematically.

---

## 2. Current Features (Working Implementations)
Based strictly on the codebase implementation, the following features are actively wired:

*   **Multi-Model Fallback LLM Chain**: Connects to IBM Watsonx.ai using credentials stored in `.env`. It attempts inference with the primary model (`meta-llama/llama-3-3-70b-instruct`) and dynamically falls back to `ibm/granite-8b-code-instruct` and `ibm/granite-guardian-3-8b` if the primary fails.
*   **User Session Authentication**: Utilizes `Flask-Login` and `Flask-Bcrypt` for registration, hashed password storage, login sessions, and page protection via `@login_required`.
*   **Persisted User Profiles**: Allows users to save/update career data (Name, Domain, Skills, Experience, and Career Goals) which is written to MongoDB and synced locally in `localStorage` (`careercompass_profile`).
*   **Persistent Chat Counseling**: Chat interface featuring real-time messaging, simulated typing animations, and custom markdown rendering (headers, bold/italic text, code blocks, lists). Conversational context is maintained by passing the last 10 chat logs to the LLM. It includes a copy-to-clipboard button and a "Clear Chat" API.
*   **Profile Career Pathway Generator**: Consumes profile parameters (domain, skills, timeline, goals) and prompts Watsonx.ai to output a structured JSON containing readiness scores, skill gaps, strengths, salary bands, suggested job roles, and milestone tasks.
*   **Interactive Readiness Score Chart**: Graphs historical career readiness scores over time using Chart.js on the dashboard page, pulling data from historical profile analyses.
*   **Milestone Checklist Tracker**: Provides an interactive dashboard panel where users can check off milestones (30 Days, 90 Days, 6 Months) which updates the backend database status with completion dates.
*   **DuckDuckGo Web Scraping Trends**: Automatically queries DuckDuckGo for live hiring trends, skills demand, and salary info based on the user's career domain, using BeautifulSoup to parse web results and LLM summarization. It falls back to pre-set estimates if scraping fails.
*   **Dynamic Theme Toggle**: Theme switcher (dark/light mode) persisted in `localStorage` (`cc_theme`) and synced across all pages.
*   **API Health Monitor**: Periodically calls `/api/health` to confirm server status, DB connection connectivity, and LLM model selection, updating the status dot on the navbar.

---

## 3. File & Folder Structure

```
a:\INTERN\PROJECT\CAREER\
├── .env                       # Environment credentials (IBM Cloud API Key, Watsonx Project ID, MongoDB URI)
├── app.py                     # Main Flask backend (routing, DB queries, LLM integration, scraping)
├── requirements.txt           # Python dependencies (missing critical packages)
├── setup.py                   # Automated script upgrading pip and installing packages
├── test_auth.py               # Authentication and registration unit tests
├── static/
│   ├── css/
│   │   └── style.css          # Core CSS stylesheet, theme colors, responsive grid, animations
│   └── js/
│       ├── app.js             # General app JS (theme toggle, chat logic, trends retrieval, markdown parser)
│       └── dashboard.js       # Dashboard-specific logic (metrics loading, Chart.js graph, checklist toggling, pathway form submits)
└── templates/
    ├── chat.html              # AI counselor workspace interface
    ├── dashboard.html         # Main user stats, milestone roadmap, and pathway forms
    ├── landing.html           # Public landing and marketing page
    ├── login.html             # User authentication login form
    ├── profile.html           # User profile editing and saving form
    ├── register.html          # New user registration form
    └── trends.html            # Labor market research page
```

---

## 4. API Endpoints

All backend endpoints are implemented in `app.py`:

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | Serves the landing page (`landing.html`). |
| `GET`/`POST` | `/register` | Public | Renders the registration form; registers a new user with bcrypt-hashed passwords. |
| `GET`/`POST` | `/login` | Public | Renders the login form; authenticates and starts session via `Flask-Login`. |
| `GET` | `/logout` | Authenticated | Clears user session and redirects to `/login`. |
| `GET`/`POST` | `/profile` | Authenticated | Renders profile editor page and processes POST form edits to MongoDB. |
| `GET` | `/chat` | Authenticated | Renders the counselor workspace (`chat.html`). |
| `GET` | `/dashboard` | Authenticated | Renders the dashboard page (`dashboard.html`). |
| `GET` | `/trends` | Authenticated | Renders the market trends page (`trends.html`). |
| `POST` | `/api/save-profile` | Authenticated | Receives JSON profile data to update user profile in MongoDB. |
| `POST` | `/api/chat` | Authenticated | Takes user messages, queries Watsonx.ai with chat history + system instruction context, stores dialogue in MongoDB, and returns AI response. |
| `POST` | `/api/analyze` | Authenticated | Consumes user profile inputs, triggers Watsonx.ai to generate structured JSON career analytics, saves the run record to history, and returns it. |
| `GET` | `/api/trends` | Authenticated | Executes 4 DuckDuckGo search queries for the user's domain, parses results, uses Watsonx.ai to generate structured market trend summaries, and returns them. |
| `POST` | `/api/clear` | Authenticated | Empties the `chat_history` array in MongoDB for the logged-in user. |
| `GET` | `/api/dashboard-stats`| Authenticated | Aggregates readiness scores, total analyses count, chat counts, and milestones status to build dashboard visuals. |
| `GET` | `/api/chat-history` | Authenticated | Returns the last 10 chat messages from MongoDB. |
| `POST` | `/api/milestone-complete`| Authenticated| Toggles milestone completion state (`completed` boolean, `completed_date` timestamp). |
| `GET` | `/api/user-profile` | Authenticated | Returns the logged-in user's profile details. |
| `GET` | `/api/health` | Public | Returns server status, target LLM IDs, and MongoDB connectivity status. |

---

## 5. Frontend Pages & Interactions

1.  **Landing Page (`landing.html`)**
    *   *Renders*: Hero section, model badge details, feature cards, and calls to action.
    *   *Interactions*: Theme toggler with persistent dark/light mode stylesheet variables.
2.  **Registration Page (`register.html`)**
    *   *Renders*: Signup form (Email, Password, Confirm Password).
    *   *Interactions*: Form submission validation; checks client-side if `password` and `confirm_password` match, appending the `.is-invalid` class and raising a validation block.
3.  **Login Page (`login.html`)**
    *   *Renders*: Credentials form (Email, Password).
    *   *Interactions*: HTML required validation and displays server-side validation error flashes.
4.  **Profile Page (`profile.html`)**
    *   *Renders*: Fields for Name, Domain select box, Experience Level select box, Skills comma-separated input, Goals textarea.
    *   *Interactions*: Form submission caches user profile in `localStorage` under `careercompass_profile` and saves it in MongoDB.
5.  **Counselor Chat Page (`chat.html`)**
    *   *Renders*: Profile details sidebar, suggested prompts chips, clear-conversation trash icon, input textbox, and message container.
    *   *Interactions*:
        *   Loads database-stored chat history on page load (`loadChatHistoryForPage`).
        *   Markdown parser renders structured code blocks (`<pre>`), bold/italic formatting, and lists inside bubble blocks.
        *   "Copy Response" button copies raw assistant response text to clipboard.
        *   Enter key triggers text submissions; typing indicators slide in.
        *   "Clear" button clears historical chats.
6.  **Dashboard Page (`dashboard.html`)**
    *   *Renders*: Metrics cards, historical readiness score graph, profile form inputs, agentic reasoning step animation, readiness score gauge ring (SVG), dynamic results containers, and a checkbox-based milestone checklist.
    *   *Interactions*:
        *   Fetches dynamic stats, milestone checkboxes, and recent chat history previews on load.
        *   Graph drawn using `Chart.js`.
        *   Milestone checkboxes trigger API status toggling, changing card color and displaying timestamp indicators.
        *   Pathway form triggers an animated agentic multi-step loader (simulated 1.2s intervals per step for 5 steps) before making the POST request, rendering analysis lists, and animating the SVG readiness score ring.
        *   Recent chats list links directly to corresponding message IDs in `/chat` (e.g. `/chat#msg-0`).
7.  **Market Trends Page (`trends.html`)**
    *   *Renders*: Domain selection message, analysis load button, dynamic lists for roles/skills, salary comparison cards, and duckduckgo citation links.
    *   *Interactions*: Triggers search scraping and LLM processing on button click, displaying formatted lists.

---

## 6. Database Schema (MongoDB `users` Collection)
There are no formal ODM (Mongoose or MongoEngine) models in Python. Database structures are accessed directly. The schema constructed by document insertions consists of:

```json
{
  "_id": "ObjectId",
  "email": "string (unique key)",
  "password_hash": "string (bcrypt)",
  "profile": {
    "name": "string",
    "domain": "string",
    "skills": "string (comma-separated list)",
    "experience": "string",
    "goal": "string"
  },
  "chat_history": [
    {
      "role": "user | assistant",
      "content": "string",
      "timestamp": "ISO-8601 string"
    }
  ],
  "analysis_history": [
    {
      "run_date": "datetime",
      "inputs": {
        "name": "string",
        "domain": "string",
        "experience": "string",
        "skills": "string",
        "goal": "string",
        "timeline": "string",
        "work_type": "string"
      },
      "results": {
        "skill_gaps": [
          {
            "skill": "string",
            "priority": "High | Medium | Low",
            "resource": "string"
          }
        ],
        "strengths": ["string"],
        "recommendations": ["string"],
        "salary_range": "string",
        "career_readiness_score": "number (0-100)",
        "job_roles": [
          {
            "title": "string",
            "salary": "string",
            "description": "string"
          }
        ],
        "timeline_milestones": {
          "30_days": "string",
          "90_days": "string",
          "6_months": "string"
        }
      }
    }
  ],
  "milestones": {
    "30_days": {
      "completed": "boolean",
      "completed_date": "datetime | null"
    },
    "90_days": {
      "completed": "boolean",
      "completed_date": "datetime | null"
    },
    "6_months": {
      "completed": "boolean",
      "completed_date": "datetime | null"
    }
  },
  "created_at": "datetime",
  "last_active": "datetime"
}
```

---

## 7. Gaps & Broken Things (Diagnostic Findings)

Based on static analysis and automated verification tests, these issues require correction:

1.  **Missing Python Dependencies in `requirements.txt`**:
    *   *Issue*: The backend (`app.py`) imports `pymongo`, `flask_bcrypt`, `flask_login`, and `bs4` (BeautifulSoup). None of these libraries are declared in `requirements.txt`.
    *   *Implication*: Clean installations via `pip install -r requirements.txt` or `python setup.py` will crash immediately with `ImportError` on launch.
2.  **MongoDB SSL TLS Alert Internal Error**:
    *   *Issue*: The MongoDB connection string configured in `.env` triggers:
        `[SSL: TLSV1_ALERT_INTERNAL_ERROR] tlsv1 alert internal error`
        This occurs because the MongoDB Atlas cluster (`cluster0.5gbp0r4.mongodb.net`) whitelists access by client IP, and the current dev server's IP is not in its access control list.
    *   *Implication*: The authentication, profile, dashboard, and counseling modules are non-functional on this machine because MongoDB client initialization fails, preventing page routes and registration submissions.
3.  **Lack of Backend Password Confirmation Validation**:
    *   *Issue*: The `/register` route in `app.py` extracts `password` but completely ignores `confirm_password`. Match validation is only performed in client-side Javascript inside `register.html`.
    *   *Implication*: If a direct HTTP POST request is made to `/register` bypassing the browser, accounts can be registered with mismatched credentials, leading to potential account lockout.
4.  **Outdated and Mismatched Documentation in `README.md`**:
    *   *Issue*: The documentation lists:
        *   A single `templates/index.html` file (the app actually uses 7 files).
        *   Outdated fallback models: `ibm/granite-3-8b-instruct` and `meta-llama/llama-3-1-8b-instruct` (the code uses `ibm/granite-8b-code-instruct` and `ibm/granite-guardian-3-8b`).
        *   Outdated environment variable values.
5.  **Scraper Fragility for Live Market Trends**:
    *   *Issue*: `/api/trends` scrapes HTML directly from DuckDuckGo using specific markup elements (e.g. `div.result`, `a.result__snippet`).
    *   *Implication*: If DuckDuckGo alters its search page layout (which happens frequently), the scraper will fail, defaulting the user to estimated fallback data.
6.  **Third-Party Assets over CDN**:
    *   *Issue*: CSS/JS frameworks (Bootstrap, Bootstrap Icons, Chart.js) are loaded via CDN links.
    *   *Implication*: The application is unusable in offline scenarios.
