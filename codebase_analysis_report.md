# CareerCompass AI Codebase Analysis Report

This document provides a comprehensive technical overview and diagnostic report of the **CareerCompass AI** codebase.

---

## 1. App Overview
**CareerCompass AI** is a web-based, AI-driven career counseling companion designed for students and early-career professionals. Built on Python Flask and powered by IBM Watsonx.ai (using `meta-llama/llama-3-3-70b-instruct` with fallbacks), the application generates tailored career pathways, skill gap assessments, labor market trends, and actionable roadmap milestones. By combining structured AI analysis with a real-time chat interface, a PDF resume analyzer, an interactive interview preparation platform, and MongoDB persistent storage, it tracks user readiness scores and milestone progress over time to help users navigate their professional growth systematically.

---

## 2. Current Features (Working Implementations)
Based strictly on the codebase implementation, the following features are actively wired:

*   **Multi-Model Fallback LLM Chain**: Connects to IBM Watsonx.ai using credentials stored in `.env`. It attempts inference with the primary model (`meta-llama/llama-3-3-70b-instruct`) and dynamically falls back to `ibm/granite-8b-code-instruct` and `ibm/granite-guardian-3-8b` if the primary fails.
*   **User Session Authentication**: Utilizes `Flask-Login` and `Flask-Bcrypt` for registration, hashed password storage, login sessions, and page protection via `@login_required`.
*   **Persisted User Profiles**: Allows users to save/update career data (Name, Domain, Skills, Experience, and Career Goals) which is written to MongoDB.
*   **Persistent Chat Counselor**: Chat interface featuring real-time messaging, simulated typing animations, and custom markdown rendering (headers, bold/italic text, code blocks, lists). Conversational context is maintained by passing the last 10 chat logs to the LLM. It includes a copy-to-clipboard button and a "Clear Chat" API.
*   **Profile Career Pathway Generator**: Consumes profile parameters (domain, skills, timeline, goals) and prompts Watsonx.ai to output a structured JSON containing readiness scores, skill gaps, strengths, salary bands, suggested job roles, and milestone tasks.
*   **Interactive Readiness Score Chart**: Graphs historical career readiness scores over time using Chart.js on the dashboard page, pulling data from historical profile analyses.
*   **Milestone Checklist Tracker**: Provides an interactive dashboard panel where users can check off milestones (30 Days, 90 Days, 6 Months) which updates the backend database status with completion dates.
*   **DuckDuckGo Web Scraping Trends**: Automatically queries DuckDuckGo for live hiring trends, skills demand, and salary info based on the user's career domain, using BeautifulSoup to parse web results and LLM summarization. It falls back to pre-set estimates if scraping fails. Includes Perplexity-style numbered citations link lists.
*   **Resume Parser & Job Fit Analyzer**: Enables uploading a PDF resume, parses its text using `PyPDF2`, extracts career details via Watsonx, syncs the parsed attributes directly to the user profile, and computes a Job Fit Analysis score alongside strengths, gaps, and an AI verdict.
*   **Interview Prep Mode**: Generates 5 job-specific interview questions based on the candidate's career goals and domain, allows typing responses, and provides constructive AI answer feedback evaluations.
*   **Autonomous Monitoring & Re-engagement (PS 15 Compliance)**: Integrates an `APScheduler` background thread running every 24 hours to monitor milestones status, profile update drift (14 days), and generate custom login re-engagement banners via Watsonx for inactive users (7+ days).
*   **Dynamic Theme Toggle**: Theme switcher (dark/light mode) persisted in `localStorage` (`cc_theme`) and synced across all pages.
*   **API Health Monitor**: Periodically calls `/api/health` to confirm server status, DB connection connectivity, and LLM model selection, updating the status dot on the navbar.

---

## 3. File & Folder Structure

```
a:\INTERN\PROJECT\CAREER\
├── .env                       # Environment credentials (IBM Cloud API Key, Watsonx Project ID, MongoDB URI)
├── app.py                     # Main Flask backend (routing, DB queries, LLM integration, scraping, background tasks)
├── requirements.txt           # Python dependencies (fully populated)
├── setup.py                   # Automated installer script upgrading pip and installing packages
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
    ├── home.html              # Student home dashboard landing page
    ├── interview.html         # Interactive interview preparation workspace
    ├── landing.html           # Public landing and marketing page
    ├── login.html             # User authentication login form
    ├── profile.html           # User profile editing and saving form
    ├── register.html          # New user registration form
    ├── resume.html            # PDF Upload and resume analysis page
    └── trends.html            # Labor market research page
```

---

## 4. API Endpoints

All backend endpoints are implemented in `app.py`:

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | Serves the landing page (`landing.html`). |
| `GET`/`POST` | `/register` | Public | Renders the registration form; registers a new user with bcrypt-hashed passwords. |
| `GET`/`POST` | `/login` | Public | Renders the login form; authenticates and starts session; generates re-engagement text if inactive >= 7 days. |
| `GET` | `/logout` | Authenticated | Clears user session and redirects to `/login`. |
| `GET` | `/home` | Authenticated | Renders the student home page (`home.html`). |
| `GET`/`POST` | `/profile` | Authenticated | Renders profile editor page and processes POST form edits to MongoDB. |
| `GET` | `/chat` | Authenticated | Renders the counselor workspace (`chat.html`). |
| `GET` | `/dashboard` | Authenticated | Renders the dashboard page (`dashboard.html`). |
| `GET` | `/trends` | Authenticated | Renders the market trends page (`trends.html`). |
| `GET`/`POST` | `/resume` | Authenticated | Renders resume upload portal (`resume.html`) and parses uploaded PDF file. |
| `GET` | `/interview` | Authenticated | Renders interview preparation page (`interview.html`). |
| `GET` | `/api/resume-fit` | Authenticated | Computes job fit details based on user's current skills and career goals. |
| `GET` | `/api/interview-questions` | Authenticated | Dynamically generates 5 job-specific interview questions via Watsonx. |
| `POST` | `/api/evaluate-answer` | Authenticated | Evaluates interview answer and provides AI feedback. |
| `POST` | `/api/save-profile` | Authenticated | Receives JSON profile data to update user profile in MongoDB. |
| `POST` | `/api/chat` | Authenticated | Takes user messages, queries Watsonx.ai with chat history + system instruction context, stores dialogue in MongoDB, and returns AI response. |
| `POST` | `/api/analyze` | Authenticated | Consumes user profile inputs, triggers Watsonx.ai to generate structured JSON career analytics, saves the run record to history, and returns it. |
| `GET` | `/api/trends` | Authenticated | Executes DuckDuckGo search queries, parses results, uses Watsonx.ai to generate structured market trend summaries, and returns them. |
| `POST` | `/api/clear` | Authenticated | Empties the `chat_history` array in MongoDB for the logged-in user. |
| `POST` | `/api/dismiss-engagement` | Authenticated | Clears/dismisses the re-engagement banner message in MongoDB. |
| `GET` | `/api/dashboard-stats` | Authenticated | Aggregates readiness scores, total analyses count, chat counts, and milestones status to build dashboard visuals. |
| `GET` | `/api/chat-history` | Authenticated | Returns the last 10 chat messages from MongoDB. |
| `POST` | `/api/milestone-complete` | Authenticated | Toggles milestone completion state (`completed` boolean, `completed_date` timestamp). |
| `GET` | `/api/user-profile` | Authenticated | Returns the logged-in user's profile details. |
| `GET` | `/api/health` | Public | Returns server status, target LLM IDs, and MongoDB connectivity status. |

---

## 5. Frontend Pages & Interactions

1.  **Landing Page (`landing.html`)**
    *   *Renders*: Hero section, model details, features list, and signup redirects.
    *   *Interactions*: Theme toggler with persistent CSS variables.
2.  **Registration Page (`register.html`)**
    *   *Renders*: Email and password signup fields.
    *   *Interactions*: Frontend validation checking password matching.
3.  **Login Page (`login.html`)**
    *   *Renders*: Credentials inputs.
    *   *Interactions*: Stores `?q=` teaser queries to auto-submit to `/chat` post-login.
4.  **Student Home Page (`home.html`)**
    *   *Renders*: Key statistics (readiness score, skill count, last active date), navigation cards.
    *   *Interactions*: Display of dynamic profile dashboard indices.
5.  **Profile Page (`profile.html`)**
    *   *Renders*: Profile fields form (Name, Domain, Experience, Skills, Goals).
    *   *Interactions*: Submits changes to Mongo and updates `localStorage` configurations.
6.  **Counselor Chat Page (`chat.html`)**
    *   *Renders*: Prompt cards, side-panel history, chat bubbles.
    *   *Interactions*: Renders markdown response text, supports clipboard copy, clears chat history.
7.  **Dashboard Page (`dashboard.html`)**
    *   *Renders*: Career stepper progress, readiness line graph (`Chart.js`), action cards.
    *   *Interactions*: Generates roadmaps with a detailed multi-step loader indicator.
8.  **Market Trends Page (`trends.html`)**
    *   *Renders*: Hiring trends overview, salaries, required skill rankings, web search citations.
    *   *Interactions*: Queries `/api/trends` to scrape DDG search indexes and summarize.
9.  **Resume Page (`resume.html`)**
    *   *Renders*: File drag-and-drop / upload input for PDF resumes, extraction logs, and Job Fit Analysis card.
    *   *Interactions*: Uploads PDF to parser, extracts details to fill user profile, and retrieves fit score details asynchronously.
10. **Interview Prep Page (`interview.html`)**
    *   *Renders*: Custom behavioral & technical question stepper, response text fields, AI evaluation cards.
    *   *Interactions*: Dynamically retrieves questions on click, submits response answers for coaching evaluation.

---

## 6. Database Schema (MongoDB `users` Collection)
Direct database connection storage mapping holds the following data structure:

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
        "skill_gap_score": "number (0-100)",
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
  "notifications": [
    {
      "type": "string (milestone_overdue_30 | milestone_overdue_90 | milestone_overdue_180 | interest_drift)",
      "message": "string",
      "timestamp": "datetime"
    }
  ],
  "re_engagement_message": "string | null",
  "created_at": "datetime",
  "last_active": "datetime"
}
```

---

## 7. Diagnostic Findings & Resolutions

### Resolved Issues
1.  **Missing Python Dependencies in `requirements.txt`**:
    *   *Resolution*: Dependency list has been updated to include all import packages (`pymongo`, `flask-bcrypt`, `flask-login`, `beautifulsoup4`, `pypdf2`, and `apscheduler`). Launch errors have been eliminated.
2.  **MongoDB Connection Connectivity**:
    *   *Resolution*: Dev environment host IP whitelist configuration verified. Connection establishes successfully, initializing index controls and passing test validations.
3.  **Mismatched & Outdated Documentation**:
    *   *Resolution*: Re-wrote `README.md` to accurately document current multi-page paths, environment configuration keys, Render deployment, and PS 15 compliance details.

### Remaining Gaps
1.  **Lack of Backend Password Confirmation Validation**:
    *   *Issue*: `/register` route extracts `password` but ignores matching checks against `confirm_password` in the backend API.
    *   *Implication*: Vulnerable to direct API exploitation where accounts could be registered with mismatched passwords.
2.  **Scraper Fragility for Live Market Trends**:
    *   *Issue*: HTML selector-dependent parsing of search engine results in `/api/trends`.
    *   *Implication*: Changes to external layouts will cause trend analysis to fall back to static estimations.
3.  **Third-Party Assets over CDN**:
    *   *Issue*: Bootstrap, Google Fonts, and Chart.js libraries load exclusively via CDN.
    *   *Implication*: App UI degrades or breaks completely in offline development settings.
