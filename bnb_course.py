"""Curso autoral e banco exclusivo do simulado completo do BNB."""
from dataclasses import dataclass
from pathlib import Path

EXAM = "bnb-2024"
MOCK = "simulado-bnb"
SECONDS = 4 * 60 * 60
SUBJECTS = ("portugues", "matematica", "bancos")
DATA = Path(__file__).with_name("data")

REFERENCES = {
    "b1": (("Banco Central · SFN", "https://www.bcb.gov.br/estabilidadefinanceira/sfn"),),
    "b6": (("Banco do Nordeste · FNE", "https://www.bnb.gov.br/fne"),
           ("Banco do Nordeste · Crediamigo", "https://www.bnb.gov.br/crediamigo"),
           ("Banco do Nordeste · Agroamigo", "https://www.bnb.gov.br/agroamigo")),
    "b7": (("BNB · Código de Conduta e base institucional", "https://www.bnb.gov.br/acesso-a-informacao/institucional"),
           ("BNB · Política de integridade", "https://www.bnb.gov.br/institucional/politica-de-integridade-e-etica")),
    "b8": (("Banco Central · Pix", "https://www.bcb.gov.br/estabilidadefinanceira/pix"),),
    "b3-funding": (("BNDES · Fontes de recursos", "https://ri.bndes.gov.br/informacoes-financeiras/fontes-de-recursos/"),),
    "b4-investimentos": (
        ("Banco Central · Diferenças entre CDB e RDB", "https://www.bcb.gov.br/meubc/faqs/p/qual-a-principal-diferenca-entre-cdb-e-rdb"),
        ("Portal do Investidor · Fundos de investimento", "https://www.gov.br/investidor/pt-br/investir/tipos-de-investimentos/fundos-de-investimentos"),
    ),
    "b4-contas": (("Banco Central · Cheques e CCF", "https://www.bcb.gov.br/meubc/faqs/s/cheques"),),
    "b4-protecao": (
        ("Susep · Capitalização", "https://www.gov.br/susep/pt-br/assuntos/meu-futuro-seguro/seguros-previdencia-e-capitalizacao/capitalizacao/duvidas-frequentes"),
        ("Susep · PGBL e VGBL", "https://www.gov.br/susep/pt-br/acesso-a-informacao/perguntas-frequentes/pasta-das-perguntas-frequentes/perguntas-mais-frequentes-sobre-planos-por-sobrevivencia-pgbl-e-vgbl"),
    ),
    "b4-spb": (
        ("Banco Central · Infraestruturas do mercado financeiro", "https://www.bcb.gov.br/estabilidadefinanceira/infraestruturamercado"),
        ("Banco Central · SPI", "https://www.bcb.gov.br/estabilidadefinanceira/sistemapagamentosinstantaneos"),
    ),
    "b5-instrumentos": (("Lei 10.931/2004 · Cédula de Crédito Bancário", "https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/l10.931.htm"),),
    "b9": (
        ("Lei 13.709/2018 · LGPD", "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm"),
        ("Lei 12.846/2013", "https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm"),
        ("Decreto 11.129/2022", "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/decreto/d11129.htm"),
        ("Resolução CMN 4.893/2021", "https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=4893&tipo=Resolu%C3%A7%C3%A3o+CMN"),
    ),
}


@dataclass(frozen=True)
class Lesson:
    subject: str
    item: str
    title: str
    theory: str
    example: str
    front: str
    back: str


def lines(filename):
    return (line for line in (DATA / filename).read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#"))


def load_lessons():
    rows = iter(lines("bnb-aulas.txt"))
    for row in rows:
        slug, subject, item, title = row.split("|")
        theory = next(rows)
        example = next(rows)
        front, back = next(rows).split("|")
        yield slug, Lesson(subject, item, title, theory, example, front, back)


# Os aprofundamentos ficam imediatamente após a aula-base, com IDs estáveis.
LESSONS = dict(sorted(load_lessons(), key=lambda entry: entry[0].split("-", 1)[0]))
STUDY_ORDER = tuple(slug for subject in ("bancos", "matematica", "portugues") for slug, unit in LESSONS.items() if unit.subject == subject)


def load_questions(filename, prefix, positions=None):
    # Posições fixas para que as tentativas salvas continuem fazendo sentido.
    if positions is None:
        positions = (1, 3, 0, 2, 4, 1, 0, 4, 2, 3, 2, 0, 4, 3, 1)
    for index, row in enumerate(lines(filename)):
        slug, lesson, prompt, correct, *tail = row.split("|")
        *options, explanation = tail
        position = positions[index % len(positions)]
        options.insert(position, correct)
        unit = LESSONS[lesson]
        yield prefix + slug, (unit.subject, unit.title, prompt, tuple(options), position, explanation)


@dataclass(frozen=True)
class Mock:
    title: str
    seconds: int
    ids: tuple[str, ...]
    full: bool = False


QUESTIONS = dict(load_questions("bnb-questoes.txt", "bnb-"))
MOCK_IDS = tuple(QUESTIONS)
MOCKS = {MOCK: Mock("Simulado completo BNB · Prova 1", SECONDS, MOCK_IDS, full=True)}
PROVA_2 = "simulado-bnb-2"
MOCK_CREDIT = "simulado-bnb-credito"
MOCK_DIGITAL = "simulado-bnb-digital"

second = dict(load_questions("bnb-prova-2.txt", "bnb2-", (
    3, 0, 4, 4, 1, 2, 0, 2, 3, 1, 3, 1, 4, 0, 2,
    2, 1, 3, 4, 0, 0, 3, 2, 1, 4, 2, 3, 1, 4, 0,
    4, 1, 2, 0, 3, 0, 2, 4, 3, 1, 1, 4, 2, 0, 3,
    3, 2, 4, 0, 1, 4, 2, 0, 3, 1, 1, 4, 0, 2, 3,
)))
thematic = dict(load_questions("bnb-simulados-tematicos.txt", "bnbt-", (
    4, 1, 3, 0, 2, 1, 4, 2, 0, 3, 2, 0, 4, 3, 1, 3, 2, 1, 0, 4,
)))
QUESTIONS.update(second)
QUESTIONS.update(thematic)
MOCKS.update({
    PROVA_2: Mock("Simulado completo BNB · Prova 2", SECONDS, tuple(second), full=True),
    MOCK_CREDIT: Mock("Temático · Crédito e atuação do BNB", 35 * 60,
                      tuple(key for key in thematic if key.startswith("bnbt-c"))),
    MOCK_DIGITAL: Mock("Temático · Bancos digitais, LGPD e integridade", 35 * 60,
                       tuple(key for key in thematic if key.startswith("bnbt-d"))),
})

PRACTICE_PREFIX = "pratica-"


def load_practice():
    for index, row in enumerate(lines("bnb-pratica.txt")):
        slug, depth, prompt, correct, *tail = row.split("|")
        *options, explanation = tail
        position = (index * 3 + 2) % 5
        options.insert(position, correct)
        lesson = LESSONS[slug]
        question = (lesson.subject, lesson.title, prompt, tuple(options), position, explanation)
        yield slug, (depth, question)


PRACTICE = dict(load_practice())
PRACTICE_QUESTIONS = {PRACTICE_PREFIX + slug: question for slug, (_, question) in PRACTICE.items()}

APPLIED_QUESTIONS = dict(load_questions("bnb-exercicios-aplicados.txt", "aplicada-", (
    4, 1, 3, 0, 2, 4, 1, 2, 0, 3, 2, 1, 0, 4, 3, 1, 0, 3, 4, 2,
)))
PRACTICE_SETS = {mode: [mode] for mode in PRACTICE_QUESTIONS}
for question_id in APPLIED_QUESTIONS:
    lesson_slug = question_id.removeprefix("aplicada-").rsplit("-", 1)[0]
    PRACTICE_SETS[PRACTICE_PREFIX + lesson_slug].append(question_id)
