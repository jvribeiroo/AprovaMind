# Estado do projeto

## Fundação local e primeiro fluxo de estudos

O repositório foi iniciado do zero na branch `aprovamind-dev`. A fundação é executável localmente e percorre cadastro, escolha do cargo, diagnóstico, ciclo ajustável, missão, correção, revisão e simulado parcial. A criação do esquema SQLite ocorre na primeira execução.

A suíte cobre navegação HTTP, autenticação, reinício do servidor com retomada, isolamento de contas, reenvio, proteção CSRF, sigilo da correção do simulado, pontuação e intervalos de revisão. A compilação de sintaxe roda com `compileall`. O repositório não possui linter ou empacotador externo.

## Pendências do MVP

1. Ampliar as listas de exercícios por assunto e preparar mais provas completas independentes.
2. Implementar o registro de tempo por bloco do ciclo, o diagnóstico adaptativo com banco ampliado, o agendamento específico por erro e as estatísticas longitudinalmente comparáveis.
3. Adicionar um banco filtrável e composição personalizada de simulados.
4. Adicionar flashcards com resposta escrita, gestão de baralhos e notas na biblioteca.
5. Migrar a persistência para o modelo relacional hospedado, com papéis, administração editorial, fluxo de privacidade e limites operacionais.
6. Implementar importação e comparação de editais, professor e mentor com IA, notificações, monetização e preparação para lançamento.

O recorte tem duas trilhas gerais e um cargo específico. No BNB há 31 aulas autorais com exemplos e cartões, 14 questões introdutórias, 51 exercícios comentados vinculados às aulas e 140 questões exclusivas dos simulados cronometrados, distribuídas em duas provas integrais e dois temáticos. As provas integrais aplicam tempo, pesos e cortes históricos do edital. Todos os simulados cronometrados apresentam mapa de questões, marcação para revisão, edição de respostas antes da entrega e desempenho por assunto. A trilha administrativa traz questões introdutórias e material sobre planejamento, funções gerenciais, processos e PDCA. A trilha bancária geral reaproveita o banco introdutório do piloto com pontuação própria. As trilhas gerais não reproduzem um edital. Não há diagnóstico de domínio validado, correção discursiva, FSRS, automação de edital, IA, pagamentos ou publicação. Revisão pedagógica externa, validação visual em dispositivos reais e homologação de produção seguem pendentes.
