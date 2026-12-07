# Estado do projeto

## Fundação local e primeiro fluxo de estudos

O repositório foi iniciado do zero na branch `aprovamind-dev`. A fundação é executável localmente e percorre cadastro, escolha do cargo, diagnóstico, ciclo ajustável, missão, correção, revisão e simulado parcial. A criação do esquema SQLite ocorre na primeira execução.

A suíte cobre navegação HTTP, autenticação, reinício do servidor com retomada, isolamento de contas, reenvio, proteção CSRF, sigilo da correção do simulado, pontuação e intervalos de revisão. A compilação de sintaxe roda com `compileall`. O repositório não possui linter ou empacotador externo.

## Pendências do MVP

1. Expandir o edital verticalizado e o conteúdo pedagógico para cobrir todos os assuntos do piloto, incluindo material e questões de LGPD e conteúdos específicos do BNB.
2. Implementar o registro de tempo por bloco do ciclo, o diagnóstico adaptativo com banco ampliado, o agendamento específico por erro e as estatísticas longitudinalmente comparáveis.
3. Ampliar o banco filtrável, os formatos de questão, o cronômetro, a navegação e a composição de simulados. Validar a equivalência de pontuação e eliminação somente em simulados com a estrutura completa.
4. Adicionar flashcards com resposta escrita, gestão de baralhos e notas na biblioteca.
5. Migrar a persistência para o modelo relacional hospedado, com papéis, administração editorial, fluxo de privacidade e limites operacionais.
6. Implementar importação e comparação de editais, professor e mentor com IA, notificações, monetização e preparação para lançamento.

O recorte tem duas trilhas gerais e um cargo específico. No BNB há 14 questões autorais e um resumo curto. A trilha administrativa traz questões introdutórias e material sobre planejamento, funções gerenciais, processos e PDCA. A trilha bancária geral reaproveita o banco introdutório do piloto com pontuação própria. As trilhas gerais não reproduzem um edital. Não há diagnóstico de domínio validado, correção discursiva, FSRS, automação de edital, IA, pagamentos ou publicação. A primeira rodada de testes não substitui homologação pedagógica, visual ou de produção.
