# Grupo 37 — Condomínio
## Projeto Final BackEnd | Entrega 2

Moradores registram ocorrências de barulho, manutenção, segurança e outros chamados vinculados ao seu apartamento e acompanham o andamento. A administração consulta as ocorrências por status, tipo e relacionamento (morador, apartamento, síndico e bloco) e registra a providência tomada ao encerrar cada ocorrência.

**Integrantes:** Karla Conceição Lima da Silva, Marcos Vinicius de Oliveira Ferreira, Yasmyn Rayssa Costa Lima, Juan Pablo Furtado Mondego Macedo e Samylli Kalei Silva Zhao.

## Rodar com Docker e MySQL (Windows)

Abra a pasta que contém `manage.py` no VS Code e abra um terminal PowerShell nessa pasta. O projeto foi testado com Python 3.12 e utiliza MySQL 8.0 via Docker Compose.

1. Crie o arquivo `.env` a partir do `.env.example` e ajuste os valores locais (sem utilizar o usuário `root` na aplicação Django):

```powershell
Copy-Item .env.example .env
```

2. Suba o serviço de banco de dados com o Docker Compose e configure o ambiente Python:

```powershell
docker compose up -d
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py test
.\venv\Scripts\python.exe manage.py runserver
```

Em Linux ou macOS, crie o ambiente com `python3.12 -m venv venv` e use `venv/bin/python` nos comandos seguintes. A configuração é para demonstração local, com API acessível sem login. Acesse `http://127.0.0.1:8000/api/ocorrencias/` e `http://127.0.0.1:8000/admin/`.

## Modelagem e Diagrama ER

O modelo relacional separa a estrutura do condomínio (`Bloco`, `Apartamento`, `Morador` e `Sindico`) do registro de `Ocorrencia`:

* `Bloco`: possui `codigo` único, `nome`, `total_andares` (>= 1) e `possui_elevador`.
* `Apartamento`: vincula-se a `Bloco` (`on_delete=PROTECT`), com `numero` único por bloco, `andar` (permitindo subsolos), `area_m2` (> 0), `taxa_condominio` (>= 0) e `ocupado`.
* `Morador`: vincula-se a `Apartamento` (`on_delete=PROTECT`), com `nome`, `cpf` único, `email` único, `telefone`, `data_entrada` e `proprietario`.
* `Sindico`: vincula-se opcionalmente a `Bloco` (`on_delete=SET_NULL`), com `nome`, `cpf` único, `email` único, `telefone`, `inicio_mandato`, `fim_mandato` e `ativo`.
* `Ocorrencia`: vincula-se a `Morador` (`PROTECT`), `Apartamento` (`PROTECT`) e `Sindico` opcional (`SET_NULL`), além de expor na leitura campos derivados como `morador_nome`, `apartamento_numero`, `apartamento_andar` e `bloco_codigo`.

```mermaid
erDiagram
    BLOCO ||--o{ APARTAMENTO : "possui (PROTECT)"
    BLOCO |o--o{ SINDICO : "administra (SET_NULL)"
    APARTAMENTO ||--o{ MORADOR : "abriga (PROTECT)"
    APARTAMENTO ||--o{ OCORRENCIA : "referente_a (PROTECT)"
    MORADOR ||--o{ OCORRENCIA : "registra (PROTECT)"
    SINDICO |o--o{ OCORRENCIA : "acompanha (SET_NULL)"

    BLOCO {
        int id PK
        string codigo UK
        string nome
        int total_andares
        boolean possui_elevador
        datetime criado_em
    }

    APARTAMENTO {
        int id PK
        int bloco_id FK
        string numero
        int andar
        decimal area_m2
        decimal taxa_condominio
        boolean ocupado
    }

    MORADOR {
        int id PK
        int apartamento_id FK
        string nome
        string cpf UK
        string email UK
        string telefone
        date data_entrada
        boolean proprietario
    }

    SINDICO {
        int id PK
        int bloco_id FK
        string nome
        string cpf UK
        string email UK
        string telefone
        date inicio_mandato
        date fim_mandato
        boolean ativo
    }

    OCORRENCIA {
        int id PK
        int morador_id FK
        int apartamento_id FK
        int sindico_id FK
        string tipo
        text descricao
        string status
        datetime data_abertura
        text resposta
    }
```

## Dados e regras

Informe `morador` (ID), `apartamento` (ID), `tipo` e `descricao` ao criar ou substituir uma ocorrência (`sindico` é opcional e pode ser nulo). Chaves estrangeiras inexistentes ou de tipo inválido retornam erro `400`. A descrição exige ao menos dez caracteres após remover espaços das extremidades. O sistema gera `id` e `data_abertura`.

Os tipos aceitos são `barulho`, `manutencao`, `seguranca` e `outro`. O status inicial é `aberta`. Use `PATCH` para alterar o status (por exemplo, para `em_analise`); não é permitido definir `resolvida` diretamente por `PUT`/`PATCH` nem alterar uma ocorrência já encerrada. A ação `resolver` grava `resposta` e `status = "resolvida"` juntos. Neste projeto o encerramento é definitivo e uma segunda resolução retorna `409`. A exclusão de registros referenciados com `on_delete=PROTECT` é bloqueada para preservar a integridade dos dados.

## Endpoints

| Verbo | Rota | Operação | Sucesso |
|---|---|---|---|
| GET / POST | /api/blocos/ | Listar e criar blocos | 200 / 201 |
| GET / PUT / PATCH / DELETE | /api/blocos/{id}/ | Detalhar, atualizar e excluir bloco | 200 / 204 |
| GET / POST | /api/apartamentos/ | Listar e criar apartamentos | 200 / 201 |
| GET / PUT / PATCH / DELETE | /api/apartamentos/{id}/ | Detalhar, atualizar e excluir apartamento | 200 / 204 |
| GET / POST | /api/moradores/ | Listar e criar moradores | 200 / 201 |
| GET / PUT / PATCH / DELETE | /api/moradores/{id}/ | Detalhar, atualizar e excluir morador | 200 / 204 |
| GET / POST | /api/sindicos/ | Listar e criar síndicos | 200 / 201 |
| GET / PUT / PATCH / DELETE | /api/sindicos/{id}/ | Detalhar, atualizar e excluir síndico | 200 / 204 |
| GET | /api/ocorrencias/ | Listar, dez registros por página | 200 |
| POST | /api/ocorrencias/ | Criar | 201 |
| GET | /api/ocorrencias/{id}/ | Detalhar | 200 |
| PUT | /api/ocorrencias/{id}/ | Enviar a representação com todos os campos obrigatórios | 200 |
| PATCH | /api/ocorrencias/{id}/ | Alterar campos selecionados | 200 |
| DELETE | /api/ocorrencias/{id}/ | Excluir | 204 |
| GET | /api/ocorrencias/resumo/ | Contar ocorrências por status, tipo e bloco | 200 |
| POST | /api/ocorrencias/{id}/resolver/ | Registrar resposta e encerrar | 200 |

Na listagem de ocorrências, combine `?tipo=manutencao&status=aberta` e filtre por relacionamento com `?morador=1`, `?apartamento=1`, `?sindico=1` ou `?bloco=1`. Use `?search=corredor` para buscar em descrição, nome do morador, número do apartamento e código do bloco, `?ordering=-apartamento__andar` ou `?ordering=-data_abertura` para ordenar e `?page=2` para avançar quando houver mais de dez registros. Erros previstos incluem `400` para dados inválidos, `404` para recurso ausente, `405` para método não aceito e `409` para conflito.

## Experimentar no Postman

Importe `docs/Grupo37.postman_collection.json`. Com o servidor local ativo, execute a coleção na ordem apresentada. A primeira requisição guarda o ID criado. As próximas usam esse ID, exercitam as validações e excluem apenas o registro da demonstração. Cada item verifica o status esperado. O roteiro de apresentação está em `docs/Apresentacao.md`.

## Exemplos de requisição e resposta

A sequência abaixo apresenta corpos JSON de uma execução local. IDs e horários variam a cada execução.

### Criar ocorrência

`POST /api/ocorrencias/`

Envio

```json
{
  "morador": 1,
  "apartamento": 1,
  "sindico": 1,
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada."
}
```

Resposta HTTP 201

```json
{
  "id": 1,
  "morador": 1,
  "morador_nome": "Ana Souza",
  "apartamento": 1,
  "apartamento_numero": "101",
  "apartamento_andar": 1,
  "bloco_codigo": "A",
  "sindico": 1,
  "sindico_nome": "Carlos Síndico",
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada.",
  "status": "aberta",
  "data_abertura": "2026-12-13T10:00:00.000000-03:00",
  "resposta": ""
}
```

### Consultar detalhe

`GET /api/ocorrencias/1/`

Resposta HTTP 200

```json
{
  "id": 1,
  "morador": 1,
  "morador_nome": "Ana Souza",
  "apartamento": 1,
  "apartamento_numero": "101",
  "apartamento_andar": 1,
  "bloco_codigo": "A",
  "sindico": 1,
  "sindico_nome": "Carlos Síndico",
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada.",
  "status": "aberta",
  "data_abertura": "2026-12-13T10:00:00.000000-03:00",
  "resposta": ""
}
```

### Listar com filtros e relacionamento

`GET /api/ocorrencias/?tipo=manutencao&status=aberta&apartamento=1`

Resposta HTTP 200

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "morador": 1,
      "morador_nome": "Ana Souza",
      "apartamento": 1,
      "apartamento_numero": "101",
      "apartamento_andar": 1,
      "bloco_codigo": "A",
      "sindico": 1,
      "sindico_nome": "Carlos Síndico",
      "tipo": "manutencao",
      "descricao": "A luz do corredor está apagada.",
      "status": "aberta",
      "data_abertura": "2026-12-13T10:00:00.000000-03:00",
      "resposta": ""
    }
  ]
}
```

### Substituir dados

`PUT /api/ocorrencias/1/`

Envio

```json
{
  "morador": 1,
  "apartamento": 2,
  "sindico": 1,
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada."
}
```

Resposta HTTP 200

```json
{
  "id": 1,
  "morador": 1,
  "morador_nome": "Ana Souza",
  "apartamento": 2,
  "apartamento_numero": "201",
  "apartamento_andar": 2,
  "bloco_codigo": "A",
  "sindico": 1,
  "sindico_nome": "Carlos Síndico",
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada.",
  "status": "aberta",
  "data_abertura": "2026-12-13T10:00:00.000000-03:00",
  "resposta": ""
}
```

### Marcar em análise

`PATCH /api/ocorrencias/1/`

Envio

```json
{
  "status": "em_analise"
}
```

Resposta HTTP 200

```json
{
  "id": 1,
  "morador": 1,
  "morador_nome": "Ana Souza",
  "apartamento": 2,
  "apartamento_numero": "201",
  "apartamento_andar": 2,
  "bloco_codigo": "A",
  "sindico": 1,
  "sindico_nome": "Carlos Síndico",
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada.",
  "status": "em_analise",
  "data_abertura": "2026-12-13T10:00:00.000000-03:00",
  "resposta": ""
}
```

### Tentar resolver sem resposta

`POST /api/ocorrencias/1/resolver/`

Envio

```json
{}
```

Resposta HTTP 400

```json
{
  "resposta": [
    "Informe a resposta para resolver a ocorrência."
  ]
}
```

### Resolver ocorrência

`POST /api/ocorrencias/1/resolver/`

Envio

```json
{
  "resposta": "A lâmpada foi trocada."
}
```

Resposta HTTP 200

```json
{
  "id": 1,
  "morador": 1,
  "morador_nome": "Ana Souza",
  "apartamento": 2,
  "apartamento_numero": "201",
  "apartamento_andar": 2,
  "bloco_codigo": "A",
  "sindico": 1,
  "sindico_nome": "Carlos Síndico",
  "tipo": "manutencao",
  "descricao": "A luz do corredor está apagada.",
  "status": "resolvida",
  "data_abertura": "2026-12-13T10:00:00.000000-03:00",
  "resposta": "A lâmpada foi trocada."
}
```

### Resumo por status, tipo e bloco

`GET /api/ocorrencias/resumo/`

Resposta HTTP 200

```json
{
  "total": 1,
  "por_status": {
    "aberta": 0,
    "em_analise": 0,
    "resolvida": 1
  },
  "por_tipo": {
    "barulho": 0,
    "manutencao": 1,
    "seguranca": 0,
    "outro": 0
  },
  "por_bloco": [
    {
      "bloco": "A",
      "total": 1
    }
  ]
}
```

### Excluir ocorrência

`DELETE /api/ocorrencias/1/`

Resposta HTTP 204, sem corpo.

## Evidências do Banco (DBeaver)
![Tabelas no DBeaver](docs/dbeaver_tabelas.png)
![Diagrama ER no DBeaver](docs/dbeaver_diagrama.png)
- Diagrama em PDF: [docs/dbeaver_diagrama.pdf](docs/dbeaver_diagrama.pdf)

## Regras de exclusão (`on_delete`)
| Entidade | Relacionamento | `on_delete` | Motivo |
| :--- | :--- | :--- | :--- |
| Apartamento | `bloco` (FK) | `PROTECT` | Impede apagar um bloco com apartamentos vinculados. |
| Morador | `apartamento` (FK) | `PROTECT` | Impede apagar um apartamento com moradores cadastrados. |
| Sindico | `bloco` (FK opcional) | `SET_NULL` | Preserva o cadastro do síndico se o bloco for removido. |
| Ocorrencia | `morador`, `apartamento`, `sindico` | `PROTECT` / `PROTECT` / `SET_NULL` | Mantém o histórico do chamado e não perde a ocorrência se o síndico sair. |
