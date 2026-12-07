"""Templates HTML com escape explícito de conteúdo dinâmico."""
from html import escape

from content import CONFIDENCE, EXAMS, QUESTIONS, SOURCE, material_for
from engine import TITLES, due_cards, plan, recommendation, score


def e(value):
    return escape(str(value), quote=True)


def form(path, csrf, content, label, style="primary"):
    return (f'<form method="post" action="{path}"><input type="hidden" name="csrf" value="{e(csrf)}">'
            f'{content}<button class="{style}">{e(label)}</button></form>')


def link(path, label):
    return f'<a class="primary action" href="{path}">{e(label)} <span aria-hidden="true">→</span></a>'


def document(title, html, account=None, path="/"):
    links = (("/", "Início"), ("/plano", "Meu plano"), ("/edital", "Edital"), ("/materiais", "Apostila"),
             ("/revisar", "Revisar"), ("/erros", "Caderno de erros"), ("/estudar/simulado", "Simulado"))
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
    attempts = [a for a in state["attempts"] if a["mode"] != "simulado"]
    accuracy = f'{sum(a["correct"] for a in attempts) / len(attempts):.0%}' if attempts else "—"
    secure = sum(a["correct"] and a["confidence"] == 0 for a in attempts)
    metrics = ((len(attempts), "Respostas em diagnóstico e missão"), (accuracy, "Taxa de acertos"),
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
        weight = f" · {count} questões · {count * points} pontos" if "year" in exam else ""
        topics.append(f'<details class="card"><summary>{e(subject)}{weight}</summary><ul>{rows}</ul></details>')
    if "year" not in exam:
        return f'<h1>Conteúdo da trilha</h1><p class="muted">{e(exam["title"])} · Programa introdutório geral</p>' + "".join(topics)
    return (f'<h1>Edital verticalizado</h1><p class="muted">{e(exam["title"])} · {e(exam["role"])} · Referência histórica de {exam["year"]}</p>'
            '<p>Seleção de tópicos do Anexo IV para o piloto. Em 2024, a prova exigiu pelo menos 50% no total, nos básicos e nos específicos, sem zerar nenhuma disciplina.</p>'
            f'<p><a href="{SOURCE}">Consultar edital oficial do BNB</a></p>' + "".join(topics))


def question_page(state, mode, csrf):
    run = state["runs"][mode]
    index, ids = run["index"], run["ids"]
    prefix = f'<p class="kicker">{TITLES[mode]}</p>'
    reference = "do edital histórico" if state["exam"] == "bnb-2024" else "da trilha geral"
    if run.get("done"):
        attempts = [a for a in state["attempts"] if a["mode"] == mode]
        points, maximum = score(attempts, state["exam"])
        rows = "".join(f'<li><b>{e(QUESTIONS[a["qid"]][2])}</b><p>{"Acertou" if a["correct"] else "Errou"}. {e(QUESTIONS[a["qid"]][5])}</p></li>' for a in attempts)
        return prefix + (f'<h1>Atividade concluída</h1><section class="card"><h2>{sum(a["correct"] for a in attempts)}/{len(attempts)} acertos</h2>'
                         f'<p>{points}/{maximum} pontos ponderados conforme os pesos {reference}.</p><ol>{rows}</ol></section>{link("/", "Voltar ao início")}')
    qid = ids[index]
    _, topic, question, options, solution, explanation = QUESTIONS[qid]
    common = f'<input type="hidden" name="qid" value="{qid}"><input type="hidden" name="mode" value="{mode}"><input type="hidden" name="exam" value="{state["exam"]}">'
    header = prefix + (f'<p class="muted">Questão {index + 1} de {len(ids)} · {e(topic)} · Autoral</p>'
                       f'<progress aria-label="Progresso da atividade" value="{index}" max="{len(ids)}"></progress><h1>{e(question)}</h1>')
    if run.get("feedback"):
        attempt = next(a for a in state["attempts"] if a["qid"] == qid and a["mode"] == mode)
        return header + (f'<section class="card"><h2>{"Resposta correta" if attempt["correct"] else "Vamos revisar este ponto"}</h2>'
                         f'<p><strong>Gabarito</strong> {e(options[solution])}</p><p>{e(explanation)}</p>'
                         f'{form("/avancar", csrf, common, "Continuar")}</section>')
    choices = "".join(f'<label class="option"><input type="radio" name="choice" value="{i}" required>{e(option)}</label>'
                      for i, option in enumerate((*options, "Em branco")))
    confidence = "".join(f'<option value="{i}">{e(value)}</option>' for i, value in enumerate(CONFIDENCE))
    fields = (f'{common}<fieldset><legend>Escolha sua resposta</legend>{choices}</fieldset>'
              f'<label>Grau de confiança<select name="confidence" required><option value="">Selecione</option>{confidence}</select></label>')
    return header + f'<section class="card">{form("/responder", csrf, fields, "Salvar resposta" if mode == "simulado" else "Confirmar resposta")}</section>'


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
