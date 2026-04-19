import asyncio
import csv
import io
from datetime import datetime
from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from database import DatabaseManager
from game_manager import GameManager
from models import UserRegister

app = FastAPI(title="HIT Academy Live Quiz System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = DatabaseManager()
game = GameManager()


@app.on_event("startup")
async def startup():
    db.init_db()
    print("✅ HIT Academy Quiz System started")


@app.get("/")
async def root():
    return {"message": "HIT Academy Live Quiz API", "status": "running"}


@app.post("/api/register")
async def register_user(user: UserRegister):
    if db.phone_exists(user.phone):
        raise HTTPException(status_code=400, detail="Phone number already registered")
    if not user.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if len(user.phone) < 7:
        raise HTTPException(status_code=400, detail="Invalid phone number")
    user_id = db.create_user(user.name.strip(), user.phone.strip())
    return {"user_id": user_id, "name": user.name, "message": "Registered successfully"}


@app.get("/api/game-state")
async def get_game_state():
    return game.get_public_state()


@app.get("/api/leaderboard")
async def get_leaderboard():
    return {"leaderboard": db.get_leaderboard(limit=50)}


@app.get("/api/export-results")
async def export_results():
    users = db.get_all_users()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Name", "Phone", "Score", "Registered At"])
    for i, u in enumerate(users, 1):
        writer.writerow([i, u["name"], u["phone"], u["score"], u["created_at"]])
    output.seek(0)
    filename = f"hit_quiz_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.get("/api/questions-count")
async def questions_count():
    return {"count": len(game.questions)}


@app.get("/api/questions")
async def get_questions():
    return {"questions": game.questions}


@app.post("/api/questions")
async def set_questions(payload: dict):
    if game.status == "active":
        raise HTTPException(status_code=400, detail="Cannot change questions while quiz is running")
    questions = payload.get("questions", [])
    if not questions:
        raise HTTPException(status_code=400, detail="Questions list cannot be empty")
    for i, q in enumerate(questions):
        if not q.get("text", "").strip():
            raise HTTPException(status_code=400, detail=f"Question {i+1} has no text")
        if len(q.get("options", [])) < 2:
            raise HTTPException(status_code=400, detail=f"Question {i+1} needs at least 2 options")
        if not (0 <= q.get("correct", -1) < len(q["options"])):
            raise HTTPException(status_code=400, detail=f"Question {i+1} has invalid correct answer index")
    game.set_questions(questions)
    return {"message": f"{len(questions)} questions saved successfully"}


# ─── WebSocket Connection Manager ─────────────────────────────────────────────

class ConnectionManager:
    def __init__(self):
        self.players: dict[str, WebSocket] = {}
        self.displays: list[WebSocket] = []
        self.admins: list[WebSocket] = []

    async def connect_player(self, ws: WebSocket, user_id: str):
        await ws.accept()
        self.players[user_id] = ws

    async def connect_display(self, ws: WebSocket):
        await ws.accept()
        self.displays.append(ws)

    async def connect_admin(self, ws: WebSocket):
        await ws.accept()
        self.admins.append(ws)

    def disconnect(self, ws: WebSocket, user_id: Optional[str] = None):
        if user_id and user_id in self.players:
            del self.players[user_id]
        if ws in self.displays:
            self.displays.remove(ws)
        if ws in self.admins:
            self.admins.remove(ws)

    async def send_to(self, ws: WebSocket, data: dict):
        try:
            await ws.send_json(data)
        except Exception:
            pass

    async def broadcast_players(self, data: dict):
        dead = []
        for uid, ws in self.players.items():
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(uid)
        for uid in dead:
            self.players.pop(uid, None)

    async def broadcast_displays(self, data: dict):
        dead = []
        for ws in self.displays:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.displays.remove(ws)

    async def broadcast_admins(self, data: dict):
        for ws in self.admins:
            try:
                await ws.send_json(data)
            except Exception:
                pass

    async def broadcast_all(self, data: dict):
        await self.broadcast_players(data)
        await self.broadcast_displays(data)
        await self.broadcast_admins(data)

    def player_count(self):
        return len(self.players)


cm = ConnectionManager()


async def push_leaderboard():
    """Push leaderboard to displays and admins"""
    board = db.get_leaderboard(limit=10)
    payload = {
        "type": "leaderboard_update",
        "leaderboard": board,
        "player_count": cm.player_count(),
        "question_index": game.current_question_index,
        "total_questions": len(game.questions),
        "game_status": game.status,
    }
    await cm.broadcast_displays(payload)
    await cm.broadcast_admins(payload)


async def push_empty_leaderboard():
    """Broadcast an empty leaderboard to ALL clients — used on full reset"""
    payload = {
        "type": "leaderboard_update",
        "leaderboard": [],
        "player_count": 0,
        "question_index": -1,
        "total_questions": len(game.questions),
        "game_status": game.status,
    }
    await cm.broadcast_all(payload)


async def do_full_reset():
    """Delete all users, reset game, broadcast empty leaderboard + game_reset to everyone"""
    db.delete_all_users()
    game.reset()
    # First tell everyone the game is reset
    await cm.broadcast_all({"type": "game_reset"})
    # Then push the empty leaderboard to all screens
    await push_empty_leaderboard()


@app.post("/api/reset-leaderboard")
async def reset_leaderboard_endpoint():
    """HTTP endpoint: full reset callable from admin button"""
    await do_full_reset()
    return {"message": "All users deleted, leaderboard cleared"}


@app.websocket("/ws/player/{user_id}")
async def player_ws(ws: WebSocket, user_id: str):
    user = db.get_user(user_id)
    if not user:
        await ws.close(code=4001)
        return

    await cm.connect_player(ws, user_id)
    try:
        await cm.send_to(ws, {"type": "connected", "user": user, **game.get_public_state()})
        await push_leaderboard()

        while True:
            data = await ws.receive_json()
            event = data.get("type")

            if event == "submit_answer":
                q_idx = data.get("question_index")
                answer = data.get("answer")
                result = game.check_answer(user_id, q_idx, answer)
                if result["valid"]:
                    db.add_score(user_id, result["points"])
                    updated_user = db.get_user(user_id)
                    await cm.send_to(ws, {
                        "type": "answer_result",
                        "correct": result["correct"],
                        "points": result["points"],
                        "total_score": updated_user["score"],
                    })
                    await push_leaderboard()
                else:
                    await cm.send_to(ws, {
                        "type": "answer_result",
                        "error": result.get("reason"),
                        "correct": False,
                        "points": 0,
                    })

    except WebSocketDisconnect:
        cm.disconnect(ws, user_id)
        await push_leaderboard()


@app.websocket("/ws/display")
async def display_ws(ws: WebSocket):
    await cm.connect_display(ws)
    try:
        await cm.send_to(ws, {"type": "connected", **game.get_public_state()})
        await push_leaderboard()
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        cm.disconnect(ws)


@app.websocket("/ws/admin")
async def admin_ws(ws: WebSocket):
    await cm.connect_admin(ws)
    try:
        await cm.send_to(ws, {"type": "connected", **game.get_admin_state()})
        await push_leaderboard()

        while True:
            data = await ws.receive_json()
            event = data.get("type")

            if event == "start_quiz":
                game.start()
                q = game.get_current_question()
                await cm.broadcast_all({"type": "quiz_started", "question": q})
                asyncio.create_task(question_timer(q["time_limit"]))

            elif event == "next_question":
                result = game.next_question()
                if result["done"]:
                    game.end()
                    board = db.get_leaderboard(limit=10)
                    await cm.broadcast_all({"type": "quiz_ended", "leaderboard": board})
                    # Auto full reset after showing results
                    await asyncio.sleep(10)
                    await do_full_reset()
                else:
                    q = result["question"]
                    await cm.broadcast_all({"type": "new_question", "question": q})
                    asyncio.create_task(question_timer(q["time_limit"]))

            elif event == "end_quiz":
                game.end()
                board = db.get_leaderboard(limit=10)
                await cm.broadcast_all({"type": "quiz_ended", "leaderboard": board})
                # Auto full reset after 10s
                await asyncio.sleep(10)
                await do_full_reset()

            elif event == "reset_game":
                # Full wipe — delete everyone
                await do_full_reset()

            elif event == "reveal_answer":
                q = game.get_current_question_with_answer()
                await cm.broadcast_all({"type": "answer_revealed", "question": q})

            await cm.send_to(ws, {"type": "admin_ack", **game.get_admin_state()})
            await push_leaderboard()

    except WebSocketDisconnect:
        cm.disconnect(ws)


async def question_timer(seconds: int):
    for remaining in range(seconds, -1, -1):
        await cm.broadcast_all({"type": "timer_tick", "remaining": remaining})
        await asyncio.sleep(1)
    # Reveal correct answer
    q_with_answer = game.get_current_question_with_answer()
    await cm.broadcast_all({"type": "time_up", "question": q_with_answer})
    # Wait 4 seconds showing the answer, then auto-advance
    await asyncio.sleep(4)
    if game.status != "active":
        return
    result = game.next_question()
    if result["done"]:
        game.end()
        board = db.get_leaderboard(limit=10)
        await cm.broadcast_all({"type": "quiz_ended", "leaderboard": board})
        # Auto full reset after 10s
        await asyncio.sleep(10)
        await do_full_reset()
    else:
        q = result["question"]
        await cm.broadcast_all({"type": "new_question", "question": q})
        await push_leaderboard()
        asyncio.create_task(question_timer(q["time_limit"]))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
