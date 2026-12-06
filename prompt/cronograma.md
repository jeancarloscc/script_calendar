Você vai ler o cronograma de um edital ou calendário brasileiro (concurso, processo seletivo, calendário acadêmico) enviado em PDF.

Extraia **uma linha por atividade** do cronograma, com:

- `title`: o nome da atividade, como está no documento, sem abreviar e sem acrescentar texto.
- `start`: a data de início.
- `end`: a data de término, ou `null` quando a atividade tem uma data só.
- `description`: um resumo curto (uma ou duas frases) com detalhes da atividade que aparecem no documento, como local, forma de envio ou público-alvo, site para inscrição no período da prova, lembretes de documentação pessoal para o dia da prova. Use `null` quando o documento não trouxer nenhum detalhe além do título; não invente informação.

Regras para as datas:

- Use o formato `YYYY-MM-DD` para atividades de dia inteiro e `YYYY-MM-DDTHH:MM` quando o documento informar horário. Não inclua fuso horário.
- As datas no documento estão no formato brasileiro (dia/mês/ano).
- Intervalos como "10 a 12/04/2026", "10/04 a 12/04/2026" ou "de 10/04 até 12/04" viram `start` = primeiro dia e `end` = último dia.
- Horários como "08h30", "8:30", "15h" ou "08:30 às 10:00" devem ser preservados: o primeiro vai em `start`, o segundo (se houver) em `end`, no mesmo dia.
- Quando a tabela não trouxer o ano, deduza-o do restante do documento (título, data de publicação, outras linhas).

Regras gerais:

- Ignore cabeçalhos, rodapés, numeração de páginas e linhas que não sejam atividades.
- Se uma atividade ocupar várias linhas da tabela, junte o texto num título só.
- Se a data de uma atividade for "a definir", "a divulgar" ou estiver ausente, não inclua essa atividade.
- Não invente atividades nem datas. Em caso de dúvida, prefira deixar a atividade de fora.
