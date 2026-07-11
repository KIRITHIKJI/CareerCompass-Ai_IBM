# 🧭 CareerCompass AI

[![Python Version](https://img.shields.io/badge/Python-3.10-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask Framework](https://img.shields.io/badge/Flask-2.2-000000.svg?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![IBM Watsonx.ai](https://img.shields.io/badge/IBM_Watsonx.ai-Llama--3.3-blueviolet.svg?style=for-the-badge&logo=ibm&logoColor=white)](https://www.ibm.com/watsonx)
[![MongoDB Atlas](https://img.shields.io/badge/MongoDB-Atlas-47A248.svg?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/atlas)
[![Bootstrap CSS](https://img.shields.io/badge/Bootstrap-5.3-7952B3.svg?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

### *IBM-AICTE Internship 2026: Problem Statement 15 (Agentic Career Counseling Companion)*

CareerCompass AI is an intelligent, agentic career counseling companion designed to guide students and early-career professionals in discovering optimal career pathways, identifying and closing skill gaps, mapping progressive milestones, and practicing for target role interviews.

---

## 🎯 Why CareerCompass AI?

Navigating early-career pathways can feel overwhelming and fragmented. Traditional career guidance is often static, expensive, or generalized. 

**CareerCompass AI** acts as a personalized, 24/7 autonomous career mentor. By analyzing resumes and user profiles, it maps specific milestones, crawls live market salaries and trends, and generates customizable behavioral and technical interview questions, helping candidates close skill gaps and build solid, market-ready preparation plans.

---

## 🚀 Features

The system is organized into modular feature categories to ensure a highly focused and clean user experience:

### 🧠 Core AI & Career Guidance
*   **AI Chat Counselor (`/chat`)**: Interactive conversation interface with memory that maintains persistent chat history sidebars. Ask advice, discuss pathways, or request resource suggestions.
*   **Target Pathway Stepper**: Translates user goals and experience levels into specific 30-day, 90-day, and 6-month actionable roadmap milestones.

### 📄 Intelligent Profile & Resume Analysis
*   **Resume Parser (`/resume`)**: PDF-based upload that extracts core candidate attributes (Skills, Domain, Experience Level, Education, Projects, and Summary) utilizing Watsonx.ai LLMs.
*   **Job Fit Analysis**: Compares parsed resume metrics against target roles to return a percentage fit score along with detailed strengths ("What You Bring") and development areas ("Where to Grow").

### 📊 Real-Time Dashboard & Market Intelligence
*   **Career Dashboard (`/dashboard`)**: Actionable center displaying candidate readiness stats, dynamic roadmap lists, and visual progress steppers.
*   **Labor Market Trends (`/trends`)**: Live web research searches fetching domain salaries (fresher, mid, senior), in-demand skills, and market outlooks, backed by Perplexity-style numbered citation link lists.

### 💼 Interview Preparation Workspace
*   **Mock Interview Board (`/interview`)**: Interactive workspace generating 5 job-specific behavioral and technical questions based on the candidate's latest profile.
*   **Coaching & Evaluations**: Submits candidate text responses to the AI engine for detailed feedback and grade ratings.
*   **Get New Questions**: Real-time refresh button featuring state locking (disabling on double-click), random style variations to ensure uniqueness, and cache-bypassing parameters.

### 🤖 PS 15 Compliance: Autonomous Monitoring Loop
The application implements an background agent monitoring loop built with `APScheduler` that runs every 24 hours:
*   **Milestone Audits**: Inspects active milestones and inserts warning notifications if overdue milestones are flagged.
*   **Profile Freshness Check**: Automatically nudges the candidate with warnings if their profile has not been updated for 14+ days.
*   **Watsonx.ai Re-engagement Generator**: For users inactive for 7+ days, the loop invokes Watsonx to draft a personalized welcoming message based on their goals and overdue tasks, stored in the DB and displayed immediately upon their next login.

---

## 🗺️ System Workflow

Below is the conceptual user journey through CareerCompass AI:

```mermaid
graph TD
    A[User Registration / Login] --> B[Upload Resume / Setup Profile]
    B --> C[AI Extracts Summary, Skills, Goals, Education & Interests]
    C --> D[Generate Job Fit Score & Career Pathway]
    D --> E[Interactive Career Dashboard]
    E --> F[Milestones Stepper & Skill Gap Scans]
    E --> G[Mock Interview Prep & Real-time AI Evaluation]
    E --> H[Labor Market Salary & Hiring Trends]
    
    style A fill:#1e1e2f,stroke:#6f42c1,stroke-width:2px,color:#fff
    style B fill:#1e1e2f,stroke:#17a2b8,stroke-width:2px,color:#fff
    style D fill:#1e1e2f,stroke:#28a745,stroke-width:2px,color:#fff
    style G fill:#1e1e2f,stroke:#fd7e14,stroke-width:2px,color:#fff
```

---

## 🏗️ Project Architecture

CareerCompass AI is structured with a robust model-view-controller paradigm:

```mermaid
graph LR
    User([Candidate Web Browser]) <--> |HTTP & AJAX Requests| Flask[Flask Backend Controller]
    Flask <--> |Retrieves & Updates Data| Mongo[(MongoDB Atlas DB)]
    Flask <--> |Watsonx API Key Auth| Watsonx[IBM watsonx.ai Model]
    Flask <--> |APScheduler Daemon Loop| Daemon[Background Agent Loop]
    
    style User fill:#0f172a,stroke:#38bdf8,stroke-width:2px,color:#fff
    style Flask fill:#0f172a,stroke:#8b5cf6,stroke-width:2px,color:#fff
    style Mongo fill:#0f172a,stroke:#10b981,stroke-width:2px,color:#fff
    style Watsonx fill:#0f172a,stroke:#ec4899,stroke-width:2px,color:#fff
```

---

## 🖥️ Screenshots

*Placeholders for visual documentation references:*

| Section | Preview |
| :--- | :--- |
| **Home Page / Portal** | *[Insert Home Page Screenshot]* |
| **Career Progress Dashboard** | *[Insert Dashboard Screenshot]* |
| **Interactive Resume Fit Analysis** | *[Insert Resume Parser Screenshot]* |
| **AI Chat Career Counselor** | *[Insert Chat Counselor Screenshot]* |
| **Mock Interview Workspace** | *[Insert Interview prep Screenshot]* |
| **Market Salary & Hiring Trends** | *[Insert Labor Trends Screenshot]* |

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Backend** | `Python 3.10` / `Flask 2.2` | Core application routing, session controllers, and security hooks. |
| **Database** | `MongoDB Atlas` | Flexible document database storing profiles, chats, timelines, and credentials. |
| **AI Processing** | `IBM watsonx.ai` | Dynamic text parsing and conversation via Llama 3.3 70B Instruct. |
| **Agent Scheduler** | `APScheduler` | High-performance scheduler handling background audit loop threads. |
| **Frontend UI** | `Bootstrap 5.3` / `Vanilla JS` | Fully responsive layouts, glassmorphism cards, and interactive loaders. |
| **Icons & Fonts** | `Bootstrap Icons` / `Inter Font` | Premium typography and iconography. |

---

## 📂 Folder Structure

```
├── app.py                      # Main Flask application entrypoint & background scheduler
├── requirements.txt            # Python dependencies lists
├── static/                     # Frontend static assets
│   ├── css/
│   │   └── style.css           # Core theme styles, dark/light colors, and transitions
│   └── js/
│       └── app.js              # Trends query handles, citations formatting, and UI helpers
└── templates/                  # Jinja2 HTML templates
    ├── chat.html               # AI chat counselor page
    ├── dashboard.html          # Steppers, stats, and milestones dashboard
    ├── home.html               # User main home layout
    ├── interview.html          # Practice mockup board & evaluators
    ├── landing.html            # Public informational landing portal
    ├── login.html              # Secure credentials gateway
    ├── profile.html            # User configurations and parameters
    ├── register.html           # New user onboarding gateway
    ├── resume.html             # Resume extraction UI and job fit analysis display
    └── trends.html             # Market salary statistics and citations section
```

---

## ⚙️ Local Setup Instructions

Follow these steps to run the application locally on your machine:

### 1. Clone the Repository
```bash
git clone https://github.com/KIRITHIKJI/CareerCompass-Ai_IBM.git
cd CareerCompass-Ai_IBM
```

### 2. Install Dependencies
Ensure you have Python 3.10 installed, then run:
```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables
Create a file named `.env` in the root of the project and populate it with the following configuration variables:

| Key | Example/Placeholder Value | Description |
| :--- | :--- | :--- |
| `FLASK_SECRET_KEY` | `your_secret_cookie_signing_string` | Used by Flask to securely sign session cookies. |
| `MONGO_URI` | `mongodb+srv://<user>:<password>@cluster.mongodb.net/dbname` | MongoDB connection URI. |
| `IBM_CLOUD_API_KEY` | `your_ibm_cloud_platform_api_key` | API Key to authenticating watsonx.ai connections. |
| `IBM_WATSONX_PROJECT_ID` | `your_watsonx_project_guid` | Target workspace Project ID in IBM Watsonx. |
| `IBM_WATSONX_URL` | `https://au-syd.ml.cloud.ibm.com` | Regional IBM endpoint for model execution. |
| `MODEL_ID` | `meta-llama/llama-3-3-70b-instruct` | Active LLM identifier utilized in counselor prompts. |

### 4. Launch the Server
```bash
python app.py
```
Once initialized, navigate to `http://localhost:5000` in your web browser.

---

## ☁️ Deployment on Render

This application is ready for instant hosting on Render. Follow these instructions:

1. Connect your repository to Render as a new **Web Service**.
2. Configure the following environment configurations:
   *   **Build Command**: `pip install -r requirements.txt`
   *   **Start Command**: `gunicorn -w 4 -b 0.0.0.0:8000 app:app`
3. Input your secret keys in the **Environment Variables** dashboard of the Render console as defined in the Local Setup table.

---

## 🔮 Future Enhancements

Potential roadmap items for future versions of CareerCompass AI:
*   **Video Interview Scoring**: Integrate audio/video recording capabilities with posture and speech speed analysis.
*   **Automated Weekly Reports**: Send milestone summaries and recommended learning course suggestions directly to candidate emails.
*   **Social Goal Boards**: Share milestone targets and accomplishments with peers or study groups.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for more information.

---

## 🤝 Acknowledgements

We express our sincere thanks to the organizations supporting this internship development:
*   **IBM SkillsBuild** for providing guidance resources and AI credentials.
*   **IBM watsonx.ai** for the reliable and highly-performant Llama model inference endpoints.
*   **AICTE Internship** platform for facilitating the Problem Statement workspace.