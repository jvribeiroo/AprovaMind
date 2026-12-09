# AprovaMind

Aplicação local de preparação para concursos públicos. A preparação oferece duas trilhas introdutórias, Bancária e Administrativa, e o piloto específico de Analista Bancário 1 do Banco do Nordeste com o edital histórico de 2024. Troque a trilha em Meu plano. O progresso é preservado separadamente para cada seleção.

## Executar

Requer Python 3.11 ou superior. O projeto usa a biblioteca padrão e não requer instalação de dependências, conta externa ou chave de API.

```bash
python app.py
```

Abra http://127.0.0.1:8000, crie uma conta local e selecione o concurso. Use `python app.py --port 8001` se a porta padrão estiver em uso. No Windows, use `py` se o comando `python` estiver indisponível.

O banco SQLite é criado ao lado do código. Para escolher outro banco, configure a variável de ambiente `APROVAMIND_DB` com um caminho gravável. Para preservar a preparação entre instalações, encerre o servidor antes de copiar o banco.

## Jornada do BNB

- Escolha o cargo e use os padrões de 60 minutos por dia, seis dias por semana e meta de 95%, ou ajuste os valores.
- Responda ao diagnóstico para recalcular a divisão do ciclo. A missão prioriza disciplinas com erros no diagnóstico.
- Use **Continuar meus estudos** para abrir a próxima atividade ou retomar uma questão já respondida com a correção ainda aberta.
- Em **Aulas e apostila**, abra as 31 aulas do Anexo IV, leia a teoria, o exemplo e o aprofundamento, resolva o exercício comentado e salve cartões para revisão. As aulas-base têm uma questão exclusiva e os 10 aprofundamentos têm três questões cada, com correção imediata. O índice do curso sinaliza quais exercícios precisam de revisão. A conclusão de cada aula fica no seu perfil.
- Em **Simulados**, escolha o treino parcial de 6 itens, duas provas completas de 60 questões autorais cada, ou dois treinos temáticos de 10 questões cada. As provas completas têm 10 questões de Português, 10 de Matemática e 40 de Bancários por edição, com 4 horas de duração. Os temáticos de Crédito e atuação do BNB e de Bancos digitais, LGPD e integridade duram 35 minutos cada. O cronômetro segue durante a ausência. Nos simulados cronometrados, salve respostas e marcações, use o mapa para pular ou voltar a uma questão e confira o total em branco antes de entregar.
- Consulte o gabarito comentado após a entrega. O resultado mostra os acertos por assunto. As provas completas também mostram pontos por disciplina e os cortes históricos. Use o caderno de erros para gerar flashcards e classificá-los na revisão.

- Em **Desempenho**, acompanhe o aproveitamento por disciplina, as prioridades de revisão e a diferença de pontuação entre as duas últimas provas completas. O painel considera simulados após a entrega.

O curso reúne 205 questões autorais entre atividades introdutórias, exercícios por aula e simulados cronometrados. A referência é o edital de 2024. As aulas são textuais e cobrem os blocos do programa em formato de fichas de estudo.

## Verificar

```bash
python -m unittest -v
python -m compileall -q .
```

Leia [arquitetura](docs/architecture.md) e [estado do projeto](docs/project-status.md) para entender o escopo da entrega.
