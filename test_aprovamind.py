import http.cookiejar
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener

import engine
from bnb_course import APPLIED_QUESTIONS, LESSONS, MOCK, MOCK_CREDIT, MOCK_DIGITAL, MOCK_IDS, MOCKS, PRACTICE_QUESTIONS, PRACTICE_SETS, PROVA_2, QUESTIONS


class RulesTest(unittest.TestCase):
    def test_cycle_keeps_available_time_and_adjusts_for_diagnostic(self):
        state = engine.fresh_state()
        state.update(exam="bnb-2024", minutes=47, days=5)
        before = dict(engine.plan(state))
        engine.answer(state, "diagnostico", "d2", 0, 0)
        after = dict(engine.plan(state))
        self.assertEqual(sum(after.values()), 235)
        math = "Matemática/Raciocínio Lógico e Quantitativo"
        self.assertGreater(after[math], before[math])
        self.assertEqual(engine.question_ids(state, "missao")[0], "m4")

    def test_full_mock_distribution_and_elimination(self):
        from collections import Counter

        self.assertEqual(len(LESSONS), 31)
        self.assertEqual(set(PRACTICE_QUESTIONS), {"pratica-" + slug for slug in LESSONS})
        self.assertTrue(set(PRACTICE_QUESTIONS).isdisjoint(MOCK_IDS))
        self.assertEqual(len(APPLIED_QUESTIONS), 20)
        self.assertEqual(sum(len(ids) == 3 for ids in PRACTICE_SETS.values()), 10)
        self.assertTrue(all(len(set(question[3])) == 5 for question in APPLIED_QUESTIONS.values()))
        self.assertEqual(Counter(QUESTIONS[key][0] for key in MOCK_IDS),
                         {"portugues": 10, "matematica": 10, "bancos": 40})
        self.assertTrue(all(len(set(QUESTIONS[key][3])) == 5 for key in MOCK_IDS))
        moment = datetime(2026, 12, 8, tzinfo=timezone.utc)
        run = {"deadline": (moment + timedelta(seconds=1)).isoformat()}
        self.assertEqual(engine.mock_seconds(run, moment), 1)
        self.assertEqual(engine.mock_seconds(run, moment + timedelta(seconds=1)), 0)
        state = engine.fresh_state()
        state["exam"] = "bnb-2024"
        for key in MOCK_IDS:
            engine.answer(state, MOCK, key, QUESTIONS[key][4], 3)
        self.assertEqual(engine.mock_result(state["attempts"])[1:], (100, True))
        for attempt in state["attempts"]:
            attempt["correct"] = attempt["subject"] != "portugues"
        self.assertEqual(engine.mock_result(state["attempts"])[1:], (90, False))

    def test_mock_banks_are_independent_and_balanced(self):
        from collections import Counter

        all_ids = [key for mock in MOCKS.values() for key in mock.ids]
        self.assertEqual(len(all_ids), 140)
        self.assertEqual(len(set(all_ids)), len(all_ids))
        self.assertEqual(len({QUESTIONS[key][2] for key in all_ids}), len(all_ids))
        self.assertTrue(set(all_ids).isdisjoint(PRACTICE_QUESTIONS))
        for mock in MOCKS.values():
            self.assertTrue(all(len(set(QUESTIONS[key][3])) == 5 for key in mock.ids))
            if mock.full:
                self.assertEqual(mock.seconds, 14400)
                self.assertEqual(Counter(QUESTIONS[key][0] for key in mock.ids),
                                 {"portugues": 10, "matematica": 10, "bancos": 40})
                self.assertEqual(Counter(QUESTIONS[key][4] for key in mock.ids),
                                 {position: 12 for position in range(5)})
            else:
                self.assertEqual(mock.seconds, 2100)
                self.assertEqual(len(mock.ids), 10)

    def test_review_intervals(self):
        now = datetime(2026, 12, 7, tzinfo=timezone.utc)
        card = {"stage": -1}
        engine.review(card, "good", now)
        self.assertEqual(card["due"], "2026-12-08T00:00:00+00:00")
        engine.review(card, "again", now)
        self.assertEqual(card["due"], "2026-12-07T00:10:00+00:00")


class JourneyTest(unittest.TestCase):
    def test_persistent_journey_and_account_isolation(self):
        with tempfile.TemporaryDirectory() as directory, socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
            probe.close()
            base = f"http://127.0.0.1:{port}"

            def start():
                server = subprocess.Popen(
                    [sys.executable, "app.py", "--port", str(port)],
                    env={**os.environ, "APROVAMIND_DB": directory + "/test.sqlite3"},
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                self.addCleanup(server.wait, timeout=3)
                self.addCleanup(server.terminate)
                for _ in range(50):
                    try:
                        with socket.create_connection(("127.0.0.1", port), timeout=.1):
                            return server
                    except OSError:
                        time.sleep(.04)
                self.fail("O servidor local não iniciou")

            def request(path="/", data=None, browser=None):
                client = browser or student
                with client.open(base + path, urlencode(data).encode() if data is not None else None) as response:
                    return response.read().decode()

            def csrf(page):
                return re.search(r'name="csrf" value="([^"]+)', page).group(1)

            def post(path, page, browser=None, **data):
                return request(path, {**data, "csrf": csrf(page)}, browser)

            server = start()
            student = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
            other = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
            credentials = {"email": "aluno@example.test", "password": "senha-longuissima"}
            page = post("/cadastro", request(), name="João", **credentials)
            page = post("/configurar", page, exam="bnb-2024", minutes=60, days=6, goal=95)
            self.assertIn("Tempo por disciplina", page)
            self.assertIn("80 pontos", request("/edital"))
            path = "/estudar/diagnostico"
            page = request(path)
            self.assertNotIn("Gabarito", page)
            values = dict(mode="diagnostico", qid="d1")
            page = post("/responder", page, **values, choice=0, confidence=0)
            self.assertIn("Gabarito", page)
            post("/responder", page, **values, choice=0, confidence=0)
            self.assertIn("1 erro(s)", request("/erros"))
            post("/sair", page)
            server.terminate()
            server.wait(timeout=3)
            start()
            self.assertIn("Retomar diagnóstico", post("/entrar", request(), **credentials))
            page = request(path)
            self.assertIn("Gabarito", page)
            page = post("/avancar", page, **values)
            for qid, choice in (("d2", 1), ("d3", 0)):
                values = dict(mode="diagnostico", qid=qid)
                page = post("/responder", page, **values, choice=choice, confidence=0)
                page = post("/avancar", page, **values)
            self.assertIn("2/3 acertos", page)
            page = request("/estudar/missao")
            for qid, choice in zip(engine.SETS["missao"], (0, 1, 2, 0, 1)):
                values = dict(mode="missao", qid=qid)
                page = post("/responder", page, **values, choice=choice, confidence=0)
                page = post("/avancar", page, **values)
            self.assertIn("5/5 acertos", page)
            page = post("/cartao", request("/materiais"), material=0)
            self.assertIn("Revelar verso", page)
            page = request("/revisar/material-0")
            self.assertIn("Agendar próxima revisão", page)
            page = post("/avaliar", page, card="material-0", rating="good")
            self.assertIn("Fila em dia", page)
            page = request("/estudar/simulado")
            for qid, choice in zip(engine.SETS["simulado"], (0, 2, 1, 0, 2, 1)):
                self.assertNotIn("Gabarito", page)
                page = post("/responder", page, mode="simulado", qid=qid, choice=choice, confidence=0)
            self.assertIn("10/10 pontos", page)
            self.assertIn("6/6 acertos", page)
            with self.assertRaises(HTTPError) as failure:
                request("/cartao", {"csrf": "inválido", "front": "a", "back": "b"})
            self.assertEqual(failure.exception.code, 403)
            page = post("/cadastro", request(browser=other), other, name="Outra conta",
                        email="outro@example.test", password="outra-senha-longa")
            post("/configurar", page, other, exam="bnb-2024", minutes=60, days=6, goal=95)
            self.assertIn("Os erros das suas atividades", request("/erros", browser=other))
            self.assertIn("0 cartões no total", request("/revisar", browser=other))

            current = request("/plano")
            switched = post("/configurar", current, exam="administrativa", minutes=60, days=6, goal=95)
            self.assertIn("Administração", switched)
            self.assertIn("Programa introdutório geral", request("/edital"))
            self.assertIn("Fundamentos de Administração", request("/materiais"))
            page = request("/estudar/diagnostico")
            self.assertIn("planejamento estratégico", page)
            page = post("/responder", page, mode="diagnostico", qid="ad-d1", choice=1, confidence=0)
            self.assertIn("Gabarito", page)
            self.assertIn("0 cartões no total", request("/revisar"))
            page = post("/configurar", request("/plano"), exam="bnb-2024", minutes=60, days=6, goal=95)
            self.assertIn("1 cartões no total", request("/revisar"))
            self.assertIn("6/6 acertos", request("/estudar/simulado"))

            page = request("/curso/b9")
            self.assertIn("LGPD", page)
            self.assertIn("Aprofundamento", page)
            mode = "pratica-b9"
            practice = request("/estudar/" + mode)
            self.assertNotIn("Gabarito", practice)
            wrong = (PRACTICE_QUESTIONS[mode][4] + 1) % 5
            practice = post("/responder", practice, mode=mode, qid=mode, choice=wrong, confidence=0)
            self.assertIn("Gabarito", practice)
            practice = post("/avancar", practice, mode=mode, qid=mode)
            self.assertIn("Voltar à aula", practice)
            self.assertIn("LGPD, anticorrupção e segurança cibernética", request("/erros"))
            self.assertIn("Revisar erros", request("/curso"))
            page = post("/concluir-aula", page, lesson="b9")
            self.assertIn("Aula concluída", page)
            self.assertIn("1 de 31 aulas concluídas", request("/curso"))
            page = post("/cartao", page, lesson="b9")
            self.assertIn("2 cartões no total", page)

            page = post("/iniciar-simulado-bnb", request("/simulados"))
            self.assertIn("Questão 1 de 60", page)
            self.assertIn("Tempo restante", page)
            first = MOCK_IDS[0]
            correct = QUESTIONS[first][4]
            page = post("/responder", page, mode=MOCK, qid=first, choice=(correct + 1) % 5, marked=1)
            self.assertIn("Questão 2 de 60", page)
            dashboard = request("/desempenho")
            self.assertNotIn("Simulado completo BNB · Prova 1", dashboard)
            self.assertIn("Resultados da preparação ativa", dashboard)
            self.assertIn("Questão 1 · Respondida · Marcada para revisão", page)
            page = post("/responder", page, mode=MOCK, jump=59)
            self.assertIn("Questão 60 de 60", page)
            self.assertIn("59 em branco · 1 marcadas", page)
            page = post("/responder", page, mode=MOCK, jump=0)
            self.assertIn(f'value="{(correct + 1) % 5}" checked', page)
            self.assertIn('name="marked" value="1" checked', page)
            for index, qid in enumerate(MOCK_IDS, start=1):
                self.assertIn(f"Questão {index} de 60", page)
                self.assertNotIn("Gabarito", page)
                page = post("/responder", page, mode=MOCK, qid=qid, choice=QUESTIONS[qid][4])
            self.assertNotIn("Gabarito", page)
            self.assertIn("0 em branco · 0 marcadas", page)
            page = post("/entregar-simulado-bnb", page, mode=MOCK)
            self.assertIn("100/100 pontos", page)
            self.assertIn("Atingiu os cortes do edital", page)
            self.assertIn("Gabarito comentado", page)

            for mode in (PROVA_2, MOCK_CREDIT, MOCK_DIGITAL):
                mock = MOCKS[mode]
                page = post("/iniciar-simulado-bnb", request("/simulados"), mode=mode)
                self.assertIn(f"Questão 1 de {len(mock.ids)}", page)
                self.assertNotIn("Gabarito", page)
                for key in mock.ids:
                    page = post("/responder", page, mode=mode, qid=key, choice=QUESTIONS[key][4])
                self.assertNotIn("Gabarito", page)
                page = post("/entregar-simulado-bnb", page, mode=mode)
                expected = "100/100 pontos" if mock.full else "10/10 acertos"
                self.assertIn(expected, page)
                self.assertIn("Desempenho por assunto", page)
                self.assertIn("Gabarito comentado", page)
            self.assertIn("100/100 pontos", request("/estudar/" + MOCK))
            dashboard = request("/desempenho")
            self.assertIn("Simulado completo BNB · Prova 1", dashboard)
            self.assertIn("Simulado completo BNB · Prova 2", dashboard)
            self.assertIn("+0 pontos", dashboard)
            self.assertIn("Prioridades de revisão", dashboard)
            self.assertIn('/curso/b9', dashboard)
            self.assertNotIn("Simulado completo BNB", request("/desempenho", browser=other))

            mode = "pratica-b4-investimentos"
            page = request("/curso/b4-investimentos")
            self.assertIn("Resolver 3 questões comentadas", page)
            page = request("/estudar/" + mode)
            for index, qid in enumerate(PRACTICE_SETS[mode], start=1):
                self.assertIn(f"Questão {index} de 3", page)
                self.assertNotIn("Gabarito", page)
                question = PRACTICE_QUESTIONS.get(qid) or APPLIED_QUESTIONS[qid]
                page = post("/responder", page, mode=mode, qid=qid, choice=question[4], confidence=0)
                self.assertIn("Gabarito", page)
                page = post("/avancar", page, mode=mode, qid=qid)
            self.assertIn("3/3 acertos", page)
            self.assertIn("3/3 acertos", request("/curso"))
