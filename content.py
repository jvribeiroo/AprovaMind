"""Conteúdo versionado do piloto. Questões autorais independentes da banca."""

SOURCE = "https://bnb.gov.br/documents/45807/5758094/Edital%2Bn%C2%BA%2B1%2B-%2BAbertura%2Bde%2Bconcurso%2Bp%C3%BAblico%2B2024.pdf/e7c60060-0998-fce8-b122-d916e0b7085b"
EXAMS = {
    "bnb-2024": {
        "title": "Banco do Nordeste",
        "role": "Analista Bancário 1",
        "year": 2024,
        "subjects": {
            "bancos": ("Conhecimentos Bancários", 40, 2, [
                "Sistema Financeiro Nacional", "Crédito bancário", "Produtos bancários",
                "Mercados financeiros", "Transformação digital", "LGPD", "Conhecimentos sobre o BNB",
            ]),
            "matematica": ("Matemática/Raciocínio Lógico e Quantitativo", 10, 1, [
                "Conjuntos", "Proporcionalidade", "Lógica", "Contagem e probabilidade", "Matemática financeira",
            ]),
            "portugues": ("Língua Portuguesa", 10, 1, [
                "Compreensão de textos", "Ortografia", "Pontuação", "Concordância", "Regência e crase",
            ]),
        },
    },
}

# IDs estáveis para preservar tentativas. Alterações de gabarito exigem um novo ID.
QUESTIONS = {
    "d1": ("bancos", "Sistema Financeiro Nacional", "Qual órgão estabelece as diretrizes gerais das políticas monetária e de crédito?",
           ("Banco do Nordeste", "Conselho Monetário Nacional", "Banco Central do Brasil"), 1,
           "O CMN estabelece diretrizes. O BCB executa a política monetária e o BNB atua como instituição financeira."),
    "d2": ("matematica", "Matemática financeira", "R$ 800 aplicados a juros simples de 2% ao mês por 3 meses geram quanto de juros?",
           ("R$ 16", "R$ 48", "R$ 848"), 1, "Multiplique capital, taxa e tempo. R$ 16 corresponde a um mês e R$ 848 é o montante."),
    "d3": ("portugues", "Compreensão de textos", "Em «Embora estivesse cansada, Ana revisou o conteúdo», que relação a oração inicial estabelece?",
           ("Concessão", "Causa", "Finalidade"), 0, "A oração apresenta um obstáculo que não impede a ação. Causa explicaria a ação e finalidade indicaria seu objetivo."),
    "m1": ("bancos", "Sistema Financeiro Nacional", "Qual instituição executa a política monetária no Brasil?",
           ("Banco Central do Brasil", "Comissão de Valores Mobiliários", "Banco do Nordeste"), 0, "O BCB executa a política monetária. A CVM atua no mercado de valores mobiliários e o BNB é um banco de desenvolvimento regional."),
    "m2": ("bancos", "Política monetária", "Em uma operação de mercado aberto, qual ação tende a retirar liquidez do sistema bancário?",
           ("Comprar títulos", "Vender títulos", "Reduzir o compulsório"), 1, "Quando vende títulos, o BCB recebe recursos. Uma compra injeta liquidez e a redução do compulsório libera recursos."),
    "m3": ("bancos", "Política monetária", "Sob condições usuais, qual efeito se espera de uma alta da taxa básica de juros sobre a demanda?",
           ("Estímulo imediato ao consumo", "Efeito sempre nulo", "Menor estímulo ao consumo e ao investimento"), 2, "Juros mais altos tendem a encarecer o crédito e reduzir o estímulo à demanda. A intensidade e o prazo variam."),
    "m4": ("matematica", "Matemática financeira", "Qual é o montante de R$ 1.000 a 10% ao período, após dois períodos de juros compostos?",
           ("R$ 1.210", "R$ 1.200", "R$ 1.100"), 0, "Multiplique R$ 1.000 por 1,10 duas vezes. R$ 1.200 usa juros simples e R$ 1.100 cobre um período."),
    "m5": ("portugues", "Concordância", "Qual frase usa corretamente o verbo haver com sentido de existir?",
           ("Houveram dúvidas.", "Havia dúvidas.", "Haviam dúvidas."), 1, "Nesse sentido, haver é impessoal e fica no singular."),
    "s1": ("bancos", "Política monetária", "Um banco central compra títulos das instituições financeiras. Qual é o efeito direto usual sobre a liquidez?",
           ("Aumenta", "Diminui", "Some integralmente"), 0, "A compra transfere recursos aos vendedores e tende a elevar a liquidez."),
    "s2": ("bancos", "Sistema Financeiro Nacional", "Uma nova diretriz geral de crédito é estabelecida por qual órgão?",
           ("Copom", "BNB", "CMN"), 2, "Cabe ao CMN estabelecer diretrizes gerais. O Copom decide a meta da Selic e o BNB realiza operações financeiras."),
    "s3": ("bancos", "Política monetária", "Se o recolhimento compulsório sobe, o banco tende a ter, mantidas as demais condições, qual efeito?",
           ("Mais recursos livres", "Menos recursos livres", "O mesmo saldo livre por definição"), 1, "Uma parcela maior dos recursos fica sujeita ao recolhimento, reduzindo a disponibilidade livre."),
    "s4": ("bancos", "Sistema Financeiro Nacional", "Em uma comparação entre CMN e BCB, qual descrição atribui corretamente uma função ao BCB?",
           ("Supervisiona instituições financeiras sob sua competência", "Concede crédito comercial a varejo", "Substitui o CMN na definição de diretrizes gerais"), 0, "A supervisão das instituições sob sua competência é função do BCB."),
    "s5": ("matematica", "Proporcionalidade", "Um valor sobe 20% e depois cai 20%. Qual é a variação acumulada?",
           ("0%", "+4%", "−4%"), 2, "Os fatores são 1,20 e 0,80. O produto 0,96 representa uma queda de 4%."),
    "s6": ("portugues", "Compreensão de textos", "Em «Ela estudou muito, portanto estava preparada», que relação o conectivo indica?",
           ("Oposição", "Conclusão", "Concessão"), 1, "Portanto introduz uma conclusão. Oposição e concessão introduziriam ideias de contraste."),
}

MATERIAL = (
    ("Quem faz o quê no SFN", "O Conselho Monetário Nacional estabelece diretrizes gerais. O Banco Central executa a política monetária e supervisiona instituições sob sua competência. O Banco do Nordeste é uma instituição financeira de desenvolvimento regional."),
    ("Operações de mercado aberto", "Imagine que um banco venda um título ao Banco Central. O pagamento aumenta a liquidez do banco vendedor. No sentido inverso, quando o Banco Central vende o título, recebe recursos e tende a retirar liquidez."),
    ("Selic e compulsório", "Juros mais altos tendem a moderar a demanda ao encarecer o crédito. Um compulsório maior restringe a parcela de recursos disponíveis para usos livres. Os efeitos finais sobre a inflação dependem do contexto."),
)
CONFIDENCE = ("Tenho certeza", "Estou em dúvida", "Chutei", "Não sei responder")
