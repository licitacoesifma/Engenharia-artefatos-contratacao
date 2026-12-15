# Engenharia de Artefatos de Contratação

Método para produzir artefatos de licitação — DFD, ETP, mapa de riscos, pesquisa de preços, TR, edital e contrato — aplicando os métodos da engenharia de software, em especial a engenharia de requisitos: ouvir o cliente (demandante), analisar requisitos e entregar artefatos com qualidade verificável, em vez de software.

A ideia central: **o produto não é o documento; o produto é a contratação que resolve o problema do cliente**. O documento é a especificação dessa solução.

Este repositório também guarda o **sistema web (piloto)** que apoia o método. O sistema **prepara o conteúdo** para depois ser transcrito no ETP Digital e no TR Digital; ele não substitui esses sistemas oficiais.

## Documentos do método (pasta [`docs/`](docs/))

- [`docs/documento-base-metodo.md`](docs/documento-base-metodo.md) — documento-base do método (v0.2): princípios, papéis, ciclo de vida em 9 fases com critérios de passagem, tipos de requisito, catálogo de artefatos, matriz de rastreabilidade, bateria de testes, MVP, métricas, roadmap e fundamentação nas fontes normativas.
- [`docs/roteiro-elicitacao-mvp.md`](docs/roteiro-elicitacao-mvp.md) — roteiro de elicitação do MVP (v0.1): entrevista guiada com o demandante para contratações comuns, com 54 perguntas em 11 blocos, triagem, sinais de alerta, modelos de ata e de requisito, mapa para as seções do ETP e do TR e instruções para agente de IA condutor.
- [`docs/template-drc.md`](docs/template-drc.md) — template do Documento de Requisitos da Contratação (v0.1): problema, resultado esperado, requisitos por tipo, quantitativos com memória de cálculo, alternativas, restrições, riscos, fiscalização, matriz de rastreabilidade, pendências e validação.
- [`docs/checklist-validacao.md`](docs/checklist-validacao.md) — checklist de validação (v0.1): bateria de testes dos artefatos antes da aprovação — completude, consistência, conformidade, restritividade, mercado e preço, simulação de impugnação, teste de fiscalização e aceitação do cliente, com registro de defeitos.

## Conceitos centrais

- **Problema antes da solução** — o demandante pede um objeto; o método volta à necessidade, ao impacto de não contratar e a quem é afetado.
- **Documento de Requisitos da Contratação (DRC)** — especificação validada pelo cliente, fonte única da verdade que alimenta ETP e TR.
- **Matriz de rastreabilidade** — necessidade → requisito → ETP → TR → edital/contrato → critério de fiscalização.
- **Testes antes de publicar** — completude, consistência, conformidade, restritividade, viabilidade de mercado, simulação de impugnação e teste de fiscalização.

## Fundamentação

O método se apoia na Lei nº 14.133/2021, no Decreto nº 10.947/2022, nas INs SEGES nº 58/2022 (ETP), 81/2022 (TR) e 65/2021 (pesquisa de preços), no Manual de Licitações & Contratos do TCU (5ª ed., 2025) e no Instrumento de Padronização dos Procedimentos de Contratação da AGU/MGI (fev/2024). O mapeamento detalhado, separando exigência das fontes de proposta do método, está na seção 15 do documento-base. A base normativa completa fica no repositório [licitacoes-leis](https://github.com/licitacoesifma/licitacoes-leis). O gerador de ETP existente está em [gerador-etp](https://github.com/licitacoesifma/gerador-etp).

## Sistema web (piloto)

Decisões do piloto:

- **Streamlit** como interface; **sem banco de dados**. Os dados ficam só na sessão do navegador.
- O rascunho é **salvo baixando um JSON** e **retomado carregando esse JSON**.
- O resultado é um **PDF para assinatura** dos participantes.
- O código fica neste repositório; a hospedagem prevista é o Streamlit Community Cloud.

### Etapa 2: DFD, triagem, entrevista guiada, ata e DRC

O app segue o fluxo **Importar DFD (Compras.gov.br) → Triagem → Entrevista → Ata → DRC**, com as etapas na barra lateral e botões de avançar/voltar.

- **Importar DFD (Compras.gov.br)** — o requisitante elabora o DFD no Compras.gov.br. O app **não gera DFD nem PDF de DFD para assinatura**: recebe o upload do PDF do DFD exportado do Compras.gov.br e extrai, pelos rótulos e pela posição das colunas, o número do DFD, a área requisitante, a data da conclusão da contratação, a UASG, quem editou, a descrição sucinta do objeto, a justificativa da prioridade, a justificativa de necessidade, os itens de materiais e serviços, os responsáveis (com o despacho: "Demandante do Serviço" identifica o demandante e "Responsável pelo lançamento da DFD" identifica quem lançou), o acompanhamento e os relacionamentos. A página de autenticação do SUAP, quando existe, é ignorada. A tela de conferência mostra os campos extraídos, que podem ser corrigidos, e indica o que não foi encontrado. A entrada manual continua disponível para quando a extração falhar. O nome, o hash e o próprio PDF original ficam registrados no JSON do processo, e o PDF original pode ser baixado de volta. O conteúdo corresponde ao art. 8º do Decreto nº 10.947/2022. O grau de prioridade (baixa, média ou alta) não aparece no PDF exportado; quando o DFD vem de importação, a falta dele é apenas um aviso.
- **Triagem** — as 5 perguntas da seção 2 do [roteiro de elicitação](docs/roteiro-elicitacao-mvp.md), com o resultado sugerido (seguir, seguir com roteiro reduzido, ajustar a demanda ou outro encaminhamento) e a possibilidade de a equipe registrar outro encaminhamento. Os sinais de alerta da seção 4 ficam à vista.
- **Entrevista guiada** — assistente passo a passo com os 11 blocos e as 54 perguntas do roteiro (mais as 4 perguntas adicionais do bloco D quando a triagem indica bem comum ou serviço comum), barra de progresso, visão geral, resposta "não sei / pendência" (que vira pendência), opção de pular com motivo, observações do entrevistador e registro de sinais de alerta. No fim, o bloco K (fechamento) mostra o playback, as pendências e os sinais, e gera a ata.
- **Ata de elicitação** — montada com as respostas literais da entrevista, no modelo da seção 5.1 do roteiro; editável, com os membros da equipe requisitante, validação e PDF para assinatura com quadro de assinaturas.
- **DRC pré-preenchido** — o botão **Gerar/atualizar DRC a partir da entrevista** aplica o mapeamento explícito de [`app/dados/mapeamento_drc.json`](app/dados/mapeamento_drc.json), que diz de quais campos do DFD, respostas da entrevista e seções da ata sai cada campo ou tabela do DRC. O que o usuário editou no DRC não é sobrescrito sem confirmação ("Manter minhas edições" ou "Substituir pelo conteúdo gerado"). As pendências da entrevista entram na seção 11 do DRC com o id `PEN-<pergunta>` e saem quando a pergunta é respondida.
- **Um único JSON do processo** (esquema 2) com DFD, triagem, entrevista, ata e DRC. Rascunhos da Etapa 1 (esquema 1, só o DRC) são aceitos e migrados ao carregar.
- O PDF da ata segue a mesma regra do DRC: versão para assinatura sempre disponível, com a seção "Pendências na data da emissão" quando houver problema crítico.

### Etapa 1: DRC

O que a Etapa 1 faz:

- formulário guiado com as 12 seções do [template do DRC](docs/template-drc.md), com tabelas editáveis para resultados, requisitos, itens e quantitativos, alternativas, restrições, riscos, matriz de rastreabilidade, pendências, participantes e histórico;
- validação com a lista do que falta e o motivo. São **críticos**: requisito essencial sem critério de aceitação, item sem memória de cálculo, pendência crítica aberta, marcador `[PREENCHER]` restante e campos obrigatórios vazios (além de ausência de resultados, de requisitos, de itens ou do demandante entre os participantes);
- **PDF RASCUNHO** com marca d'água, sempre disponível;
- **PDF versão para assinatura**, sempre disponível. Se houver problemas críticos, o app avisa antes do download e o PDF sai com a seção "Pendências na data da emissão", sem a marca RASCUNHO. O bloqueio pode ser religado com a constante `BLOQUEAR_PDF_COM_CRITICOS` em `app/pdf_drc.py` (padrão: `False`);
- os dois PDFs trazem cabeçalho do IFMA (texto), versão do DRC, data, hash curto do conteúdo e quadro de assinaturas.

### Como rodar localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Abra http://localhost:8501. O botão **Exemplo** carrega o exemplo fictício de [`exemplos/`](exemplos/).

### Testes

```bash
python -m pytest
```

### Deploy no Streamlit Community Cloud

1. Em https://share.streamlit.io → **Create app** → repositório `licitacoesifma/Engenharia-artefatos-contratacao`, branch desejada.
2. **Main file path:** `streamlit_app.py`.
3. Não há segredos nem banco de dados a configurar.

### Estrutura

```text
streamlit_app.py          # interface Streamlit (arquivo principal para o deploy)
app/
  modelo.py               # estrutura do DRC, esquema e hash do conteúdo
  validacao.py            # regras de validação do DRC (críticos e avisos)
  rascunho.py             # salvar/carregar JSON do DRC (esquema 1)
  pdf_drc.py              # geração do PDF do DRC (fpdf2)
  processo.py             # processo (esquema 2): DFD, triagem, entrevista, ata, migração do esquema 1
  importar_dfd.py         # leitura do PDF do DFD exportado do Compras.gov.br (pdfplumber)
  mapeamento.py           # pré-preenchimento do DRC e proteção das edições do usuário
  pdf_documentos.py       # PDFs do DFD e da ata de elicitação
  ui_etapa2.py            # telas do DFD, da triagem, da entrevista e da ata
  dados/regras_etp.json   # 13 elementos do art. 18, § 1º, da Lei 14.133 (para a Etapa 3)
  dados/roteiro_elicitacao.json  # triagem, blocos, perguntas e sinais de alerta do roteiro
  dados/mapeamento_drc.json      # mapeamento de DFD, entrevista e ata para o DRC
  fonts/                  # fontes DejaVu (licença em LICENSE-DejaVu.txt)
docs/                     # documentos do método
exemplos/                 # exemplos fictícios (DRC da Etapa 1 e processo completo da Etapa 2)
tests/dados/              # PDF sintético de DFD do Compras.gov.br, com dados fictícios, usado nos testes
tests/                    # testes pytest
requirements.txt
.streamlit/config.toml
```

## Estado atual

MVP em construção, com escopo em contratações comuns: roteiro de elicitação + DRC + ETP + matriz de rastreabilidade + checklist de validação, a validar num caso real. Obras e engenharia, TIC, serviços contínuos com dedicação exclusiva, diálogo competitivo e contratação direta entram nos ciclos seguintes.

Sistema (piloto): **Etapa 1 concluída** (DRC estruturado, validação, rascunho em JSON e PDF) e **Etapa 2 em revisão** (DFD, triagem, entrevista guiada, ata de elicitação e pré-preenchimento do DRC). Próxima etapa prevista: ETP a partir do DRC, preparando o conteúdo para transcrição no ETP Digital.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).

As fontes DejaVu em `app/fonts/` seguem a licença própria, registrada em `app/fonts/LICENSE-DejaVu.txt`.
