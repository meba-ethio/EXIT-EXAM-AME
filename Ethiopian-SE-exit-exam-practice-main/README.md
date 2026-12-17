# Ethiopian Software Engineering Exit Exam — Practice App

A web-based MCQ simulator for Ethiopian university **Software Engineering exit exam** preparation. Practice under real exam conditions with a **3-hour timer**, then review every question with **deep explanations for all four choices** (why the correct answer fits and why each distractor fails).

Built for students preparing for the national MoE exit exam and related model papers (2015–2017, AAU, BDU, ASTU, MoEE).

---

## Screenshots

### Home — study by subject or take a timed exam

Browse **748 questions** grouped into **17 subjects** in the sidebar, or start/resume a full 3-hour exam from the main grid.

![Home page with subject sidebar and exam list](docs/screenshots/home-subjects-and-exams.png)

### Study by subject — scrollable practice with explanations

Pick a subject (e.g. Operating Systems), scroll through all related questions across every exam, choose an answer, and get instant feedback plus a deep explanation — same style as Feedback Mode.

![Study by subject page with interactive Q&A and explanation](docs/screenshots/study-by-subject.png)

### Exam mode — timed simulation

Practice under real exam conditions: 3-hour timer, question panel, flagging, and answers hidden until you submit.

![Timed exam mode with question navigation panel](docs/screenshots/exam-mode.png)

---

## Features

- **Study by subject** — 748 questions across 8 exams, grouped into 17 topics; scrollable practice with pick-then-explain flow
- **Exam mode** — timed 3-hour sessions, answers hidden until submit (like the real test)
- **Feedback mode** — step through one exam at a time with instant feedback and detailed breakdowns
- **Deep explanations** — overview, per-option analysis (A–D), and study tips for every question
- **Score summary** — percentage score, **score by topic**, and **focus areas** for weak concepts
- **Resume exam** — continue an in-progress attempt (saved in your browser)
- **Mobile-friendly** — responsive layout for phone and desktop

---

## Exams included

| Exam | Questions | Deep explanations |
|------|-----------|-------------------|
| Exit Exam 2015 | 93 | Yes |
| 2016 Software Engineering Exit Exam | 100 | Yes |
| 2017 Software Engineering Exit Exam | 96 | Yes |
| AAU Model Exit Exam | 100 | Yes |
| BDU Model Exit Exam | 99 | Yes |
| ASTU Software Engineering MCQs | 60 | Yes |
| MoEE Model Exam 1 | 100 | Yes |
| 2025 MoEE Exit Exam | 100 | Yes |

Topics covered across exams include: programming fundamentals, data structures, OOP/Java, C++, web development, Android, databases, operating systems, software engineering, software architecture, project management, software testing, networking, security, AI/ML, and general SE concepts.

> **Note:** The 2017 exam has 96 of 100 questions. Four items (Q11, Q22, Q23, Q81) are missing from the source screenshots and could not be recovered from OCR.

---

## Quick start (local)

**Requirements:** Python 3.10+ (stdlib only — no pip packages required to run the server)

```bash
cd practice-app
python server/server.py
```

Open **http://localhost:8081** in your browser.

Default port is `8081`. Override with:

**Windows (PowerShell):**
```powershell
$env:PORT=3000
python server/server.py
```

**Linux / macOS:**
```bash
PORT=3000 python server/server.py
```

---

## How to use

1. **Home** — click a **subject** in the sidebar to practice by topic, or pick an **exam** for timed mode
2. **Study by subject** — scroll through all questions in that topic; pick an answer to reveal the explanation
3. **Start Exam (3h)** — timed attempt; flag questions and navigate freely before submitting
4. **Feedback Mode** — learn one exam at a time; explanations load after you pick an answer
5. **View Results** — see your last score, topic breakdown, and questions you missed

Progress and results are stored in **localStorage** in your browser (no account required). Explanations come from **offline deep explanation** files bundled with each exam.

After updating exam data locally, do a **hard refresh** (Ctrl+Shift+R) so the browser loads new JSON.


## Admin and payment approval

- Students register and sign in from the main page. Student accounts cannot access admin endpoints.
- Select **Admin Login** on the sign-in screen, or open `/admin`.
- The admin dashboard lists payment requests, receipt files, transaction references, and status. Admins can approve or reject a request. Approval unlocks paid exam content for that student's account; rejection keeps paid content locked.
- Admin email defaults to `mengistubirhan721@gmail.com` (override with `ADMIN_EMAIL`). Set `ADMIN_PASSWORD` as a private server environment variable before starting the server. No real admin password is included in this ZIP. For local Windows PowerShell use `$env:ADMIN_PASSWORD="your-private-password"`; for Linux/macOS use `export ADMIN_PASSWORD="your-private-password"`. Never commit real credentials to GitHub.
- Payment requests and receipt files are stored under `STORE_DIR` (default: `data/`). Use persistent private storage in production; do not expose this directory as static content.


## Password reset email (Gmail SMTP)

The **Forgot Password** form sends a short 6-digit reset-code email to the student's registered email address. The code expires after 15 minutes; the student enters it on the reset screen and chooses a new password.

Configure these environment variables on the server (Render: **Dashboard → Service → Environment**):

- `SMTP_USER`: the Gmail address that will send password-reset messages.
- `SMTP_PASS`: a Google **App Password** for that Gmail account (not the normal Gmail sign-in password).
- `SMTP_HOST`: optional; defaults to `smtp.gmail.com`.
- `SMTP_PORT`: optional; defaults to `465`.

To create a Google App Password, enable 2-Step Verification on the sender Gmail account, then create an App Password in the Google Account security settings. Keep the App Password private. Never commit it to GitHub or put it in frontend JavaScript. Set `SMTP_USER` and `SMTP_PASS` as private server environment variables. The destination address is the student's registered email.

If SMTP is not configured or Gmail rejects the credentials, the Forgot Password page displays an error instead of pretending the email was sent. Check the server logs for the SMTP failure reason.


## Appearance and typography

The interface uses Times New Roman with an Ethiopic-compatible fallback for Amharic text. A Light/Dark mode toggle is available on the student and admin pages; the selected theme is remembered in the browser. Theme preference is stored locally per browser.


## Language selector and navigation

- Use the floating language button to switch common interface labels between Amharic and English. The selected language is remembered in the browser. Exam question wording and detailed explanation content remain in their original source language; they are not automatically machine-translated.
- The student sign-in screen includes **Back to System Home**. The admin page also includes a return-to-home link.
- `admin.env.example` is a template only; replace the placeholder locally if you use it, and do not publish secrets. The application reads admin credentials from environment variables only.


### Admin quick actions
The admin dashboard includes shortcuts for pending payment approvals, creating exam banks with scheduled start times and durations, adding MCQ questions to an exam bank, and opening/closing student registration. Registration state and exam schedule metadata are stored in the server data store (`admin_config.json`). Keep the data store persistent in production.

## Admin analytics and live activity

The Admin Dashboard includes a department distribution chart, pass/fail chart, and recent activity/alert feed. New registrations, exam submissions, and tab/page visibility changes during an active timed exam are recorded in the server data store (`admin_activity.json` and `exam_results.json` under `STORE_DIR`). Dashboard analytics refresh every 15 seconds.

- New accounts default to the `Software Engineering` department because this version is limited to Software Engineering students. Older accounts without a department are shown as `Not specified`.
- The pass/fail chart currently uses a 50% pass threshold. Change the threshold in `server/server.py` if the institution specifies a different official pass mark.
- A tab-switch alert records that the exam page became hidden while a timed exam was running. It is an activity signal for administrator review, not proof of cheating by itself.
- Use a persistent `STORE_DIR` on the hosting provider so activity and exam-result records survive redeployments.


## Public Home Page and Free Sample
- The public landing page includes the system brand, Login and Sign Up actions, the requested exit-exam headline, benefits, pricing (200 ETB), CBE Birr / Commercial Bank of Ethiopia payment information, and Telegram support at @gebrealbsrat19.
- Visitors can try 20 free questions from the 2015 Software Engineering Exit Exam without creating an account. The server exposes only the public catalog, limited cognitive-practice data, and those 20 sample questions to anonymous visitors.
- Paid exam sets remain protected and require student authentication plus approved payment. Admin-created exam sets remain private and require explicit assignment to an approved student account.

## Email verification and persistent admin-created exams

- Student registration sends a 6-digit email verification code. The code expires after 15 minutes; students cannot sign in until the email is verified. The verification screen supports resending the code (rate-limited).
- Password reset validates email addresses correctly and sends a 6-digit reset code by Gmail SMTP.
- Configure `SMTP_USER` and `SMTP_PASS` (Google App Password), and optionally `SMTP_HOST` / `SMTP_PORT`, in the hosting environment for both verification and password-reset emails.
- Admin-created exam question banks and their catalog are stored under `STORE_DIR/admin_exams/` and `STORE_DIR/admin_exams_catalog.json`, not in the deployable source tree. Use a persistent disk mounted at `STORE_DIR` on Render to retain them across deploys/restarts.
