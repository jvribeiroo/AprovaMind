# AprovaMind

Aplicação local de preparação para concursos públicos. A preparação oferece duas trilhas introdutórias, Bancária e Administrativa, e o piloto específico de Analista Bancário 1 do Banco do Nordeste com o edital histórico de 2024. Troque a trilha em Meu plano. O progresso é preservado separadamente para cada seleção.

## Executar

Requer Python 3.11 ou superior. O projeto usa a biblioteca padrão e não requer instalação de dependências, conta externa ou chave de API.

```bash
python app.py
```

Abra http://127.0.0.1:8000, crie uma conta local e selecione o concurso. Use `python app.py --port 8001` se a porta padrão estiver em uso. No Windows, use `py` se o comando `python` estiver indisponível.

O banco SQLite é criado ao lado do código. Para escolher outro banco, configure a variável de ambiente `APROVAMIND_DB` com um caminho gravável. Para preservar a preparação entre instalações, encerre o servidor antes de copiar o banco.

## Jornada do piloto

- Escolha o cargo e use os padrões de 60 minutos por dia, seis dias por semana e meta de 95%, ou ajuste os valores.
- Responda ao diagnóstico para recalcular a divisão do ciclo. A missão prioriza disciplinas com erros no diagnóstico.
- Use **Continuar meus estudos** para abrir a próxima atividade ou retomar uma questão já respondida com a correção ainda aberta.
- No piloto do BNB, estude 14 questões autorais, distribuídas em diagnóstico, missão e simulado parcial. A correção do simulado aparece na conclusão.
- Consulte o caderno de erros e o resumo de SFN e política monetária. Crie cartões próprios ou a partir dos materiais e dos erros.
- Classifique cada cartão revelado para definir o próximo intervalo de revisão.

## Verificar

```bash
python -m unittest -v
python -m compileall -q .
```

Leia [arquitetura](docs/architecture.md) e [estado do projeto](docs/project-status.md) para entender o escopo da entrega.
