[README.md](https://github.com/user-attachments/files/25085266/README.md)
# Projeto CoinCap - Coleta e Armazenamento no BigQuery

Este projeto realiza a coleta de dados da API pública CoinCap e grava os resultados diretamente no **Google BigQuery**.  
São coletados snapshots (ativos, exchanges, mercados e taxas) e histórico de preços dos principais criptoativos.  

O tratamento final dos dados é realizado diretamente no BigQuery por meio de views e queries.

---

## Requisitos

- Python 3
- Bibliotecas Python:
  - os
  - requests
  - pandas
  - google-cloud-bigquery
  - datetime
  - pandas.json_normalize (já incluso no pandas)
  - config (arquivo local com variáveis de configuração)

- Chave de serviço do Google Cloud (`.json`)

---

## Estrutura de Configuração

O arquivo `config.py` contém parâmetros sensíveis, como:
```
API_KEY = "sua_api_key"
PROJECT_ID = "seu_projeto_id"
DATASET = "nome_do_dataset"
CREDENTIALS_FILE = "caminho/para/chave.json"
TOP_N = 10
DAYS_BACK = 90
```

---

## Como Executar

1. Criar e preencher o arquivo `config.py` com suas configurações.
2. Executar o script principal: main.py
3. Os dados serão carregados no BigQuery nas tabelas do dataset configurado.

---

## Observações
- O tratamento e modelagem final dos dados são feitos dentro do BigQuery usando **views**.
- Em caso de cenário real de aplicacao, eu utilizaria o secret manager do GCP para armazer as keys e tokens para não deixa-las expostas. 
- link do looker studio: https://lookerstudio.google.com/reporting/91bce5e2-6ed7-41a2-a911-cc19e34d8340/page/p_l0kfrv6qtc
