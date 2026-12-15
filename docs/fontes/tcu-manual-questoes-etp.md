# Listas de questões sobre o ETP no Manual do TCU

**Fonte:** Tribunal de Contas da União. *Licitações e Contratos: Orientações e Jurisprudência do TCU*, 5ª edição. Brasília: TCU, Secretaria-Geral da Presidência, 2025. Arquivo "versão 4.0".

- Página da publicação: https://portal.tcu.gov.br/publicacoes-institucionais/cartilha-manual-ou-tutorial/licitacoes-e-contratos-orientacoes-e-jurisprudencia-do-tcu
- PDF: https://portal.tcu.gov.br/uploads/Manual_de_Licitacoes_e_Contratos_5a_edicao_versao_4_0_1d0589214f.pdf
- Download feito em 15/12/2026. O PDF tem 1.046 páginas.

A 5ª edição é de 2025, não de 2024, conforme a folha de rosto do próprio manual.

## Como as listas foram localizadas

Na versão baixada, as listas **não estão em figuras**. Elas são texto do PDF:

- `pdftotext` extraiu as listas diretamente.
- `pdfimages -list` mostrou, nas páginas do capítulo do ETP, apenas as duas imagens de cabeçalho/rodapé por página; não há figura com texto.
- Mesmo assim, as páginas foram renderizadas com `pdftoppm` e lidas com OCR (`tesseract -l por`), e cada lista foi conferida olhando a imagem da página.

O OCR errou pouco: confundiu chamadas de nota de rodapé com caracteres (por exemplo, "atendido*''") e, na lista do Acórdão 1567/2018, leu "(i)" como "(3)" e "(iii)" como "(i)". Esses erros foram corrigidos pela imagem. Os colchetes "[órgão]" e as reticências entre colchetes "[...]" são do próprio manual.

Foram procuradas, em todo o PDF, as expressões "questões como", "perguntas a seguir", "responder a" e todas as linhas com "?". No capítulo do ETP (item 4.1, páginas impressas 239 a 306) há três listas de questões:

| Lista | Item do manual | Página impressa | Página do PDF | Onde está |
|---|---|---|---|---|
| L1 | 4.1.1 Descrição da necessidade da contratação | 243 | 252 | Texto corrido, introduzido por "deve responder a questões como:" |
| L2 | Antes do item 4.1 (Quadro 84 – Jurisprudência do TCU, Acórdão 4039/2020-TCU-Plenário, item 9.5.7.8) | 240 | 249 | Quadro de jurisprudência |
| L3 | 4.1.5 Levantamento de mercado (Quadro 100 – Jurisprudência do TCU, Acórdão 1567/2018-TCU-Plenário, Voto, item 20) | 265 | 274 | Quadro de jurisprudência |

Só a L1 usa a fórmula "responder a questões como". As listas L2 e L3 são perguntas citadas em acórdãos dentro dos quadros de jurisprudência do ETP; foram incluídas porque também são listas de questões sobre o planejamento da contratação.

## L1 — Item 4.1.1, página impressa 243

> deve responder a questões como:
>
> a) qual é o problema que se pretende resolver? Por exemplo, tempo de espera prolongado para a prestação de um serviço público e dificuldade de solicitar esse serviço;
>
> b) quais são os atores interessados na solução desse problema e quais as perspectivas desses atores sobre o problema? Por exemplo, área requisitante, servidores que atuam diretamente na prestação do serviço e usuários do serviço;
>
> c) qual é o interesse público a ser atendido? Como, por exemplo, aprimorar a prestação do serviço; e
>
> d) quais os resultados e os benefícios que serão alcançados ao resolvê-lo? A exemplo da redução do tempo de atendimento ou da disponibilização do serviço por meio de autoatendimento, e da possibilidade de prestação do serviço de forma digital, possibilitando que os usuários não necessitem se deslocar a uma repartição pública. Esses resultados e benefícios poderão ser comparados com o custo para resolver o problema.

## L2 — Quadro 84, Acórdão 4039/2020-TCU-Plenário, página impressa 240

> 9.5.7.8. avaliar se a solução é divisível ou não, levando em conta o mercado que a fornece e atentando que a solução deve ser parcelada quando as respostas a todas as quatro perguntas a seguir forem positivas: "(I) é tecnicamente viável dividir a solução? (II) é economicamente viável dividir a solução? (III) não há perda de escala ao dividir a solução? (IV) há o melhor aproveitamento do mercado e ampliação da competitividade ao dividir a solução? ";

## L3 — Quadro 100, Acórdão 1567/2018-TCU-Plenário, página impressa 265

> [Voto] 20. Caso o planejamento deste pregão tivesse sido adequado, o estudo técnico preliminar mostraria quais as formas e/ou modelos de licenciamento da solução pretendida existem no mercado e, dentre essas, qual(is) a(s) mais adequada(s) ao que o [órgão] buscava contratar. Ou seja, o ETP deveria ter avaliado, entre outras questões, as seguintes: (i) quais empresas atuam no mercado da solução pretendida pelo [órgão]; (ii) como essas empresas atuam, quais são seus modelos de licenciamento; (iii) qual a sistemática utilizada por essas empresas para formação de preços; e (iv) qual a opção mais adequada ao atendimento das necessidades do [órgão].

O cruzamento dessas questões com o roteiro de elicitação está em `docs/cruzamento-roteiro-tcu.md`.
