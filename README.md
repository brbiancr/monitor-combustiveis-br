# Pipeline de preços de combustíveis (ANP)

> 🚧 **Projeto em andamento.** As etapas concluídas estão marcadas no roteiro abaixo.

Pipeline de dados de ponta a ponta sobre preços de combustíveis no Brasil, usando os [dados abertos da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos).

## Perguntas que o projeto quer responder

1. Como o preço da gasolina variou por estado ao longo do tempo?
2. Em quais cidades e períodos o etanol compensou mais que a gasolina?
3. Quais bandeiras de posto costumam cobrar mais caro na mesma cidade?

## Arquitetura planejada

```mermaid
flowchart LR
    A[Dados da ANP] --> B[Ingestão em Python]
    B --> C[Parquet bruto]
    C --> D[DuckDB + dbt]
    D --> E[Dashboard]
```

## Tecnologias previstas

- Python (ingestão) e pytest (testes)
- DuckDB e dbt (armazenamento, transformação e qualidade)
- GitHub Actions (automação)
- Streamlit (dashboard)

## Roteiro

- [ ] Repositório e ingestão dos dados
- [ ] Limpeza e modelagem em esquema estrela
- [ ] Testes de qualidade
- [ ] Análises em SQL
- [ ] Automação do pipeline
- [ ] Dashboard e documentação final

## Como preparar o ambiente

```bash
git clone https://github.com/SEU-USUARIO/pipeline-combustiveis-anp.git
cd pipeline-combustiveis-anp
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

As instruções para executar o pipeline serão adicionadas quando a ingestão estiver pronta.

## Autor

**Bianca Ribeiro** · [LinkedIn](https://www.linkedin.com/in/brbiancr)