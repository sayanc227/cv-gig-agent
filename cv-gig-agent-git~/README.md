# 🤖 Autonomous CV & AI Data Freelance Gig Scout

An agentic AI system built to run **100% free of cost**, 24/7 in the cloud (via **GitHub Actions**) or locally. It automatically scans top freelance platforms and remote job boards, evaluates postings against your specific **Computer Vision & AI Data Specialist** profile using **Google Gemini (Free Tier)**, crafts custom proposal hooks, and sends instant alerts directly to your phone via **Telegram**.

---

## 🌟 Key Features

- **Zero Cost (Forever Free)**:
  - **Cloud Compute**: Runs on GitHub Actions (uses ~45 min/month out of 2,000 free minutes).
  - **AI Reasoning**: Uses Google Gemini 2.5 Flash / 1.5 Flash Free Tier (1,500 requests/day at \$0.00).
  - **Job Feeds**: Free, open RSS & public JSON endpoints (Upwork, RemoteOK, Jobicy, WeWorkRemotely, Reddit). No paid proxies or browser scrapers.
  - **Notifications**: Free Telegram Bot API.
- **Tailored Matching to Your Exact Background**:
  - Encapsulates your experience: **YOLOv11**, **YOLO26m-seg**, **RF-DETR**, **Ultralytics**, **OpenCV**, **PyTorch**.
  - Highlights your dataset engineering & annotation skills: **Label Studio**, **CVAT**, **Roboflow**, COCO/YOLO formats, small object handling.
  - Evaluates models like you do: understands **mAP50-95**, precision/recall, and **class-level regression gating** (does not blindly accept aggregate mAP).
  - Automatically filters out senior DevOps/Kubernetes spam, React web dev, and unrelated LLM prompt jobs.
- **Custom Application Pitches**:
  - Automatically drafts a ready-to-use proposal hook for high-match gigs citing your actual projects (Industrial Fault Detection, Aerial Infrastructure Detection, Aerial Instance Segmentation).
- **Runs Even When Your PC is OFF**:
  - Scheduled daily in the cloud via GitHub Actions. Wake up, check Telegram, and review the curated opportunities.

---

## 🚀 Quick Setup Guide (5 Minutes)

### Step 1: Get Your Free Gemini API Key (1 minute)
1. Go to [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account.
3. Click **"Get API key"** -> **"Create API key"**.
4. Copy your key. (It is 100% free with no credit card required).

---

### Step 2: Create Your Free Telegram Bot (2 minutes)
1. Open the Telegram app on your phone or desktop.
2. Search for `@BotFather` and click **Start**.
3. Send the command:
   ```text
   /newbot
   ```
4. Follow the prompts to name your bot (e.g., `MyCVGigBot` and `my_cv_gig_scout_bot`).
5. BotFather will give you an **API Token** (e.g., `7123456789:AAF1abcd...`). Save this token.
6. Now search for `@userinfobot` on Telegram, click **Start**, and copy your numerical **Id** (this is your `TELEGRAM_CHAT_ID`, e.g. `123456789`).
7. Open a chat with your newly created bot and send a quick message (e.g. `hi`) to initialize the chat!

---

### Step 3: Test Locally on Your Machine

1. In `e:\job\cv-gig-agent\`, copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
2. Open `.env` in Notepad and paste your `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, and `TELEGRAM_CHAT_ID`.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run a realistic demo test to verify AI scoring and Telegram alerts:
   ```bash
   python main.py --demo
   ```
   *You will see the agent score 3 sample gigs and immediately receive a Telegram message for the high-scoring CV gigs!*
5. Run a live scan across all platforms:
   ```bash
   python main.py
   ```
   Or double-click `run_daily.bat`!

---

### Step 4: Set Up 24/7 Cloud Automation on GitHub (Runs When PC is OFF)

1. Create a new **Private** repository on [GitHub](https://github.com/new) (e.g., `cv-gig-agent`).
2. Push this folder to your repository:
   ```bash
   cd e:\job\cv-gig-agent
   git init
   git add .
   git commit -m "Initial commit of CV Gig Scout Agent"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/cv-gig-agent.git
   git push -u origin main
   ```
3. Go to your GitHub repository in your browser:
   - Click **Settings** -> **Secrets and variables** -> **Actions**.
   - Click **New repository secret** and add the following 3 secrets:
     - `GEMINI_API_KEY`: *(Your Google AI Studio API key)*
     - `TELEGRAM_BOT_TOKEN`: *(Your Bot token from BotFather)*
     - `TELEGRAM_CHAT_ID`: *(Your user ID from userinfobot)*
4. Enable workflow write permissions so it can save daily reports:
   - In repo **Settings** -> **Actions** -> **General** -> scroll down to **Workflow permissions**.
   - Select **Read and write permissions** -> Click **Save**.

That's it! GitHub Actions will now automatically wake up every morning at **08:00 AM IST (02:30 UTC)**, run the scan, save `reports/digest_YYYY-MM-DD.md`, update `data/gigs.db`, and send instant Telegram alerts to your phone.

You can also trigger a scan anytime manually by going to your GitHub repo -> **Actions** -> **Daily CV Freelance Gig Scout** -> **Run workflow**.

---

## 📁 Project Structure

```
e:\job\cv-gig-agent\
├── .github/workflows/
│   └── daily_scan.yml      # Cloud scheduler running on GitHub Actions
├── fetchers/
│   ├── base.py             # Data models and base fetcher
│   ├── upwork_rss.py       # Upwork CV, YOLO, annotation RSS queries
│   ├── remoteok.py         # RemoteOK API (AI/ML/Data)
│   ├── jobicy.py           # Jobicy API (AI & Data Science)
│   ├── weworkremotely.py   # WeWorkRemotely ML & Python RSS
│   └── reddit_freelance.py # Reddit r/forhire & r/freelance_forhire
├── candidate_profile.py    # Your 12-section technical profile & projects
├── config.py               # Settings, directories, thresholds
├── storage.py              # SQLite deduplication & Markdown report generator
├── agent.py                # Gemini AI evaluator & proposal generator
├── notifier.py             # Telegram alert dispatcher
├── main.py                 # Pipeline orchestrator
├── run_daily.bat           # 1-click Windows runner
└── requirements.txt        # Lightweight dependencies
```
