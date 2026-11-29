"""Gera dados sintéticos para o banco de dados e os carrega no MySQL.

    Para funcionar é necessário:
    1. Rodar sql/schema.sql no MySQL para criar as tabelas.
    2. Configurar o arquivo .env com as credenciais do banco de dados.
    3. Instalar as dependências do projeto com pip install -r requirements.txt.
"""

import os
import random
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from faker import Faker
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# -----------------------------------------------
# Parâmetros
# -----------------------------------------------
SEED = 42
DATA_INICIO = pd.Timestamp("2024-01-01")
DATA_FIM = pd.Timestamp("2026-10-31")
N_CLIENTES = 300
N_MATERIAIS = 60
N_FORNECEDORES = 25
N_PEDIDOS_VENDA = 5000
N_PEDIDOS_COMPRA = 800

RAIZ = Path(__file__).resolve().parent.parent
CSV_DIR = RAIZ / "data" /"csv"

random.seed(SEED)
np.random.seed(SEED)
Faker.seed(SEED)
fake = Faker("pt_BR")

UF_REGIAO = {
    "SP": "Sudeste", "RJ": "Sudeste", "MG": "Sudeste", "ES": "Sudeste",
    "PR": "Sul", "SC": "Sul", "RS": "Sul",
    "BA": "Nordeste", "PE": "Nordeste", "CE": "Nordeste",
    "GO": "Centro-Oeste", "DF": "Centro-Oeste", "AM": "Norte",
}
UFS = list(UF_REGIAO)
PESO_UF = [30, 10, 10, 3, 8, 6, 8, 6, 4, 3, 5, 4, 3]
CATEGORIAS = ["Eletrônicos", "Escritório", "Embalagens", "Peças Industriais", "Limpeza"]
MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]

# -----------------------------------------------
# Funções auxiliares (a partir daqui pedi a IA para criar as funções helpers)
# -----------------------------------------------

def datas_sorteadas(n):
    """Sorteia n datas, com mais volume em nov/dez e leve crescimento por ano."""
    dias = pd.date_range(DATA_INICIO, DATA_FIM)
    pesos = np.where(dias.month.isin([11, 12]), 1.6, 1.0)
    pesos = pesos * (1 + 0.15 * (np.asarray(dias.year) - DATA_INICIO.year))
    pesos = pesos / pesos.sum()
    sorteio = np.random.choice(dias.values, size=n, p=pesos)
    return pd.DatetimeIndex(np.sort(sorteio))


# ----------------------------------------------------------------------
# Dados mestres
# ----------------------------------------------------------------------
def gerar_clientes():
    ufs = random.choices(UFS, weights=PESO_UF, k=N_CLIENTES)
    cadastro = np.random.choice(pd.date_range("2018-01-01", "2023-12-31").values, N_CLIENTES)
    return pd.DataFrame({
        "cliente_id": range(100000, 100000 + N_CLIENTES),
        "nome": [fake.company() for _ in range(N_CLIENTES)],
        "segmento": random.choices(["Varejo", "Indústria", "Serviços", "Atacado"],
                                   weights=[40, 25, 20, 15], k=N_CLIENTES),
        "uf": ufs,
        "regiao": [UF_REGIAO[u] for u in ufs],
        "data_cadastro": pd.to_datetime(cadastro),
    })


def gerar_materiais():
    cats = random.choices(CATEGORIAS, k=N_MATERIAIS)
    custo = np.round(np.random.uniform(10, 800, N_MATERIAIS), 2)
    margem = np.random.uniform(1.2, 1.7, N_MATERIAIS)
    return pd.DataFrame({
        "material_id": range(5000, 5000 + N_MATERIAIS),
        "descricao": [f"{c} {fake.word().capitalize()} {i:03d}" for i, c in enumerate(cats, 1)],
        "categoria": cats,
        "unidade": random.choices(["UN", "CX", "KG"], weights=[70, 20, 10], k=N_MATERIAIS),
        "preco_custo": custo,
        "preco_venda": np.round(custo * margem, 2),
    })


def gerar_fornecedores():
    return pd.DataFrame({
        "fornecedor_id": range(200000, 200000 + N_FORNECEDORES),
        "nome": [fake.company() for _ in range(N_FORNECEDORES)],
        "uf": random.choices(UFS, weights=PESO_UF, k=N_FORNECEDORES),
        "prazo_pagamento_dias": random.choices([30, 45, 60], k=N_FORNECEDORES),
    })


def gerar_calendario():
    d = pd.date_range(f"{DATA_INICIO.year}-01-01", f"{DATA_FIM.year}-12-31")
    return pd.DataFrame({
        "data": d,
        "ano": d.year,
        "trimestre": d.quarter,
        "mes": d.month,
        "nome_mes": [MESES[m - 1] for m in d.month],
        "dia_semana": [DIAS[i] for i in d.dayofweek],
    })


# ----------------------------------------------------------------------
# Order-to-Cash (vendas)
# ----------------------------------------------------------------------
def gerar_vendas(clientes, materiais):
    n = N_PEDIDOS_VENDA

    # Poucos clientes concentram boa parte dos pedidos (curva ABC realista)
    pesos = np.random.pareto(1.5, len(clientes)) + 1
    pesos = pesos / pesos.sum()

    datas = datas_sorteadas(n)
    prazo = np.random.randint(3, 16, n)
    atraso = np.where(np.random.rand(n) < 0.25, np.random.randint(1, 11, n), 0)
    prevista = datas + pd.to_timedelta(prazo, unit="D")
    real = prevista + pd.to_timedelta(atraso, unit="D")

    pedidos = pd.DataFrame({
        "pedido_id": range(4500000, 4500000 + n),
        "cliente_id": np.random.choice(clientes["cliente_id"], n, p=pesos),
        "data_pedido": datas,
        "data_entrega_prevista": prevista,
        "data_entrega_real": real,
    })
    cancelado = np.random.rand(n) < 0.04
    pendente = pedidos["data_entrega_real"] > DATA_FIM
    pedidos["status"] = np.select([cancelado, pendente],
                                  ["Cancelado", "Em transporte"], default="Entregue")
    pedidos.loc[pedidos["status"] != "Entregue", "data_entrega_real"] = pd.NaT

    # Itens do pedido
    preco = materiais.set_index("material_id")["preco_venda"]
    ids_mat = list(preco.index)
    linhas = []
    for pid in pedidos["pedido_id"]:
        for mid in random.sample(ids_mat, random.randint(1, 5)):
            linhas.append((pid, mid, random.randint(1, 50), preco[mid],
                           random.choice([0, 0, 0, 0.05, 0.10, 0.15])))
    itens = pd.DataFrame(linhas, columns=["pedido_id", "material_id", "quantidade",
                                          "preco_unitario", "desconto_pct"])
    itens.insert(0, "item_id", range(1, len(itens) + 1))

    # Faturas: uma por pedido entregue, emitida na data de entrega
    itens["valor"] = itens["quantidade"] * itens["preco_unitario"] * (1 - itens["desconto_pct"])
    valor_pedido = itens.groupby("pedido_id")["valor"].sum().round(2)
    entregues = pedidos[pedidos["status"] == "Entregue"]
    faturas = pd.DataFrame({
        "fatura_id": range(9000000, 9000000 + len(entregues)),
        "pedido_id": entregues["pedido_id"].values,
        "data_emissao": entregues["data_entrega_real"].values,
        "valor_total": valor_pedido.loc[entregues["pedido_id"]].values,
    })
    itens = itens.drop(columns="valor")

    # Contas a receber: ~88% pagas, com variação em torno do vencimento
    m = len(faturas)
    venc = faturas["data_emissao"] + pd.to_timedelta(np.random.choice([30, 45, 60], m), unit="D")
    paga = np.random.rand(m) < 0.88
    pagamento = venc + pd.to_timedelta(np.random.randint(-5, 41, m), unit="D")
    pagamento = pagamento.where(paga & (pagamento <= DATA_FIM))
    titulos = pd.DataFrame({
        "titulo_id": range(1, m + 1),
        "fatura_id": faturas["fatura_id"],
        "cliente_id": entregues["cliente_id"].values,
        "valor": faturas["valor_total"],
        "data_vencimento": venc,
        "data_pagamento": pagamento,
    })
    return pedidos, itens, faturas, titulos


# ----------------------------------------------------------------------
# Procure-to-Pay (compras)
# ----------------------------------------------------------------------
def gerar_compras(fornecedores, materiais):
    n = N_PEDIDOS_COMPRA
    datas = datas_sorteadas(n)
    ids_forn = fornecedores["fornecedor_id"].to_numpy()

    # Cada fornecedor tem sua própria propensão a atrasar
    p_atraso = dict(zip(ids_forn, np.random.uniform(0.05, 0.5, len(ids_forn))))
    forn = np.random.choice(ids_forn, n)
    prevista = datas + pd.to_timedelta(np.random.randint(5, 31, n), unit="D")
    atraso = np.array([random.randint(1, 15) if random.random() < p_atraso[f] else 0
                       for f in forn])
    real = prevista + pd.to_timedelta(atraso, unit="D")

    pedidos = pd.DataFrame({
        "pedido_compra_id": range(4600000, 4600000 + n),
        "fornecedor_id": forn,
        "data_pedido": datas,
        "data_entrega_prevista": prevista,
        "data_entrega_real": real,
    })
    pedidos["status"] = np.where(pedidos["data_entrega_real"] > DATA_FIM, "Aberto", "Recebido")
    pedidos.loc[pedidos["status"] == "Aberto", "data_entrega_real"] = pd.NaT

    custo = materiais.set_index("material_id")["preco_custo"]
    ids_mat = list(custo.index)
    linhas = []
    for pid in pedidos["pedido_compra_id"]:
        for mid in random.sample(ids_mat, random.randint(1, 4)):
            linhas.append((pid, mid, random.randint(50, 500),
                           round(custo[mid] * random.uniform(0.9, 1.1), 2)))
    itens = pd.DataFrame(linhas, columns=["pedido_compra_id", "material_id",
                                          "quantidade", "preco_unitario"])
    itens.insert(0, "item_compra_id", range(1, len(itens) + 1))
    return pedidos, itens


# ----------------------------------------------------------------------
# Persistência (MySQL)
# ----------------------------------------------------------------------
def criar_engine():
    """Monta a conexão lendo usuário e senha do arquivo .env (fora do Git)."""
    load_dotenv(RAIZ / ".env")
    try:
        url = URL.create(
            "mysql+pymysql",
            username=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.getenv("DB_NAME", "erp_sap"),
        )
    except KeyError as erro:
        raise SystemExit(f"Variável {erro} não encontrada no .env")
    return create_engine(url)


def salvar(tabelas):
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    engine = criar_engine()

    # engine.begin() abre uma transação: se algo der errado, nada é gravado
    with engine.begin() as con:
        # Esvazia as tabelas (filhas primeiro) para o script poder rodar de novo
        for nome in reversed(list(tabelas)):
            con.execute(text(f"DELETE FROM {nome}"))

        for nome, df in tabelas.items():  # a ordem respeita as chaves estrangeiras
            df = df.copy()
            for col in df.columns:
                if pd.api.types.is_datetime64_any_dtype(df[col]):
                    df[col] = df[col].dt.strftime("%Y-%m-%d")
            df.to_sql(nome, con, if_exists="append", index=False, chunksize=2000)
            df.to_csv(CSV_DIR / f"{nome}.csv", index=False)
            print(f"{nome:<18} {len(df):>7,} linhas")


def main():
    clientes = gerar_clientes()
    materiais = gerar_materiais()
    fornecedores = gerar_fornecedores()
    calendario = gerar_calendario()
    pedidos_v, itens_v, faturas, titulos = gerar_vendas(clientes, materiais)
    pedidos_c, itens_c = gerar_compras(fornecedores, materiais)

    salvar({
        "clientes": clientes,
        "materiais": materiais,
        "fornecedores": fornecedores,
        "calendario": calendario,
        "pedidos_venda": pedidos_v,
        "itens_venda": itens_v,
        "faturas": faturas,
        "titulos_receber": titulos,
        "pedidos_compra": pedidos_c,
        "itens_compra": itens_c,
    })
    print("\nDados carregados no MySQL com sucesso.")


if __name__ == "__main__":
    main()