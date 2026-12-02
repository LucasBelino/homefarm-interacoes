# HomeFarm

Controle dos remédios guardados em casa, com os medicamentos conferidos na base
de dados abertos da Anvisa.

**Vídeo de demonstração:** [link do vídeo](https://youtu.be/Lm1u5wkOjWc)

## Objetivo e tema

Em casa é comum acumular remédios sem saber o que ainda está dentro da validade,
onde cada caixa foi guardada e como deve ser usada. O HomeFarm resolve isso com
um estoque doméstico de medicamentos:

- o remédio é escolhido a partir da base oficial de medicamentos registrados na
  Anvisa, o que evita nomes digitados errado e medicamentos com registro inativo;
- cada item do estoque guarda lote, validade, quantidade, local, frequência de
  uso e observação;
- a aplicação mostra o que está vencido ou vence nos próximos 30 dias.

Projeto Final da disciplina C216 — Sistemas Distribuídos (Inatel, 2026.2).

## Funcionalidades

- **Busca de medicamentos** na base da Anvisa por nome, princípio ativo,
  farmacêutica ou número de registro. Dá para combinar palavras, por exemplo
  `prednisona ems`, e também digitar o registro impresso na embalagem
  (`1.0583.0839.001-3`).
- **Cadastro, consulta, edição e exclusão** de itens do estoque.
- **Status da validade** calculado pela API: vencido, vencendo (até 30 dias) ou
  em dia, com filtros na tela.
- **Regras de negócio:**
  - só aceita medicamentos que existem na base da Anvisa;
  - recusa medicamentos com registro inativo;
  - não permite repetir o mesmo lote do mesmo medicamento;
  - quantidade entre 1 e 999.
- **Importação dos dados abertos da Anvisa**, completa ou com a amostra
  versionada no projeto.
- **Mensagens de carregamento, sucesso e erro** na interface, inclusive as
  mensagens de erro enviadas pela API.

## Tecnologias

| Parte | Ferramentas |
| --- | --- |
| Backend | Python 3.13, FastAPI, SQLAlchemy, Alembic, Pydantic, Poetry, Ruff, Pytest |
| Banco de dados | PostgreSQL 16 |
| Frontend | React, Vite, Tailwind CSS, Biome, Vitest, Testing Library, Playwright |
| Infraestrutura | Docker, Docker Compose, Makefile, GitHub Actions |

## Arquitetura

```text
Navegador (React)  :5173
      │  HTTP/JSON (fetch) — origem diferente, liberada por CORS
      ▼
API FastAPI        :8000   rotas → serviços → repositórios
      │  SQLAlchemy
      ▼
PostgreSQL         :5432   tabelas medications e stock_items
```

- **Rotas** (`app/api/routes`) tratam o HTTP e convertem erros de negócio em
  códigos de status (404, 409, 422).
- **Serviços** (`app/services`) concentram as regras de negócio e o cálculo do
  status da validade.
- **Repositórios** (`app/repositories`) fazem o acesso ao banco.
- **Schemas** (`app/schemas`) validam a entrada e definem a saída da API.
- **Models** (`app/models`) mapeiam as tabelas.

No frontend, todas as chamadas HTTP ficam em `src/services`, um módulo por
recurso da API.

## Estrutura

```text
.
├── .github/workflows/        # CI do backend e do frontend
├── backend/
│   ├── app/
│   │   ├── api/routes/       # endpoints
│   │   ├── core/             # configuração por variáveis de ambiente
│   │   ├── database/         # conexão e sessão
│   │   ├── models/           # tabelas (SQLAlchemy)
│   │   ├── repositories/     # acesso aos dados
│   │   ├── schemas/          # entrada e saída (Pydantic)
│   │   ├── scripts/          # importação da Anvisa
│   │   └── services/         # regras de negócio
│   ├── alembic/versions/     # migrations
│   ├── data/                 # amostra dos dados abertos da Anvisa
│   ├── tests/                # unit e integration
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/       # busca, formulário, filtros e lista
│   │   └── services/         # chamadas à API
│   ├── tests/                # unit, integration e e2e
│   └── Dockerfile
├── compose.yaml              # db + api + frontend
├── Makefile
└── .env.example
```

## Pré-requisitos

- Docker e Docker Compose
- GNU Make (no Windows, rode os comandos pelo **Git Bash**)
- Para rodar os testes fora do Docker: Python 3.13 com Poetry e Node.js 22

## Variáveis de ambiente

Copie o exemplo e ajuste a senha:

```bash
cp .env.example .env
```

| Variável | Uso |
| --- | --- |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | criação do banco no container `db` |
| `POSTGRES_PORT` | porta do PostgreSQL publicada na máquina |
| `DATABASE_URL` | conexão da API com o banco (host `db`, nome do serviço no Compose) |
| `API_PORT` | porta da API publicada na máquina |
| `CORS_ORIGINS` | origens que podem chamar a API (separadas por vírgula) |
| `FRONTEND_PORT` | porta do frontend publicada na máquina |
| `VITE_API_URL` | endereço da API usado pelo navegador |

O arquivo `.env` não é versionado.

## Como executar

```bash
cp .env.example .env
make up-build               # sobe db, api e frontend
make ps                     # os três serviços devem aparecer como healthy
make anvisa-import          # importa a base completa da Anvisa (cerca de 44 MB)
```

Sem internet, ou para testar rápido, importe a amostra que já vem no projeto
(500 linhas do arquivo oficial):

```bash
make anvisa-import-sample
```

Acesse:

- Aplicação: <http://localhost:5173>
- API: <http://localhost:8000>
- Documentação da API (Swagger): <http://localhost:8000/docs>

O código é copiado para as imagens; depois de alterar o código, rode
`make up-build` de novo. Para parar: `make down`.

### Dados da Anvisa

A base vem do arquivo oficial de dados abertos
[`DADOS_ABERTOS_MEDICAMENTOS.csv`](https://dados.anvisa.gov.br/dados/DADOS_ABERTOS_MEDICAMENTOS.csv).
A importação lê o CSV (latin1, separado por `;`), mantém apenas os produtos do
tipo medicamento e, quando o mesmo registro aparece mais de uma vez, fica com a
linha de situação "Ativo". Rodar a importação de novo atualiza os registros já
existentes em vez de duplicar.

A base guarda o registro do produto com 9 dígitos. O número impresso na
embalagem tem 13 dígitos; os 9 primeiros são o registro do produto, e é por eles
que a busca encontra o medicamento.

### Interações medicamentosas

O HomeFarm avisa quando remédios do estoque podem interagir entre si. As interações vêm do projeto de Machine Learning **Interação Medicamentosa** (disciplina C318), em [LucasBelino/interacao-medicamentosa-ml](https://github.com/LucasBelino/interacao-medicamentosa-ml).

Aquele projeto treina o modelo offline e gera duas tabelas. O HomeFarm só consulta o resultado, sem treinar nem executar o modelo:

| Arquivo em `backend/data/interacoes/` | Conteúdo |
| --- | --- |
| `interacoes.csv` | pares de fármacos com interação conhecida na base DDInter ou prevista pelo modelo |
| `registro_farmacos.csv` | registro da Anvisa e o princípio ativo padronizado de cada produto |

Para importar, com os serviços no ar:

```bash
make interacoes-import
```

Para usar uma versão nova do modelo, copie os dois arquivos da pasta [`output/`](https://github.com/LucasBelino/interacao-medicamentosa-ml/tree/main/output) daquele repositório para `backend/data/interacoes/`, rode `make up-build` e importe de novo.

Na interface:

- a lista do estoque mostra o quadro **Interações entre os remédios de casa**, com a gravidade de cada combinação;
- ao escolher um remédio no formulário, aparece um aviso se ele interage com o que já está em casa;
- interações da base científica e previsões do modelo aparecem com textos diferentes, e as previsões mostram a chance de interação estimada pelo modelo.

As previsões servem como alerta. Elas não substituem a orientação de um farmacêutico ou médico.

## Migrações

As migrations ficam em `backend/alembic/versions` e são aplicadas
automaticamente quando o container da API sobe.

| Comando | Ação |
| --- | --- |
| `make db-upgrade` | aplica as migrations pendentes no container da API |
| `make db-current` | mostra a versão atual do banco |
| `make db-migration msg="descricao"` | gera uma migration a partir dos models (exige `make install` e o banco no ar) |

## API

| Método | Caminho | Descrição |
| --- | --- | --- |
| `GET` | `/medicamentos?busca=` | busca na base da Anvisa (mínimo de 2 caracteres) |
| `GET` | `/medicamentos/{registro}` | detalhes de um medicamento |
| `GET` | `/estoque?status=&local=` | lista o estoque (`status`: `vencido`, `vencendo` ou `ok`) |
| `GET` | `/estoque/{id}` | busca um item |
| `POST` | `/estoque` | cadastra um item |
| `PUT` | `/estoque/{id}` | atualiza um item |
| `DELETE` | `/estoque/{id}` | remove um item |
| `GET` | `/interacoes` | interações entre os remédios do estoque |
| `GET` | `/interacoes/verificar?registro=` | interações que um medicamento teria com o estoque |

Respostas de erro:

| Situação | Código | Mensagem |
| --- | --- | --- |
| medicamento fora da base | 404 | Medicamento não encontrado na base da Anvisa |
| registro inativo | 422 | Registro inativo na Anvisa |
| lote repetido | 409 | Este lote já está cadastrado para o medicamento |
| item inexistente | 404 | Item {id} não encontrado no estoque |
| dados inválidos | 422 | detalhes da validação |

## Testes

| Comando | O que executa |
| --- | --- |
| `make test` | testes do backend (Pytest, com SQLite em memória) |
| `make lint` / `make format-check` | lint e formatação do backend (Ruff) |
| `make frontend-test` | testes unitários e de integração do frontend (Vitest), com `fetch` simulado |
| `make frontend-check` | lint e formatação do frontend (Biome) |
| `make frontend-build` | build de produção do frontend |
| `make e2e` | testes E2E com Playwright usando frontend, API e PostgreSQL reais |
| `make check-all` | todas as verificações acima (exige Docker) |

Antes de rodar os testes fora do Docker, instale as dependências com
`make install` e `make frontend-install`. Na primeira vez, o Playwright pode
pedir o navegador: `npx --prefix frontend playwright install chromium`.

O `make e2e` sobe uma stack separada (projeto `homefarm-e2e`, portas 8001, 5174
e 5433), importa a amostra da Anvisa, roda o Playwright e remove tudo com
`down -v`, sem tocar no banco de desenvolvimento.

## Integração contínua

| Workflow | Jobs |
| --- | --- |
| `CI - Backend` | Formatacao e lint (Ruff) e Pytest |
| `CI - Frontend` | Biome (lint e formatacao) e, em seguida, Vitest, Build e E2E (`make e2e`) |

Os workflows rodam a cada push nas branches `main` e `projeto-final` e em todo
Pull Request.

## Comandos disponíveis

```bash
make help
```
