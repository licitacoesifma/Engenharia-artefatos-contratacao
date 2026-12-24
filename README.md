# Engenharia de Artefatos de Contratação

Método para produzir artefatos de licitação — DFD, ETP, mapa de riscos, pesquisa de preços, TR, edital e contrato — aplicando os métodos da engenharia de software, em especial a engenharia de requisitos: ouvir o cliente (demandante), analisar requisitos e entregar artefatos com qualidade verificável, em vez de software.

A ideia central: **o produto não é o documento; o produto é a contratação que resolve o problema do cliente**. O documento é a especificação dessa solução.

## Documentos

- [`documento-base-metodo.md`](documento-base-metodo.md) — documento-base do método (v0.2): princípios, papéis, ciclo de vida em 9 fases com critérios de passagem, tipos de requisito, catálogo de artefatos, matriz de rastreabilidade, bateria de testes, MVP, métricas, roadmap e fundamentação nas fontes normativas.
- [`roteiro-elicitacao-mvp.md`](roteiro-elicitacao-mvp.md) — roteiro de elicitação do MVP (v0.2): entrevista guiada com o demandante para contratações comuns, com 48 perguntas em 11 blocos, cada uma com a origem indicada (dispositivo normativo ou técnica de elicitação que a gerou), triagem, sinais de alerta, modelos de ata e de requisito, mapa para as seções do ETP e do TR e instruções para agente de IA condutor.
- [`template-drc.md`](template-drc.md) — template do Documento de Requisitos da Contratação (v0.1): problema, resultado esperado, requisitos por tipo, quantitativos com memória de cálculo, alternativas, restrições, riscos, fiscalização, matriz de rastreabilidade, pendências e validação.
- [`checklist-validacao.md`](checklist-validacao.md) — checklist de validação (v0.1): bateria de testes dos artefatos antes da homologação — completude, consistência, conformidade, restritividade, mercado e preço, simulação de impugnação, teste de fiscalização e aceitação do cliente, com registro de defeitos.

## Conceitos centrais

- **Problema antes da solução** — o demandante pede um objeto; o método volta à necessidade, ao impacto de não contratar e a quem é afetado.
- **Documento de Requisitos da Contratação (DRC)** — especificação validada pelo cliente, fonte única da verdade que alimenta ETP e TR.
- **Matriz de rastreabilidade** — necessidade → requisito → ETP → TR → edital/contrato → critério de fiscalização.
- **Testes antes de publicar** — completude, consistência, conformidade, restritividade, viabilidade de mercado, simulação de impugnação e teste de fiscalização.

## Fundamentação

O método se apoia na Lei nº 14.133/2021, no Decreto nº 10.947/2022, nas INs SEGES nº 58/2022 (ETP), 81/2022 (TR) e 65/2021 (pesquisa de preços), no Manual de Licitações & Contratos do TCU (5ª ed., 2025) e no Instrumento de Padronização dos Procedimentos de Contratação da AGU/MGI (fev/2024). O mapeamento detalhado, separando exigência das fontes de proposta do método, está na seção 15 do documento-base. A base normativa completa fica no repositório [licitacoes-leis](https://github.com/licitacoesifma/licitacoes-leis).

## Estado atual

MVP em construção, com escopo em contratações comuns: roteiro de elicitação + DRC + ETP + matriz de rastreabilidade + checklist de validação, a validar num caso real. Obras e engenharia, TIC, serviços contínuos com dedicação exclusiva, diálogo competitivo e contratação direta entram nos ciclos seguintes.
