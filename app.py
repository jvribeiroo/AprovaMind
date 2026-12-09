"""Servidor local do AprovaMind. Execute com python app.py."""
import argparse
import hmac
import json
import re
import secrets
import sqlite3
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import engine
import storage
import views
from bnb_course import EXAM, LESSONS, MOCK, MOCKS
from content import EXAMS, QUESTIONS, material_for


def update(conn, account, state, action, data):
    csrf = account["csrf"]
    if not hmac.compare_digest(csrf.encode(), data.get("csrf", "").encode()):
        raise PermissionError("Sessão inválida. Recarregue a página.")
    if action == "/sair":
        conn.execute("DELETE FROM sessions WHERE csrf=?", (csrf,))
        return "/"
    if action == "/configurar":
        exam = data.get("exam") or state["exam"]
        if exam not in EXAMS:
            raise ValueError("Selecione um concurso.")
        for field, low, high in (("minutes", 15, 600), ("days", 1, 7), ("goal", 1, 100)):
            value = int(data[field])
            if not low <= value <= high:
                raise ValueError("Confira sua disponibilidade e sua meta.")
            state[field] = value
        engine.select_exam(state, exam)
        return "/plano"
    if not state["exam"]:
        return "/"
    if state["exam"] == EXAM:
        if action in ("/iniciar-simulado-bnb", "/entregar-simulado-bnb"):
            mode = data.get("mode", MOCK)
            if mode not in MOCKS:
                raise ValueError("Simulado inválido.")
            if action == "/iniciar-simulado-bnb":
                engine.start_mock(state, mode)
            elif mode in state["runs"]:
                engine.finish_mock(state, mode)
            return "/estudar/" + mode
        if action == "/concluir-aula" and data.get("lesson") in LESSONS:
            slug = data["lesson"]
            completed = state.setdefault("lessons", [])
            if slug not in completed:
                completed.append(slug)
            return "/curso/" + slug
    if action in ("/responder", "/avancar"):
        mode = data.get("mode")
        if not engine.allowed_mode(state, mode):
            raise ValueError("Atividade inválida.")
        if mode in MOCKS:
            return update_mock_answer(state, mode, action, data)
        run = state["runs"].setdefault(mode, {
            "ids": engine.question_ids(state, mode), "index": 0, "feedback": False,
        })
        destination = "/estudar/" + mode
        if run.get("done") or run["ids"][run["index"]] != data.get("qid") or data.get("exam", state["exam"]) != state["exam"]:
            return destination
        if action == "/responder" and not run["feedback"]:
            attempt = engine.answer(state, mode, data["qid"], int(data["choice"]), int(data["confidence"]))
            if mode == "simulado":
                run["index"] += 1
            else:
                engine.record_errors(state, [attempt])
                run["feedback"] = True
        elif action == "/avancar" and run["feedback"]:
            run["index"] += 1
            run["feedback"] = False
        if run["index"] == len(run["ids"]):
            run["done"] = True
            if mode == "simulado":
                engine.record_errors(state, [a for a in state["attempts"] if a["mode"] == mode])
        return destination
    if action == "/cartao":
        preset = None
        if "lesson" in data:
            slug = data["lesson"]
            if state["exam"] != EXAM or slug not in LESSONS:
                raise ValueError("Aula inválida.")
            front, back = LESSONS[slug].front, LESSONS[slug].back
            preset = "bnb-aula-" + slug
        elif "material" in data:
            materials = material_for(state["exam"])
            index = int(data["material"])
            if index not in range(len(materials)):
                raise ValueError("Material inválido.")
            front, back = materials[index]
            preset = f"material-{index}"
        elif "error" in data:
            qid = data["error"]
            if not any(entry["last"]["qid"] == qid for entry in state["errors"].values()):
                raise ValueError("Erro não encontrado.")
            _, _, front, _, _, back = QUESTIONS[qid]
            preset = "erro-" + qid
        else:
            front, back = data.get("front", "").strip(), data.get("back", "").strip()
        if not (1 <= len(front) <= 400 and 1 <= len(back) <= 1200):
            raise ValueError("Preencha os dois lados do cartão dentro dos limites.")
        state["cards"].setdefault(preset or secrets.token_hex(8),
                                  {"front": front, "back": back, "stage": -1, "due": engine.now().isoformat()})
        return "/revisar"
    if action == "/avaliar":
        key, rating = data.get("card"), data.get("rating")
        if rating not in ("again", "hard", "good", "easy"):
            raise ValueError("Avaliação inválida.")
        if key in engine.due_cards(state):
            engine.review(state["cards"][key], rating)
        return "/revisar"
    raise ValueError("Ação desconhecida.")


def update_mock_answer(state, mode, action, data):
    run = state["runs"].get(mode)
    if run is None:
        return "/simulados"
    destination = "/estudar/" + mode
    if run.get("done"):
        return destination
    if not engine.mock_seconds(run):
        engine.finish_mock(state, mode)
        return destination
    if action != "/responder" or data.get("exam", state["exam"]) != state["exam"]:
        return destination
    if "jump" in data:
        target = int(data["jump"])
        if not 0 <= target < len(run["ids"]):
            raise ValueError("Questão inválida.")
        run["index"] = target
        return destination
    qid = data.get("qid")
    if qid != run["ids"][run["index"]]:
        return destination
    choice = int(data.get("choice", "-1"))
    engine.answer(state, mode, qid, choice, 3)
    marked = run.setdefault("marked", [])
    if data.get("marked") == "1" and qid not in marked:
        marked.append(qid)
    elif data.get("marked") != "1" and qid in marked:
        marked.remove(qid)
    run["index"] = min(run["index"] + 1, len(run["ids"]) - 1)
    return destination


class Handler(BaseHTTPRequestHandler):
    def cookies(self):
        cookies = SimpleCookie()
        cookies.load(self.headers.get("Cookie", ""))
        return {key: value.value for key, value in cookies.items()}

    def send(self, status, body="", kind="text/html; charset=utf-8", headers=()):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        for key, value in headers:
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, path, cookie=None):
        headers = [("Location", path)]
        if cookie:
            headers.append(("Set-Cookie", cookie))
        self.send(HTTPStatus.SEE_OTHER, headers=headers)

    def fail(self, code, message):
        self.send(code, views.document("Aviso", f'<h1>{views.e(message)}</h1><p><a href="/">Voltar ao início</a></p>'))

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/style.css":
            self.send(200, Path(__file__).with_name("style.css").read_text(), "text/css; charset=utf-8")
            return
        if path == "/timer.js":
            self.send(200, Path(__file__).with_name("timer.js").read_text(), "text/javascript; charset=utf-8")
            return
        cookies = self.cookies()
        with storage.database() as conn:
            account = storage.authenticated(conn, cookies.get("am_session", ""))
        if not account:
            token = secrets.token_urlsafe(24)
            self.send(200, views.document("Entrar", views.auth(token)), headers=(
                ("Set-Cookie", f"am_guest={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=600"),
            ))
            return
        state = json.loads(account["state"])
        csrf = account["csrf"]
        if not state["exam"]:
            content = views.onboarding(state, csrf)
        elif path == "/":
            content = views.home(account, state)
        elif path == "/plano":
            content = views.plan_page(state, csrf)
        elif path == "/edital":
            content = views.edital(state)
        elif path == "/desempenho":
            content = views.performance_page(state)
        elif path == "/simulados":
            content = views.simulations(state, csrf)
        elif path in ("/materiais", "/curso"):
            content = views.course_page(state) if state["exam"] == EXAM else views.materials(state, csrf)
        elif state["exam"] == EXAM and path.startswith("/curso/") and (lesson := path.removeprefix("/curso/")) in LESSONS:
            content = views.lesson_page(state, csrf, lesson)
        elif path == "/erros":
            content = views.errors_page(state, csrf)
        elif path == "/revisar" or path.startswith("/revisar/"):
            content = views.cards_page(state, csrf, path.removeprefix("/revisar/"))
        elif path.startswith("/estudar/") and engine.allowed_mode(state, mode := path.removeprefix("/estudar/")):
            if mode in MOCKS and mode not in state["runs"]:
                self.redirect("/simulados")
                return
            state["runs"].setdefault(mode, {"ids": engine.question_ids(state, mode), "index": 0})
            content = views.question_page(state, mode, csrf)
        else:
            self.fail(404, "Página não encontrada.")
            return
        self.send(200, views.document("Área de estudos", content, account, path))

    def complete_auth(self, action, cookies, data):
        guest = cookies.get("am_guest", "")
        if not guest or not hmac.compare_digest(guest.encode(), data.get("csrf", "").encode()):
            raise PermissionError("Recarregue a página antes de entrar.")
        email, password = data.get("email", "").strip().lower(), data.get("password", "")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or not 10 <= len(password) <= 128 or len(email) > 254:
            raise ValueError("Confira o e-mail e use uma senha de 10 a 128 caracteres.")
        if action == "/cadastro":
            name = data.get("name", "").strip()
            if not 1 <= len(name) <= 50:
                raise ValueError("Informe seu primeiro nome.")
            with storage.database(write=True) as conn:
                account = storage.register(conn, email, name, password)
                token = storage.session(conn, account)
        else:
            with storage.database() as conn:
                account = storage.login(conn, email, password)
            if not account:
                raise PermissionError("E-mail ou senha inválidos.")
            with storage.database(write=True) as conn:
                token = storage.session(conn, account)
        self.redirect("/", f"am_session={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=604800")

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                self.fail(413, "Formulário excede o limite permitido.")
                return
            if self.headers.get_content_type() != "application/x-www-form-urlencoded":
                self.fail(415, "Formato de formulário inválido.")
                return
            values = parse_qs(self.rfile.read(size).decode(), max_num_fields=12)
            data = {key: value[0] for key, value in values.items()}
            action = urlsplit(self.path).path
            cookies = self.cookies()
            if action in ("/entrar", "/cadastro"):
                self.complete_auth(action, cookies, data)
                return
            with storage.database(write=True) as conn:
                account = storage.authenticated(conn, cookies.get("am_session", ""))
                if not account:
                    raise PermissionError("Entre na sua conta para continuar.")
                state = json.loads(account["state"])
                destination = update(conn, account, state, action, data)
                storage.save(conn, account["id"], state)
            cookie = "am_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0" if action == "/sair" else None
            self.redirect(destination, cookie)
        except PermissionError as error:
            self.fail(403, str(error))
        except sqlite3.IntegrityError:
            self.fail(409, "Não foi possível criar a conta com esse e-mail.")
        except (ValueError, KeyError, IndexError) as error:
            self.fail(400, str(error) if isinstance(error, ValueError) and error.args else "Formulário inválido.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    storage.initialize()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"AprovaMind em http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
