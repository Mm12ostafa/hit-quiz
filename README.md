# 🎓 HIT Academy Live Quiz System

A real-time multiplayer quiz platform for 100+ concurrent users, built for university events.

---

## 📁 Project Structure

```
hit-quiz/
├── backend/
│   ├── main.py          # FastAPI app + WebSocket handlers
│   ├── game_manager.py  # Quiz logic, scoring, questions
│   ├── database.py      # SQLite database manager
│   ├── models.py        # Pydantic models
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── RegisterPage.js   # Player join screen (mobile)
│   │   │   ├── PlayerPage.js     # Live quiz screen
│   │   │   ├── AdminPage.js      # Admin control panel
│   │   │   ├── DisplayPage.js    # Projector/TV leaderboard
│   │   │   └── WinnerPage.js     # End screen
│   │   ├── components/
│   │   │   ├── HitLogo.js
│   │   │   ├── CountdownRing.js
│   │   │   └── Leaderboard.js
│   │   ├── config.js    # API URL configuration
│   │   └── App.js
│   ├── public/index.html
│   ├── Dockerfile
│   └── nginx.conf
└── docker-compose.yml
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start the Frontend

```bash
cd frontend
npm install --legacy-peer-deps
npm start
```

The app will be at **http://localhost:3000**

---

## 🌐 URL Guide

| URL | Purpose |
|-----|---------|
| `http://localhost:3000/` | Player registration (share this with students) |
| `http://localhost:3000/admin` | Admin control panel (host only) |
| `http://localhost:3000/display` | Projector/TV display screen |

---

## 🐳 Docker (Recommended for Production)

```bash
# Build and run everything
docker-compose up --build

# Access at http://localhost:3000
```

---

## ☁️ Deploy to Render.com

### Backend (Web Service)
1. Create new **Web Service** → connect your GitHub repo
2. Root Directory: `backend`
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Note your backend URL (e.g. `https://hit-quiz-api.onrender.com`)

### Frontend (Static Site)
1. Create new **Static Site** → same repo
2. Root Directory: `frontend`
3. Build Command: `npm install --legacy-peer-deps && npm run build`
4. Publish Directory: `build`
5. Environment Variable: `REACT_APP_API_URL=https://hit-quiz-api.onrender.com`

---

## 🚂 Deploy to Railway

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

Set environment variable `REACT_APP_API_URL` to your backend Railway URL.

---

## 🧠 How It Works

### Game Flow
1. **Players** visit `/` and register with name + phone
2. **Admin** opens `/admin` and clicks **▶ Start Quiz**
3. Questions appear on players' phones simultaneously
4. Players tap their answer — faster correct answers = more points (100–1000 pts)
5. Admin clicks **⏭ Next Question** after each question
6. Live leaderboard updates in real-time on `/display`
7. Admin clicks **⏹ End Quiz** → Winner screen appears everywhere

### Scoring Formula
```
points = 100 + (1000 - 100) × (1 - elapsed / time_limit)
```
A correct answer at the very start → 1000 pts  
A correct answer just before time's up → ~100 pts  
Wrong answer → 0 pts

---

## 📝 Adding / Editing Questions

Edit the `QUESTIONS` list in `backend/game_manager.py`:

```python
{
    "id": 11,
    "text": "Your question here?",
    "type": "multiple_choice",   # or "true_false"
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct": 0,                # 0-indexed correct answer
    "time_limit": 20,            # seconds
},
```

For True/False questions:
```python
{
    "id": 12,
    "text": "The Earth is flat.",
    "type": "true_false",
    "options": ["True", "False"],
    "correct": 1,
    "time_limit": 15,
},
```

---

## 📊 Export Results

Visit `http://localhost:8000/api/export-results` or click the button in the Admin panel to download a CSV with all player scores.

---

## 🔌 WebSocket Events Reference

### Player ← Server
| Event | Description |
|-------|-------------|
| `connected` | Initial state on join |
| `quiz_started` | Quiz begins, first question |
| `new_question` | Next question data |
| `timer_tick` | `{remaining: N}` every second |
| `time_up` | Timer reached zero |
| `answer_result` | `{correct, points, total_score}` |
| `leaderboard_update` | Live rankings |
| `quiz_ended` | Final leaderboard |
| `game_reset` | Game was reset |

### Player → Server
| Event | Description |
|-------|-------------|
| `submit_answer` | `{question_index, answer}` |

### Admin → Server
| Event | Description |
|-------|-------------|
| `start_quiz` | Begin the quiz |
| `next_question` | Move to next question |
| `reveal_answer` | Show correct answer |
| `end_quiz` | End quiz immediately |
| `reset_game` | Reset everything |

---

## 🛡️ Security Notes

- Phone number uniqueness is enforced at the database level
- Each player can only answer each question once
- Admin panel has no authentication by default — restrict by IP or add basic auth before production use

---

## 📞 Support

Built for HIT Academy events. For issues or customization, review the source code or reach out to your development team.
