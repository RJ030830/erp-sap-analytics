-- =====================================================================
-- ERP SAP Analytics - esquema do banco (MySQL 8+)
-- =====================================================================

CREATE DATABASE IF NOT EXISTS erp_sap;
USE erp_sap;

CREATE TABLE clientes (
    cliente_id     INT PRIMARY KEY AUTO_INCREMENT,
    nome           VARCHAR(100) NOT NULL,
    segmento       VARCHAR(30)  NOT NULL,
    uf             CHAR(2)      NOT NULL,
    regiao         VARCHAR(20)  NOT NULL,
    data_cadastro  DATE         NOT NULL
);

CREATE TABLE materiais (
    material_id  INT PRIMARY KEY AUTO_INCREMENT,
    descricao    VARCHAR(100)  NOT NULL,
    categoria    VARCHAR(30)   NOT NULL,
    unidade      VARCHAR(5)    NOT NULL,
    preco_custo  DECIMAL(10,2) NOT NULL,
    preco_venda  DECIMAL(10,2) NOT NULL
);

CREATE TABLE fornecedores (
    fornecedor_id         INT PRIMARY KEY AUTO_INCREMENT,
    nome                  VARCHAR(100) NOT NULL,
    uf                    CHAR(2)      NOT NULL,
    prazo_pagamento_dias  INT          NOT NULL
);

CREATE TABLE calendario (
    data        DATE PRIMARY KEY,
    ano         SMALLINT    NOT NULL,
    trimestre   TINYINT     NOT NULL,
    mes         TINYINT     NOT NULL,
    nome_mes    VARCHAR(15) NOT NULL,
    dia_semana  VARCHAR(15) NOT NULL
);

CREATE TABLE pedidos_venda (
    pedido_id              INT PRIMARY KEY AUTO_INCREMENT,
    cliente_id             INT  NOT NULL,
    data_pedido            DATE NOT NULL,
    data_entrega_prevista  DATE NOT NULL,
    data_entrega_real      DATE NULL,
    status                 ENUM('Entregue', 'Em transporte', 'Cancelado') NOT NULL,
    FOREIGN KEY (cliente_id) REFERENCES clientes (cliente_id)
);


CREATE TABLE itens_venda (
    item_id         INT PRIMARY KEY AUTO_INCREMENT,
    pedido_id       INT           NOT NULL,
    material_id     INT           NOT NULL,
    quantidade      INT           NOT NULL,
    preco_unitario  DECIMAL(10,2) NOT NULL,
    desconto_pct    DECIMAL(4,2)  NOT NULL DEFAULT 0,
    FOREIGN KEY (pedido_id)   REFERENCES pedidos_venda (pedido_id),
    FOREIGN KEY (material_id) REFERENCES materiais (material_id)
);


CREATE TABLE faturas (
    fatura_id     INT PRIMARY KEY AUTO_INCREMENT,
    pedido_id     INT           NOT NULL UNIQUE,
    data_emissao  DATE          NOT NULL,
    valor_total   DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (pedido_id) REFERENCES pedidos_venda (pedido_id)
);

CREATE TABLE titulos_receber (
    titulo_id        INT PRIMARY KEY AUTO_INCREMENT,
    fatura_id        INT           NOT NULL,
    cliente_id       INT           NOT NULL,
    valor            DECIMAL(12,2) NOT NULL,
    data_vencimento  DATE          NOT NULL,
    data_pagamento   DATE          NULL,
    FOREIGN KEY (fatura_id)  REFERENCES faturas (fatura_id),
    FOREIGN KEY (cliente_id) REFERENCES clientes (cliente_id)
);

CREATE TABLE pedidos_compra (
    pedido_compra_id       INT PRIMARY KEY AUTO_INCREMENT,
    fornecedor_id          INT  NOT NULL,
    data_pedido            DATE NOT NULL,
    data_entrega_prevista  DATE NOT NULL,
    data_entrega_real      DATE NULL,
    status                 ENUM('Recebido', 'Aberto') NOT NULL,
    FOREIGN KEY (fornecedor_id) REFERENCES fornecedores (fornecedor_id)
);

CREATE TABLE itens_compra (
    item_compra_id    INT PRIMARY KEY AUTO_INCREMENT,
    pedido_compra_id  INT           NOT NULL,
    material_id       INT           NOT NULL,
    quantidade        INT           NOT NULL,
    preco_unitario    DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (pedido_compra_id) REFERENCES pedidos_compra (pedido_compra_id),
    FOREIGN KEY (material_id)      REFERENCES materiais (material_id)
);