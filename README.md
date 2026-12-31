# API de Pedidos com JWT — Desafio Prático (Rocketseat, Módulo 9)

API de pedidos com **autenticação e autorização por JWT**, construída no
padrão **MVC** (Model-View-Controller), com banco **SQLite** e **testes
unitários** dos controllers. Cada usuário só enxerga e cria os próprios
pedidos (isolamento de dados).

## Como o JWT funciona aqui

O token tem o formato `Header.Payload.Signature`:

- **Header** — tipo do token e algoritmo de assinatura (**HS256**, HMAC
  com SHA-256).
- **Payload** — as claims: `sub`/`id` do usuário, `username`, emissão
  (`iat`) e expiração (`exp`, 1 hora). O payload é apenas codificado,
  qualquer pessoa consegue ler — por isso **nunca** vai senha nele.
- **Signature** — assinatura com a chave secreta do servidor. Se alguém
  alterar o payload, a assinatura não bate e o token é rejeitado
  (integridade e autenticidade).

Fluxo: o usuário faz `POST /login`, recebe o token e o envia nas próximas
requisições no header `Authorization: Bearer <token>`. As rotas protegidas
validam a assinatura e a expiração e usam o `id` que veio **do token**
(nunca um id enviado no corpo) para filtrar os pedidos — é isso que
garante o isolamento entre usuários.

A chave secreta vem da variável de ambiente `JWT_SECRET_KEY`, com um valor
de desenvolvimento como fallback. Em produção, defina a variável com um
segredo forte e nunca versione o valor real.

## Segurança aplicada

- Senha guardada somente como **hash** (`generate_password_hash` /
  `check_password_hash` do werkzeug), nunca em texto puro, e nunca
  devolvida nas respostas.
- Login errado retorna `401` com a mesma mensagem para usuário inexistente
  e senha errada, sem revelar qual campo errou.
- Token ausente, malformado, inválido ou expirado → `401` em JSON.
- Username duplicado no cadastro → `409`; campo obrigatório faltando → `422`.

## Usuários de exemplo (banco já populado)

| Username | Senha |
|---|---|
| `maria.silva` | `senha123` |
| `joao.santos` | `senha456` |

A Maria tem 2 pedidos e o João tem 3, para provar o isolamento: logando
com cada um, a listagem mostra somente os pedidos dele. Script de criação
e população em `init/schema.sql` (senhas já como hash).

## Estrutura

```
run.py                        # sobe a API na porta 3000
init/schema.sql               # criação + população do banco
storage.db                    # banco SQLite populado
src/
  models/sqlite/entities/     # Usuario e Pedido (SQLAlchemy)
  models/sqlite/settings/     # conexão com o SQLite
  controllers/                # cadastro, login, listar/criar pedidos + testes
  views/                      # camada HTTP (recebe requisição, devolve resposta)
  repositories/               # acesso a dados (isola o banco do resto)
  security/                   # criação e validação do JWT (HS256)
  error_types/                # erros HTTP 400/401/409/422 em JSON
  main/                       # servidor Flask, rotas e composers
```

## Como rodar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

A API sobe em `http://127.0.0.1:3000`. Passo a passo detalhado, incluindo
os testes no Postman, em `COMO-RODAR.md`.

## Rotas

| Método | Rota | Protegida | Descrição |
|---|---|---|---|
| POST | `/usuarios` | Não | Cadastra usuário `{ "username": "...", "senha": "..." }` → `201` |
| POST | `/login` | Não | Autentica e retorna `{ id, username, token }` → `200` |
| GET | `/pedidos` | Sim (Bearer) | Lista somente os pedidos do usuário do token → `200` |
| POST | `/pedidos` | Sim (Bearer) | Cria pedido `{ "descricao": "..." }` para o usuário do token → `201` |

## Testes

```bash
python -m pytest src -q
```

Testes unitários dos controllers com mocks: cadastro guardando hash,
cadastro duplicado, login retornando token com id/username, login com
senha errada, listagem sem token e com token inválido barradas, isolamento
entre usuários e criação de pedido vinculada ao usuário do token.
