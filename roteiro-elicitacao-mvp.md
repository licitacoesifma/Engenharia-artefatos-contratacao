# Roteiro de Elicitação — MVP

## Engenharia de Artefatos de Contratação · versão 0.2 · 24/12/2026

Roteiro de entrevista guiada com o demandante para contratações comuns (bens e serviços comuns). É a ferramenta das fases 1 (elicitação) e 2 (análise e especificação de requisitos) do documento-base do método.

**Entradas:** DFD, previsão no PCA, contratação anterior semelhante (se houver).  
**Saídas:** ata de elicitação validada pelo demandante e rascunho do Documento de Requisitos da Contratação (DRC), prontos para alimentar o ETP.  
**Duração estimada:** 40 a 60 minutos de entrevista; blocos sem aplicação são pulados com justificativa registrada.

---

## 1. Regras de condução

1. **Uma pergunta por vez.** Não despejar o roteiro inteiro no demandante.
2. **Problema antes da solução.** Se o demandante começar pelo objeto (“preciso comprar X”), registrar a hipótese e voltar ao bloco B: qual problema X resolve?
3. **Registrar a resposta, não a interpretação.** A ata guarda o que foi dito; a interpretação vira requisito no DRC, validado depois.
4. **Não inventar.** Resposta que o demandante não sabe vira pendência com responsável e prazo — nunca chute do entrevistador ou da IA.
5. **Quantidade sem memória de cálculo é pendência**, não dado. Número redondo (“umas 100 unidades”) dispara as perguntas de aprofundamento do bloco E.
6. **Marca citada é sinal de alerta**, não especificação. Perguntar qual característica daquela marca é indispensável e registrar a característica, não a marca.
7. **Fechar com playback:** ler de volta problema, resultado esperado e requisitos essenciais, e só encerrar com a validação do demandante.

## 2. Triagem rápida (antes da entrevista)

Preencher com o DFD em mãos; se algo falhar, resolver antes de elicitar.

- [ ] Demanda prevista no PCA? Se não, há justificativa e caminho de inclusão? (Lei nº 14.133/2021, art. 18, caput; IN 58/2022, art. 7º)
- [ ] É contratação comum? Se for obra/engenharia, TIC, publicidade ou diálogo competitivo, está fora do MVP — registrar e seguir o fluxo específico.
- [ ] Incide hipótese de ETP facultado/dispensado (IN 58/2022, art. 14) ou de TR dispensado (IN 81/2022, art. 11)? Se sim, aplicar o roteiro reduzido: blocos B, C, E e K.
- [ ] Demandante identificado e com conhecimento do problema? Quem mais usa o objeto e deveria ser ouvido?
- [ ] Existe contratação anterior idêntica ou semelhante? Trazer desempenho, quantitativos executados e problemas ocorridos (IN 58/2022, art. 10, III).

## 3. Blocos de perguntas

Cada pergunta indica onde a resposta é registrada, o que ela alimenta e a **origem da pergunta**: o dispositivo normativo ou a técnica de elicitação que a gerou. As perguntas não vieram de um questionário pronto — foram elaboradas por engenharia reversa dos artefatos de saída (elementos do ETP, do TR e do DFD), com ordem e técnica de entrevista adaptadas da engenharia de requisitos. Onde a origem diz “proposta do método”, não há correspondente normativo direto. “ETP §n” refere-se às 16 seções do gerador de ETP (formato ETP Digital): 1 Informações Básicas; 2 Descrição da necessidade; 3 Área requisitante; 4 Descrição dos Requisitos da Contratação; 5 Levantamento de Mercado; 6 Descrição da solução como um todo; 7 Estimativa das Quantidades; 8 Estimativa do Valor; 9 Justificativa para o Parcelamento; 10 Contratações Correlatas/Interdependentes; 11 Alinhamento com o Planejamento; 12 Benefícios a serem alcançados; 13 Providências a serem Adotadas; 14 Possíveis Impactos Ambientais; 15 Declaração de Viabilidade; 16 Responsáveis. Seções obrigatórias: 2, 7, 8, 9 e 15.

### Bloco A — Contexto e enquadramento

| # | Pergunta | Registra em | Alimenta | Origem da pergunta |
|---|---|---|---|---|
| A1 | Qual unidade demanda e quem é o responsável pela necessidade? | Ata | ETP §1, §3, §16 | Decreto nº 10.947/2022, art. 8º, VIII (área requisitante e responsável no DFD) |
| A2 | A demanda está no PCA? Qual item? | Ata | ETP §11 | IN 58/2022, art. 7º e art. 9º, IX (alinhamento e previsão no PCA) |
| A3 | Existe data limite para a solução estar funcionando? O que acontece se atrasar? | Restrição no DRC | ETP §2; risco | Decreto nº 10.947/2022, art. 8º, V (data pretendida); técnica de elicitação: restrição de prazo |
| A4 | Já houve contratação para essa mesma necessidade? Como foi o desempenho? | Ata | ETP §2, §5; lições aprendidas | IN 58/2022, art. 10, III (contratações anteriores idênticas ou semelhantes) |

### Bloco B — Problema e necessidade

Objetivo: descrever o problema sem mencionar a solução. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, I; IN 58/2022, art. 6º e art. 9º, I.

| # | Pergunta | Aprofundar se… | Alimenta | Origem da pergunta |
|---|---|---|---|---|
| B1 | Qual problema você precisa resolver? Descreva a situação atual. | A resposta citar um objeto → “e esse objeto resolveria o quê, exatamente?” | ETP §2 | Lei nº 14.133/2021, art. 18, § 1º, I; IN 58/2022, art. 6º e art. 9º, I (problema a ser resolvido) |
| B2 | Quem é afetado pelo problema? Quantas pessoas/unidades? | Resposta vaga → pedir ordem de grandeza e fonte | ETP §2 | IN 58/2022, art. 9º, I (problema sob a perspectiva do interesse público); técnica: identificação dos afetados/stakeholders |
| B3 | Com que frequência o problema ocorre? É contínuo, sazonal, pontual? | — | ETP §2, §7 | Técnica de elicitação: caracterização do contexto; subsidia quantitativo (IN 58/2022, art. 9º, V) |
| B4 | O que acontece se nada for contratado? Qual o impacto concreto? | “Vai ficar ruim” → impacto em prazo, custo, atendimento, obrigação legal | ETP §2, §12, §15 | IN 58/2022, art. 9º, X e XIII (resultados pretendidos e posicionamento conclusivo); técnica: impacto de não fazer |
| B5 | Como a necessidade é atendida hoje? O que falta nessa forma atual? | — | ETP §2, §5 | IN 58/2022, art. 9º, III (análise das alternativas, incluída a situação atual); técnica: estado atual (as-is) |
| B6 | A necessidade é permanente ou temporária? Por quanto tempo? | — | Prazo contratual; ETP §6 | IN 81/2022, art. 9º, I, a (prazo do contrato); técnica: horizonte da necessidade |

### Bloco C — Resultado esperado e aceitação

Objetivo: definir como se saberá que a contratação deu certo. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IX (resultados pretendidos); critérios de medição e pagamento no TR (art. 6º, XXIII, g).

| # | Pergunta | Aprofundar se… | Alimenta | Origem da pergunta |
|---|---|---|---|---|
| C1 | Se a contratação funcionar perfeitamente, o que muda na prática? | — | ETP §12 | Lei nº 14.133/2021, art. 18, § 1º, IX; IN 58/2022, art. 9º, X (resultados pretendidos) |
| C2 | Como você mediria esse resultado? Existe indicador ou meta? | Sem indicador → propor medição simples e validar | Critério de aceitação no DRC; ETP §12 | Proposta do método: critério de aceitação verificável; alimenta IN 81/2022, art. 9º, VII (medição e pagamento) |
| C3 | Qual o nível mínimo aceitável de desempenho/qualidade? Abaixo disso, não serve? | — | Requisito essencial; ETP §4 | IN 58/2022, art. 9º, II (padrões mínimos de qualidade e desempenho) |
| C4 | Em quanto tempo o resultado precisa aparecer? | — | ETP §6; modelo de execução do TR | IN 81/2022, art. 9º, V (modelo de execução); técnica: prazo do resultado |

### Bloco D — Requisitos da solução

Objetivo: requisitos necessários e suficientes, sem fechar a competição. Fundamento: IN 58/2022, art. 9º, II e § 2º.

| # | Pergunta | Aprofundar se… | Alimenta | Origem da pergunta |
|---|---|---|---|---|
| D1 | O que a solução precisa entregar/fazer, no mínimo? | Lista de características sem função → ligar cada uma ao problema | Requisitos funcionais; ETP §4 | IN 58/2022, art. 9º, II (requisitos necessários e suficientes) |
| D2 | Existem padrões mínimos de qualidade ou desempenho exigidos por norma? Quais? | — | ETP §4 | IN 58/2022, art. 9º, II (leis/regulamentações específicas e padrões mínimos) |
| D3 | Precisa ser compatível com algo que já existe (equipamento, sistema, padrão do órgão)? | Compatibilidade alegada → é técnica ou preferência? | ETP §4; risco de restritividade | IN 81/2022, art. 9º, I, b (compatibilidade); teste de restritividade da IN 58/2022, art. 9º, § 2º |
| D4 | Garantia, manutenção ou assistência técnica são necessárias? Por quanto tempo e com qual prazo de atendimento? | — | ETP §4, §6; TR | IN 58/2022, art. 9º, IV (manutenção e assistência técnica); IN 81/2022, art. 9º, I, d (garantia) |
| D5 | Há critérios de sustentabilidade aplicáveis (consumo de energia, material reciclado, logística reversa)? | — | ETP §4, §14 | IN 58/2022, art. 9º, II (sustentabilidade) e XII (impactos e logística reversa) |
| D6 | Alguma característica é indispensável a ponto de eliminar fornecedores? Por quê? | Sempre aprofundar: é o teste de restritividade | ETP §4, §5 | IN 58/2022, art. 9º, § 2º (requisitos que limitam a participação devem ser indispensáveis) |

**Se for bem comum, acrescentar** (origem: IN 81/2022, art. 9º, I, b — catálogo de padronização, qualidade, durabilidade e segurança)**:** especificação segue catálogo eletrônico de padronização? Unidade de fornecimento e embalagem? Prazo de validade/vida útil mínima? Instalação ou montagem incluída?

**Se for serviço comum, acrescentar** (origem: IN 81/2022, art. 9º, I, a, e V — natureza, prazo e modelo de execução)**:** natureza continuada ou por escopo? Frequência e horário de execução? Equipe, materiais e equipamentos são do contratado ou do órgão? Nível de serviço esperado (tempo de resposta, disponibilidade)?

### Bloco E — Quantitativos

Objetivo: quantidade com memória de cálculo. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IV; IN 58/2022, art. 9º, V. Seção obrigatória do ETP (§7).

| # | Pergunta | Aprofundar se… | Alimenta | Origem da pergunta |
|---|---|---|---|---|
| E1 | Qual a quantidade necessária e em qual unidade de medida? | — | ETP §7 | Decreto nº 10.947/2022, art. 8º, III; IN 58/2022, art. 9º, V (estimativa das quantidades) |
| E2 | Como você chegou a esse número? Mostre a conta ou a fonte. | Número redondo ou “estimativa” → reconstruir a partir de consumo, usuários, área, histórico | Memória de cálculo; ETP §7 | Lei nº 14.133/2021, art. 18, § 1º, IV; IN 58/2022, art. 9º, V (memórias de cálculo) |
| E3 | Qual foi o consumo/uso nos últimos 12 meses? Houve falta ou sobra? | Sem histórico → registrar como pendência e buscar registros | ETP §7 | Decreto nº 10.947/2022, art. 8º, III (expectativa de consumo anual); técnica: evidência histórica |
| E4 | A quantidade varia ao longo do ano ou entre unidades? | — | ETP §7, §9 | Técnica de elicitação: variação da demanda; subsidia parcelamento (IN 58/2022, art. 9º, VII) |
| E5 | A entrega/execução é de uma vez ou parcelada? Em quais locais e quantidades por local? | — | ETP §7, §9; TR | IN 81/2022, art. 9º, I, c (locais de entrega); IN 58/2022, art. 9º, VII (parcelamento) |
| E6 | Essa quantidade depende de outra contratação (correlata ou interdependente)? | — | ETP §10 | IN 58/2022, art. 9º, V e VIII (interdependência e contratações correlatas); Decreto nº 10.947/2022, art. 8º, VII |

### Bloco F — Condições de entrega e execução

| # | Pergunta | Alimenta | Origem da pergunta |
|---|---|---|---|
| F1 | Onde e em que prazo deve ser entregue/executado, após a contratação? | Modelo de execução do TR; ETP §6 | IN 81/2022, art. 9º, I, c, e V (locais de entrega e modelo de execução) |
| F2 | Como será o recebimento: quem confere, com quais critérios, provisório e definitivo? | TR; critério de aceitação | IN 81/2022, art. 9º, I, c (recebimentos provisório e definitivo) |
| F3 | Precisa de instalação, configuração ou treinamento? Para quantas pessoas? | ETP §6, §13 | IN 58/2022, art. 9º, IV (solução como um todo) e XI (capacitação prévia) |
| F4 | Existem janelas de horário ou restrições do local (acesso, segurança, funcionamento)? | TR; risco | Técnica de elicitação: restrições operacionais do ambiente; IN 81/2022, art. 9º, V |

### Bloco G — Mercado e alternativas (visão do demandante)

Objetivo: colher o que o demandante sabe; o levantamento formal é da equipe de planejamento. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, V; IN 58/2022, art. 9º, III.

| # | Pergunta | Alimenta | Origem da pergunta |
|---|---|---|---|
| G1 | Que soluções você conhece para esse problema? Já viu outro órgão resolver? Como? | ETP §5 | IN 58/2022, art. 9º, III, a (contratações similares de outros órgãos) |
| G2 | Faz sentido comprar, locar, contratar serviço ou executar internamente? Por quê? | ETP §5, §15 | IN 58/2022, art. 9º, III, c (compra, locação ou acesso a bens) e caput do inciso (alternativas) |
| G3 | Conhece fornecedores que atendem? Quantos, aproximadamente? | ETP §5; risco de mercado restrito | IN 58/2022, art. 9º, III e § 2º (levantamento de mercado e fornecedores restritos) |
| G4 | Tem referência de preço (contratação anterior, cotação, tabela)? Qual a fonte e a data? | ETP §8; pesquisa de preços (IN 65/2021) | IN 58/2022, art. 9º, VI (estimativa do valor); IN 65/2021 (pesquisa de preços) |
| G5 | O objeto pode ser dividido em itens/lotes sem prejuízo? Ganharia ou perderia escala? | ETP §9 (obrigatória) | IN 58/2022, art. 9º, VII (justificativa para o parcelamento ou não) |

### Bloco H — Restrições

| # | Pergunta | Alimenta | Origem da pergunta |
|---|---|---|---|
| H1 | Existe teto orçamentário ou estimativa preliminar de valor? Qual a fonte? | ETP §8; restrição no DRC | Decreto nº 10.947/2022, art. 8º, IV (estimativa preliminar); IN 81/2022, art. 9º, X (adequação orçamentária) |
| H2 | Há norma interna, padronização ou contrato vigente que limite as opções? | ETP §4, §11 | Lei nº 14.133/2021, art. 19 (padronização); IN 81/2022, art. 9º, I, b (catálogo de padronização) |
| H3 | Alguma informação precisa ser sigilosa até a licitação? | ETP §8; classificação do ETP/TR | IN 58/2022, art. 9º, VI (sigilo da estimativa) e art. 13; IN 81/2022, art. 10 (classificação) |
| H4 | A contratação pode esperar o próximo ciclo do PCA ou é urgente? Por quê? | ETP §11; risco | Decreto nº 10.947/2022, art. 8º, V e VI (data pretendida e prioridade); IN 58/2022, art. 7º (PCA) |

### Bloco I — Riscos e providências

Fundamento: Lei nº 14.133/2021, art. 18, X, e art. 169; mapa de riscos atualizado ao final do ETP e do TR (Instrumento AGU/MGI).

| # | Pergunta | Alimenta | Origem da pergunta |
|---|---|---|---|
| I1 | O que pode dar errado nessa contratação ou na execução? | Mapa de riscos | Lei nº 14.133/2021, art. 18, X, e art. 169 (análise e gestão de riscos) |
| I2 | O ambiente está pronto para receber a solução (espaço, rede, energia, pessoal)? O que falta providenciar? | ETP §13 | IN 58/2022, art. 9º, XI (providências e adaptações no ambiente) |
| I3 | Precisa de licença, autorização ou capacitação prévia de servidores? | ETP §13 | IN 58/2022, art. 9º, XI (licenças, outorgas e capacitação de fiscais) |
| I4 | Há impacto ambiental esperado? Como mitigar? | ETP §14 | IN 58/2022, art. 9º, XII (impactos ambientais e medidas mitigadoras) |
| I5 | Se o fornecedor atrasar ou falhar, qual o plano B? | Mapa de riscos; modelo de gestão | Lei nº 14.133/2021, art. 169 (gestão de riscos); proposta do método: plano de contingência |

### Bloco J — Gestão e fiscalização

Fundamento: modelo de gestão do contrato e critérios de medição e pagamento (Lei nº 14.133/2021, art. 6º, XXIII, f e g; IN 81/2022, art. 9º, VI e VII); fiscalização pelo art. 117 da Lei.

| # | Pergunta | Alimenta | Origem da pergunta |
|---|---|---|---|
| J1 | Quem vai fiscalizar/gestionar o contrato? Já está designado ou indicado? | ETP §13, §16; TR | Lei nº 14.133/2021, art. 117 (fiscalização); IN 58/2022, art. 9º, XI (capacitação para fiscalização e gestão) |
| J2 | Como o fiscal vai verificar, na prática, se o requisito foi cumprido? Com que frequência? | Critério de aceitação; TR | IN 81/2022, art. 9º, VI (modelo de gestão e fiscalização); proposta do método: requisito verificável na execução |
| J3 | O pagamento depende de medição de resultado ou é fixo? O que reduz o pagamento? | Critérios de medição e pagamento do TR | IN 81/2022, art. 9º, VII (critérios de medição e de pagamento) |
| J4 | Que ocorrências devem gerar registro, glosa ou sanção? | Modelo de gestão do TR | IN 81/2022, art. 9º, VI (modelo de gestão); proposta do método: ligar ocorrência a glosa/sanção prevista |

### Bloco K — Fechamento e validação

1. **Playback** (origem: técnica de elicitação — validação com o cliente)**:** o entrevistador lê problema (B), resultado esperado (C), requisitos essenciais (D), quantitativo e sua memória (E) e restrições (H). O demandante corrige o que estiver errado.
2. **Priorização** (origem: técnica de elicitação — priorização de requisitos, adaptada)**:** cada requisito é classificado como essencial, importante ou desejável, com o demandante.
3. **Pendências** (origem: proposta do método — gate de saída)**:** listar o que ficou sem resposta, com responsável e prazo. Pendência crítica impede o gate da fase 2.
4. **Validação** (origem: proposta do método — homologação pelo demandante)**:** demandante valida a ata (assinatura ou registro equivalente). Sem validação, a elicitação não está concluída.

## 4. Sinais de alerta durante a entrevista

| Sinal | Risco | Reação |
|---|---|---|
| Objeto descrito com marca/modelo específico | Direcionamento; restrição indevida | Perguntar D6: qual característica é indispensável? |
| Quantidade redonda sem memória | Sobrepreço, desperdício ou falta | Reconstruir pelo bloco E; se não der, pendência |
| “Sempre foi assim” / cópia do TR anterior | Requisito herdado sem necessidade atual | Voltar ao bloco B; conferir desempenho anterior (A4) |
| Prazo de entrega muito curto sem justificativa | Restrição de competição | Perguntar A3/H4: o que define esse prazo? |
| Especificação detalhada demais para bem comum | Cópia de catálogo de fornecedor | Testar cada característica contra o problema (D1) |
| Demandante não sabe quem usa nem quanto usa | Necessidade não evidenciada | Ouvir usuários reais antes de especificar |
| Urgência sem fato gerador | Dispensa indevida; planejamento atropelado | Registrar o fato e a data; avaliar hipótese legal |

## 5. Saídas: ata e rascunho do DRC

### 5.1 Modelo de ata de elicitação

```text
ATA DE ELICITAÇÃO — [objeto/necessidade resumida]
Data: __/__/____  Demandante: __________  Unidade: __________
Entrevistador: __________  DFD/PCA: __________

Problema (bloco B): ...
Resultado esperado e aceitação (bloco C): ...
Requisitos levantados (bloco D): REQ-001..., REQ-002...
Quantitativo e memória de cálculo (bloco E): ...
Condições de entrega/execução (bloco F): ...
Alternativas e mercado — visão do demandante (bloco G): ...
Restrições (bloco H): ...
Riscos e providências (bloco I): ...
Gestão e fiscalização (bloco J): ...
Pendências: [descrição — responsável — prazo]
Validação do demandante: __________ (assinatura/registro)
```

### 5.2 Do roteiro ao DRC

Cada resposta relevante vira requisito no formato do documento-base (ID, tipo, descrição, origem, justificativa, critério de aceitação, prioridade, artefatos afetados, status). A origem cita o bloco e a pergunta (ex.: “elicitação D4”), o que já nasce rastreável. Requisito sem critério de aceitação volta para o bloco C/J antes de ser validado.

Exemplo ilustrativo:

```text
ID: REQ-003
Tipo: não funcional
Descrição: assistência técnica com atendimento em até 48 horas úteis após o chamado
Origem: elicitação D4 (demandante, 13/12/2026)
Justificativa: equipamento é usado diariamente em atendimento ao público; parada maior que 2 dias interrompe o serviço
Critério de aceitação: registro de chamados com data/hora de abertura e de atendimento; meta de 95% dentro do prazo
Prioridade: essencial
Artefatos afetados: ETP §4 e §6; TR modelo de execução e de gestão; fiscalização mensal
Status: validado
```

## 6. Mapa roteiro → artefatos → fontes

| Bloco | ETP (gerador) | TR (IN 81/2022, art. 9º) | Fonte principal |
|---|---|---|---|
| A Contexto | §1, §3, §11, §16 | — | Decreto 10.947/2022 (DFD/PCA) |
| B Problema | §2 | II fundamentação | Lei 14.133, art. 18, § 1º, I; IN 58/2022, art. 9º, I |
| C Resultado/aceitação | §12 | VII medição e pagamento | Lei 14.133, art. 18, § 1º, IX |
| D Requisitos | §4 | IV requisitos da contratação | IN 58/2022, art. 9º, II e § 2º |
| E Quantitativos | §7, §9, §10 | I definição do objeto | Lei 14.133, art. 18, § 1º, IV |
| F Entrega/execução | §6 | V modelo de execução | IN 81/2022, art. 9º, I e V |
| G Mercado/alternativas | §5, §8, §9, §15 | VIII seleção do fornecedor | Lei 14.133, art. 18, § 1º, V; IN 65/2021 |
| H Restrições | §8, §11 | X adequação orçamentária | Lei 14.133, art. 18, caput |
| I Riscos/providências | §13, §14 | VI modelo de gestão | Lei 14.133, art. 18, X, e art. 169 |
| J Gestão/fiscalização | §13, §16 | VI e VII | Lei 14.133, art. 117 |
| K Validação | §15, §16 | — | Proposta do método |

## 7. Gate de saída da elicitação (Definition of Ready)

A elicitação está pronta para virar DRC e alimentar o ETP quando:

- [ ] Problema descrito sem depender da solução (bloco B completo).
- [ ] Resultado esperado com critério de aceitação verificável (blocos C e J).
- [ ] Requisitos classificados por prioridade e testados quanto à restritividade (D6).
- [ ] Quantitativo com memória de cálculo ou pendência crítica registrada (bloco E).
- [ ] Restrições, riscos e providências registrados (blocos H e I).
- [ ] Ata validada pelo demandante (bloco K).

## 8. Instruções para agente de IA condutor

Quando um agente de IA conduzir a entrevista (com o demandante ou com a equipe de planejamento):

1. Comece pela triagem (seção 2) e confirme o enquadramento antes de perguntar.
2. Faça uma pergunta por vez, na ordem dos blocos, pulando apenas o que a triagem dispensar — e registre o motivo do salto.
3. Se a resposta já estiver no DFD, confirme em vez de perguntar do zero: “no DFD consta X; continua válido?”
4. Diante de sinal de alerta (seção 4), aplique a reação indicada antes de avançar.
5. Nunca complete resposta que o demandante não deu; registre pendência.
6. Ao final, gere a ata no modelo da seção 5.1 e o rascunho do DRC com os requisitos numerados, e apresente o playback do bloco K para validação.
7. Não redija o ETP nesta etapa: a saída da elicitação é ata + DRC. O ETP é gerado depois, a partir do DRC validado.
