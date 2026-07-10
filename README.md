# CareerCompass AI 🧭

**An AI-Powered Agentic Career Counseling Companion**
Built with Python Flask + IBM Watsonx.ai (`meta-llama/llama-3-3-70b-instruct`)

---

## Features

| Feature | Description |
|---|---|
| 🎯 Career Pathways | Personalised role suggestions with match scores |
| 📊 Skill Gap Analysis | Visual analysis of current vs. required skills |
| 📚 Course Recommendations | Curated resources with platform & duration info |
| 💼 Salary Insights | Job roles with realistic salary ranges |
| 🚀 Action Plan | Concrete, actionable next steps for the week |
| 🤖 Chat Counselor | Real-time conversational career guidance |
| 🌙 Dark Mode | Toggleable light/dark theme with persistence |
| 📱 Responsive | Mobile-first Bootstrap 5 layout |

---

## Quick Start

### 1. Install Dependencies

```bash
python setup.py
```

Or manually:

```bash
pip install -r requirements.txt
```

### 2. Verify Credentials (pre-filled)

Your `.env` file is already configured with:

```
IBM_CLOUD_API_KEY=x-wMt3EWGUGGh5RYQRczutZs9IEXnyWEIE6C7KkSko3x
IBM_WATSONX_PROJECT_ID=971d301a-d827-42a5-88bf-b99b2700776a
IBM_WATSONX_URL=https://au-syd.ml.cloud.ibm.com
MODEL_ID=meta-llama/llama-3-3-70b-instruct
```

### 3. Run the Application

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Model Fallback Chain

The app automatically tries models in this order:

1. `meta-llama/llama-3-3-70b-instruct` *(primary)*
2. `ibm/granite-3-8b-instruct` *(fallback 1)*
3. `meta-llama/llama-3-1-8b-instruct` *(fallback 2)*

---

## Project Structure

```
├── app.py                  # Flask backend + Watsonx.ai integration
├── requirements.txt        # Python dependencies
├── setup.py                # Automated installer
├── .env                    # IBM Cloud credentials (pre-filled)
├── templates/
│   └── index.html          # Full responsive frontend
└── static/
    ├── css/style.css        # Custom styles & dark mode
    └── js/app.js            # Frontend application logic
```

---

## Customising the Agent

Open `app.py` and edit the **`AGENT_INSTRUCTIONS`** block at the top of the file.
You can change:

- **Tone & Style** – formal, casual, motivational
- **Career Domain Specialisation** – restrict to specific industries
- **Response Framework** – add or remove sections
- **Safety Rules** – adjust content policies
- **Conversational Rules** – memory depth, follow-up style

---

## Deployment (Production)

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Using Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t careercompass-ai .
docker run -p 5000:5000 --env-file .env careercompass-ai
```

### Environment Variables (for cloud platforms)

Set these in your platform's environment config instead of `.env`:

| Variable | Value |
|---|---|
| `IBM_CLOUD_API_KEY` | Your IBM Cloud API Key |
| `IBM_WATSONX_PROJECT_ID` | Your Watsonx Project ID |
| `IBM_WATSONX_URL` | `https://au-syd.ml.cloud.ibm.com` |
| `MODEL_ID` | `meta-llama/llama-3-3-70b-instruct` |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Main web application |
| `POST` | `/api/chat` | Chat with AI counselor |
| `POST` | `/api/analyze` | Full profile analysis |
| `POST` | `/api/clear` | Clear chat history |
| `GET` | `/api/health` | Health check & model info |

---

## Tech Stack

- **Backend**: Python 3.10+, Flask 3.x
- **AI**: IBM Watsonx.ai SDK (`ibm-watsonx-ai`)
- **Model**: `meta-llama/llama-3-3-70b-instruct`
- **Frontend**: Bootstrap 5.3, Vanilla JS (ES2022)
- **Styling**: Custom CSS with CSS Variables, animations

---

*CareerCompass AI – Guidance for every professional journey.*
