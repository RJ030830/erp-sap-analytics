# Projeto de Análise de Dados simulando um sistema ERP / SAP
## STACK - Git (versionamento), SQL (MySQL), Python (Pandas, Matplotlib, Seaborn), Excel e PowerBI 

## Estrutura do projeto

```
projeto_data_analysis/
├── data/
│   └── csv/                 # CSVs gerados pelo script (não versionados)
├── docs/
│   └── modelo_er.png        # diagrama entidade-relacionamento
├── excel/                   # modelo Power Pivot
├── notebooks/
│   └── 01_exploracao.ipynb  # análise exploratória com Pandas
├── powerbi/                 # dashboard Power BI
├── scripts/
│   └── gerar_dados.py       # gerador de dados sintéticos + carga no MySQL
├── sql/
│   └── schema.sql           # criação do banco e das 10 tabelas
├── .env.example             # modelo das variáveis de ambiente
├── .gitignore
├── README.md
└── requirements.txt         # dependências Python
```
## Pré-requisitos

- **MySQL 8.0 ou superior**: as window functions só existem a partir da versão 8
- **MySQL Workbench**: para executar o `schema.sql` e as consultas
- **Python 3.10 ou superior (recomendado 3.13)**
- **Git**
- **Power BI Desktop** (somente Windows): para abrir o dashboard
- **Excel com Power Pivot** (por exemplo, Microsoft 365 desktop): para o modelo em `excel/`

## Configuração do Banco de Dados

O projeto usa **MySQL 8+ para conseguir utilizar as window functions, que só existem a partir dessa versão**

### 1. Criar o banco e as tabelas
No MySQL Workbench, conectado como administrador (root), abra `sql/schema.sql` e execute o arquivo inteiro (Ctrl + Shift + Enter). Esse processo cria o banco 'erp_sap' e as 10 tabelas, e pode ser reexecutado para recriar tudo do zero quantas vezes for necessário.

### 2. Criar um usuário dedicado ao projeto
Em vez de usar o `root`, o projeto usa um usuário com permissões mínimas (só leitura e escrita no banco `erp_sap`).

```sql
CREATE USER 'erp_user'@'localhost' IDENTIFIED BY 'escolha_uma_senha';
GRANT SELECT, INSERT, UPDATE, DELETE ON erp_sap.* TO 'erp_user'@'localhost';
```

### 3. Configurar as credenciais
Copie `.env.example` para `.env` e preencha usuário e senha conforme sua configuração.
O `.env` está listado em `.gitignore` e nunca é versionado por razões de segurança de informações.

### 4. Instalar as dependências e gerar os dados
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/gerar_dados.py
```

### 5. Conferir geração de dados
```sql
SELECT COUNT(*) FROM pedidos_venda; -- valor esperado: 5000
```

## Registros técnicos

### MySQL ao invés de SQLite
Na idealização do projeto, projetei para usar o SQLite, porém no meio do caminho decidi mudar a ferramenta para o MySQL com o objetivo de tentar aproximar mais o projeto do que seria um ambiente empresarial, usando os tipos de coluna de uma forma mais "realista" para o dia a dia de um Analista de Dados, tendo assim tipos de coluna como "DATE" E "DECIMAL".

### Script DDL SQL - ENUM em campos de Status
Uma das decisões que tomei foi de usar "ENUM" para listar tipos válidos de Status (por exemplo) ao invés de permitir texto livre e utilização de tipos de status que não seriam válidos.

### Script gerar_dados.py
No caso desse script em específico, utilizei de IA (Claude) para me ajudar com esse código, isso porque embora em minha formação eu tenha aprendido um pouco sobre a biblioteca Faker, não senti que possuía todo o conhecimento necessário para atuar de maneira 100% independente nessa etapa, mas atuei com algumas técnicas de Prompt Engineering dando ao Claude o contexto necessário para atuar nessa função.

## Status do projeto

### Concluído
- [x] Definição do escopo (processos de vendas e compras no estilo SAP)
- [x] Estrutura do repositório e fluxo de trabalho com Git (branches e Pull Requests)
- [x] Modelagem do banco de dados (MySQL, 10 tabelas)
- [x] Usuário dedicado com permissões mínimas
- [x] Geração de dados sintéticos com Python e Faker
- [x] Carga dos dados no MySQL

### Em andamento
- [ ] Análise exploratória com Pandas
- [ ] Consultas SQL de análise (JOINs, agregações e window functions)

### Próximas etapas
- [ ] Visualizações com Matplotlib e Seaborn
- [ ] Dashboard no Power BI (modelo estrela e medidas em DAX)
- [ ] Modelo no Excel com Power Pivot
- [ ] Conclusões e prints dos resultados no README