import time
from typing import Optional


QUESTIONS = [
    {
        "id": 1,
        "text": "What does HTML stand for?",
        "type": "multiple_choice",
        "options": [
            "Hyper Text Markup Language",
            "High Tech Modern Language",
            "Hyper Transfer Markup Language",
            "Home Tool Markup Language",
        ],
        "correct": 0,
        "time_limit": 20,
    },
    {
        "id": 2,
        "text": "Python is a compiled language.",
        "type": "true_false",
        "options": ["True", "False"],
        "correct": 1,
        "time_limit": 15,
    },
    {
        "id": 3,
        "text": "Which data structure uses LIFO (Last In First Out)?",
        "type": "multiple_choice",
        "options": ["Queue", "Stack", "Array", "Linked List"],
        "correct": 1,
        "time_limit": 20,
    },
    {
        "id": 4,
        "text": "What is the time complexity of Binary Search?",
        "type": "multiple_choice",
        "options": ["O(n)", "O(n²)", "O(log n)", "O(1)"],
        "correct": 2,
        "time_limit": 25,
    },
    {
        "id": 5,
        "text": "HTTP stands for HyperText Transfer Protocol.",
        "type": "true_false",
        "options": ["True", "False"],
        "correct": 0,
        "time_limit": 15,
    },
    {
        "id": 6,
        "text": "Which of the following is NOT a programming language?",
        "type": "multiple_choice",
        "options": ["Java", "Python", "HTML", "C++"],
        "correct": 2,
        "time_limit": 20,
    },
    {
        "id": 7,
        "text": "What does CPU stand for?",
        "type": "multiple_choice",
        "options": [
            "Central Processing Unit",
            "Computer Personal Unit",
            "Central Program Unit",
            "Core Processing Utility",
        ],
        "correct": 0,
        "time_limit": 20,
    },
    {
        "id": 8,
        "text": "An IP address version 4 consists of 128 bits.",
        "type": "true_false",
        "options": ["True", "False"],
        "correct": 1,
        "time_limit": 15,
    },
    {
        "id": 9,
        "text": "Which protocol is used to send emails?",
        "type": "multiple_choice",
        "options": ["FTP", "HTTP", "SMTP", "SSH"],
        "correct": 2,
        "time_limit": 20,
    },
    {
        "id": 10,
        "text": "What is the default port for HTTPS?",
        "type": "multiple_choice",
        "options": ["80", "443", "8080", "22"],
        "correct": 1,
        "time_limit": 20,
    },
]

MAX_POINTS = 1000
MIN_POINTS = 100


class GameManager:
    def __init__(self):
        self.questions = QUESTIONS
        self.reset()

    def set_questions(self, questions: list):
        """Replace questions — normalizes structure"""
        normalized = []
        for i, q in enumerate(questions):
            normalized.append({
                "id": i + 1,
                "text": q["text"].strip(),
                "type": q.get("type", "multiple_choice"),
                "options": [o.strip() for o in q["options"]],
                "correct": int(q["correct"]),
                "time_limit": int(q.get("time_limit", 15)),
            })
        self.questions = normalized

    def reset(self):
        self.status = "waiting"  # waiting | active | ended
        self.current_question_index = -1
        self.question_start_time: Optional[float] = None
        self.answered_users: dict[int, set] = {}  # q_idx -> set of user_ids

    def start(self):
        self.status = "active"
        self.current_question_index = 0
        self.question_start_time = time.time()
        self.answered_users[0] = set()

    def end(self):
        self.status = "ended"

    def next_question(self) -> dict:
        next_idx = self.current_question_index + 1
        if next_idx >= len(self.questions):
            return {"done": True}
        self.current_question_index = next_idx
        self.question_start_time = time.time()
        self.answered_users[next_idx] = set()
        return {"done": False, "question": self.get_current_question()}

    def get_current_question(self) -> Optional[dict]:
        if self.current_question_index < 0:
            return None
        q = self.questions[self.current_question_index]
        # Never expose correct answer to players
        return {
            "index": self.current_question_index,
            "id": q["id"],
            "text": q["text"],
            "type": q["type"],
            "options": q["options"],
            "time_limit": q["time_limit"],
            "total": len(self.questions),
        }

    def get_current_question_with_answer(self) -> Optional[dict]:
        if self.current_question_index < 0:
            return None
        q = self.questions[self.current_question_index]
        return {**self.get_current_question(), "correct": q["correct"]}

    def check_answer(self, user_id: str, q_idx: int, answer: int) -> dict:
        if self.status != "active":
            return {"valid": False, "reason": "Game not active"}
        if q_idx != self.current_question_index:
            return {"valid": False, "reason": "Wrong question"}
        if user_id in self.answered_users.get(q_idx, set()):
            return {"valid": False, "reason": "Already answered"}

        self.answered_users.setdefault(q_idx, set()).add(user_id)
        q = self.questions[q_idx]
        correct = answer == q["correct"]

        points = 0
        if correct:
            elapsed = time.time() - (self.question_start_time or time.time())
            time_ratio = max(0, 1 - elapsed / q["time_limit"])
            points = int(MIN_POINTS + (MAX_POINTS - MIN_POINTS) * time_ratio)

        return {"valid": True, "correct": correct, "points": points}

    def get_public_state(self) -> dict:
        return {
            "game_status": self.status,
            "question": self.get_current_question() if self.status == "active" else None,
            "question_index": self.current_question_index,
            "total_questions": len(self.questions),
        }

    def get_admin_state(self) -> dict:
        return {
            **self.get_public_state(),
            "total_questions": len(self.questions),
            "current_question_with_answer": self.get_current_question_with_answer(),
        }
