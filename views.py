"""Templates HTML com escape explícito de conteúdo dinâmico."""
from html import escape

from bnb_course import EXAM, LESSONS, MOCKS, PRACTICE, PRACTICE_PREFIX, PRACTICE_QUESTIONS, PRACTICE_SETS, REFERENCES, STUDY_ORDER, SUBJECTS
from content import CONFIDENCE, EXAMS, QUESTIONS, SOURCE, material_for
from engine import activity_title, due_cards, mock_result, mock_seconds, performance, plan, recommendation, score


def e(value):
    return escape(str(value), quote=True)


def form(path, csrf, content, label, style="primary"):
    return (f'<form method="post" action="{path}"><input type="hidden" name="csrf" value="{e(csrf)}">'
            f'{content}<button class="{style}">{e(label)}</button></form>')


def link(path, label):
    return f'<a class="primary action" href="{path}">{e(label)} <span aria-hidden="true">→</span></a>'


def document(title, html, account=None, path="/"):
    links = (("/", "Início"), ("/plano", "Meu plano"), ("/edital", "Edital"), ("/materiais", "Aulas e apostila"),
             ("/revisar", "Revisar"), ("/erros", "Caderno de erros"), ("/simulados", "Simulados"), ("/desempenho", "Desempenho"))
    nav = "".join(
        f'<a href="{url}" {"aria-current=page" if path == url else ""}>{label}</a>' for url, label in links
    ) if account else ""
    logout = form("/sair", account["csrf"], "", "Sair", "quiet") if account else ""
    sidebar = f'<aside><a class="brand" href="/"><b aria-hidden="true">A</b>AprovaMind</a><nav aria-label="Principal">{nav}</nav>{logout}</aside>'
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{e(title)} · AprovaMind</title><link rel="stylesheet" href="/style.css"></head>'
            f'<body><a class="skip" href="#conteudo">Pular para o conteúdo</a>{sidebar}'
            f'<main id="conteudo">{html}</main></body></html>')


def auth(csrf):
    email = '<label>E-mail<input name="email" type="email" autocomplete="email" required maxlength="254"></label>'
    current = '<label>Senha<input name="password" type="password" autocomplete="current-password" required maxlength="128"></label>'
    new = '<label>Senha <small>(mínimo de 10 caracteres)</small><input name="password" type="password" autocomplete="new-password" minlength="10" maxlength="128" required></label>'
    name = '<label>Primeiro nome<input name="name" autocomplete="given-name" required maxlength="50"></label>'
    return ('<section class="hero"><p class="kicker">Preparação para concursos</p><h1>Saiba o que estudar hoje.</h1>'
            '<p>Escolha sua preparação, faça o diagnóstico e siga um ciclo que cabe na sua rotina.</p></section>'
            f'<div class="grid two"><section class="card"><h2>Entrar</h2>{form("/entrar", csrf, email + current, "Entrar")}</section>'
            f'<section class="card"><h2>Criar conta</h2>{form("/cadastro", csrf, name + email + new, "Criar minha conta")}</section></div>')


def preferences(state):
    return (
        f'<label>Minutos por dia<input type="number" name="minutes" min="15" max="600" value="{state["minutes"]}" required></label>'
        f'<label>Dias por semana<input type="number" name="days" min="1" max="7" value="{state["days"]}" required></label>'
        f'<label>Meta de acertos (%)<input type="number" name="goal" min="1" max="100" value="{state["goal"]}" required></label>'
    )


def track_selector(state):
    exams = "".join(
        f'<option value="{key}" {"selected" if key == state["exam"] else ""}>{e(exam["title"])} · {e(exam["role"])}</option>'
        for key in ("bancaria", "administrativa", "bnb-2024") for exam in (EXAMS[key],)
    )
    return f'<label>Área ou concurso<select name="exam">{exams}</select></label>'


def onboarding(state, csrf):
    fields = track_selector(state)
    fields += f'<details><summary>Ajustar disponibilidade e meta</summary>{preferences(state)}</details>'
    return ('<h1>Escolha sua preparação</h1><p class="muted">Você pode ajustar sua rotina depois.</p>'
            f'<section class="card">{form("/configurar", csrf, fields, "Começar preparação")}</section>')


def home(account, state):
    exam = EXAMS[state["exam"]]
    url, title, why = recommendation(state)
    attempts = [a for a in state["attempts"] if a["mode"] != "simulado" and a["mode"] not in MOCKS]
    accuracy = f'{sum(a["correct"] for a in attempts) / len(attempts):.0%}' if attempts else "—"
    secure = sum(a["correct"] and a["confidence"] == 0 for a in attempts)
    metrics = ((len(attempts), "Respostas em atividades de estudo"), (accuracy, "Taxa de acertos"),
               (secure, "Acertos com certeza"), (len(due_cards(state)), "Revisões disponíveis"))
    tiles = "".join(f'<article class="card stat"><strong>{value}</strong><p>{label}</p></article>' for value, label in metrics)
    return (f'<p class="kicker">{e(exam["title"])} · {e(exam["role"])}</p><h1>Olá, {e(account["name"])}.</h1>'
            f'<section class="hero"><p class="kicker">Próxima atividade</p><h2>{e(title)}</h2><p>{e(why)}</p>'
            f'{link(url, "Continuar meus estudos")}</section><h2>Seu progresso</h2><div class="grid stats">{tiles}</div>')


def plan_page(state, csrf):
    rows = "".join(f'<li><strong>{e(subject)}</strong><span>{minutes} min</span></li>' for subject, minutes in plan(state))
    return (f'<h1>Meu plano</h1><p class="muted">Ciclo flexível · meta de {state["goal"]}% de acertos</p>'
            f'<section class="card"><h2>Tempo por disciplina</h2><p>{("Os pontos do edital" if state["exam"] == "bnb-2024" else "As prioridades da trilha")} orientam a divisão. '
            f'Um erro no diagnóstico aumenta a prioridade da disciplina.</p><ul class="rows">{rows}</ul></section>'
            f'<section class="card"><h2>Minha disponibilidade</h2>{form("/configurar", csrf, track_selector(state) + preferences(state), "Atualizar preparação")}</section>'
            + link(recommendation(state)[0], "Continuar meus estudos"))


def edital(state):
    exam = EXAMS[state["exam"]]
    topics = []
    for key, (subject, count, points, names) in exam["subjects"].items():
        studied = {a["topic"] for a in state["attempts"] if a["subject"] == key and a["mode"] != "simulado"}
        rows = "".join(f'<li>{e(name)} <small>· {"Já praticado" if name in studied else "Sem prática registrada"}</small></li>' for name in names)
        if state["exam"] == EXAM:
            rows = "".join(f'<li>{e(unit.item)} · <a href="/curso/{slug}">{e(unit.title)}</a></li>'
                           for slug, unit in LESSONS.items() if unit.subject == key)
        weight = f" · {count} questões · {count * points} pontos" if "year" in exam else ""
        topics.append(f'<details class="card"><summary>{e(subject)}{weight}</summary><ul>{rows}</ul></details>')
    if "year" not in exam:
        return f'<h1>Conteúdo da trilha</h1><p class="muted">{e(exam["title"])} · Programa introdutório geral</p>' + "".join(topics)
    return (f'<h1>Edital verticalizado</h1><p class="muted">{e(exam["title"])} · {e(exam["role"])} · Referência histórica de {exam["year"]}</p>'
            '<p>Mapa das aulas por item do Anexo IV. Em 2024, a prova exigiu pelo menos 50% no total, nos básicos e nos específicos, sem zerar nenhuma disciplina.</p>'
            f'<p><a href="{SOURCE}">Consultar edital oficial do BNB</a></p>' + "".join(topics))


def question_page(state, mode, csrf):
    run = state["runs"][mode]
    index, ids = run["index"], run["ids"]
    prefix = f'<p class="kicker">{e(activity_title(mode))}</p>'
    reference = "do edital histórico" if state["exam"] == "bnb-2024" else "da trilha geral"
    mock_fields = f'<input type="hidden" name="mode" value="{e(mode)}">'
    expired = mode in MOCKS and not mock_seconds(run)
    if run.get("done") or expired:
        if expired and not run.get("done"):
            return prefix + '<h1>Tempo encerrado</h1>' + form("/entregar-simulado-bnb", csrf, mock_fields, "Ver resultado")
        attempts = [a for a in state["attempts"] if a["mode"] == mode]
        points, maximum = score(attempts, state["exam"])
        if mode in MOCKS:
            return prefix + mock_report(attempts, ids, MOCKS[mode].full)
        back = (link("/curso/" + mode.removeprefix(PRACTICE_PREFIX), "Voltar à aula")
                if mode in PRACTICE_QUESTIONS else link("/", "Voltar ao início"))
        rows = "".join(f'<li><b>{e(QUESTIONS[a["qid"]][2])}</b><p>{"Acertou" if a["correct"] else "Errou"}. {e(QUESTIONS[a["qid"]][5])}</p></li>' for a in attempts)
        return prefix + (f'<h1>Atividade concluída</h1><section class="card"><h2>{sum(a["correct"] for a in attempts)}/{len(attempts)} acertos</h2>'
                         f'<p>{points}/{maximum} pontos ponderados conforme os pesos {reference}.</p><ol>{rows}</ol></section>{back}')
    qid = ids[index]
    _, topic, question, options, solution, explanation = QUESTIONS[qid]
    common = f'<input type="hidden" name="qid" value="{qid}"><input type="hidden" name="mode" value="{mode}"><input type="hidden" name="exam" value="{state["exam"]}">'
    progress = (sum(a["choice"] >= 0 for a in state["attempts"] if a["mode"] == mode)
                if mode in MOCKS else index)
    header = prefix + (f'<p class="muted">Questão {index + 1} de {len(ids)} · {e(topic)} · Autoral</p>'
                       f'<progress aria-label="Progresso da atividade" value="{progress}" max="{len(ids)}"></progress><h1>{e(question)}</h1>')
    if run.get("feedback"):
        attempt = next(a for a in state["attempts"] if a["qid"] == qid and a["mode"] == mode)
        return header + (f'<section class="card"><h2>{"Resposta correta" if attempt["correct"] else "Vamos revisar este ponto"}</h2>'
                         f'<p><strong>Gabarito</strong> {e(options[solution])}</p><p>{e(explanation)}</p>'
                         f'{form("/avancar", csrf, common, "Continuar")}</section>')
    if mode in MOCKS:
        seconds = mock_seconds(run)
        header = (f'<p class="muted">Tempo restante <strong data-timer="{seconds}">'
                  f'{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}</strong></p>'
                  '<script src="/timer.js" defer></script>' + header)
        return header + mock_controls(state, mode, csrf, common, mock_fields, options)
    choices = "".join(f'<label class="option"><input type="radio" name="choice" value="{i}" required>{e(option)}</label>'
                      for i, option in enumerate((*options, "Em branco")))
    confidence = "".join(f'<option value="{i}">{e(value)}</option>' for i, value in enumerate(CONFIDENCE))
    fields = (f'{common}<fieldset><legend>Escolha sua resposta</legend>{choices}</fieldset>'
              f'<label>Grau de confiança<select name="confidence" required><option value="">Selecione</option>{confidence}</select></label>')
    return header + f'<section class="card">{form("/responder", csrf, fields, "Salvar resposta" if mode == "simulado" else "Confirmar resposta")}</section>'


def mock_controls(state, mode, csrf, common, mock_fields, options):
    run = state["runs"][mode]
    index, ids = run["index"], run["ids"]
    qid = ids[index]
    answers = {a["qid"]: a["choice"] for a in state["attempts"] if a["mode"] == mode}
    selected = answers.get(qid, -1)
    marked = set(run.get("marked", []))
    choices = []
    for value, option in (*enumerate(options), (-1, "Em branco")):
        label = f"{chr(65 + value)}. {option}" if value >= 0 else option
        checked = "checked" if selected == value else ""
        choices.append(f'<label class="option"><input type="radio" name="choice" value="{value}" {checked}>{e(label)}</label>')
    mark = "checked" if qid in marked else ""
    fields = (common + f'<fieldset><legend>Escolha sua resposta</legend>{"".join(choices)}</fieldset>'
              f'<label class="option"><input type="checkbox" name="marked" value="1" {mark}>Marcar para revisão</label>')
    submit_label = "Salvar resposta" if index == len(ids) - 1 else "Salvar e avançar"
    jump_buttons = []
    for number, key in enumerate(ids):
        status = "Respondida" if answers.get(key, -1) >= 0 else "Em branco"
        if key in marked:
            status += " · Marcada para revisão"
        current = 'aria-current="step"' if number == index else ""
        jump_buttons.append(f'<button class="quiet" name="jump" value="{number}" {current}'
                            f' aria-label="Questão {number + 1} · {status}">{number + 1}<small>{status}</small></button>')
    navigation = (f'<form class="question-map" method="post" action="/responder">'
                  f'<input type="hidden" name="csrf" value="{e(csrf)}">{mock_fields}{"".join(jump_buttons)}</form>')
    blanks = len(ids) - sum(answers.get(key, -1) >= 0 for key in ids)
    finish = (f'<details><summary>Revisar e entregar</summary><p>{blanks} em branco · {len(marked)} marcadas.</p>'
              f'{form("/entregar-simulado-bnb", csrf, mock_fields, "Entregar prova", "quiet")}</details>')
    return (f'<section class="card">{form("/responder", csrf, fields, submit_label)}</section>'
            f'<section class="card"><h2>Mapa de questões</h2><p>Salve a resposta antes de usar o mapa.</p>{navigation}</section>'
            f'<section class="card">{finish}</section>')


def materials(state, csrf):
    title = "Fundamentos de Administração" if state["exam"] == "administrativa" else "SFN e política monetária"
    source = "" if state["exam"] == "administrativa" else '<p><a href="https://www.bcb.gov.br/estabilidadefinanceira/sfn">Fonte de consulta do Banco Central</a></p>'
    cards = "".join(f'<section class="card"><h2>{e(title)}</h2><p>{e(body)}</p>'
                    f'{form("/cartao", csrf, f"""<input type="hidden" name="material" value="{i}">""", "Criar flashcard", "quiet")}</section>'
                    for i, (title, body) in enumerate(material_for(state["exam"])))
    return f'<h1>Apostila · {e(title)}</h1><p class="muted">Resumo autoral · versão 1</p>' + source + cards


def cards_page(state, csrf, card_id=None):
    fields = ('<label>Frente<textarea name="front" maxlength="400" required></textarea></label>'
              '<label>Verso<textarea name="back" maxlength="1200" required></textarea></label>')
    due = due_cards(state)
    html = f'<h1>Revisar</h1><p class="muted">{len(due)} disponíveis · {len(state["cards"])} cartões no total</p>'
    if due:
        key = due[0]
        card = state["cards"][key]
        if card_id == key:
            ratings = "".join(f'<option value="{rating}">{label}</option>' for rating, label in
                              (("again", "Errei"), ("hard", "Difícil"), ("good", "Bom"), ("easy", "Fácil")))
            body = f'<p>{e(card["back"])}</p>' + form("/avaliar", csrf, f'<input type="hidden" name="card" value="{key}"><label>Dificuldade<select name="rating">{ratings}</select></label>', "Agendar próxima revisão")
        else:
            body = link(f"/revisar/{key}", "Revelar verso")
        html += f'<section class="card"><h2>{e(card["front"])}</h2>{body}</section>'
    else:
        html += '<section class="card"><h2>Fila em dia</h2><p>Crie cartões ou volte quando chegar a próxima revisão.</p></section>'
    return html + f'<section class="card"><h2>Novo flashcard</h2>{form("/cartao", csrf, fields, "Salvar flashcard")}</section>'


def errors_page(state, csrf):
    entries = sorted(state["errors"].items(), key=lambda item: (item[1]["high"], item[1]["count"]), reverse=True)
    html = '<h1>Caderno de erros</h1>'
    if not entries:
        return html + '<p>Os erros das suas atividades aparecerão aqui.</p>'
    for topic, entry in entries:
        attempt = entry["last"]
        qid = attempt["qid"]
        _, _, prompt, options, solution, explanation = QUESTIONS[qid]
        choice = "Em branco" if attempt["choice"] < 0 else options[attempt["choice"]]
        html += (f'<section class="card"><h2>{e(topic)}</h2><p>{entry["count"]} erro(s)'
                 f'{" · Prioridade alta" if entry["high"] else ""}</p><p>{e(prompt)}</p>'
                 f'<p>Sua resposta: {e(choice)} · {e(CONFIDENCE[attempt["confidence"]])}</p>'
                 f'<p>Resposta correta: {e(options[solution])}. {e(explanation)}</p>'
                 f'{form("/cartao", csrf, f"""<input type="hidden" name="error" value="{qid}">""", "Criar cartão de revisão", "quiet")}</section>')
    return html


def course_page(state):
    completed = set(state.get("lessons", []))
    subjects = EXAMS[EXAM]["subjects"]
    practiced = {}
    for attempt in state["attempts"]:
        if attempt["mode"] in PRACTICE_SETS:
            practiced.setdefault(attempt["mode"], []).append(attempt["correct"])

    def practice_status(slug):
        mode = PRACTICE_PREFIX + slug
        answers = practiced.get(mode)
        if not answers:
            return ""
        correct = sum(answers)
        suffix = " · Revisar erros" if correct < len(answers) else ""
        return f" · {correct}/{len(PRACTICE_SETS[mode])} acertos{suffix}"

    blocks = []
    for subject in ("bancos", "matematica", "portugues"):
        rows = "".join(
            f'<li><a href="/curso/{slug}">{e(unit.title)}</a> '
            f'<small>· {"Concluída" if slug in completed else "Anexo IV " + e(unit.item)}'
            f'{practice_status(slug)}</small></li>'
            for slug, unit in LESSONS.items() if unit.subject == subject
        )
        blocks.append(f'<section class="card"><h2>{e(subjects[subject][0])}</h2><ol>{rows}</ol></section>')
    return (f'<h1>Curso BNB</h1><p class="muted">Analista Bancário 1 · Edital de 2024 · '
            f'{len(completed)} de {len(LESSONS)} aulas concluídas</p>' + "".join(blocks))


def lesson_page(state, csrf, slug):
    unit = LESSONS[slug]
    subject = EXAMS[EXAM]["subjects"][unit.subject][0]
    fields = f'<input type="hidden" name="lesson" value="{slug}">'
    references = "".join(f'<li><a href="{e(url)}">{e(title)}</a></li>' for title, url in REFERENCES.get(slug, ()))
    if references:
        references = f'<section class="card"><h2>Fontes para leitura</h2><ul>{references}</ul></section>'
    position = STUDY_ORDER.index(slug) + 1
    following = (link("/curso/" + STUDY_ORDER[position], "Próxima aula")
                 if position < len(STUDY_ORDER) else link("/simulados", "Ver simulados"))
    depth, _ = PRACTICE[slug]
    mode = PRACTICE_PREFIX + slug
    total = len(PRACTICE_SETS[mode])
    practice_label = "Fazer exercício comentado" if total == 1 else f"Resolver {total} questões comentadas"
    if state["runs"].get(mode, {}).get("done"):
        practice_label = "Ver resultado da prática"
    practice = link("/estudar/" + mode, practice_label)
    completed = slug in state.get("lessons", [])
    status = '<p role="status">Aula concluída</p>' if completed else form("/concluir-aula", csrf, fields, "Marcar aula como concluída")
    return (
        f'<p class="kicker">{e(subject)} · Anexo IV {e(unit.item)}</p><h1>{e(unit.title)}</h1>'
        f'<section class="card"><h2>Teoria</h2><p>{e(unit.theory)}</p><p>{e(unit.example)}</p></section>'
        f'<section class="card"><h2>Teste sua memória</h2><p>{e(unit.front)}</p>'
        f'<details><summary>Ver resposta comentada</summary><p>{e(unit.back)}</p></details>'
        f'{form("/cartao", csrf, fields, "Salvar flashcard", "quiet")}</section>'
        f'<section class="card"><h2>Aprofundamento</h2><p>{e(depth)}</p>{practice}</section>'
        f'{references}<section class="card">{status}{following} <a href="/curso">Todas as aulas</a></section>'
    )


def simulations(state, csrf):
    html = '<h1>Simulados</h1><section class="card"><h2>Simulado parcial</h2><p>Treino curto com correção ao final.</p>'
    html += link("/estudar/simulado", "Abrir simulado parcial") + '</section>'
    if state["exam"] == EXAM:
        for mode, mock in MOCKS.items():
            run = state["runs"].get(mode)
            if run:
                label = "Ver resultado" if run.get("done") else "Retomar simulado"
                button = link("/estudar/" + mode, label)
            else:
                field = f'<input type="hidden" name="mode" value="{mode}">'
                button = form("/iniciar-simulado-bnb", csrf, field, "Iniciar prova")
            duration = "4 horas · 100 pontos" if mock.full else f"{mock.seconds // 60} minutos"
            html += (f'<section class="card"><h2>{e(mock.title)}</h2>'
                     f'<p>{len(mock.ids)} questões autorais · {duration}</p>'
                     f'<p>O cronômetro continua durante sua ausência. O gabarito aparece após a entrega.</p>{button}</section>')
    return html


def mock_report(attempts, ids, full):
    correct_count = sum(a["correct"] for a in attempts)
    if full:
        points, total, meets_cutoff = mock_result(attempts)
        score_rows = "".join(
            f'<li>{e(EXAMS[EXAM]["subjects"][key][0])} · {points[key]}/{maximum} pontos</li>'
            for key, maximum in zip(SUBJECTS, (10, 10, 80))
        )
        status = "Atingiu os cortes do edital de 2024" if meets_cutoff else "Ficou abaixo dos cortes do edital de 2024"
        result = f'<h2>{total}/100 pontos</h2><p>{status}</p><ul>{score_rows}</ul>'
    else:
        result = f'<h2>{correct_count}/{len(ids)} acertos</h2><p>Resultado do treino temático.</p>'
    by_question = {a["qid"]: a for a in attempts}
    topics = {}
    for qid in ids:
        topic = QUESTIONS[qid][1]
        correct, count = topics.get(topic, (0, 0))
        topics[topic] = (correct + bool(by_question.get(qid, {}).get("correct")), count + 1)
    topic_rows = "".join(f'<li>{e(topic)} · {correct}/{count} acertos</li>'
                         for topic, (correct, count) in topics.items())
    review = []
    for qid in ids:
        _, _, prompt, options, correct, explanation = QUESTIONS[qid]
        selected = by_question.get(qid, {}).get("choice", -1)
        choice = options[selected] if selected >= 0 else "Em branco"
        review.append(f'<li><details><summary>{e(prompt)}</summary><p>Sua resposta · {e(choice)}</p>'
                      f'<p>Gabarito · {e(options[correct])}</p><p>{e(explanation)}</p></details></li>')
    return (f'<h1>Resultado do simulado</h1><section class="card">{result}</section>'
            f'<section class="card"><h2>Desempenho por assunto</h2><ul>{topic_rows}</ul></section>'
            f'<section class="card"><h2>Gabarito comentado</h2><ol>{"".join(review)}</ol></section>'
            + link("/simulados", "Voltar aos simulados"))


def performance_page(state):
    subjects, priorities, history = performance(state)
    names = EXAMS[state["exam"]]["subjects"]
    header = '<h1>Desempenho</h1><p class="muted">Resultados da preparação ativa.</p>'
    if not subjects:
        return header + '<section class="card"><p>Conclua uma atividade para ver seus primeiros resultados.</p>' + link("/", "Ir para meus estudos") + '</section>'

    rows = []
    for key, (name, *_) in names.items():
        correct, total = subjects.get(key, (0, 0))
        if total:
            value = f'{correct}/{total} acertos · {correct / total:.0%}'
            meter = f'<progress aria-label="{e(name)}" value="{correct}" max="{total}"></progress>'
        else:
            value, meter = "Sem respostas avaliadas", ""
        rows.append(f'<li><strong>{e(name)}</strong><p>{value}</p>{meter}</li>')

    lessons = {lesson.title: slug for slug, lesson in LESSONS.items()} if state["exam"] == EXAM else {}
    review = []
    for (subject, topic), correct, total in priorities[:8]:
        slug = lessons.get(topic)
        label = f'<a href="/curso/{slug}">{e(topic)}</a>' if slug else e(topic)
        review.append(f'<li>{label}<p>{e(names[subject][0])} · {total - correct} a revisar em {total} questões</p></li>')
    review_list = f'<ol>{"".join(review)}</ol>' if review else '<p>Os assuntos com erros ou omissões aparecem aqui.</p>'

    exams = []
    for result in history:
        mode = result["mode"]
        title = e(activity_title(mode))
        score_label = f'{result["correct"]}/{result["count"]} acertos'
        if result["score"] is not None:
            score_label += f' · {result["score"]}/100 pontos'
            score_label += ' · Atingiu os cortes' if result["cutoff"] else ' · Abaixo dos cortes'
        exams.append(f'<li><a href="/estudar/{mode}">{title}</a><p>{score_label}</p></li>')
    full = [result for result in history if result["score"] is not None]
    change = ""
    if len(full) >= 2:
        delta = full[0]["score"] - full[1]["score"]
        change = f'<p><strong>{delta:+d} pontos</strong> entre as duas últimas provas completas.</p>'
    history_list = f'<ul>{"".join(exams)}</ul>' if exams else '<p>Os simulados cronometrados aparecem aqui após a entrega.</p>'

    return (header + f'<section class="card"><h2>Acertos por disciplina</h2>'
            f'<p>Inclui exercícios respondidos e questões em branco nas provas cronometradas entregues.</p>'
            f'<ul>{"".join(rows)}</ul></section>'
            f'<section class="card"><h2>Prioridades de revisão</h2>{review_list}'
            f'<a href="/erros">Abrir caderno de erros</a></section>'
            f'<section class="card"><h2>Histórico de simulados</h2>{change}{history_list}</section>')
