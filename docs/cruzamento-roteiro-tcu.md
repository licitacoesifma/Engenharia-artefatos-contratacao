# Cruzamento do roteiro de elicitação com as questões do Manual do TCU

Data: 15/12/2026. Situação: as 6 propostas da seção 5 foram **aprovadas pelo Kristiano e aplicadas em 15/12/2026** no roteiro, no JSON do roteiro, no app e no mapeamento para o DRC. As seções 3 a 5 registram o cruzamento como foi feito antes das mudanças; a cobertura depois da aplicação está na seção 7.

**Fonte:** TCU, *Licitações e Contratos: Orientações e Jurisprudência do TCU*, 5ª ed., 2025 (versão 4.0). PDF: https://portal.tcu.gov.br/uploads/Manual_de_Licitacoes_e_Contratos_5a_edicao_versao_4_0_1d0589214f.pdf (página da publicação: https://portal.tcu.gov.br/publicacoes-institucionais/cartilha-manual-ou-tutorial/licitacoes-e-contratos-orientacoes-e-jurisprudencia-do-tcu).

As listas transcritas, com página, quadro e item, estão em `docs/fontes/tcu-manual-questoes-etp.md`.

## 1. O que foi encontrado

Ao contrário do que se supunha, nesta versão do manual as listas não estão em figuras: são texto, e foram extraídas com `pdftotext`, conferidas por OCR e pela imagem das páginas.

| Lista | Local | Questões |
|---|---|---|
| L1 | Item 4.1.1, p. 243, "deve responder a questões como:" | 4 (a–d) |
| L2 | Quadro 84, Acórdão 4039/2020-TCU-Plenário, p. 240 (antes do item 4.1) | 4 (I–IV) |
| L3 | Quadro 100, item 4.1.5, Acórdão 1567/2018-TCU-Plenário, p. 265 | 4 (i–iv) |
| **Total** | | **12** |

## 2. Critério de classificação

- **Coberta:** alguma pergunta do roteiro pede diretamente a informação da questão do TCU.
- **Parcialmente coberta:** o roteiro toca no tema, mas não pede um aspecto relevante da questão (por exemplo, pergunta o impacto, mas não o interesse público; pergunta se pode dividir, mas não cada teste do parcelamento).
- **Não coberta:** nenhuma pergunta do roteiro trata do tema.

O cruzamento considera o que o demandante responde. O levantamento formal de mercado continua sendo tarefa da equipe de planejamento; o bloco G colhe só a visão do demandante.

## 3. Resultado

| # | Questão do TCU (resumo fiel) | Lista | Classificação | Perguntas do roteiro |
|---|---|---|---|---|
| 1 | Qual é o problema que se pretende resolver? | L1-a | Coberta | B1 (e o aprofundamento de B1) |
| 2 | Quais são os atores interessados e quais as perspectivas desses atores sobre o problema? | L1-b | Parcialmente coberta | B2 pergunta quem é afetado e quantos, mas não as perspectivas de cada ator; T4 pergunta quem mais usa e deveria ser ouvido |
| 3 | Qual é o interesse público a ser atendido? | L1-c | Parcialmente coberta | B4 pergunta o impacto de nada contratar, o que ajuda a evidenciar o interesse público, mas nenhuma pergunta o nomeia |
| 4 | Quais os resultados e os benefícios que serão alcançados ao resolvê-lo? | L1-d | Coberta | C1 (o que muda na prática); apoio em C2 e B4 |
| 5 | É tecnicamente viável dividir a solução? | L2-I | Parcialmente coberta | G5 pergunta se o objeto pode ser dividido "sem prejuízo", sem separar a viabilidade técnica |
| 6 | É economicamente viável dividir a solução? | L2-II | Parcialmente coberta | G5, mesma pergunta genérica |
| 7 | Não há perda de escala ao dividir a solução? | L2-III | Coberta | G5 ("Ganharia ou perderia escala?"); apoio em E6 |
| 8 | Há o melhor aproveitamento do mercado e ampliação da competitividade ao dividir a solução? | L2-IV | Parcialmente coberta | G5 não pergunta sobre competitividade; G3 conta fornecedores, mas não liga isso à divisão |
| 9 | Quais empresas atuam no mercado da solução pretendida? | L3-i | Parcialmente coberta | G3 pergunta se conhece fornecedores e quantos, aproximadamente, mas não quais são |
| 10 | Como essas empresas atuam, quais são seus modelos de licenciamento (formas de oferta, contratação ou cobrança)? | L3-ii | Não coberta | — (G2 compara comprar, locar, contratar serviço ou fazer internamente, mas pelo lado da Administração, não dos modelos praticados pelo mercado) |
| 11 | Qual a sistemática utilizada por essas empresas para formação de preços? | L3-iii | Parcialmente coberta | G4 pede referência de preço, fonte e data, mas não como o preço é formado (por unidade, por usuário, por licença, mensalidade etc.) |
| 12 | Qual a opção mais adequada ao atendimento das necessidades? | L3-iv | Coberta | G2 (forma de atendimento e por quê); apoio em G1 |

**Totais:** 12 questões — **4 cobertas** (1, 4, 7, 12), **7 parcialmente cobertas** (2, 3, 5, 6, 8, 9, 11) e **1 não coberta** (10).

## 4. Principais lacunas

1. **Perspectiva dos atores (L1-b).** O roteiro conta quem é afetado, mas não pergunta como cada grupo vê o problema. Usuários, executores e gestores podem descrever necessidades diferentes.
2. **Interesse público (L1-c).** A lei pede a necessidade "sob a perspectiva do interesse público" (art. 18, § 1º, I). O roteiro chega perto pelo impacto (B4), mas não pede que o demandante diga qual interesse público será atendido.
3. **Parcelamento (L2).** G5 junta numa só pergunta os quatro testes do Acórdão 4039/2020. Ficam implícitos a viabilidade técnica, a viabilidade econômica e o efeito sobre a competitividade.
4. **Modelos de oferta do mercado (L3).** É a maior lacuna: o roteiro não pergunta como os fornecedores oferecem, licenciam ou cobram a solução, e só em parte pergunta quem são eles e como formam preço. No caso julgado pelo Acórdão 1567/2018, foi justamente a falta dessa análise no ETP que o TCU apontou.

## 5. Perguntas propostas (aprovadas e aplicadas em 15/12/2026)

As propostas abaixo foram aprovadas e aplicadas em 15/12/2026. O desdobramento de G5 recebeu os IDs G5a (viabilidade técnica), G5b (viabilidade econômica), G5c (perda de escala) e G5d (mercado e competição).

| ID sugerido | Bloco | Pergunta proposta | Trata | Origem proposta | Tipo |
|---|---|---|---|---|---|
| B2 (ajuste) | B | Manter B2 e acrescentar: "Como cada grupo afetado vê o problema? As visões são diferentes?" | 2 | Técnica de engenharia de requisitos: identificação de partes interessadas e de seus pontos de vista. Apoio: Manual do TCU, 5ª ed., item 4.1.1, alínea b | Técnica |
| B7 | B | "Qual interesse público será atendido ao resolver esse problema?" | 3 | Lei nº 14.133/2021, art. 18, caput, I, e § 1º, I (necessidade sob a perspectiva do interesse público); IN SEGES nº 58/2022, art. 9º, I | Norma |
| G5 (ajuste) | G | Desdobrar G5 em quatro verificações: é tecnicamente viável dividir? É economicamente viável dividir? Há perda de escala? A divisão aproveita melhor o mercado e amplia a competição? | 5, 6, 8 | Lei nº 14.133/2021, art. 18, § 1º, VIII, art. 40, §§ 2º e 3º, e art. 47, § 1º. Apoio: Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8 (Manual do TCU, p. 240) | Norma |
| G3 (ajuste) | G | Trocar "Quantos, aproximadamente?" por "Quais são e quantos são, aproximadamente?" | 9 | IN SEGES nº 58/2022, art. 9º, III (levantamento de mercado). Apoio: Acórdão 1567/2018-TCU-Plenário | Norma |
| G6 | G | "Como os fornecedores costumam oferecer essa solução: venda, locação, assinatura, licença, serviço por demanda? Há modelos diferentes no mercado?" | 10 | IN SEGES nº 58/2022, art. 9º, III, c (avaliar compra, locação ou acesso a bens e prospectar arranjos inovadores). Apoio: Acórdão 1567/2018-TCU-Plenário, Voto, item 20 | Norma |
| G7 | G | "Como o preço costuma ser formado nesse mercado: por unidade, por usuário, por licença, por mensalidade, por hora?" | 11 | Lei nº 14.133/2021, art. 18, § 1º, VI; IN SEGES/ME nº 65/2021. Apoio: Acórdão 1567/2018-TCU-Plenário | Norma |
| — | G | A questão 12 já está coberta por G2; nenhuma mudança proposta. | 12 | — | — |

Observação sobre G6 e G7: o demandante pode não conhecer o mercado. Pela regra 4 do roteiro ("não inventar"), a resposta "não sei" viraria pendência para a equipe de planejamento, que faz o levantamento formal.

## 6. Origem das perguntas (resumo antes das mudanças)

Foram classificados 72 itens: triagem T1–T5, 48 perguntas A1–J4, 8 adicionais do bloco D, 4 passos do bloco K e 7 sinais de alerta.

| Tipo de origem | Itens |
|---|---|
| Norma | 60 |
| Técnica | 7 (B2, B3, B5, F4, K1, K2, S6) |
| Prática | 5 (I5, K3, K4, S3, S4) |

Os 12 itens sem base normativa direta estão listados acima. O detalhe de cada um está na coluna "Origem" de `docs/roteiro-elicitacao-mvp.md` e nos campos `origem` e `tipo_origem` de `app/dados/roteiro_elicitacao.json`.

## 7. Aplicação das propostas e nova cobertura (15/12/2026)

Mudanças aplicadas:

| ID | Mudança |
|---|---|
| B2 | Passa a perguntar também: "Como cada grupo afetado vê o problema? As visões são diferentes?" |
| B7 | Nova: "Qual interesse público será atendido ao resolver esse problema?" |
| G3 | Passa a perguntar: "Conhece fornecedores que atendem? Quais são e quantos são, aproximadamente?" |
| G5a–G5d | G5 desdobrada em quatro perguntas: viabilidade técnica, viabilidade econômica, perda de escala e efeito sobre o mercado e a competição |
| G6 | Nova: "Como os fornecedores costumam oferecer essa solução: venda, locação, assinatura, licença, serviço por demanda? Há modelos diferentes no mercado?" |
| G7 | Nova: "Como o preço costuma ser formado nesse mercado: por unidade, por usuário, por licença, por mensalidade, por hora?" |

Rascunhos salvos antes da mudança com resposta na antiga G5 continuam carregando: a resposta vai para G5a, com uma observação indicando a origem.

Nova cobertura, com o mesmo critério da seção 2:

| # | Questão do TCU | Antes | Depois | Perguntas do roteiro |
|---|---|---|---|---|
| 1 | Problema a resolver | Coberta | Coberta | B1 |
| 2 | Atores interessados e suas perspectivas | Parcialmente coberta | Coberta | B2 (agora pergunta também como cada grupo vê o problema); apoio em T4 |
| 3 | Interesse público a ser atendido | Parcialmente coberta | Coberta | B7; apoio em B4 |
| 4 | Resultados e benefícios | Coberta | Coberta | C1 |
| 5 | Viabilidade técnica de dividir | Parcialmente coberta | Coberta | G5a |
| 6 | Viabilidade econômica de dividir | Parcialmente coberta | Coberta | G5b |
| 7 | Perda de escala ao dividir | Coberta | Coberta | G5c; apoio em E6 |
| 8 | Mercado e competitividade ao dividir | Parcialmente coberta | Coberta | G5d |
| 9 | Quais empresas atuam no mercado | Parcialmente coberta | Coberta | G3 (agora pergunta quais são e quantos são) |
| 10 | Como as empresas atuam e seus modelos de licenciamento | Não coberta | Coberta | G6 |
| 11 | Sistemática de formação de preços | Parcialmente coberta | Coberta | G7; apoio em G4 |
| 12 | Opção mais adequada | Coberta | Coberta | G2 |

**Nova cobertura:** 12 questões — **12 cobertas**, 0 parcialmente cobertas e 0 não cobertas.

Ressalva: a cobertura é do roteiro de entrevista com o demandante. O demandante pode não conhecer o mercado (questões 9 a 11); nesse caso, pela regra 4 do roteiro, a resposta "não sei" vira pendência para a equipe de planejamento, que faz o levantamento formal. A cobertura também não substitui o teste do roteiro com demandantes reais.

Contagem depois das mudanças: 54 perguntas A1–J4 (eram 48), mais as 8 adicionais do bloco D. Itens com origem registrada: 78 (triagem 5, perguntas 54, adicionais 8, fechamento 4, sinais 7): 66 norma, 7 técnica e 5 prática.
