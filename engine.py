"""Regras determinísticas independentes da interface."""
from datetime import datetime, timedelta, timezone
from math import ceil

from bnb_course import EXAM, LESSONS, MOCKS, PRACTICE_QUESTIONS, PRACTICE_SETS, STUDY_ORDER, SUBJECTS
from content import EXAMS, QUESTIONS

SETS = {
    "diagnostico": ("d1", "d2", "d3"),
    "missao": ("m1", "m2", "m3", "m4", "m5"),
    "simulado": ("s1", "s2", "s3", "s4", "s5", "s6"),
}
ADMIN_SETS = {
    "diagnostico": ("ad-d1", "d2", "d3"),
    "missao": ("ad-m1", "ad-m2", "ad-m3", "m4", "m5"),
    "simulado": ("ad-s1", "ad-s2", "ad-s3", "ad-s4", "s5", "s6"),
}
PROGRESS_KEYS = ("runs", "attempts", "cards", "errors", "lessons")
TITLES = {"diagnostico": "Diagnóstico inicial", "missao": "Missão de estudo", "simulado": "Simulado parcial"}
INTERVALS = (1, 3, 7, 15, 30, 60)


def now():
    return datetime.now(timezone.utc)


def fresh_state():
    return {
        "exam": None, "minutes": 60, "days": 6, "goal": 95,
        "runs": {}, "attempts": [], "cards": {}, "errors": {}, "lessons": [],
    }


def select_exam(state, exam):
    current = state["exam"]
    if current == exam:
        return
    archive = state.setdefault("track_progress", {})
    if current:
        archive[current] = {key: state[key] for key in PROGRESS_KEYS if key in state}
    previous = archive.pop(exam, fresh_state())
    defaults = fresh_state()
    state.update({key: previous.get(key, defaults[key]) for key in PROGRESS_KEYS})
    state["exam"] = exam


def plan(state):
    subjects = EXAMS[state["exam"]]["subjects"]
    diagnostic = {a["subject"]: a["correct"] for a in state["attempts"] if a["mode"] == "diagnostico"}
    weights = {
        key: count * points * (1.4 if diagnostic.get(key) is False else 1)
        for key, (_, count, points, _) in subjects.items()
    }
    total = state["days"] * state["minutes"]
    # Um ciclo completo usa como referência o tempo disponível na semana.
    exact = {key: total * weight / sum(weights.values()) for key, weight in weights.items()}
    minutes = {key: int(value) for key, value in exact.items()}
    remainder = total - sum(minutes.values())
    for key in sorted(exact, key=lambda key: exact[key] - minutes[key], reverse=True)[:remainder]:
        minutes[key] += 1
    return [(subjects[key][0], minutes[key]) for key in sorted(minutes, key=minutes.get, reverse=True)]


def due_cards(state):
    moment = now().isoformat()
    return sorted(
        (key for key, card in state["cards"].items() if card["due"] <= moment),
        key=lambda key: state["cards"][key]["due"],
    )


def recommendation(state):
    for mode in (*TITLES, *MOCKS, *PRACTICE_QUESTIONS):
        if mode in state["runs"] and not state["runs"][mode].get("done"):
            return "/estudar/" + mode, "Retomar " + activity_title(mode).lower(), "Sua posição foi salva."
    if "diagnostico" not in state["runs"]:
        return "/estudar/diagnostico", "Fazer meu diagnóstico", "Três questões para orientar seu primeiro ciclo."
    if due_cards(state):
        return "/revisar", "Revisar flashcards", "Você tem cartões no prazo de revisão."
    for mode in ("missao", "simulado"):
        if mode not in state["runs"]:
            return "/estudar/" + mode, "Iniciar " + activity_title(mode).lower(), "Pratique e acompanhe a evolução da sua preparação."
    if state["exam"] == EXAM:
        remaining = next((slug for slug in STUDY_ORDER if slug not in state.get("lessons", [])), None)
        if remaining:
            return "/curso/" + remaining, "Estudar a próxima aula", LESSONS[remaining].title
        if any(mode not in state["runs"] for mode, mock in MOCKS.items() if mock.full):
            return "/simulados", "Fazer o simulado completo", "Confira sua pontuação e os cortes do edital de referência."
    return "/materiais", "Revisar a apostila", "Retome os conceitos e crie cartões para suas próximas revisões."


def activity_title(mode):
    if mode in MOCKS:
        return MOCKS[mode].title
    if mode in PRACTICE_QUESTIONS:
        return PRACTICE_QUESTIONS[mode][1]
    return TITLES[mode]


def question_ids(state, mode):
    if mode in PRACTICE_QUESTIONS:
        return PRACTICE_SETS[mode]
    if mode in MOCKS:
        return MOCKS[mode].ids
    sets = ADMIN_SETS if state["exam"] == "administrativa" else SETS
    if mode != "missao":
        return sets[mode]
    missed = {a["subject"] for a in state["attempts"] if a["mode"] == "diagnostico" and not a["correct"]}
    return tuple(sorted(sets[mode], key=lambda key: QUESTIONS[key][0] not in missed))


def answer(state, mode, qid, choice, confidence):
    subject, topic, _, options, solution, _ = QUESTIONS[qid]
    if confidence not in range(4) or (choice not in range(len(options)) and not (choice == -1 and confidence == 3)):
        raise ValueError("Escolha uma alternativa e informe sua confiança.")
    attempt = {
        "qid": qid, "subject": subject, "topic": topic, "choice": choice, "confidence": confidence,
        "correct": choice == solution, "mode": mode, "at": now().isoformat(),
    }
    if mode in MOCKS:
        state["attempts"] = [previous for previous in state["attempts"]
                             if (previous["mode"], previous["qid"]) != (mode, qid)]
    state["attempts"].append(attempt)
    return attempt


def record_errors(state, attempts):
    for attempt in attempts:
        if not attempt["correct"]:
            error = state["errors"].setdefault(attempt["topic"], {"count": 0, "high": False})
            error["count"] += 1
            error["high"] |= attempt["confidence"] == 0
            error["last"] = attempt


def review(card, rating, moment=None):
    moment = moment or now()
    current = card["stage"]
    if rating == "again":
        card.update(stage=0, due=(moment + timedelta(minutes=10)).isoformat())
        return
    offset = {"hard": 0, "good": 1, "easy": 2}[rating]
    stage = min(len(INTERVALS) - 1, max(0, current + offset))
    card.update(stage=stage, due=(moment + timedelta(days=INTERVALS[stage])).isoformat())


def score(attempts, exam):
    subjects = EXAMS[exam]["subjects"]
    return (
        sum(subjects[a["subject"]][2] for a in attempts if a["correct"]),
        sum(subjects[a["subject"]][2] for a in attempts),
    )


def allowed_mode(state, mode):
    return mode in SETS or (state["exam"] == EXAM and (mode in MOCKS or mode in PRACTICE_QUESTIONS))


def mock_seconds(run, moment=None):
    return max(0, ceil((datetime.fromisoformat(run["deadline"]) - (moment or now())).total_seconds()))


def start_mock(state, mode):
    mock = MOCKS[mode]
    state["runs"].setdefault(mode, {
        "ids": mock.ids, "index": 0, "feedback": False,
        "deadline": (now() + timedelta(seconds=mock.seconds)).isoformat(),
    })


def finish_mock(state, mode):
    run = state["runs"][mode]
    if not run.get("done"):
        run["done"] = True
        run["finished_at"] = now().isoformat()
        record_errors(state, [attempt for attempt in state["attempts"] if attempt["mode"] == mode])


def mock_result(attempts):
    subjects = EXAMS[EXAM]["subjects"]
    points = {
        key: sum(subjects[key][2] for attempt in attempts if attempt["subject"] == key and attempt["correct"])
        for key in SUBJECTS
    }
    total = sum(points.values())
    meets_cutoff = total >= 50 and points["portugues"] + points["matematica"] >= 10 and points["bancos"] >= 40 and all(points.values())
    return points, total, bool(meets_cutoff)


def performance(state):
    """Conta respostas de estudo e provas entregues, incluindo omissões na prova."""
    runs = state["runs"]
    subjects, topics, history = {}, {}, []
    mock_attempts = {}
    for attempt in state["attempts"]:
        mode = attempt["mode"]
        if mode in MOCKS:
            mock_attempts.setdefault(mode, {})[attempt["qid"]] = attempt
        elif mode != "simulado" or runs.get(mode, {}).get("done"):
            add_performance(subjects, topics, attempt["qid"], attempt["correct"])

    for mode in MOCKS:
        run = runs.get(mode)
        if not run or not run.get("done"):
            continue
        attempts = mock_attempts.get(mode, {})
        ids = run["ids"]
        for qid in ids:
            add_performance(subjects, topics, qid, attempts.get(qid, {}).get("correct", False))
        points, total, cutoff = mock_result(attempts.values()) if MOCKS[mode].full else (None, None, None)
        history.append({
            "mode": mode, "finished": run.get("finished_at", ""),
            "correct": sum(attempt["correct"] for attempt in attempts.values()), "count": len(ids),
            "score": total, "points": points, "cutoff": cutoff,
        })
    history.sort(key=lambda item: item["finished"], reverse=True)
    priorities = sorted(
        ((key, correct, total) for key, (correct, total) in topics.items() if correct < total),
        key=lambda row: (-(row[2] - row[1]), row[1] / row[2], row[0][1]),
    )
    return subjects, priorities, history


def add_performance(subjects, topics, qid, correct):
    subject, topic, *_ = QUESTIONS[qid]
    for bucket, key in ((subjects, subject), (topics, (subject, topic))):
        hits, total = bucket.get(key, (0, 0))
        bucket[key] = hits + correct, total + 1
