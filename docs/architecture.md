# Arquitetura inicial

| Arquivo | Responsabilidade |
|---|---|
| app.py | Rotas HTTP, autenticação, formulários e comandos de estudo |
| views.py e style.css | Templates HTML com escape e interface responsiva |
| content.py | Catálogo do piloto e conteúdo autoral com IDs estáveis |
| engine.py | Plano, recomendações, tentativas, pontuação e revisão |
| storage.py | Esquema SQLite v1, contas, sessões e transações |

O servidor escuta na interface local. As requisições autenticadas resolvem o usuário pelo hash do token de sessão. As senhas usam scrypt com salt. Os formulários usam token CSRF. Alterações de progresso usam transações de escrita para evitar perda de concorrência. Cada resposta é vinculada à questão ativa. Reenvios de formulários de resposta não duplicam tentativas.

## Dados

A tabela `accounts` contém identificação, hash da senha e estado pedagógico em JSON. A tabela `sessions` possui vínculo com a conta, hash do token, expiração e token CSRF. O estado pedagógico contém preferências, sessões de atividades, tentativas, cartões e erros. A aplicação separa dados pelo vínculo entre a sessão e a conta. A versão inicial do esquema é criada automaticamente.

A evolução para um SaaS hospedado exige normalizar o estado pedagógico, migrar dados com testes e validar PostgreSQL, políticas por usuário e papéis editoriais. Autenticação por e-mail verificado, recuperação de conta, HTTPS, rate limiting e operação de dados pessoais pertencem à etapa de hospedagem.

## Regras pedagógicas

O ciclo usa os pontos do edital como pesos iniciais. Um erro na questão diagnóstica aumenta em 40% o peso relativo da disciplina. A missão começa pelas disciplinas sinalizadas. Esses parâmetros são heurísticas do piloto e não estimam domínio consolidado.

O simulado usa o peso por questão de cada disciplina. Seu resultado descreve o treino parcial, sem aplicar cortes oficiais de eliminação. Revisões usam degraus de 1, 3, 7, 15, 30 e 60 dias e reapresentação em 10 minutos após erro. Trata-se de um agendamento heurístico.

## Fontes e conteúdo

A referência é o edital do BNB de 26/01/2024. A estrutura de pontuação segue o item 7.1 e a seleção de tópicos veio do Anexo IV. A classificação de LGPD está dentro de Conhecimentos Bancários, no tópico de atualidades do mercado financeiro. O material de SFN aponta para a página oficial do Banco Central. O piloto não importa questões de prova.
