# Como rodar — API de Pedidos com JWT (Desafio Módulo 9)

## 1. Abrir a pasta no VS Code

Abra a pasta do projeto (onde estão `run.py` e `requirements.txt`) e abra um
terminal dentro dela (Terminal → Novo Terminal).

## 2. Criar e ativar o ambiente virtual

```powershell
python -m venv .venv
.venv\Scripts\activate
```

O terminal precisa mostrar `(.venv)` no começo da linha — e precisa ser o
`.venv` **desta pasta**. Se o terminal já abriu com `(.venv)` vindo de outra
pasta (por exemplo, da pasta ROCKETSEAT ou de outro módulo), rode
`.venv\Scripts\activate` mesmo assim, para trocar para o venv do desafio.
Sem isso, o `python` é de outro projeto e as bibliotecas não são encontradas.

## 3. Instalar as dependências

```powershell
python -m pip install -r requirements.txt
```

## 4. Subir a API

```powershell
python run.py
```

A API sobe em `http://127.0.0.1:3000`. Deixe esse terminal aberto rodando.
O banco `storage.db` já vai populado com 2 usuários e os pedidos de cada um
(script em `init/schema.sql`):

| Username | Senha | Pedidos |
|---|---|---|
| `maria.silva` | `senha123` | 2 |
| `joao.santos` | `senha456` | 3 |

A raiz `http://127.0.0.1:3000/` retorna 404 — é esperado, não existe rota `/`.
E `GET /pedidos` direto no navegador retorna `401`, porque o navegador não
envia o token — também é esperado. O teste completo é no Postman, abaixo.

## 5. Testar no Postman (extensão do VS Code)

**Login da Maria** — método `POST`, URL `http://127.0.0.1:3000/login`,
Body → raw → JSON:

```json
{ "username": "maria.silva", "senha": "senha123" }
```

Resposta esperada: `200` com `id: 1`, `username: "maria.silva"` e o
`token` (texto longo com duas partes separadas por ponto:
Header.Payload.Signature). **Copie o valor do token.**

**Listar pedidos da Maria** — método `GET`, URL
`http://127.0.0.1:3000/pedidos`, aba **Headers**: adicione
`Authorization` com valor `Bearer <token copiado>` (a palavra Bearer, um
espaço e o token). Resposta esperada: `200`, `count: 2`, só os pedidos da
Maria (notebook e mouse sem fio).

**Criar pedido da Maria** — método `POST`, mesma URL e mesmo header,
Body JSON:

```json
{ "descricao": "Pedido novo da Maria" }
```

Resposta esperada: `201`, pedido criado com `usuario_id: 1`.

**Provar o isolamento** — faça login com o João
(`{ "username": "joao.santos", "senha": "senha456" }`), copie o token dele,
troque o header `Authorization` pelo token do João e liste os pedidos de
novo: `200`, `count: 3`, somente os pedidos do João (teclado, monitor e
cadeira). Nenhum pedido da Maria aparece — cada token só enxerga os
próprios pedidos.

**Sem token** — apague o header `Authorization` e liste de novo:
`401` com "Token de autenticacao nao fornecido."

**Login errado** — `POST /login` com a senha errada: `401` com
"Credenciais invalidas." (a mesma mensagem vale para usuário inexistente).

**Cadastrar usuário novo** — `POST http://127.0.0.1:3000/usuarios` com
`{ "username": "ana.teste", "senha": "senha789" }` → `201`. Repetir o mesmo
cadastro → `409` "Username ja cadastrado."

O token expira em 1 hora. Se listar pedidos depois disso, a resposta é
`401` "Token expirado" — é só fazer login de novo e copiar o token novo.

## 6. Rodar os testes unitários

Com o servidor parado ou em outro terminal (com `(.venv)` ativo):

```powershell
python -m pytest src -q
```

Todos os testes dos controllers devem passar, sem nenhum pulado.

## Problemas comuns

- **`ModuleNotFoundError: No module named 'flask'`** (ou `'jwt'`) — o
  ambiente virtual ativo não é o desta pasta, ou as dependências não foram
  instaladas nele. Rode `.venv\Scripts\activate` nesta pasta, confira o
  `(.venv)` e rode o passo 3 de novo.
- **Porta 3000 ocupada** — outro servidor esquecido está usando a porta
  (por exemplo, o projeto do Módulo 8 ou o desafio do banco). Feche esse
  servidor com Ctrl+C no terminal dele, ou mate os Pythons esquecidos com
  `taskkill /IM python.exe /F`, e rode `python run.py` de novo.
- **O pip corta a conexão com o PyPI** (`ConnectionResetError` ao baixar os
  pacotes) — é a rede, não o projeto. Atalho que já funcionou: copiar os
  pacotes já instalados do venv do MODULO_8 para o venv deste desafio, no
  terminal desta pasta:

  ```powershell
  Copy-Item -Recurse -Force ..\MODULO_8\.venv\Lib\site-packages\* .venv\Lib\site-packages\
  ```

  Atenção ao limite desse atalho: o venv do MODULO_8 já tem Flask,
  Flask-Cors, SQLAlchemy e pytest, mas o **PyJWT pode não estar nele**
  (não era usado nos módulos anteriores). Depois de copiar, confira com
  `python -c "import jwt"`. Se der `ModuleNotFoundError`, falta só esse
  pacote: quando a rede voltar, instale apenas ele com
  `python -m pip install PyJWT==2.15.1` — ou copie a pasta `jwt` de outro
  venv que já tenha o PyJWT instalado.
- **Quero o banco zerado de novo** — apague o `storage.db` e recrie a partir
  de `init/schema.sql` (ou extraia o zip de novo em outra pasta).
