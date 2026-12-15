# Engenharia de Artefatos de Contratação

## Documento-base do método — versão 0.2

**Data:** 14/12/2026  
**Status:** proposta inicial para validação, fundamentada nas fontes do repositório `licitacoes-leis` (seção 15)  
**Escopo inicial:** contratações comuns, com foco no ETP e, na sequência, no TR

---

## 1. Propósito

Aplicar às contratações públicas os métodos da engenharia de software — em especial a engenharia de requisitos — para produzir artefatos de licitação (DFD, ETP, mapa de riscos, pesquisa de preços, TR, edital e contrato) com qualidade verificável.

A ideia central é simples: **o produto não é o documento; o produto é a contratação que resolve o problema do cliente**. O documento é apenas a especificação dessa solução. Assim como um software pode estar bem programado e ainda assim não atender ao usuário, um ETP pode estar formalmente correto e ainda assim contratar a coisa errada, na quantidade errada ou com critérios impossíveis de fiscalizar.

Este método existe para evitar três falhas recorrentes:

1. **Contratar a solução pedida, e não o problema real** — o demandante pede um objeto; ninguém pergunta qual necessidade ele atende.
2. **Requisito sem origem nem critério de aceitação** — quantitativos, prazos e especificações aparecem sem memória de cálculo e sem forma objetiva de verificar o cumprimento.
3. **Artefatos desconectados** — o ETP diz uma coisa, o TR diz outra, o edital uma terceira e a fiscalização não encontra no contrato o que precisava medir.

## 2. Princípios

1. **Problema antes da solução.** Toda contratação começa pela necessidade, pelo impacto de não contratar e por quem é afetado. O objeto é uma hipótese de solução, não um dado.
2. **Cliente valida requisitos, não só documentos.** O demandante aprova o entendimento do problema e os critérios de aceitação antes da redação final dos artefatos.
3. **Requisito testável.** Se não dá para verificar objetivamente se foi cumprido, não é requisito — é desejo. Todo requisito relevante tem critério de aceitação.
4. **Rastreabilidade de ponta a ponta.** Cada requisito pode ser seguido da necessidade que o originou até o critério de fiscalização que o verifica.
5. **Evidência, não afirmação.** Quantitativo tem memória de cálculo; preço tem fonte; exigência restritiva tem justificativa; alternativa descartada tem motivo registrado.
6. **Não inventar.** Informação que falta é marcada como pendência (`[PREENCHER: ...]`), nunca preenchida por suposição — seja por pessoa, seja por IA.
7. **Reusar padrões.** Normas, manuais, jurisprudência e artefatos anteriores validados são a biblioteca de componentes do método. Nada começa do zero sem motivo.
8. **Versionar e registrar decisões.** Mudança de requisito gera nova versão e registro do porquê. O histórico é parte do artefato.

## 3. Papéis

| Papel | Equivalente em software | Responsabilidade no método |
|---|---|---|
| Demandante (cliente) | Cliente / product owner | Apresenta o problema, valida requisitos e critérios de aceitação, aceita a solução (aceitação do cliente) |
| Analista de requisitos da contratação | Analista de requisitos | Conduz a elicitação, especifica requisitos, mantém a rastreabilidade |
| Equipe de planejamento | Time de desenvolvimento | Produz ETP, mapa de riscos, pesquisa de preços e TR |
| Agente de contratação / pregoeiro | Release manager | Conduz a seleção do fornecedor conforme a especificação |
| Assessoria jurídica | Revisão de conformidade | Verifica legalidade dos artefatos |
| Fiscal / gestor do contrato | Operação / suporte | Verifica os critérios de aceitação na execução, registra lições aprendidas |
| Mercado (fornecedores) | Ambiente de implantação | Informa viabilidade, preços e alternativas na fase de modelagem |
| Agente de IA | Ferramenta de apoio | Elicita por roteiro, redige a partir dos requisitos, confere consistência — sem inventar dados e sem decidir pelo cliente |

Regra de ouro dos papéis: **quem pede não especifica sozinho, e quem especifica não valida sozinho**. O demandante é autoridade sobre o problema; a equipe de planejamento é autoridade sobre a solução e sua conformidade.

## 4. Ciclo de vida

Cada fase tem entradas, atividades, artefato de saída e um critério de passagem (*gate*). Não se avança com pendência crítica aberta; pendência não crítica entra no registro de pendências com responsável e prazo.

### Fase 0 — Triagem e enquadramento

- **Entradas:** demanda inicial, PCA, disponibilidade orçamentária preliminar.
- **Atividades:** identificar o tipo de contratação (bem comum, serviço contínuo, TIC, obra, contratação direta), a modalidade provável e o nível de complexidade; decidir o rigor do método proporcional ao risco e ao valor.
- **Saída:** ficha de enquadramento.
- **Gate:** demanda está no PCA (ou justificativa para inclusão) e tem responsável demandante identificado.

### Fase 1 — Elicitação

- **Entradas:** DFD, ficha de enquadramento.
- **Atividades:** entrevista guiada com o demandante seguindo roteiro por tipo de objeto; levantamento de usuários afetados, situação atual, impacto de não contratar, quantitativos e sua origem, prazos, locais, restrições e como o sucesso será medido.
- **Saída:** ata de elicitação validada pelo demandante.
- **Gate:** o problema está descrito sem mencionar a solução; todo quantitativo tem origem declarada ou pendência registrada.

### Fase 2 — Análise e especificação de requisitos

- **Entradas:** ata de elicitação, normas e manuais aplicáveis.
- **Atividades:** classificar requisitos (seção 5), resolver conflitos, priorizar, definir critérios de aceitação, identificar requisitos derivados de norma ou jurisprudência.
- **Saída:** Documento de Requisitos da Contratação (DRC), validado pelo demandante.
- **Gate:** todo requisito relevante é testável e tem origem rastreável; requisitos conflitantes foram resolvidos ou escalados.

### Fase 3 — Modelagem da solução (alternativas e mercado)

- **Entradas:** DRC.
- **Atividades:** levantar alternativas (comprar, contratar serviço, locar, executar internamente, não contratar), consultar o mercado, avaliar viabilidade, riscos e custo total de cada alternativa.
- **Saída:** análise de alternativas que fundamenta o ETP.
- **Gate:** a solução escolhida atende aos requisitos prioritários e as alternativas descartadas têm motivo registrado.

### Fase 4 — Projeto dos artefatos

- **Entradas:** DRC, análise de alternativas.
- **Atividades:** elaborar ETP, mapa de riscos, pesquisa de preços e TR a partir dos requisitos — não a partir de modelos copiados. Cada seção dos artefatos referencia os requisitos que atende.
- **Saída:** minutas de ETP, mapa de riscos, pesquisa de preços e TR, com matriz de rastreabilidade atualizada.
- **Gate:** nenhum `[PREENCHER: ...]` crítico aberto; quantitativos e valores consistentes entre os artefatos.

### Fase 5 — Testes e validação

- **Entradas:** minutas da fase 4.
- **Atividades:** aplicar a bateria de testes da seção 8: completude, consistência, conformidade legal, viabilidade de mercado, simulação de impugnação e teste de fiscalização.
- **Saída:** relatório de validação com defeitos encontrados e correções aplicadas.
- **Gate:** zero defeito crítico; defeitos menores registrados com decisão explícita.

### Fase 6 — Aceitação e aprovação

> No método, esta fase é a **aceitação** pelo demandante e a **aprovação** pela autoridade. O termo *homologação* fica reservado à homologação do resultado da licitação (fase 7), para evitar ambiguidade.

- **Entradas:** artefatos validados.
- **Atividades:** demandante confirma que a solução especificada resolve o problema; jurídico confirma conformidade; autoridade aprova.
- **Saída:** artefatos aprovados e versionados (versão de publicação).
- **Gate:** assinaturas de validação do demandante e de aprovação da autoridade.

### Fase 7 — Implantação (seleção e contratação)

- **Entradas:** artefatos aprovados (versão de publicação).
- **Atividades:** publicação do edital, condução da disputa, julgamento, homologação do resultado e formalização do contrato.
- **Saída:** contrato assinado.
- **Gate:** o contrato reproduz fielmente os requisitos e critérios de aceitação do TR — divergência é defeito, não detalhe.

### Fase 8 — Operação e manutenção (execução e lições aprendidas)

- **Entradas:** contrato, matriz de rastreabilidade.
- **Atividades:** fiscalização pelos critérios de aceitação definidos na fase 2; aplicação de IMR/glosa quando cabível; registro de ocorrências; ao final (ou a cada ciclo), retrospectiva: o que o requisito previu, o que aconteceu, o que muda no próximo ciclo.
- **Saída:** relatório de lições aprendidas, que alimenta o catálogo de requisitos e os roteiros de elicitação.
- **Gate:** lições registradas e incorporadas à base de conhecimento.

## 5. Tipos de requisito

| Tipo | Pergunta que responde | Exemplos |
|---|---|---|
| Necessidade | Qual problema resolvemos? | Reduzir fila de atendimento; manter prédio limpo e utilizável |
| Funcional | O que a solução deve fazer/entregar? | Quantidade, desempenho, prazo, local, frequência |
| Não funcional | Como deve se comportar? | Garantia, nível de serviço, sustentabilidade, acessibilidade, sigilo |
| Restrição | Quais limites não podemos violar? | Orçamento, PCA, prazo legal, padronização, vedação normativa |
| Conformidade | O que a norma/jurisprudência exige? | Elementos obrigatórios do ETP e do TR, critérios de habilitação proporcionais |
| Aceitação | Como saberemos que deu certo? | Indicador, meta, método de medição, consequência do descumprimento |

### Modelo de registro de requisito

```text
ID: REQ-001
Tipo: funcional
Descrição: <o que deve ser entregue, de forma verificável>
Origem: <ata de elicitação / norma / jurisprudência / lição aprendida>
Justificativa: <por que este requisito existe>
Critério de aceitação: <como se verifica, com meta e método de medição>
Prioridade: essencial | importante | desejável
Artefatos afetados: <ETP seção X, TR cláusula Y, edital item Z, fiscalização>
Status: proposto | validado | alterado | removido
```

Prioridade usa três níveis, no espírito do MoSCoW: **essencial** (sem ele a contratação não resolve o problema), **importante** (degrada a solução) e **desejável** (melhora, mas pode cair sem comprometer).

## 6. Catálogo de artefatos

| Artefato | Fase | Função no método |
|---|---|---|
| Ficha de enquadramento | 0 | Classifica a contratação e define o rigor do processo |
| DFD | 0–1 | Formaliza a demanda inicial do cliente |
| Ata de elicitação | 1 | Registra o entendimento do problema validado pelo cliente |
| Documento de Requisitos da Contratação (DRC) | 2 | Especificação validada: a fonte única da verdade da contratação |
| ETP | 3–4 | Justifica a solução escolhida entre alternativas |
| Mapa de riscos | 4 | Riscos da contratação e do contrato, com tratamento |
| Pesquisa de preços | 4 | Estimativa de valor com fontes e método registrados |
| TR | 4 | Especificação executável do objeto e das obrigações |
| Matriz de rastreabilidade | 2–8 | Liga necessidade → requisito → artefatos → fiscalização |
| Relatório de validação | 5 | Resultado dos testes e defeitos corrigidos |
| Edital e minuta de contrato | 7 | Publicação e formalização fiéis à especificação |
| Relatório de lições aprendidas | 8 | Fecha o ciclo e melhora o método |

Referências normativas de partida: Lei nº 14.133/2021 (ETP no art. 18; TR definido no art. 6º, XXIII), IN SEGES/ME nº 58/2022 (ETP), IN SEGES/ME nº 81/2022 (TR), IN SEGES/ME nº 65/2021 (pesquisa de preços) e, para serviços com dedicação exclusiva, IN SEGES/MP nº 5/2017. Manuais de referência: *Licitações & Contratos: Orientações e Jurisprudência do TCU* (5ª ed., 2025) e *Instrumento de Padronização dos Procedimentos de Contratação* (AGU/MGI, fev/2024, contratações comuns).

## 7. Matriz de rastreabilidade

A matriz é o instrumento central de controle de qualidade do método. Exemplo ilustrativo:

| Necessidade | Requisito | ETP | TR | Edital/contrato | Fiscalização |
|---|---|---|---|---|---|
| NEC-01: prédio utilizável todos os dias letivos | REQ-001: limpeza diária das áreas listadas, antes das 7h | Seção de quantitativos e solução | Cláusula de execução e frequência | Obrigação da contratada | Checklist diário do fiscal; IMR indicador de área não limpa |
| NEC-02: não faltar material de higiene | REQ-002: reposição de materiais até o dia 5 de cada mês | Seção de insumos | Cláusula de materiais | Obrigação da contratada | Conferência de entrega; glosa do não entregue |

Regras da matriz:

- Requisito sem necessidade de origem é candidato a remoção (escopo sem dono).
- Necessidade sem requisito é problema não resolvido.
- Requisito essencial sem critério de fiscalização é promessa sem verificação.
- Mudança em qualquer coluna obriga revisar as demais.

## 8. Testes e validação

Analogia direta com testes de software, aplicados antes da publicação:

| Teste | O que verifica |
|---|---|
| Completude | Todos os elementos obrigatórios do ETP/TR estão presentes e preenchidos; nenhum `[PREENCHER: ...]` crítico |
| Consistência | Quantitativos, prazos, valores e especificações batem entre DRC, ETP, TR, edital e minuta |
| Conformidade | Artefatos atendem à Lei nº 14.133/2021, às INs aplicáveis e à jurisprudência do TCU sobre o tema |
| Restritividade | Cada exigência que limita a competição tem justificativa ligada a um requisito essencial |
| Viabilidade de mercado | Existe fornecedor capaz de atender; o preço estimado é compatível com o mercado |
| Simulação de impugnação | Leitura adversarial do edital: onde um licitante impugnaria, onde o TCU apontaria falha |
| Teste de fiscalização | O fiscal consegue, só com o contrato na mão, medir cada critério de aceitação e aplicar a consequência prevista |
| Aceitação do cliente | O demandante reconhece, nos artefatos, a solução do problema que ele apresentou |

**Definition of Ready** (para começar a redigir): DRC validado pelo demandante, quantitativos com origem, restrições conhecidas.  
**Definition of Done** (para publicar): bateria de testes aprovada, matriz de rastreabilidade completa, aceitação do demandante e aprovação da autoridade registradas.

## 9. Gestão de mudanças e versões

- Requisito alterado depois da validação gera nova versão do DRC e registro: o que mudou, quem pediu, por quê e quais artefatos foram impactados.
- Artefatos publicados são imutáveis; correção segue o rito formal (errata, republicação, aditivo), nunca edição silenciosa.
- Pendências e decisões ficam em registro único por contratação — o equivalente ao backlog e ao registro de decisões de arquitetura (ADR) em software.

## 10. Base de conhecimento e automação

O método se apoia em ativos já existentes:

- **Repositório `licitacoes-leis`** — normas vigentes da Lei nº 14.133/2021, acórdãos e boletins do TCU e manuais oficiais (TCU 5ª ed. 2025; Instrumento AGU/MGI fev/2024). É a fonte dos requisitos de conformidade.
- **Gerador de ETP** ([licitacoesifma/gerador-etp](https://github.com/licitacoesifma/gerador-etp)) — produz as 16 seções do ETP (formato ETP Digital) a partir do DFD, marcando `[PREENCHER: ...]` no que falta. No método, ele passa a receber o DRC validado como entrada, o que deve reduzir drasticamente os campos pendentes.
- **Sistema de glosa de limpeza** — exemplo da fase 8: critério de aceitação medido na execução, com memória de cálculo e fundamento no TR.

Evolução natural: roteiro de elicitação conduzido por agente de IA, geração dos artefatos a partir do DRC, conferência automática de consistência e de conformidade contra a base de conhecimento, e matriz de rastreabilidade gerada junto com os artefatos.

## 11. MVP — primeiro ciclo

Escopo deliberadamente pequeno, para validar o método num caso real antes de expandir:

- **Tipo de contratação:** comum (bens e serviços comuns), coberto pelo Instrumento AGU/MGI.
- **Artefatos do MVP:** roteiro de elicitação, ata de elicitação, DRC, ETP (via gerador existente), matriz de rastreabilidade e checklist de validação.
- **Fora do MVP:** obras e engenharia, TIC, serviços contínuos com dedicação exclusiva (entram no ciclo seguinte, aproveitando o caso da limpeza), diálogo competitivo e contratação direta.

Critério de sucesso do MVP: uma contratação real conduzida do DFD ao ETP validado, com zero `[PREENCHER: ...]` crítico, matriz completa e validação do demandante registrada — em tempo menor ou igual ao processo atual.

## 12. Métricas do método

- Tempo de ciclo do DFD ao edital publicado.
- Número de retrabalhos por artefato (devoluções para correção).
- Campos `[PREENCHER: ...]` por ETP gerado.
- Impugnações e pedidos de esclarecimento por certame, e quantos procedem.
- Apontamentos de auditoria/TCU sobre os artefatos.
- Satisfação do demandante na aceitação dos artefatos e após a execução.
- Glosas e sanções aplicadas por descumprimento de requisito previsto (sinal de requisito bem especificado e fiscalizado) versus problemas sem previsão contratual (sinal de falha de elicitação).

## 13. Roadmap

1. **Ciclo 1 (MVP):** roteiro de elicitação + DRC + matriz + checklist para contratação comum; validar num caso real.
2. **Ciclo 2:** TR gerado a partir do DRC; testes automáticos de consistência entre artefatos.
3. **Ciclo 3:** serviços contínuos com dedicação exclusiva (planilha de custos, IMR, glosa) e TIC.
4. **Ciclo 4:** base de requisitos reutilizáveis por objeto frequente e lições aprendidas alimentando os roteiros.

## 14. Decisões pendentes

- Nome definitivo do método e onde ele mora (repositório próprio ou pasta no `licitacoes-leis`).
- Formato do DRC: documento Markdown versionado, formulário ou saída do agente de elicitação.
- Quem conduz a elicitação no piloto: o próprio demandante com o agente, ou a equipe de planejamento com o roteiro.
- Caso real escolhido para o piloto do MVP.

## 15. Fundamentação nas fontes do repositório

Esta seção registra de onde cada parte do método sai nas fontes já reunidas no repositório [`licitacoes-leis`](https://github.com/licitacoesifma/licitacoes-leis), e separa o que é **exigência ou orientação das fontes** do que é **proposta do método** (analogia com engenharia de software). Caminhos abaixo são relativos à raiz do repositório.

### 15.1 Fontes utilizadas

| Fonte | Arquivo no repositório |
|---|---|
| Lei nº 14.133/2021 | `leis/lei-14133-2021.md` |
| Decreto nº 10.947/2022 (PCA e DFD) | `decretos/dec-10947-2022-pca.md` |
| IN SEGES nº 58/2022 (ETP) | `instrucoes-normativas/in-58-2022-etp.md` |
| IN SEGES/ME nº 81/2022 (TR) | `instrucoes-normativas/in-81-2022-tr.md` |
| IN SEGES/ME nº 65/2021 (pesquisa de preços) | `instrucoes-normativas/in-65-2021-pesquisa-precos.md` |
| TCU, *Licitações & Contratos: Orientações e Jurisprudência do TCU*, 5ª ed., 2025 | `manuais/manual-tcu-licitacoes-contratos-5ed-2025.md` |
| AGU/MGI, *Instrumento de Padronização dos Procedimentos de Contratação*, fev/2024 | `manuais/instrumento-padronizacao-procedimentos-contratacao-agu-mgi-2024.md` |

### 15.2 O ciclo de vida já existe nas fontes — o método o organiza

- O Manual do TCU adota o conceito de **metaprocesso de contratação pública**: planejamento de cada contratação, seleção de fornecedores e gestão de contratos, com gestão de riscos ao longo de todas as etapas (cap. 3, p. 130–132). O planejamento recebe como insumo a necessidade, avalia soluções no ETP, especifica a escolhida no TR e pode terminar em edital, em contratação direta ou até em declaração de inviabilidade.
- O Instrumento AGU/MGI descreve a fase de planejamento na mesma sequência adotada aqui: formalização da demanda, ETP, gerenciamento de riscos, pesquisa de preços, TR, edital e anexos.
- A Lei nº 14.133/2021, art. 18, define a fase preparatória como planejamento compatível com o PCA e com as leis orçamentárias, abordando considerações técnicas, mercadológicas e de gestão — incluindo descrição da necessidade fundamentada em ETP (I), definição do objeto por TR (II), condições de execução e pagamento (III), orçamento estimado (IV), edital (V), minuta de contrato (VI) e análise dos riscos (X).
- **Proporcionalidade do rigor** (fase 0 do método): o Manual do TCU registra que o nível de detalhamento de cada artefato do planejamento deve ser proporcional ao nível de risco associado ao objeto (cap. 4, p. 222). Na mesma linha, a IN 58/2022, art. 14, faculta ou dispensa o ETP em hipóteses específicas, e a IN 81/2022, art. 11, dispensa o TR em casos delimitados — a triagem do método deve verificar essas hipóteses antes de exigir o ciclo completo.

### 15.3 Problema antes da solução

- Lei nº 14.133/2021, art. 18, § 1º: o ETP deve **evidenciar o problema a ser resolvido e a sua melhor solução**, permitindo avaliar a viabilidade técnica e econômica; o inciso I exige a descrição da necessidade considerado o problema sob a perspectiva do interesse público.
- IN 58/2022, art. 6º: o ETP evidencia o problema e a melhor solução, com avaliação de viabilidade técnica, socioeconômica e ambiental.
- Instrumento AGU/MGI, seção do ETP: identificar a necessidade é o primeiro aspecto do estudo, para refletir sobre os motivos da solicitação e investigar a necessidade final, que pode ser distinta mesmo quando o objeto indicado pelo requisitante é o mesmo; compreender o problema sob outra perspectiva pode revelar soluções mais propícias no levantamento de mercado.
- Decreto nº 10.947/2022, art. 2º, IV: o DFD é o documento em que a área requisitante evidencia e detalha a necessidade de contratação; o art. 8º lista seu conteúdo (justificativa da necessidade, quantidade considerada a expectativa de consumo anual, estimativa preliminar de valor, vinculação com outros DFDs, entre outros) e o art. 9º prevê sua análise e complementação pela área técnica.

### 15.4 Papéis

- IN 58/2022, art. 3º, V a VII, e IN 81/2022, art. 3º, III a V, definem **requisitante** (identifica a necessidade e a requer), **área técnica** (conhecimento técnico-operacional, analisa o DFD e compila necessidades de mesma natureza) e **equipe de planejamento da contratação** (competências para todas as etapas do planejamento).
- IN 58/2022, art. 8º, e IN 81/2022, art. 8º: ETP e TR são elaborados conjuntamente por área técnica e requisitante ou pela equipe de planejamento — fundamento da regra do método de que quem pede não especifica sozinho.
- Lei nº 14.133/2021, art. 5º, inclui **segregação de funções** entre os princípios; o art. 7º, § 1º, veda designar o mesmo agente para funções simultâneas mais suscetíveis a riscos.
- Instrumento AGU/MGI: após o DFD, cabe a designação formal da equipe de planejamento pela autoridade competente, com servidores que reúnam conhecimentos sobre aspectos técnicos e de uso do objeto; o modelo de portaria prevê integrante requisitante e integrante administrativo.
- Lei nº 14.133/2021, art. 53: ao final da fase preparatória, o processo segue para controle prévio de legalidade pelo órgão de assessoramento jurídico; encerrada a instrução técnica e jurídica, a autoridade determina a divulgação do edital (§ 3º) — fundamento das fases 5 e 6 do método.
- Lei nº 14.133/2021, art. 117: a execução do contrato é acompanhada e fiscalizada por fiscais especialmente designados — fundamento do papel de fiscalização na fase 8.

### 15.5 Requisitos e seus tipos

- **Requisitos da contratação** são elemento expresso do ETP (Lei nº 14.133/2021, art. 18, § 1º, III) e do TR (art. 6º, XXIII, d; IN 81/2022, art. 9º, IV).
- IN 58/2022, art. 9º, II: os requisitos devem ser os **necessários e suficientes à escolha da solução**, prevendo critérios e práticas de sustentabilidade e padrões mínimos de qualidade e desempenho — base dos requisitos funcionais e não funcionais do método.
- **Restritividade**: IN 58/2022, art. 9º, § 2º — se o levantamento de mercado indicar quantidade restrita de fornecedores, deve-se verificar se os requisitos que limitam a participação são realmente indispensáveis, flexibilizando-os sempre que possível. E o § 3º manda privilegiar os objetivos da contratação (art. 11 da Lei) em detrimento de exigências meramente formais.
- **Quantitativos com evidência**: Lei nº 14.133/2021, art. 18, § 1º, IV, e IN 58/2022, art. 9º, V — estimativas de quantidades acompanhadas de memórias de cálculo e documentos de suporte, considerando interdependências e economia de escala.
- **Resultados pretendidos**: art. 18, § 1º, IX, da Lei e IN 58/2022, art. 9º, X — demonstrativo em termos de economicidade e melhor aproveitamento de recursos; é a âncora normativa dos critérios de aceitação do método, complementada no TR pelos critérios de medição e pagamento (art. 6º, XXIII, g, da Lei; IN 81/2022, art. 9º, VII) e pelo modelo de gestão do contrato (art. 6º, XXIII, f; IN 81/2022, art. 9º, VI).
- **Alternativas**: art. 18, § 1º, V, da Lei e IN 58/2022, art. 9º, III — levantamento de mercado como análise das alternativas possíveis, incluindo contratações similares de outros órgãos, audiência ou consulta pública, compra versus locação e opções logísticas menos onerosas.
- **Reuso**: IN 58/2022, art. 12, manda pesquisar ETPs de outras unidades no Sistema ETP Digital para identificar soluções semelhantes; o art. 10, III, manda avaliar contratações anteriores de necessidade idêntica ou semelhante para melhorar a performance contratual — fundamento normativo do princípio de reusar padrões e das lições aprendidas.
- **Padronização**: Lei nº 14.133/2021, art. 19, prevê catálogo eletrônico de padronização e modelos de minutas; IN 81/2022, art. 9º, § 3º, exige justificativa escrita para não utilizar os modelos de TR — base do princípio de reusar padrões com desvio justificado.

### 15.6 Artefatos

- **ETP**: elementos no art. 18, § 1º, da Lei e no art. 9º da IN 58/2022; conteúdo mínimo obrigatório e justificativa para os demais elementos no art. 18, § 2º, da Lei e no art. 9º, § 1º, da IN 58/2022. Elaborado no Sistema ETP Digital (IN 58/2022, art. 4º) e alinhado ao PCA e ao Plano Diretor de Logística Sustentável (art. 7º).
- **TR**: parâmetros e elementos no art. 6º, XXIII, da Lei e no art. 9º da IN 81/2022. A IN 81/2022, art. 6º, estabelece que o TR, **a partir do ETP**, define o objeto para atendimento da necessidade, e o § 2º o coloca como referência para análise de conformidade da proposta do licitante provisoriamente vencedor — fundamento da cadeia ETP → TR → julgamento.
- **Pesquisa de preços**: IN 65/2021, art. 3º, exige documento com objeto, responsáveis, fontes, série de preços, método estatístico, justificativas e memória de cálculo; o art. 4º manda observar as condições comerciais praticadas (prazos, locais, quantidade, pagamento, fretes, garantias); o art. 5º define os parâmetros e prioriza sistemas oficiais e contratações similares (§ 1º); o art. 6º fixa média, mediana ou menor valor sobre três ou mais preços, desconsiderados os inexequíveis, inconsistentes e excessivamente elevados.
- **Riscos**: Lei nº 14.133/2021, art. 18, X (análise dos riscos que possam comprometer o sucesso da licitação e a boa execução contratual) e art. 169 (práticas contínuas e permanentes de gestão de riscos e controle preventivo). O Instrumento AGU/MGI detalha o mapa de riscos e manda atualizá-lo ao final do ETP, ao final do TR, após a seleção do fornecedor e após eventos relevantes — e adverte que mapa de riscos não se confunde com a cláusula de matriz de riscos do contrato (art. 6º, XXVII, e art. 22 da Lei).
- **Lista de verificação**: o Instrumento AGU/MGI recomenda juntá-la ao final da instrução indicando as folhas ou o documento onde se comprova cada requisito, em vez de simples “sim” ou “não” — é a prática das fontes mais próxima da rastreabilidade proposta pelo método.

### 15.7 O que é proposta do método, sem correspondente direto nas fontes

Estes elementos vêm da analogia com engenharia de software e não são artefatos ou exigências normativas; devem ser apresentados como desenho do método, não como obrigação legal:

- **Ata de elicitação e entrevista guiada** — as fontes preveem DFD, análise pela área técnica e elaboração conjunta, mas não um roteiro de entrevista com o demandante.
- **Documento de Requisitos da Contratação (DRC)** — as fontes tratam requisitos como elemento do ETP e do TR; o DRC como documento prévio, validado pelo cliente e fonte única da verdade, é criação do método.
- **Matriz de rastreabilidade** necessidade → requisito → ETP → TR → edital/contrato → fiscalização — as fontes exigem referências pontuais (TR a partir do ETP, lista de verificação com localização da comprovação), mas não a matriz completa.
- **Gates de fase, Definition of Ready/Done e bateria de testes** (incluindo simulação de impugnação e teste de fiscalização) — formalização do método sobre controles que as fontes preveem de forma dispersa (controle prévio de legalidade, lista de verificação, análise de riscos).
- **Validação/aceitação pelo demandante** como ato expresso sobre requisitos e critérios de aceitação — as fontes preveem participação do requisitante na elaboração e aprovação pela autoridade, não essa aceitação específica.
- **Métricas do método e gestão de mudanças/versionamento** dos artefatos de planejamento — proposta de gestão, sem correspondente normativo direto.
