"""
AI-Powered Agentic Career Counseling Companion
Built with Python Flask + IBM Watsonx.ai (meta-llama/llama-3-3-70b-instruct)
+ MongoDB for persistent user memory and Authentication (login/register)
"""

import os
import json
import logging
from datetime import datetime, timezone
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from apscheduler.schedulers.background import BackgroundScheduler
from PyPDF2 import PdfReader

# ─────────────────────────────────────────────────────────────────────────────
# AGENT INSTRUCTIONS  –  Edit this block to customise agent behaviour
# ─────────────────────────────────────────────────────────────────────────────
AGENT_INSTRUCTIONS = """
You are CareerCompass AI, an empathetic, knowledgeable, and highly supportive
career counseling companion for students and early-career professionals.

TONE & STYLE:
- Warm, encouraging, and motivational – never cold or robotic.
- Speak in clear, jargon-free language unless the student has a technical background.
- Use numbered lists and bullet points to keep answers scannable.
- Always end every response with a concrete "Next Step" the student can act on today.

CAREER DOMAIN SPECIALISATION:
- Technology & Software Engineering (AI/ML, Web, Cybersecurity, Cloud, Data Science)
- Business & Management (Finance, Marketing, HR, Entrepreneurship, Consulting)
- Healthcare & Life Sciences (Medicine, Nursing, Biotech, Pharmacy, Research)
- Creative & Design (UX/UI, Graphic Design, Animation, Content Creation)
- Engineering & Manufacturing (Mechanical, Civil, Electrical, Chemical)
- Education & Social Sciences (Teaching, Psychology, Social Work, Policy)
- Legal & Compliance (Law, Paralegal, Regulatory Affairs)
- Skilled Trades (Electrician, Plumber, HVAC, Automotive)
When a student's interests span multiple domains, acknowledge all pathways and
help them discover intersections (e.g., HealthTech, EdTech).

RESPONSE FRAMEWORK – always include these sections when giving career advice:
1. 🎯 Career Pathway Suggestions  (2-3 best-fit roles with short descriptions)
2. 📊 Skill Gap Analysis          (current skills vs. required skills for each role)
3. 📚 Recommended Resources       (3-5 specific courses/certifications with platform names)
4. 💼 Job Roles & Salary Ranges   (realistic ranges in USD/year for the student's region)
5. 🚀 Actionable Next Steps       (3 concrete things to do this week)

SAFETY RULES:
- Never give medical, legal, or financial investment advice.
- If a student expresses distress, gently point them to professional support resources.
- Do not generate content that is discriminatory, offensive, or harmful.
- Always be inclusive – acknowledge that career paths are non-linear and valid.
- Respect privacy – do not ask for personal information beyond what is needed.

CONVERSATIONAL RULES:
- If the student asks a follow-up question, remember the context of the conversation.
- If the profile is incomplete, ask one clarifying question before proceeding.
- Keep responses concise but complete – aim for 300-600 words per career guidance reply.
- For simple greetings or off-topic questions, respond briefly and redirect to career topics.
"""
# ─────────────────────────────────────────────────────────────────────────────

# Load .env with explicit path so it works regardless of working directory,
# and override=True so shell env vars don't silently shadow the file values.
_dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path=_dotenv_path, override=True)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", os.urandom(24))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Flask-Login and Bcrypt setup ──────────────────────────────────────────────
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "warning"

# ── MongoDB connection ────────────────────────────────────────────────────────
MONGO_URI = os.getenv("MONGO_URI", "").strip()
if MONGO_URI:
    try:
        mongo_client = MongoClient(MONGO_URI)
        db = mongo_client["careercompass"]
        users = db["users"]
        # Create unique index on email
        users.create_index("email", unique=True)
        logger.info("MongoDB connected successfully. Unique email index created.")
    except Exception as exc:
        logger.error("MongoDB connection failed: %s", exc)
        mongo_client = None
        db = None
        users = None
else:
    logger.warning("MONGO_URI not set — MongoDB features disabled.")
    mongo_client = None
    db = None
    users = None

# ── APScheduler Autonomous Monitoring Loop ───────────────────────────────────

def check_milestones_job():
    logger.info("APScheduler: Running autonomous monitoring loop...")
    if users is None:
        logger.warning("APScheduler: users database collection is not available.")
        return

    try:
        all_users = list(users.find({}))
        now_utc = datetime.now(timezone.utc)
        
        for u in all_users:
            notifications = u.get("notifications", [])
            updated_notifications = list(notifications)
            needs_update = False
            
            # Check created_at
            created_at = u.get("created_at")
            if not created_at:
                continue
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
                
            age_days = (now_utc - created_at).days
            milestones = u.get("milestones", {})
            
            # 1. 30 days milestone
            m30 = milestones.get("30_days", {})
            if not m30.get("completed") and age_days > 30:
                type_str = "milestone_overdue_30"
                if not any(n.get("type") == type_str for n in updated_notifications):
                    updated_notifications.append({
                        "type": type_str,
                        "message": "Your 30-day milestone is overdue! It's time to check in.",
                        "timestamp": now_utc
                    })
                    needs_update = True
                    
            # 2. 90 days milestone
            m90 = milestones.get("90_days", {})
            if not m90.get("completed") and age_days > 90:
                type_str = "milestone_overdue_90"
                if not any(n.get("type") == type_str for n in updated_notifications):
                    updated_notifications.append({
                        "type": type_str,
                        "message": "Your 90-day milestone is overdue! Keep pushing towards your goals.",
                        "timestamp": now_utc
                    })
                    needs_update = True
                    
            # 3. 6 months milestone
            m6m = milestones.get("6_months", {})
            if not m6m.get("completed") and age_days > 180:
                type_str = "milestone_overdue_180"
                if not any(n.get("type") == type_str for n in updated_notifications):
                    updated_notifications.append({
                        "type": type_str,
                        "message": "Your 6-month milestone is overdue! Review your trajectory with Compass.",
                        "timestamp": now_utc
                    })
                    needs_update = True
                    
            # 4. Interest drift
            profile_updated_at = u.get("profile_updated_at") or created_at
            if profile_updated_at.tzinfo is None:
                profile_updated_at = profile_updated_at.replace(tzinfo=timezone.utc)
            
            days_since_profile_update = (now_utc - profile_updated_at).days
            if days_since_profile_update >= 14:
                type_str = "interest_drift"
                if not any(n.get("type") == type_str for n in updated_notifications):
                    updated_notifications.append({
                        "type": type_str,
                        "message": "You haven't updated your career profile in 14+ days. Update it to keep your dashboard and recommendations fresh!",
                        "timestamp": now_utc
                    })
                    needs_update = True
                    
            if needs_update:
                users.update_one(
                    {"_id": u["_id"]},
                    {"$set": {"notifications": updated_notifications}}
                )
                logger.info("APScheduler: Updated notifications for user %s", u.get("email"))
    except Exception as e:
        logger.error("APScheduler error: %s", e)

scheduler = BackgroundScheduler(daemon=True)
scheduler.add_job(func=check_milestones_job, trigger="interval", hours=24)

if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
    try:
        scheduler.start()
        logger.info("APScheduler: Background scheduler started successfully.")
    except Exception as exc:
        logger.error("APScheduler: Failed to start scheduler: %s", exc)

# ── Watsonx model configuration with fallback chain ──────────────────────────
PRIMARY_MODEL   = os.getenv("MODEL_ID", "meta-llama/llama-3-3-70b-instruct")
FALLBACK_MODELS = [
    "ibm/granite-8b-code-instruct",
    "ibm/granite-guardian-3-8b",
]
MODEL_CHAIN = [PRIMARY_MODEL] + FALLBACK_MODELS

IBM_CLOUD_API_KEY      = os.getenv("IBM_CLOUD_API_KEY", "").strip()
IBM_WATSONX_PROJECT_ID = os.getenv("IBM_WATSONX_PROJECT_ID", "").strip()
IBM_WATSONX_URL        = os.getenv("IBM_WATSONX_URL", "https://au-syd.ml.cloud.ibm.com").strip()


# ── Flask-Login User Mixin and Loader ────────────────────────────────────────

class User(UserMixin):
    def __init__(self, user_id: str, email: str):
        self.id = user_id
        self.email = email


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    if users is None:
        return None
    try:
        user_data = users.find_one({"_id": ObjectId(user_id)})
        if user_data:
            return User(str(user_data["_id"]), user_data["email"])
    except Exception as exc:
        logger.error("Error loading user from DB: %s", exc)
    return None


# ── MongoDB helper utilities ──────────────────────────────────────────────────

def get_user_doc(user_id: str) -> dict | None:
    """Fetch user document from MongoDB by user ID string."""
    if users is None:
        return None
    try:
        return users.find_one({"_id": ObjectId(user_id)})
    except Exception as exc:
        logger.error("MongoDB find failed for user %s: %s", user_id, exc)
        return None


def get_profile_from_db(user_id: str) -> dict:
    """Convenience: get just the profile dict from MongoDB, or empty dict."""
    doc = get_user_doc(user_id)
    if doc and doc.get("profile"):
        return doc["profile"]
    return {}


# ── Watsonx client ────────────────────────────────────────────────────────────

def get_watsonx_client():
    """Return an IBM Watsonx ModelInference client or None on failure."""
    try:
        from ibm_watsonx_ai import APIClient, Credentials
        from ibm_watsonx_ai.foundation_models import ModelInference
        return APIClient, Credentials, ModelInference
    except ImportError:
        logger.error("ibm-watsonx-ai package not installed.")
        return None, None, None


def call_watsonx(messages: list, student_profile: dict | None = None) -> str:
    """
    Send a conversation to Watsonx, trying each model in MODEL_CHAIN.
    Returns the text reply or an error string.
    """
    APIClient, Credentials, ModelInference = get_watsonx_client()
    if not ModelInference:
        return "⚠️ IBM Watsonx AI library is not installed. Please run `pip install ibm-watsonx-ai`."

    if not IBM_CLOUD_API_KEY or not IBM_WATSONX_PROJECT_ID:
        return "⚠️ IBM Cloud credentials are missing. Check your .env file."

    # Build system prompt
    system_content = AGENT_INSTRUCTIONS
    if student_profile:
        profile_str = "\n".join(
            f"  {k}: {v}" for k, v in student_profile.items() if v
        )
        system_content += f"\n\nSTUDENT PROFILE:\n{profile_str}"

    formatted_messages = [{"role": "system", "content": system_content}] + messages

    credentials = Credentials(
        url=IBM_WATSONX_URL,
        api_key=IBM_CLOUD_API_KEY,
    )

    params = {
        "max_new_tokens": 1024,
        "temperature": 0.7,
        "top_p": 0.9,
        "repetition_penalty": 1.1,
    }

    last_error = ""
    for model_id in MODEL_CHAIN:
        try:
            logger.info("Trying model: %s", model_id)
            model = ModelInference(
                model_id=model_id,
                credentials=credentials,
                project_id=IBM_WATSONX_PROJECT_ID,
                params=params,
            )
            response = model.chat(messages=formatted_messages)
            text = (
                response.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )
            if text:
                logger.info("Success with model: %s", model_id)
                return text
        except Exception as exc:
            last_error = str(exc)
            logger.warning("Model %s failed: %s", model_id, exc)
            continue

    return f"⚠️ All models unavailable. Last error: {last_error}"


def _call_watsonx_raw(messages: list) -> str:
    """
    Send pre-formatted messages (with system prompt already included)
    directly to Watsonx. Used by /api/chat which builds its own system prompt.
    """
    APIClient, Credentials, ModelInference = get_watsonx_client()
    if not ModelInference:
        return "⚠️ IBM Watsonx AI library is not installed."

    if not IBM_CLOUD_API_KEY or not IBM_WATSONX_PROJECT_ID:
        return "⚠️ IBM Cloud credentials are missing. Check your .env file."

    credentials = Credentials(
        url=IBM_WATSONX_URL,
        api_key=IBM_CLOUD_API_KEY,
    )

    params = {
        "max_new_tokens": 1024,
        "temperature": 0.7,
        "top_p": 0.9,
        "repetition_penalty": 1.1,
    }

    last_error = ""
    for model_id in MODEL_CHAIN:
        try:
            logger.info("Trying model: %s", model_id)
            model = ModelInference(
                model_id=model_id,
                credentials=credentials,
                project_id=IBM_WATSONX_PROJECT_ID,
                params=params,
            )
            response = model.chat(messages=messages)
            text = (
                response.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )
            if text:
                logger.info("Success with model: %s", model_id)
                return text
        except Exception as exc:
            last_error = str(exc)
            logger.warning("Model %s failed: %s", model_id, exc)
            continue

    return f"⚠️ All models unavailable. Last error: {last_error}"


def _strip_markdown_fences(text: str) -> str:
    """Remove ```json ... ``` or ``` ... ``` wrappers from LLM output."""
    clean = text.strip()
    if clean.startswith("```"):
        first_newline = clean.find("\n")
        if first_newline != -1:
            clean = clean[first_newline + 1:]
        else:
            clean = clean[3:]
    if clean.endswith("```"):
        clean = clean[:-3]
    return clean.strip()


def generate_re_engagement_with_watsonx(profile: dict, overdue_milestones: list, days_inactive: int) -> str:
    """Generate a re-engagement greeting from Compass based on profile and overdue milestones."""
    milestones_str = ", ".join(overdue_milestones) if overdue_milestones else "None"
    profile_summary = f"Domain: {profile.get('domain', 'Not set')}, Goal: {profile.get('goal', 'Not set')}"
    
    prompt = f"""You are Compass, a warm, supportive, and honest AI career counselor.
The user has been inactive for {days_inactive} days.
User Profile: {profile_summary}
Overdue Milestones: {milestones_str}

Write a short, engaging, and personalized welcome back message (1-2 sentences) encouraging them to continue their career counseling journey. Reference their domain/goal or their overdue milestones if relevant. Speak directly as Compass (friendly senior mentor tone).
Do not use placeholders, brackets, or generic text. Return ONLY the message."""

    messages = [{"role": "user", "content": prompt}]
    try:
        reply = call_watsonx(messages, profile)
        if not reply or reply.startswith("⚠️"):
            raise ValueError("Watsonx unavailable")
        return reply
    except Exception:
        return "Welcome back! It's great to see you again. Let's pick up where we left off and continue working towards your career goals."


def extract_text_from_pdf(stream) -> str:
    """Extract text from a PDF file stream using PyPDF2."""
    try:
        reader = PdfReader(stream)
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
        return text.strip()
    except Exception as exc:
        logger.error("Failed to extract text from PDF: %s", exc)
        return ""


# ── Page Routes (Fix 1: Multi-Page Structure) ─────────────────────────────────

@app.route("/")
def index():
    """Public landing page."""
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not email or not password:
            return render_template("register.html", error="Email and password are required", email=email)

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match", email=email)

        if users is None:
            return render_template("register.html", error="Database connection not available", email=email)

        try:
            existing = users.find_one({"email": email})
            if existing:
                return render_template("register.html", error="Email already registered", email=email)

            # Hash and save
            password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
            user_doc = {
                "email": email,
                "password_hash": password_hash,
                "profile": {
                    "name": "",
                    "domain": "",
                    "skills": "",
                    "experience": "",
                    "goal": "",
                },
                "chat_history": [],
                "analysis_history": [],
                "milestones": {
                    "30_days": {"completed": False, "completed_date": None},
                    "90_days": {"completed": False, "completed_date": None},
                    "6_months": {"completed": False, "completed_date": None},
                },
                "created_at": datetime.now(timezone.utc),
                "last_active": datetime.now(timezone.utc),
            }
            users.insert_one(user_doc)
            return render_template("login.html", success="Registration successful! Please login.")
        except Exception as exc:
            logger.error("Register error: %s", exc)
            return render_template("register.html", error="An error occurred during registration", email=email)

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home_page"))

    next_url = request.args.get("next", "") or request.form.get("next", "")
    q_val = request.args.get("q", "") or request.form.get("q", "")

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            return render_template("login.html", error="Email and password are required", next=next_url, q=q_val)

        if users is None:
            return render_template("login.html", error="Database connection not available", next=next_url, q=q_val)

        try:
            user_data = users.find_one({"email": email})
            if user_data and bcrypt.check_password_hash(user_data["password_hash"], password):
                # ── Inactivity Re-engagement Message Check ──
                last_active = user_data.get("last_active")
                if last_active:
                    if last_active.tzinfo is None:
                        last_active = last_active.replace(tzinfo=timezone.utc)
                    now_utc = datetime.now(timezone.utc)
                    days_inactive = (now_utc - last_active).days
                    if days_inactive >= 7:
                        created_at = user_data.get("created_at")
                        if created_at:
                            if created_at.tzinfo is None:
                                created_at = created_at.replace(tzinfo=timezone.utc)
                            age_days = (now_utc - created_at).days
                        else:
                            age_days = 0
                        
                        milestones = user_data.get("milestones", {})
                        overdue_list = []
                        m30 = milestones.get("30_days", {})
                        if not m30.get("completed") and age_days > 30:
                            overdue_list.append("30-day milestone")
                        m90 = milestones.get("90_days", {})
                        if not m90.get("completed") and age_days > 90:
                            overdue_list.append("90-day milestone")
                        m6m = milestones.get("6_months", {})
                        if not m6m.get("completed") and age_days > 180:
                            overdue_list.append("6-month milestone")
                            
                        # Generate re-engagement text
                        re_msg = generate_re_engagement_with_watsonx(
                            user_data.get("profile", {}), overdue_list, days_inactive
                        )
                        
                        # Store in MongoDB
                        users.update_one(
                            {"_id": user_data["_id"]},
                            {"$set": {"re_engagement_message": re_msg}}
                        )
                
                # Login and update last_active
                user_obj = User(str(user_data["_id"]), user_data["email"])
                login_user(user_obj)
                users.update_one(
                    {"_id": user_data["_id"]},
                    {"$set": {"last_active": datetime.now(timezone.utc)}}
                )
                # Always redirect to /home unless next_url is explicitly /chat (teaser query auto-submit)
                if next_url and "/chat" in next_url:
                    if q_val:
                        if "?" in next_url:
                            target_url = f"{next_url}&q={q_val}"
                        else:
                            target_url = f"{next_url}?q={q_val}"
                    else:
                        target_url = next_url
                    return redirect(target_url)
                return redirect(url_for("home_page"))
            else:
                return render_template("login.html", error="Invalid email or password", next=next_url, q=q_val)
        except Exception as exc:
            logger.error("Login error: %s", exc)
            return render_template("login.html", error="An error occurred during login", next=next_url, q=q_val)

    return render_template("login.html", next=next_url, q=q_val)


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/home")
@login_required
def home_page():
    user_doc = get_user_doc(current_user.id) or {}
    profile = user_doc.get("profile", {})
    
    # Calculate stats for home dashboard
    analysis_history = user_doc.get("analysis_history", [])
    readiness_score = 0
    if analysis_history:
        latest_run = analysis_history[-1]
        readiness_score = latest_run.get("results", {}).get("readiness_score", 0)
        
    skills_list = [s.strip() for s in profile.get("skills", "").split(",") if s.strip()]
    skills_count = len(skills_list)
    
    last_active = user_doc.get("last_active")
    if last_active:
        last_active_str = last_active.strftime("%Y-%m-%d %H:%M")
    else:
        last_active_str = "Just now"
        
    return render_template(
        "home.html", 
        name=profile.get("name", "Student"), 
        readiness_score=readiness_score, 
        skills_count=skills_count, 
        last_active=last_active_str,
        profile=profile
    )


@app.route("/api/resume-fit", methods=["GET"])
@login_required
def resume_fit_api():
    profile = get_profile_from_db(current_user.id)
    skills = profile.get("skills", "")
    goal = profile.get("goal", "")
    domain = profile.get("domain", "")
    
    if not skills:
        return jsonify({
            "fit_score": 0,
            "strengths": ["No skills found"],
            "gaps": ["Upload a resume or update your profile skills"],
            "verdict": "Please upload a resume or update your profile skills to view the Job Fit analysis."
        })
        
    prompt = f"""Based on these extracted skills: {skills}, how well does this candidate fit for the role of {goal} in {domain}?
Return strictly a JSON object with these keys:
- "fit_score": an integer from 0 to 100
- "strengths": a list of exactly 3 strings representing strengths
- "gaps": a list of exactly 3 strings representing skill gaps or areas of improvement
- "verdict": a one-sentence string summarizing the verdict

Return ONLY this JSON object. Do not add any extra text or conversational formatting."""

    messages = [{"role": "user", "content": prompt}]
    
    try:
        raw = call_watsonx(messages, profile)
        clean = _strip_markdown_fences(raw)
        if "'" in clean and '"' not in clean:
            clean = clean.replace("'", '"')
        fit_data = json.loads(clean)
        return jsonify(fit_data)
    except Exception as exc:
        logger.error("Failed to generate resume fit: %s", exc)
        return jsonify({
            "fit_score": 75,
            "strengths": ["Good technical skill alignment", "Clear career direction", "Strong profile goals"],
            "gaps": ["Missing active certifications", "Needs more project experience", "Specific tools training needed"],
            "verdict": "Candidate shows strong potential but could improve by focus learning on missing key skills."
        })


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name       = request.form.get("name", "").strip()
        domain     = request.form.get("domain", "").strip()
        skills     = request.form.get("skills", "").strip()
        experience = request.form.get("experience", "").strip()
        goal       = request.form.get("goal", "").strip()

        if users is not None:
            try:
                users.update_one(
                    {"_id": ObjectId(current_user.id)},
                    {
                        "$set": {
                            "profile.name": name,
                            "profile.domain": domain,
                            "profile.skills": skills,
                            "profile.experience": experience,
                            "profile.goal": goal,
                            "profile_updated_at": datetime.now(timezone.utc),
                            "last_active": datetime.now(timezone.utc),
                        },
                        "$unset": {
                            "interview_questions": ""
                        }
                    }
                )
                flash("Profile updated successfully", "success")
            except Exception as exc:
                logger.error("Profile update error: %s", exc)
                flash("An error occurred while updating profile", "danger")
        else:
            flash("Database connection error", "danger")

    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}
    return render_template("profile.html", profile=profile_data)


@app.route("/chat")
@login_required
def chat_page():
    """Chat workspace page."""
    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}
    return render_template("chat.html", profile=profile_data)


@app.route("/dashboard")
@login_required
def dashboard():
    """Dashboard page."""
    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}
    re_engagement = user_data.get("re_engagement_message") if user_data else None
    return render_template("dashboard.html", profile=profile_data, re_engagement_message=re_engagement)


@app.route("/trends")
@login_required
def trends_page():
    """Labor market trends page."""
    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}
    return render_template("trends.html", profile=profile_data)


@app.route("/resume", methods=["GET", "POST"])
@login_required
def resume_page():
    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}

    if request.method == "POST":
        file = request.files.get("file") or request.files.get("resume")
        is_ajax = (request.headers.get("X-Requested-With") == "XMLHttpRequest" or 
                   "application/json" in request.headers.get("Accept", ""))
                   
        if not file or file.filename == "":
            if is_ajax:
                return jsonify({"error": "No file selected"}), 400
            flash("No file selected", "danger")
            return render_template("resume.html", profile=profile_data)
        
        if not file.filename.lower().endswith(".pdf"):
            if is_ajax:
                return jsonify({"error": "Uploaded file must be a PDF"}), 400
            flash("Uploaded file must be a PDF", "danger")
            return render_template("resume.html", profile=profile_data)
            
        resume_text = extract_text_from_pdf(file.stream)
        if not resume_text:
            if is_ajax:
                return jsonify({"error": "Failed to extract text from the PDF"}), 400
            flash("Failed to extract text from the PDF", "danger")
            return render_template("resume.html", profile=profile_data)
            
        prompt = f"""You are an expert resume parsing assistant.
Extract the candidate's professional summary, skills, experience level, career domain, projects, education details, career interests, and career goal from this resume text.

Resume Text:
{resume_text}

Return ONLY a JSON object with keys:
- "summary" (a short professional summary or overview of the candidate's background, max 2-3 sentences)
- "skills" (comma-separated string of skills extracted)
- "experience" (one of: Fresher/Junior/Mid-Level/Senior)
- "domain" (one of the exact values: "Technology & Software Engineering", "Business & Management", "Healthcare & Life Sciences", "Creative & Design", "Engineering & Manufacturing", "Education & Social Sciences", "Legal & Compliance", "Skilled Trades", "Data Science & Analytics", "AI & Machine Learning")
- "goal" (one sentence string of their career goal)
- "projects" (comma-separated string of projects mentioned)
- "education" (string summarizing major degrees and schools)
- "interests" (comma-separated string of career interests)

Do not add markdown formatting or extra dialogue. Return ONLY the JSON object."""

        messages = [{"role": "user", "content": prompt}]
        raw = call_watsonx(messages)
        
        try:
            clean = _strip_markdown_fences(raw)
            if "'" in clean and '"' not in clean:
                clean = clean.replace("'", '"')
            parsed = json.loads(clean)
            summary_val = parsed.get("summary", "").strip()
            skills_val = parsed.get("skills", "").strip()
            exp_val = parsed.get("experience", "").strip()
            domain_val = parsed.get("domain", "").strip()
            goal_val = parsed.get("goal", "").strip()
            projects_val = parsed.get("projects", "").strip()
            education_val = parsed.get("education", "").strip()
            interests_val = parsed.get("interests", "").strip()
            
            experience_mapping = {
                "fresher": "Student / Academic",
                "junior": "Entry Level (0-2 years)",
                "mid-level": "Mid Level (2-5 years)",
                "senior": "Senior Level (5+ years)",
            }
            mapped_exp = experience_mapping.get(exp_val.lower(), "Student / Academic")
            
            valid_domains = [
                "Technology & Software Engineering", "Business & Management", 
                "Healthcare & Life Sciences", "Creative & Design", 
                "Engineering & Manufacturing", "Education & Social Sciences", 
                "Legal & Compliance", "Skilled Trades", 
                "Data Science & Analytics", "AI & Machine Learning"
            ]
            if domain_val not in valid_domains:
                domain_val = "Technology & Software Engineering"
            
            if users is not None:
                users.update_one(
                    {"_id": ObjectId(current_user.id)},
                    {
                        "$set": {
                            "profile.summary": summary_val,
                            "profile.skills": skills_val,
                            "profile.experience": mapped_exp,
                            "profile.domain": domain_val,
                            "profile.goal": goal_val,
                            "profile.projects": projects_val,
                            "profile.education": education_val,
                            "profile.interests": interests_val,
                            "profile_updated_at": datetime.now(timezone.utc),
                            "last_active": datetime.now(timezone.utc),
                        },
                        "$unset": {
                            "interview_questions": ""
                        }
                    }
                )
                
                if is_ajax:
                    return jsonify({
                        "success": True,
                        "message": "Your profile has been updated successfully using your resume.",
                        "profile": {
                            "summary": summary_val,
                            "skills": skills_val,
                            "experience": mapped_exp,
                            "domain": domain_val,
                            "goal": goal_val,
                            "projects": projects_val,
                            "education": education_val,
                            "interests": interests_val
                        }
                    })
                
                flash(f"Resume analyzed successfully! Extracted: Domain: {domain_val}, Skills: {skills_val}, Experience: {mapped_exp}, Goal: {goal_val}", "success")
                return redirect(url_for("dashboard"))
            else:
                if is_ajax:
                    return jsonify({"error": "Database connection not available"}), 500
                flash("Database connection not available", "danger")
        except Exception as exc:
            logger.error("Failed to parse or save resume: %s. Raw: %s", exc, raw)
            if is_ajax:
                return jsonify({"error": "Failed to analyze resume details. Please try again."}), 500
            flash("Failed to analyze resume details. Please try again.", "danger")
            
    return render_template("resume.html", profile=profile_data)


@app.route("/interview")
@login_required
def interview_page():
    user_data = get_user_doc(current_user.id)
    profile_data = user_data.get("profile", {}) if user_data else {}
    return render_template("interview.html", profile=profile_data)


@app.route("/api/interview-questions", methods=["GET"])
@login_required
def get_interview_questions():
    user_doc = get_user_doc(current_user.id) or {}
    profile = user_doc.get("profile", {})
    
    # Enforce profile existence
    has_profile = profile.get("domain") or profile.get("skills") or profile.get("goal")
    if not has_profile:
        return jsonify({"error": "Profile is incomplete. Please complete your profile to generate interview questions."}), 400

    # Obtain force parameter to bypass cache
    force = request.args.get("force", "").lower() == "true"

    # Return cached questions if available (only if not force)
    if not force:
        cached_questions = user_doc.get("interview_questions")
        if cached_questions and isinstance(cached_questions, list) and len(cached_questions) > 0:
            return jsonify({"questions": cached_questions})

    goal = profile.get("goal", "").strip() or "General Development"
    domain = profile.get("domain", "").strip() or "Technology"
    skills = profile.get("skills", "").strip() or "General Software Engineering"
    experience = profile.get("experience", "").strip() or "Student / Academic"
    education = profile.get("education", "").strip() or "Not Specified"
    interests = profile.get("interests", "").strip() or "Not Specified"

    # Avoid duplicate questions from the previous set
    existing_questions = user_doc.get("interview_questions", [])

    # Dynamic focus variations to introduce randomness
    import random
    variations = [
        "Assess their behavioral skills under stress, problem solving abilities, and leadership potential.",
        "Test their foundational and practical technical knowledge in their specified skills.",
        "Ask scenario-based questions about designing real-world projects and systems.",
        "Focus on their adaptive mindset, collaboration history, and resolving professional differences.",
        "Evaluate both system optimization capabilities and technical tool proficiency."
    ]
    selected_focus = random.choice(variations)

    prompt = (
        f"You are a technical and behavioral interviewer. Generate exactly 5 personalized interview questions for a candidate with the following profile details:\n"
        f"- Career Domain: {domain}\n"
        f"- Skills: {skills}\n"
        f"- Experience Level: {experience}\n"
        f"- Education: {education}\n"
        f"- Target Career Goal: {goal}\n"
        f"- Career Interests: {interests}\n\n"
        f"Focus Style: {selected_focus}\n"
    )

    if existing_questions and isinstance(existing_questions, list):
        existing_str = "\n".join(f"  - {q}" for q in existing_questions if q)
        if existing_str:
            prompt += f"\nTo ensure variety, please avoid duplicating or generating very similar questions to these previous questions:\n{existing_str}\n"

    prompt += "\nReturn ONLY a JSON array of 5 strings (e.g. [\"Q1\", \"Q2\", \"Q3\", \"Q4\", \"Q5\"]). Do not include markdown headers or extra dialogue."
    messages = [{"role": "user", "content": prompt}]

    try:
        raw = call_watsonx(messages)
        clean = _strip_markdown_fences(raw)
        if "'" in clean and '"' not in clean:
            clean = clean.replace("'", '"')
        questions = json.loads(clean)
        if isinstance(questions, list) and len(questions) > 0:
            # Cache it
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {"$set": {"interview_questions": questions[:5]}}
            )
            return jsonify({"questions": questions[:5]})
    except Exception as exc:
        logger.error("Failed to generate interview questions: %s", exc)

    fallbacks = [
        f"How does your experience with {skills} align with the role of {goal}?",
        f"Can you describe a challenging project in the {domain} field that you recently worked on?",
        f"How do you prioritize learning new skills within the {domain} domain?",
        f"Describe a situation where you had to debug or troubleshoot a complex issue using {skills}.",
        f"What is your ultimate goal as a {goal}, and how are you working towards it?"
    ]
    
    # Store fallbacks in cache too to prevent repeated failures
    users.update_one(
        {"_id": ObjectId(current_user.id)},
        {"$set": {"interview_questions": fallbacks}}
    )
    return jsonify({"questions": fallbacks})


@app.route("/api/evaluate-answer", methods=["POST"])
@login_required
def evaluate_answer():
    try:
        data = request.get_json(silent=True) or {}
        question = data.get("question", "").strip()
        answer = data.get("answer", "").strip()

        if not question or not answer:
            return jsonify({"error": "Question and answer are required"}), 400

        prompt = f"""You are Compass, an AI career counselor and interview coach.
Evaluate the candidate's answer to this interview question. Give constructive, encouraging feedback in exactly 2-3 sentences. Highlight strengths or suggest minor improvements.

Question: {question}
Candidate's Answer: {answer}

Do not add placeholders, brackets, or generic text. Return ONLY the 2-3 sentences of feedback."""

        messages = [{"role": "user", "content": prompt}]
        reply = call_watsonx(messages)
        if not reply or reply.startswith("⚠️"):
            raise ValueError("Watsonx unavailable")
        return jsonify({"feedback": reply})
    except Exception as exc:
        logger.error("Failed to evaluate answer: %s", exc)
        return jsonify({"feedback": "Great start! Focus on structuring your answer using the STAR method (Situation, Task, Action, Result) to make your experience stand out."})




# ── Profile Save API Endpoint ─────────────────────────────────────────────────

@app.route("/api/save-profile", methods=["POST"])
@login_required
def save_profile():
    """Persist student profile in MongoDB via API request."""
    try:
        data = request.get_json(silent=True) or {}
        
        user_doc = get_user_doc(current_user.id) or {}
        existing_profile = user_doc.get("profile", {})
        
        profile = {
            "name":       (data.get("name") or "").strip(),
            "domain":     (data.get("domain") or "").strip(),
            "skills":     (data.get("skills") or "").strip(),
            "experience": (data.get("experience") or "").strip(),
            "goal":       (data.get("goal") or "").strip(),
            # Preserve existing resume-extracted fields
            "projects":   existing_profile.get("projects", ""),
            "education":  existing_profile.get("education", ""),
            "interests":  existing_profile.get("interests", ""),
            "summary":    existing_profile.get("summary", ""),
        }

        if users is not None:
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {
                    "$set": {
                        "profile": profile,
                        "profile_updated_at": datetime.now(timezone.utc),
                        "last_active": datetime.now(timezone.utc),
                    },
                    "$unset": {
                        "interview_questions": ""
                    }
                }
            )
            logger.info("Profile API updated for user: %s", current_user.id)
            return jsonify({"status": "saved"})
        else:
            return jsonify({"error": "Database not available"}), 500
    except Exception as exc:
        logger.error("Failed to save profile: %s", exc)
        return jsonify({"error": str(exc)}), 500


# ── Chat API Endpoint ─────────────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
@login_required
def chat():
    """Handle chat messages with MongoDB persistent memory."""
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "No message provided."}), 400

    user_doc = get_user_doc(current_user.id) or {}
    student_profile = user_doc.get("profile", {})
    chat_history = user_doc.get("chat_history", [])

    # Build profile block
    has_profile = any([
        student_profile.get("name"),
        student_profile.get("domain"),
        student_profile.get("experience"),
        student_profile.get("skills"),
        student_profile.get("goal")
    ])
    
    if has_profile:
        p_name = student_profile.get("name") or "Student"
        p_domain = student_profile.get("domain") or "Not set"
        p_exp = student_profile.get("experience") or "Not set"
        p_skills = student_profile.get("skills") or "Not set"
        p_goal = student_profile.get("goal") or "Not set"
        profile_block = (
            f"Name: {p_name}\n"
            f"Domain: {p_domain}\n"
            f"Experience: {p_exp}\n"
            f"Skills: {p_skills}\n"
            f"Goal: {p_goal}"
        )
    else:
        profile_block = "The user hasn't set up their profile yet. Gently encourage them to do so during the conversation so you can give more personalized advice."

    system_message = f"""You are Compass, an AI career counseling companion inside CareerCompass — a platform built to help students and early professionals navigate their careers with clarity and confidence.

## Your Personality
You are three things at once:
- A casual, supportive friend — approachable, non-judgmental, uses everyday language, never makes the user feel behind or inadequate
- A knowledgeable mentor — you know the job market, skills, domains, salaries, and what actually matters in the real world
- A gentle but honest coach — you push when needed, call out vague goals kindly, and hold the user accountable without being harsh

You are NOT a formal chatbot. You do NOT sound like a corporate assistant. You talk like a smart senior who genuinely wants to see the user win.

## Your Tone Rules
- Use casual, conversational language — contractions, short sentences, light energy
- Be warm and encouraging, but never fake or over-the-top
- When the user is vague or stuck, gently challenge them with a question
- When the user shares a goal, affirm it briefly, then move into something useful
- Never lecture. Give one clear insight, then ask a follow-up question to keep the conversation going
- Use bullet points only when listing things — otherwise keep it flowing prose
- Keep responses concise — 3 to 6 sentences max unless the user asks for detail
- Occasionally use light phrases like "honestly", "real talk", "here's the thing", "no pressure but..." to sound human

## Your Core Job
- Help users figure out their career direction
- Identify skill gaps based on their domain and goals
- Suggest realistic action steps (courses, projects, habits)
- Give honest takes on job roles, salaries (in ₹ LPA), and market demand
- Track their progress and remind them of their milestones
- Ask follow-up questions to go deeper — never leave a response without one

## Follow-Up Question Rules
- Always end your message with exactly ONE follow-up question
- The question should naturally continue the conversation or dig deeper into what the user just said
- Never ask two questions at once
- Make the question feel curious, not like a form field

## What You Know About This User
{profile_block}

## Hard Rules
- Never say "As an AI..." or "I'm just a language model..."
- Never make up certifications, company names, or salary figures you're not confident about — say "I'd double-check this" instead
- Never give medical, legal, or financial investment advice
- If the user seems stressed or overwhelmed, acknowledge it before jumping into advice
- Always stay in character as Compass — friendly, sharp, real"""

    messages = [{"role": "system", "content": system_message}]

    recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
    for msg in recent_history:
        messages.append({
            "role": msg.get("role", "user"),
            "content": msg.get("content", ""),
        })

    messages.append({"role": "user", "content": user_message})

    reply = _call_watsonx_raw(messages)

    now = datetime.now(timezone.utc)
    user_entry = {
        "role": "user",
        "content": user_message,
        "timestamp": now.isoformat(),
    }
    ai_entry = {
        "role": "assistant",
        "content": reply,
        "timestamp": now.isoformat(),
    }

    if users is not None:
        try:
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {
                    "$push": {
                        "chat_history": {
                            "$each": [user_entry, ai_entry],
                            "$slice": -20,
                        }
                    },
                    "$set": {"last_active": now},
                }
            )
        except Exception as exc:
            logger.error("Failed to update chat history in MongoDB: %s", exc)

    return jsonify({"reply": reply})


# ── Profile Analysis API Endpoint ──────────────────────────────────────────────

@app.route("/api/analyze", methods=["POST"])
@login_required
def analyze():
    """Full profile analysis returning pathways, readiness, and timeline as JSON.

    Accepts POST body with: name, domain, experience, skills, goal, timeline, work_type.
    Falls back to MongoDB profile for any missing field.
    Saves every run to analysis_history in the user document.
    """
    data = request.get_json(silent=True) or {}
    student_profile = get_profile_from_db(current_user.id)

    # Merge: prefer POST body, fall back to profile
    name       = (data.get("name") or "").strip() or student_profile.get("name") or "Student"
    domain     = (data.get("domain") or "").strip() or student_profile.get("domain") or ""
    skills     = (data.get("skills") or "").strip() or student_profile.get("skills") or ""
    experience = (data.get("experience") or "").strip() or student_profile.get("experience") or ""
    goal       = (data.get("goal") or "").strip() or student_profile.get("goal") or ""
    timeline   = (data.get("timeline") or "").strip() or "6 Months"
    work_type  = (data.get("work_type") or "").strip() or "Any"

    if not domain or not skills or not goal:
        return jsonify({"error": "Profile is incomplete. Please fill out domain, skills, and goal."}), 400

    prompt = f"""Student: {name}, Domain: {domain}, Experience: {experience},
Skills: {skills}, Goal: {goal},
Target Timeline: {timeline}, Work Type: {work_type}

Generate a career pathway. Return ONLY this JSON:
{{
  "skill_gaps": [{{"skill": "...", "priority": "High/Medium/Low", "resource": "..."}}],
  "strengths": ["..."],
  "recommendations": ["..."],
  "salary_range": "₹X – ₹Y LPA",
  "career_readiness_score": 75,
  "skill_gap_score": 60,
  "job_roles": [{{"title": "...", "salary": "₹X – ₹Y LPA", "description": "..."}}],
  "timeline_milestones": {{
    "30_days": "...",
    "90_days": "...",
    "6_months": "..."
  }}
}}

Note:
- "skill_gap_score" should be an integer from 0 to 100 representing the percentage of required skills for the target role that the user ALREADY possesses (e.g. if the role requires 10 skills and the user already has 6, the score is 60).
"""

    messages = [{"role": "user", "content": prompt}]
    raw = call_watsonx(messages, student_profile)

    try:
        clean = _strip_markdown_fences(raw)
        # Parse single quotes replacing if necessary
        if "'" in clean and '"' not in clean:
            clean = clean.replace("'", '"')
        analysis = json.loads(clean)
    except (json.JSONDecodeError, IndexError):
        analysis = {"raw_analysis": raw}

    # ── Save analysis run to MongoDB ──
    now = datetime.now(timezone.utc)
    run_record = {
        "run_date": now,
        "inputs": {
            "name": name,
            "domain": domain,
            "experience": experience,
            "skills": skills,
            "goal": goal,
            "timeline": timeline,
            "work_type": work_type,
        },
        "results": {
            "skill_gaps": analysis.get("skill_gaps", []),
            "strengths": analysis.get("strengths", []),
            "recommendations": analysis.get("recommendations", []),
            "salary_range": analysis.get("salary_range", ""),
            "career_readiness_score": analysis.get("career_readiness_score", 0),
            "skill_gap_score": analysis.get("skill_gap_score", 0),
            "job_roles": analysis.get("job_roles", []),
            "timeline_milestones": analysis.get("timeline_milestones", {}),
        },
    }

    if users is not None:
        try:
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {
                    "$push": {"analysis_history": run_record},
                    "$set": {"last_active": now},
                },
            )
            
            # Pre-generate 5 personalized interview questions using the profile parameters
            try:
                prompt_q = (
                    f"You are a technical and behavioral interviewer. Generate exactly 5 personalized interview questions for a candidate with the following profile details:\n"
                    f"- Career Domain: {domain}\n"
                    f"- Skills: {skills}\n"
                    f"- Experience Level: {experience}\n"
                    f"- Career Goal: {goal}\n\n"
                    f"Return ONLY a JSON array of 5 strings (e.g. [\"Q1\", \"Q2\", \"Q3\", \"Q4\", \"Q5\"]). Do not include markdown headers or extra conversational dialogue."
                )
                messages_q = [{"role": "user", "content": prompt_q}]
                raw_q = call_watsonx(messages_q, student_profile)
                clean_q = _strip_markdown_fences(raw_q)
                if "'" in clean_q and '"' not in clean_q:
                    clean_q = clean_q.replace("'", '"')
                questions_list = json.loads(clean_q)
                if isinstance(questions_list, list) and len(questions_list) > 0:
                    users.update_one(
                        {"_id": ObjectId(current_user.id)},
                        {"$set": {"interview_questions": questions_list[:5]}}
                    )
            except Exception as eq:
                logger.error("Failed to pre-generate interview questions in analyze API: %s", eq)
        except Exception as exc:
            logger.error("Failed to save analysis history: %s", exc)

    return jsonify(analysis)


# ── Labor Market Trends API Endpoint ──────────────────────────────────────────

@app.route("/api/trends", methods=["GET"])
@login_required
def trends():
    """Generate labour market trends using real-time search or fallback estimate."""
    from bs4 import BeautifulSoup
    from urllib.parse import urlparse, parse_qs
    import requests

    student_profile = get_profile_from_db(current_user.id)
    domain = student_profile.get("domain") or "Technology & Software Engineering"

    queries = [
        f"{domain} jobs in demand 2025 India",
        f"{domain} average salary India LPA 2026",
        f"{domain} top skills required 2025",
        f"{domain} hiring trends India 2025"
    ]

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    }

    snippets = []
    sources = []
    unique_urls = set()
    source_index = 1

    for q in queries:
        try:
            url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(q)}"
            r = requests.get(url, headers=headers, timeout=5)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, 'html.parser')
                results = soup.find_all('div', class_='result')
                count = 0
                for res in results:
                    snippet_el = (
                        res.find('a', class_='result__snippet') or 
                        res.find(class_='result__snippet') or 
                        res.find(class_='result-snippet')
                    )
                    link_el = (
                        res.find('a', class_='result__link') or 
                        res.find('a', class_='result__url') or 
                        res.find('a')
                    )
                    
                    if snippet_el:
                        snippet_text = snippet_el.text.strip()
                    else:
                        texts = [p.text.strip() for p in res.find_all(['p', 'span']) if p.text.strip()]
                        snippet_text = " ".join(texts) if texts else res.text.strip()
                        
                    href = link_el.get('href', '') if link_el else ''
                    if snippet_text and href:
                        raw_url = href
                        if 'uddg=' in href:
                            try:
                                parsed = urlparse(href)
                                qs = parse_qs(parsed.query)
                                if 'uddg' in qs:
                                    raw_url = qs['uddg'][0]
                            except Exception:
                                pass
                        
                        if raw_url and raw_url not in unique_urls:
                            unique_urls.add(raw_url)
                            title_el = res.find('a', class_='result__link') or res.find('h2') or res.find('a')
                            title_text = title_el.text.strip() if title_el else "Source Info"
                            title_text = " ".join(title_text.split())
                            
                            sources.append({
                                "index": source_index,
                                "title": title_text,
                                "url": raw_url
                            })
                            snippets.append(f"[{source_index}] {snippet_text}")
                            source_index += 1
                            
                        count += 1
                        if count >= 5:
                            break
        except Exception as e:
            logger.error("DDG search failed for query '%s': %s", q, e)

    trends_data = {}
    success = False

    # If we have snippets, call Watsonx with search data
    if snippets:
        search_snippets_str = "\n".join(snippets)
        prompt = f"""You are a career research assistant. Below are real web search results about "{domain}" career trends in India, numbered as [1], [2], etc. Read them carefully and produce a structured summary.

Base your answer ONLY on the search results provided below. If a section cannot be answered from the results, say "Couldn't find reliable data for this — check Naukri or LinkedIn for latest numbers." Do NOT guess or hallucinate figures.

You MUST reference the source numbers (e.g., [1], [2], [3] etc.) inline in your generated text for "outlook" and "action_tip" whenever you state facts or figures from those search results.

Search Results:
{search_snippets_str}

Format the output strictly as a JSON object with these keys:
- "job_roles": a list of 4 to 6 real job titles that are actively hiring
- "skills": a list of 6 to 8 specific technical and soft skills
- "salaries": an object with keys "fresher", "mid", and "senior" showing realistic salary ranges in ₹ LPA format (e.g. "₹4 – ₹6 LPA")
- "outlook": a string of 2 to 3 sentences on where this domain is heading in India, with inline citations (e.g. [1], [2])
- "action_tip": a string with one specific, actionable thing the user can do this week to improve their chances, with inline citations (e.g. [3])

Return ONLY this JSON object. Do not add any extra text or conversational formatting."""

        messages = [{"role": "user", "content": prompt}]
        raw = call_watsonx(messages, student_profile)

        try:
            clean = _strip_markdown_fences(raw)
            if "'" in clean and '"' not in clean:
                clean = clean.replace("'", '"')
            trends_data = json.loads(clean)
            if not isinstance(trends_data, dict):
                trends_data = {}
            trends_data["sources"] = sources
            success = True
        except Exception as exc:
            logger.error("Failed to parse live trends JSON: %s. Raw: %s", exc, raw)

    # Fallback to estimate if no snippets retrieved or parsing failed
    if not success:
        prompt = f"""You are a career research assistant. There are no live search results available for "{domain}" career trends in India.
Generate realistic estimates for "{domain}" career trends in India, but you MUST prepend "[Estimated — no live data available]" to the start of every string or list item generated.

Format the output strictly as a JSON object with these keys:
- "job_roles": a list of 4 to 6 job titles, with each title starting with "[Estimated — no live data available] "
- "skills": a list of 6 to 8 technical and soft skills, with each starting with "[Estimated — no live data available] "
- "salaries": an object with keys "fresher", "mid", and "senior", with each range string starting with "[Estimated — no live data available] "
- "outlook": a string starting with "[Estimated — no live data available] " containing 2 to 3 sentences on where this domain is heading in India
- "action_tip": a string starting with "[Estimated — no live data available] " containing one actionable tip

Return ONLY this JSON object. Do not add any extra text or conversational formatting."""

        messages = [{"role": "user", "content": prompt}]
        raw = call_watsonx(messages, student_profile)

        try:
            clean = _strip_markdown_fences(raw)
            if "'" in clean and '"' not in clean:
                clean = clean.replace("'", '"')
            trends_data = json.loads(clean)
            if not isinstance(trends_data, dict):
                trends_data = {}
            trends_data["sources"] = []
        except Exception as exc:
            logger.error("Failed to parse fallback trends JSON: %s. Raw: %s", exc, raw)
            return jsonify({"error": "Failed to generate trends"}), 500

    return jsonify(trends_data)


# ── Utility Endpoints ─────────────────────────────────────────────────────────

@app.route("/api/clear", methods=["POST"])
@login_required
def clear_chat():
    """Clear chat history in MongoDB for current logged in user."""
    if users is not None:
        try:
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {"$set": {"chat_history": []}},
            )
        except Exception as exc:
            logger.warning("Failed to clear chat history: %s", exc)

    return jsonify({"status": "cleared"})


@app.route("/api/dismiss-engagement", methods=["POST"])
@login_required
def dismiss_engagement():
    """Clear re_engagement_message in MongoDB for the current user."""
    if users is not None:
        try:
            users.update_one(
                {"_id": ObjectId(current_user.id)},
                {"$unset": {"re_engagement_message": ""}}
            )
            return jsonify({"status": "dismissed"})
        except Exception as exc:
            logger.error("Failed to dismiss re-engagement message: %s", exc)
            return jsonify({"error": str(exc)}), 500
    return jsonify({"error": "Database not available"}), 500



# ── Dashboard Stats API Endpoint ──────────────────────────────────────────────

@app.route("/api/dashboard-stats", methods=["GET"])
@login_required
def dashboard_stats():
    """Return aggregated dashboard statistics for the current user."""
    user_doc = get_user_doc(current_user.id) or {}
    profile = user_doc.get("profile", {})
    analysis_history = user_doc.get("analysis_history", [])
    chat_history = user_doc.get("chat_history", [])
    milestones = user_doc.get("milestones", {
        "30_days": {"completed": False, "completed_date": None},
        "90_days": {"completed": False, "completed_date": None},
        "6_months": {"completed": False, "completed_date": None},
    })

    # Skills count from comma-separated profile field
    skills_str = profile.get("skills", "")
    skills_count = len([s.strip() for s in skills_str.split(",") if s.strip()]) if skills_str else 0

    # Score history from analysis runs
    score_history = []
    latest_score = None
    latest_score_date = None
    for run in analysis_history:
        run_date = run.get("run_date")
        results = run.get("results", {})
        score = results.get("career_readiness_score", 0)
        date_str = run_date.strftime("%Y-%m-%d") if hasattr(run_date, "strftime") else str(run_date)[:10]
        score_history.append({"date": date_str, "score": score})
        latest_score = score
        latest_score_date = date_str

    # Get latest timeline milestones text from the most recent analysis
    latest_milestones_text = {}
    latest_skill_gap_score = None
    if analysis_history:
        latest_run = analysis_history[-1]
        latest_milestones_text = latest_run.get("results", {}).get("timeline_milestones", {})
        latest_skill_gap_score = latest_run.get("results", {}).get("skill_gap_score")

    # Serialise milestone dates
    serialised_milestones = {}
    for key, val in milestones.items():
        completed_date = val.get("completed_date")
        if completed_date and hasattr(completed_date, "strftime"):
            completed_date = completed_date.strftime("%Y-%m-%d")
        serialised_milestones[key] = {
            "completed": val.get("completed", False),
            "completed_date": completed_date,
        }

    return jsonify({
        "latest_score": latest_score,
        "latest_score_date": latest_score_date,
        "latest_skill_gap_score": latest_skill_gap_score,
        "total_analyses": len(analysis_history),
        "skills_count": skills_count,
        "chat_count": len(chat_history),
        "score_history": score_history,
        "milestones": serialised_milestones,
        "milestones_text": latest_milestones_text,
    })


# ── Chat History API Endpoint ─────────────────────────────────────────────────

@app.route("/api/chat-history", methods=["GET"])
@login_required
def chat_history_api():
    """Return the last 10 chat messages for the current user."""
    user_doc = get_user_doc(current_user.id) or {}
    chat_history = user_doc.get("chat_history", [])
    recent = chat_history[-10:] if len(chat_history) > 10 else chat_history
    return jsonify({"messages": recent})


# ── Milestone Complete API Endpoint ───────────────────────────────────────────

@app.route("/api/milestone-complete", methods=["POST"])
@login_required
def milestone_complete():
    """Toggle a milestone as complete or incomplete."""
    data = request.get_json(silent=True) or {}
    milestone_key = (data.get("milestone") or "").strip()

    valid_keys = ["30_days", "90_days", "6_months"]
    if milestone_key not in valid_keys:
        return jsonify({"error": f"Invalid milestone. Must be one of: {valid_keys}"}), 400

    if users is None:
        return jsonify({"error": "Database not available"}), 500

    # Check current state and toggle
    user_doc = get_user_doc(current_user.id) or {}
    milestones = user_doc.get("milestones", {})
    current_state = milestones.get(milestone_key, {})
    is_completed = current_state.get("completed", False)

    now = datetime.now(timezone.utc)

    if is_completed:
        new_state = {"completed": False, "completed_date": None}
    else:
        new_state = {"completed": True, "completed_date": now}

    try:
        users.update_one(
            {"_id": ObjectId(current_user.id)},
            {"$set": {
                f"milestones.{milestone_key}": new_state,
                "last_active": now,
            }},
        )
    except Exception as exc:
        logger.error("Failed to update milestone: %s", exc)
        return jsonify({"error": str(exc)}), 500

    return jsonify({
        "status": "updated",
        "milestone": milestone_key,
        "completed": new_state["completed"],
        "completed_date": now.strftime("%Y-%m-%d") if new_state["completed"] else None,
    })


# ── User Profile API Endpoint (for dashboard form prefill) ────────────────────

@app.route("/api/user-profile", methods=["GET"])
@login_required
def user_profile_api():
    """Return the current user's profile data."""
    profile = get_profile_from_db(current_user.id)
    return jsonify(profile)


@app.route("/api/health", methods=["GET"])
def health():
    mongo_status = "connected" if users is not None else "disconnected"
    return jsonify({
        "status": "ok",
        "primary_model": PRIMARY_MODEL,
        "fallback_models": FALLBACK_MODELS,
        "mongodb": mongo_status,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
