-- Script de criacao e populacao do banco da API de Pedidos com JWT.
-- As senhas abaixo estao guardadas como HASH (werkzeug/scrypt), nunca
-- em texto puro. Usuarios de exemplo para testar (documentados no
-- README e no COMO-RODAR):
--   maria.silva / senha123
--   joao.santos / senha456

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    senha TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    data_criacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario_id INTEGER NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
);

INSERT INTO usuarios (username, senha)
VALUES
    ('maria.silva', 'scrypt:32768:8:1$4zThJtYL9sf8bU8o$8b31acbe8c27f23a55a2e7ca38f65ca8da5bc9db0a8fcc4c0d0aea0faff63f90c6be1641a1078adb8c5ba2af86120910aefaaffeb9464bc1d82d26a8ff75b39d'),
    ('joao.santos', 'scrypt:32768:8:1$T94glE07zvT1rWJo$d0ce607732204bb50c62b3d3018cf936777f1868333f117679a217cc8374f8fbd07df5702cf2dec079b70ddfab12a0f1afe10cebd92f85c4b70889a6bcfb6170');

INSERT INTO pedidos (descricao, data_criacao, usuario_id)
VALUES
    ('Pedido de notebook da Maria', '2026-12-31 10:00:00', 1),
    ('Pedido de mouse sem fio da Maria', '2026-12-31 10:05:00', 1),
    ('Pedido de teclado do Joao', '2026-12-31 11:00:00', 2),
    ('Pedido de monitor do Joao', '2026-12-31 11:05:00', 2),
    ('Pedido de cadeira do Joao', '2026-12-31 11:10:00', 2);
