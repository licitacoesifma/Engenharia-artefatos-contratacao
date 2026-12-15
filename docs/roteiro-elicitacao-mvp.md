# Roteiro de Elicitação — MVP

## Engenharia de Artefatos de Contratação · versão 0.1 · 14/12/2026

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
  **Origem:** Norma — Lei nº 14.133/2021, art. 18, caput (fase preparatória compatível com o PCA) e § 1º, II; IN SEGES nº 58/2022, art. 7º e art. 9º, IX
- [ ] É contratação comum? Se for obra/engenharia, TIC, publicidade ou diálogo competitivo, está fora do MVP — registrar e seguir o fluxo específico.  
  **Origem:** Norma — Lei nº 14.133/2021, art. 6º, XIII (definição de bens e serviços comuns). A exclusão de obra, TIC, publicidade e diálogo competitivo do MVP é proposta do método
- [ ] Incide hipótese de ETP facultado/dispensado (IN 58/2022, art. 14) ou de TR dispensado (IN 81/2022, art. 11)? Se sim, aplicar o roteiro reduzido: blocos B, C, E e K.  
  **Origem:** Norma — IN SEGES nº 58/2022, art. 14 (ETP facultado ou dispensado); IN SEGES/ME nº 81/2022, art. 11 (TR dispensado). O roteiro reduzido (blocos B, C, E e K) é proposta do método
- [ ] Demandante identificado e com conhecimento do problema? Quem mais usa o objeto e deveria ser ouvido?  
  **Origem:** Norma — IN SEGES nº 58/2022, art. 3º, V (requisitante) e VI (área técnica, com conhecimento técnico-operacional do objeto). Identificar quem mais usa o objeto: Técnica de engenharia de requisitos: identificação de partes interessadas
- [ ] Existe contratação anterior idêntica ou semelhante? Trazer desempenho, quantitativos executados e problemas ocorridos (IN 58/2022, art. 10, III).  
  **Origem:** Norma — IN SEGES nº 58/2022, art. 10, III (avaliar contratações anteriores voltadas a necessidade idêntica ou semelhante)

## 3. Blocos de perguntas

Cada pergunta indica onde a resposta é registrada e o que ela alimenta. “ETP §n” refere-se às 16 seções do gerador de ETP (formato ETP Digital): 1 Informações Básicas; 2 Descrição da necessidade; 3 Área requisitante; 4 Descrição dos Requisitos da Contratação; 5 Levantamento de Mercado; 6 Descrição da solução como um todo; 7 Estimativa das Quantidades; 8 Estimativa do Valor; 9 Justificativa para o Parcelamento; 10 Contratações Correlatas/Interdependentes; 11 Alinhamento com o Planejamento; 12 Benefícios a serem alcançados; 13 Providências a serem Adotadas; 14 Possíveis Impactos Ambientais; 15 Declaração de Viabilidade; 16 Responsáveis. Seções obrigatórias: 2, 7, 8, 9 e 15.

### Bloco A — Contexto e enquadramento

| # | Pergunta | Registra em | Alimenta | Origem |
|---|---|---|---|
| A1 | Qual unidade demanda e quem é o responsável pela necessidade? | Ata | ETP §1, §3, §16 | Norma — Decreto nº 10.947/2022, art. 8º, VIII (área requisitante e identificação do responsável); IN SEGES nº 58/2022, art. 3º, V |
| A2 | A demanda está no PCA? Qual item? | Ata | ETP §11 | Norma — Lei nº 14.133/2021, art. 18, § 1º, II; IN SEGES nº 58/2022, art. 9º, IX |
| A3 | Existe data limite para a solução estar funcionando? O que acontece se atrasar? | Restrição no DRC | ETP §2; risco | Norma — Decreto nº 10.947/2022, art. 8º, V (data pretendida para a conclusão da contratação, para não gerar prejuízo ou descontinuidade) |
| A4 | Já houve contratação para essa mesma necessidade? Como foi o desempenho? | Ata | ETP §2, §5; lições aprendidas | Norma — IN SEGES nº 58/2022, art. 10, III |

### Bloco B — Problema e necessidade

Objetivo: descrever o problema sem mencionar a solução. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, I; IN 58/2022, art. 6º e art. 9º, I.

| # | Pergunta | Aprofundar se… | Alimenta | Origem |
|---|---|---|---|
| B1 | Qual problema você precisa resolver? Descreva a situação atual. | A resposta citar um objeto → “e esse objeto resolveria o quê, exatamente?” | ETP §2 | Norma — Lei nº 14.133/2021, art. 18, § 1º (o ETP deve evidenciar o problema a ser resolvido) e § 1º, I; IN SEGES nº 58/2022, art. 6º e art. 9º, I |
| B2 | Quem é afetado pelo problema? Quantas pessoas/unidades? Como cada grupo afetado vê o problema? As visões são diferentes? | Resposta vaga → pedir ordem de grandeza e fonte | ETP §2 | Técnica — Técnica de engenharia de requisitos: identificação de partes interessadas (stakeholders) e de seus pontos de vista. Apoio: Manual do TCU, 5ª ed., item 4.1.1, alínea b (atores interessados e suas perspectivas) |
| B3 | Com que frequência o problema ocorre? É contínuo, sazonal, pontual? | — | ETP §2, §7 | Técnica — Técnica de engenharia de requisitos: caracterização do problema (frequência e padrão de ocorrência) |
| B4 | O que acontece se nada for contratado? Qual o impacto concreto? | “Vai ficar ruim” → impacto em prazo, custo, atendimento, obrigação legal | ETP §2, §12, §15 | Norma — Lei nº 14.133/2021, art. 18, caput, I, e § 1º, I (necessidade fundamentada em estudo que caracterize o interesse público envolvido) |
| B5 | Como a necessidade é atendida hoje? O que falta nessa forma atual? | — | ETP §2, §5 | Técnica — Técnica de engenharia de requisitos: análise da situação atual (as-is) antes de definir a solução |
| B6 | A necessidade é permanente ou temporária? Por quanto tempo? | — | Prazo contratual; ETP §6 | Norma — Lei nº 14.133/2021, art. 6º, XV (serviços e fornecimentos contínuos decorrem de necessidades permanentes ou prolongadas) e XXIII, a (prazo do contrato e prorrogação) |
| B7 | Qual interesse público será atendido ao resolver esse problema? | — | ETP §2 | Norma — Lei nº 14.133/2021, art. 18, caput, I, e § 1º, I (necessidade sob a perspectiva do interesse público); IN SEGES nº 58/2022, art. 9º, I. Apoio: Manual do TCU, 5ª ed., item 4.1.1, alínea c |

### Bloco C — Resultado esperado e aceitação

Objetivo: definir como se saberá que a contratação deu certo. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IX (resultados pretendidos); critérios de medição e pagamento no TR (art. 6º, XXIII, g).

| # | Pergunta | Aprofundar se… | Alimenta | Origem |
|---|---|---|---|
| C1 | Se a contratação funcionar perfeitamente, o que muda na prática? | — | ETP §12 | Norma — Lei nº 14.133/2021, art. 18, § 1º, IX; IN SEGES nº 58/2022, art. 9º, X (resultados pretendidos) |
| C2 | Como você mediria esse resultado? Existe indicador ou meta? | Sem indicador → propor medição simples e validar | Critério de aceitação no DRC; ETP §12 | Norma — Lei nº 14.133/2021, art. 6º, XXIII, g; IN SEGES/ME nº 81/2022, art. 9º, VII (critérios de medição e de pagamento). O critério de aceitação do DRC é proposta do método |
| C3 | Qual o nível mínimo aceitável de desempenho/qualidade? Abaixo disso, não serve? | — | Requisito essencial; ETP §4 | Norma — IN SEGES nº 58/2022, art. 9º, II (padrões mínimos de qualidade e desempenho); Lei nº 14.133/2021, art. 6º, XIII |
| C4 | Em quanto tempo o resultado precisa aparecer? | — | ETP §6; modelo de execução do TR | Norma — Lei nº 14.133/2021, art. 6º, XXIII, e; IN SEGES/ME nº 81/2022, art. 9º, V (modelo de execução do objeto) |

### Bloco D — Requisitos da solução

Objetivo: requisitos necessários e suficientes, sem fechar a competição. Fundamento: IN 58/2022, art. 9º, II e § 2º.

| # | Pergunta | Aprofundar se… | Alimenta | Origem |
|---|---|---|---|
| D1 | O que a solução precisa entregar/fazer, no mínimo? | Lista de características sem função → ligar cada uma ao problema | Requisitos funcionais; ETP §4 | Norma — Lei nº 14.133/2021, art. 18, § 1º, III; IN SEGES nº 58/2022, art. 9º, II (requisitos necessários e suficientes à escolha da solução) |
| D2 | Existem padrões mínimos de qualidade ou desempenho exigidos por norma? Quais? | — | ETP §4 | Norma — IN SEGES nº 58/2022, art. 9º, II (padrões mínimos de qualidade e desempenho) |
| D3 | Precisa ser compatível com algo que já existe (equipamento, sistema, padrão do órgão)? | Compatibilidade alegada → é técnica ou preferência? | ETP §4; risco de restritividade | Norma — Lei nº 14.133/2021, art. 41, I, b (indicação de marca admitida para manter compatibilidade com plataformas e padrões já adotados) e art. 40, § 1º, I (compatibilidade) |
| D4 | Garantia, manutenção ou assistência técnica são necessárias? Por quanto tempo e com qual prazo de atendimento? | — | ETP §4, §6; TR | Norma — Lei nº 14.133/2021, art. 18, § 1º, VII, e art. 40, § 1º, III; IN SEGES/ME nº 81/2022, art. 9º, I, d (garantia, manutenção e assistência técnica) |
| D5 | Há critérios de sustentabilidade aplicáveis (consumo de energia, material reciclado, logística reversa)? | — | ETP §4, §14 | Norma — IN SEGES nº 58/2022, art. 9º, II (critérios e práticas de sustentabilidade); Lei nº 14.133/2021, art. 18, § 1º, XII |
| D6 | Alguma característica é indispensável a ponto de eliminar fornecedores? Por quê? | Sempre aprofundar: é o teste de restritividade | ETP §4, §5 | Norma — IN SEGES nº 58/2022, art. 9º, § 2º (verificar se os requisitos que limitam a participação são realmente indispensáveis) |

**Se for bem comum, acrescentar:** especificação segue catálogo eletrônico de padronização? Unidade de fornecimento e embalagem? Prazo de validade/vida útil mínima? Instalação ou montagem incluída?

**Se for serviço comum, acrescentar:** natureza continuada ou por escopo? Frequência e horário de execução? Equipe, materiais e equipamentos são do contratado ou do órgão? Nível de serviço esperado (tempo de resposta, disponibilidade)?

**Origem das perguntas adicionais do bloco D:**

| # | Pergunta | Tipo | Origem |
|---|---|---|---|
| DB1 | Especificação segue catálogo eletrônico de padronização? | Bem comum | Norma — Lei nº 14.133/2021, art. 40, § 1º, I; IN SEGES/ME nº 81/2022, art. 9º, I, b (especificação preferencialmente conforme catálogo eletrônico de padronização) |
| DB2 | Unidade de fornecimento e embalagem? | Bem comum | Norma — Lei nº 14.133/2021, art. 40, III (determinação de unidades e quantidades a serem adquiridas) |
| DB3 | Prazo de validade/vida útil mínima? | Bem comum | Norma — Lei nº 14.133/2021, art. 40, § 1º, I (requisitos de durabilidade); IN SEGES/ME nº 81/2022, art. 9º, I, b |
| DB4 | Instalação ou montagem incluída? | Bem comum | Norma — Lei nº 14.133/2021, art. 6º, XXIII, e; IN SEGES/ME nº 81/2022, art. 9º, V (modelo de execução do objeto) |
| DS1 | Natureza continuada ou por escopo? | Serviço comum | Norma — Lei nº 14.133/2021, art. 6º, XV (serviços contínuos) e XXIII, a (natureza do objeto e prazo do contrato) |
| DS2 | Frequência e horário de execução? | Serviço comum | Norma — Lei nº 14.133/2021, art. 6º, XXIII, e; IN SEGES/ME nº 81/2022, art. 9º, V (modelo de execução do objeto) |
| DS3 | Equipe, materiais e equipamentos são do contratado ou do órgão? | Serviço comum | Norma — Lei nº 14.133/2021, art. 6º, XXIII, e; IN SEGES/ME nº 81/2022, art. 9º, V (modelo de execução do objeto) |
| DS4 | Nível de serviço esperado (tempo de resposta, disponibilidade)? | Serviço comum | Norma — Lei nº 14.133/2021, art. 6º, XXIII, f e g; IN SEGES/ME nº 81/2022, art. 9º, VI e VII (modelo de gestão; critérios de medição) |

### Bloco E — Quantitativos

Objetivo: quantidade com memória de cálculo. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IV; IN 58/2022, art. 9º, V. Seção obrigatória do ETP (§7).

| # | Pergunta | Aprofundar se… | Alimenta | Origem |
|---|---|---|---|
| E1 | Qual a quantidade necessária e em qual unidade de medida? | — | ETP §7 | Norma — Lei nº 14.133/2021, art. 18, § 1º, IV, e art. 40, III (unidades e quantidades) |
| E2 | Como você chegou a esse número? Mostre a conta ou a fonte. | Número redondo ou “estimativa” → reconstruir a partir de consumo, usuários, área, histórico | Memória de cálculo; ETP §7 | Norma — Lei nº 14.133/2021, art. 18, § 1º, IV (memórias de cálculo e documentos de suporte); IN SEGES nº 58/2022, art. 9º, V. O aprofundamento diante de número redondo é técnica de engenharia de requisitos (aprofundamento) |
| E3 | Qual foi o consumo/uso nos últimos 12 meses? Houve falta ou sobra? | Sem histórico → registrar como pendência e buscar registros | ETP §7 | Norma — Lei nº 14.133/2021, art. 40, caput (expectativa de consumo anual); Decreto nº 10.947/2022, art. 8º, III |
| E4 | A quantidade varia ao longo do ano ou entre unidades? | — | ETP §7, §9 | Norma — Lei nº 14.133/2021, art. 40, III (consumo e utilização prováveis) |
| E5 | A entrega/execução é de uma vez ou parcelada? Em quais locais e quantidades por local? | — | ETP §7, §9; TR | Norma — Lei nº 14.133/2021, art. 40, § 1º, II (locais de entrega); IN SEGES/ME nº 81/2022, art. 9º, I, c |
| E6 | Essa quantidade depende de outra contratação (correlata ou interdependente)? | — | ETP §10 | Norma — Lei nº 14.133/2021, art. 18, § 1º, IV (interdependências com outras contratações) e XI; Decreto nº 10.947/2022, art. 8º, VII |

### Bloco F — Condições de entrega e execução

| # | Pergunta | Alimenta | Origem |
|---|---|---|---|
| F1 | Onde e em que prazo deve ser entregue/executado, após a contratação? | Modelo de execução do TR; ETP §6 | Norma — Lei nº 14.133/2021, art. 40, § 1º, II, e art. 6º, XXIII, e; IN SEGES/ME nº 81/2022, art. 9º, I, c, e V |
| F2 | Como será o recebimento: quem confere, com quais critérios, provisório e definitivo? | TR; critério de aceitação | Norma — Lei nº 14.133/2021, art. 140 (recebimento provisório e definitivo), art. 40, § 1º, II, e art. 18, caput, III; IN SEGES/ME nº 81/2022, art. 9º, I, c |
| F3 | Precisa de instalação, configuração ou treinamento? Para quantas pessoas? | ETP §6, §13 | Norma — Lei nº 14.133/2021, art. 18, § 1º, VII (solução como um todo) e X (capacitação de servidores); IN SEGES nº 58/2022, art. 9º, IV e XI |
| F4 | Existem janelas de horário ou restrições do local (acesso, segurança, funcionamento)? | TR; risco | Técnica — Técnica de engenharia de requisitos: levantamento de restrições. Relaciona-se ao modelo de execução do objeto (Lei nº 14.133/2021, art. 6º, XXIII, e), que não trata expressamente dessas restrições |

### Bloco G — Mercado e alternativas (visão do demandante)

Objetivo: colher o que o demandante sabe; o levantamento formal é da equipe de planejamento. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, V; IN 58/2022, art. 9º, III.

| # | Pergunta | Alimenta | Origem |
|---|---|---|---|
| G1 | Que soluções você conhece para esse problema? Já viu outro órgão resolver? Como? | ETP §5 | Norma — IN SEGES nº 58/2022, art. 9º, III, a (contratações similares feitas por outros órgãos), e art. 12; Lei nº 14.133/2021, art. 18, § 1º, V |
| G2 | Faz sentido comprar, locar, contratar serviço ou executar internamente? Por quê? | ETP §5, §15 | Norma — IN SEGES nº 58/2022, art. 9º, III, c (avaliar compra, locação ou acesso a bens); Lei nº 14.133/2021, art. 18, § 1º, V |
| G3 | Conhece fornecedores que atendem? Quais são e quantos são, aproximadamente? | ETP §5; risco de mercado restrito | Norma — IN SEGES nº 58/2022, art. 9º, III (levantamento de mercado) e § 2º (quantidade de fornecedores considerada restrita). Apoio: Manual do TCU, 5ª ed., Quadro 100, Acórdão 1567/2018-TCU-Plenário, Voto, item 20 (p. 265) |
| G4 | Tem referência de preço (contratação anterior, cotação, tabela)? Qual a fonte e a data? | ETP §8; pesquisa de preços (IN 65/2021) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VI; IN SEGES/ME nº 65/2021 (pesquisa de preços: fontes, série de preços e memória de cálculo) |
| G5a | É tecnicamente viável dividir a solução em itens ou lotes? | ETP §9 (obrigatória) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VIII; art. 40, V, b, e §§ 2º e 3º; art. 47, II e § 1º. Apoio: Manual do TCU, 5ª ed., Quadro 84, Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8 (p. 240) |
| G5b | É economicamente viável dividir a solução? | ETP §9 (obrigatória) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VIII; art. 40, V, b, e §§ 2º e 3º; art. 47, II e § 1º. Apoio: Manual do TCU, 5ª ed., Quadro 84, Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8 (p. 240) |
| G5c | Há perda de escala ao dividir a solução? | ETP §9 (obrigatória) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VIII; art. 40, V, b, e §§ 2º e 3º; art. 47, II e § 1º. Apoio: Manual do TCU, 5ª ed., Quadro 84, Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8 (p. 240) |
| G5d | A divisão aproveita melhor o mercado e amplia a competição? | ETP §9 (obrigatória) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VIII; art. 40, V, b, e §§ 2º e 3º; art. 47, II e § 1º. Apoio: Manual do TCU, 5ª ed., Quadro 84, Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8 (p. 240) |
| G6 | Como os fornecedores costumam oferecer essa solução: venda, locação, assinatura, licença, serviço por demanda? Há modelos diferentes no mercado? | ETP §5 | Norma — IN SEGES nº 58/2022, art. 9º, III, c (avaliar compra, locação ou acesso a bens e prospectar arranjos inovadores). Apoio: Manual do TCU, 5ª ed., Quadro 100, Acórdão 1567/2018-TCU-Plenário, Voto, item 20 (p. 265) |
| G7 | Como o preço costuma ser formado nesse mercado: por unidade, por usuário, por licença, por mensalidade, por hora? | ETP §8; pesquisa de preços (IN 65/2021) | Norma — Lei nº 14.133/2021, art. 18, § 1º, VI; IN SEGES/ME nº 65/2021 (pesquisa de preços). Apoio: Manual do TCU, 5ª ed., Quadro 100, Acórdão 1567/2018-TCU-Plenário, Voto, item 20 (p. 265) |

G5 foi desdobrada em G5a–G5d em 15/12/2026, após o cruzamento com o Manual do TCU. Rascunhos salvos antes disso com resposta em G5 continuam carregando: a resposta antiga vai para G5a, com uma observação indicando a origem, e as demais perguntas do desdobramento ficam em branco.

### Bloco H — Restrições

| # | Pergunta | Alimenta | Origem |
|---|---|---|---|
| H1 | Existe teto orçamentário ou estimativa preliminar de valor? Qual a fonte? | ETP §8; restrição no DRC | Norma — Decreto nº 10.947/2022, art. 8º, IV (estimativa preliminar do valor); Lei nº 14.133/2021, art. 18, § 1º, VI |
| H2 | Há norma interna, padronização ou contrato vigente que limite as opções? | ETP §4, §11 | Norma — Lei nº 14.133/2021, art. 19, II, e art. 40, V, a (padronização); IN SEGES nº 58/2022, art. 7º |
| H3 | Alguma informação precisa ser sigilosa até a licitação? | ETP §8; classificação do ETP/TR | Norma — Lei nº 14.133/2021, art. 18, § 1º, VI, e art. 24 (orçamento sigiloso); IN SEGES nº 58/2022, art. 13 |
| H4 | A contratação pode esperar o próximo ciclo do PCA ou é urgente? Por quê? | ETP §11; risco | Norma — Decreto nº 10.947/2022, art. 8º, V (data pretendida) e VI (grau de prioridade) |

### Bloco I — Riscos e providências

Fundamento: Lei nº 14.133/2021, art. 18, X, e art. 169; mapa de riscos atualizado ao final do ETP e do TR (Instrumento AGU/MGI).

| # | Pergunta | Alimenta | Origem |
|---|---|---|---|
| I1 | O que pode dar errado nessa contratação ou na execução? | Mapa de riscos | Norma — Lei nº 14.133/2021, art. 18, caput, X (análise dos riscos), e art. 169 |
| I2 | O ambiente está pronto para receber a solução (espaço, rede, energia, pessoal)? O que falta providenciar? | ETP §13 | Norma — Lei nº 14.133/2021, art. 18, § 1º, X; IN SEGES nº 58/2022, art. 9º, XI (adaptações no ambiente do órgão) |
| I3 | Precisa de licença, autorização ou capacitação prévia de servidores? | ETP §13 | Norma — Lei nº 14.133/2021, art. 18, § 1º, X; IN SEGES nº 58/2022, art. 9º, XI (licenças, outorgas ou autorizações; capacitação de servidores) |
| I4 | Há impacto ambiental esperado? Como mitigar? | ETP §14 | Norma — Lei nº 14.133/2021, art. 18, § 1º, XII; IN SEGES nº 58/2022, art. 9º, XII |
| I5 | Se o fornecedor atrasar ou falhar, qual o plano B? | Mapa de riscos; modelo de gestão | Prática — Proposta do método: antecipar a resposta a falhas do fornecedor. Relaciona-se à análise de riscos (Lei nº 14.133/2021, art. 18, caput, X), que não exige plano B |

### Bloco J — Gestão e fiscalização

Fundamento: modelo de gestão do contrato e critérios de medição e pagamento (Lei nº 14.133/2021, art. 6º, XXIII, f e g; IN 81/2022, art. 9º, VI e VII); fiscalização pelo art. 117 da Lei.

| # | Pergunta | Alimenta | Origem |
|---|---|---|---|
| J1 | Quem vai fiscalizar/gestionar o contrato? Já está designado ou indicado? | ETP §13, §16; TR | Norma — Lei nº 14.133/2021, art. 117, caput (fiscais especialmente designados) |
| J2 | Como o fiscal vai verificar, na prática, se o requisito foi cumprido? Com que frequência? | Critério de aceitação; TR | Norma — Lei nº 14.133/2021, art. 6º, XXIII, f e g; IN SEGES/ME nº 81/2022, art. 9º, VI e VII |
| J3 | O pagamento depende de medição de resultado ou é fixo? O que reduz o pagamento? | Critérios de medição e pagamento do TR | Norma — Lei nº 14.133/2021, art. 6º, XXIII, g; IN SEGES/ME nº 81/2022, art. 9º, VII (critérios de medição e de pagamento) |
| J4 | Que ocorrências devem gerar registro, glosa ou sanção? | Modelo de gestão do TR | Norma — Lei nº 14.133/2021, art. 117, § 1º (registro das ocorrências pelo fiscal); art. 6º, XXIII, f |

### Bloco K — Fechamento e validação

1. **Playback:** o entrevistador lê problema (B), resultado esperado (C), requisitos essenciais (D), quantitativo e sua memória (E) e restrições (H). O demandante corrige o que estiver errado.  
   **Origem:** Técnica — Técnica de engenharia de requisitos: playback (releitura das respostas para confirmação pelo demandante). A ata de elicitação é proposta do método (documento-base, seção 15.7)
2. **Priorização:** cada requisito é classificado como essencial, importante ou desejável, com o demandante.  
   **Origem:** Técnica — Técnica de engenharia de requisitos: priorização de requisitos (essencial, importante, desejável)
3. **Pendências:** listar o que ficou sem resposta, com responsável e prazo. Pendência crítica impede o gate da fase 2.  
   **Origem:** Prática — Proposta do método: pendências com responsável e prazo e gates de fase (documento-base, seção 15.7)
4. **Validação:** demandante valida a ata (assinatura ou registro equivalente). Sem validação, a elicitação não está concluída.  
   **Origem:** Prática — Proposta do método: validação da ata pelo demandante (documento-base, seção 15.7)

## 4. Sinais de alerta durante a entrevista

| Sinal | Risco | Reação | Origem |
|---|---|---|---|
| Objeto descrito com marca/modelo específico | Direcionamento; restrição indevida | Perguntar D6: qual característica é indispensável? | Norma — Lei nº 14.133/2021, art. 41, I (indicação de marca só excepcionalmente e com justificativa formal). Apoio: Instrumento AGU/MGI, 2024 (direcionamento de marca como restrição indevida); Manual do TCU, 5ª ed., p. 243 |
| Quantidade redonda sem memória | Sobrepreço, desperdício ou falta | Reconstruir pelo bloco E; se não der, pendência | Norma — Lei nº 14.133/2021, art. 18, § 1º, IV (quantidades acompanhadas das memórias de cálculo) |
| “Sempre foi assim” / cópia do TR anterior | Requisito herdado sem necessidade atual | Voltar ao bloco B; conferir desempenho anterior (A4) | Prática — Prática de planejamento: requisito herdado sem reavaliação da necessidade atual. Relaciona-se à IN SEGES nº 58/2022, art. 10, III, que não trata da cópia de TR anterior |
| Prazo de entrega muito curto sem justificativa | Restrição de competição | Perguntar A3/H4: o que define esse prazo? | Prática — Prática de planejamento: prazo curto sem justificativa como possível restrição à competição. Sem dispositivo específico localizado |
| Especificação detalhada demais para bem comum | Cópia de catálogo de fornecedor | Testar cada característica contra o problema (D1) | Norma — IN SEGES nº 58/2022, art. 9º, II (requisitos necessários e suficientes) e § 3º (evitar exigências meramente formais) |
| Demandante não sabe quem usa nem quanto usa | Necessidade não evidenciada | Ouvir usuários reais antes de especificar | Técnica — Técnica de engenharia de requisitos: ouvir os usuários reais (partes interessadas) antes de especificar |
| Urgência sem fato gerador | Dispensa indevida; planejamento atropelado | Registrar o fato e a data; avaliar hipótese legal | Norma — Lei nº 14.133/2021, art. 75, VIII (dispensa por emergência exige urgência caracterizada e situação que possa ocasionar prejuízo ou comprometer a continuidade dos serviços) |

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

## 9. Origem das perguntas

A coluna **Origem** foi acrescentada em 15/12/2026 para dar rastreabilidade ao próprio roteiro. Cada item traz o tipo de origem e a origem:

- **Norma:** dispositivo legal ou normativo conferido no texto das normas (Lei nº 14.133/2021, Decreto nº 10.947/2022, IN SEGES nº 58/2022, IN SEGES/ME nº 81/2022, IN SEGES/ME nº 65/2021). Indica de qual elemento exigido a pergunta foi derivada; a norma exige o conteúdo do artefato, não a pergunta em si.
- **Técnica:** técnica de engenharia de requisitos (identificação de partes interessadas, caracterização do problema, análise da situação atual, levantamento de restrições, playback, priorização), sem dispositivo normativo correspondente.
- **Prática:** proposta do método (documento-base, seção 15.7) ou prática de planejamento, sem dispositivo específico.

Os mesmos dados estão em `app/dados/roteiro_elicitacao.json` (campos `origem` e `tipo_origem`) e aparecem no app, em cada pergunta da entrevista. O cruzamento com as listas de questões do Manual do TCU está em `docs/cruzamento-roteiro-tcu.md`; as propostas desse cruzamento foram aprovadas e aplicadas em 15/12/2026 (B2 e G3 ajustadas, B7, G6 e G7 novas, G5 desdobrada em G5a–G5d).
