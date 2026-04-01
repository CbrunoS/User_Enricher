# User Enricher

Aplicação em Python para enriquecer usuários de um arquivo CSV com dados vindos de uma API externa.

O projeto funciona de duas formas:

- modo batch, processando o arquivo local e gerando saídas em `JSON` e `CSV`
- modo API, expondo endpoints com `FastAPI`

Também há um fallback local para continuar funcionando quando a API externa estiver indisponível.

## O Que O Projeto Faz

O fluxo principal é simples:

1. lê um CSV com `id`, `nome` e `email`
2. consulta uma fonte remota de usuários
3. cruza os registros pelo e-mail
4. adiciona dados complementares como empresa, cidade e telefone
5. classifica cada usuário como `encontrado`, `nao_encontrado` ou `email_invalido`
6. salva os resultados em arquivos de saída

## Principais Recursos

- leitura e validação de CSV
- enriquecimento de usuários por e-mail
- geração de saída em `JSON` e `CSV`
- logs de execução
- fallback local para cenários sem acesso à API externa
- API HTTP com FastAPI
- configuração por variáveis de ambiente

## Estrutura Do Projeto

```text
user_enricher/
├── app/
│   ├── api.py
│   ├── config.py
│   ├── logger_config.py
│   ├── main.py
│   ├── processor.py
│   ├── reader.py
│   ├── service.py
│   └── writer.py
├── data/
│   ├── api_users_fallback.json
│   └── entrada.csv
├── logs/
│   └── app.log
├── output/
│   ├── nao_encontrados.json
│   ├── saida.csv
│   └── saida.json
└── requirements.txt
```

## Tecnologias

- Python
- Requests
- FastAPI
- Uvicorn

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Como Executar

### 1. Processamento Em Lote

Executa o fluxo principal usando o arquivo `data/entrada.csv`:

```bash
python3 -m app.main
```

Arquivos gerados:

- `output/saida.json`
- `output/saida.csv`
- `output/nao_encontrados.json`

### 2. API Web

Para subir a API localmente:

```bash
python3 -m app.api
```

Ou, se preferir:

```bash
uvicorn app.api:app --host 127.0.0.1 --port 8000 --reload
```

Depois, abra no navegador:

- `http://127.0.0.1:8000/docs`

## Endpoints Da API

- `GET /`
- `GET /health`
- `POST /enrich`
- `POST /process-file`

## Exemplo De Requisição

### Enriquecer Usuários Via API

```bash
curl -X POST http://127.0.0.1:8000/enrich \
  -H "Content-Type: application/json" \
  -d '{
    "users": [
      {"id": "1", "nome": "Leanne Graham", "email": "Sincere@april.biz"},
      {"id": "2", "nome": "Usuário Teste", "email": "email-invalido"}
    ],
    "save_outputs": false
  }'
```

### Processar O Arquivo Configurado

```bash
curl -X POST http://127.0.0.1:8000/process-file
```

## Formato Do Arquivo De Entrada

Arquivo padrão: `data/entrada.csv`

Exemplo:

```csv
id,nome,email
1,Leanne Graham,Sincere@april.biz
2,Ervin Howell,Shanna@melissa.tv
3,Usuario Inexistente,inexistente@email.com
```

Colunas obrigatórias:

- `id`
- `nome`
- `email`

## Formato Da Saída

Cada registro enriquecido contém:

- `id_arquivo`
- `nome_arquivo`
- `email`
- `status`
- `empresa`
- `cidade`
- `telefone`
- `processed_at`

Status possíveis:

- `encontrado`
- `nao_encontrado`
- `email_invalido`

Exemplo:

```json
{
  "id_arquivo": "1",
  "nome_arquivo": "Leanne Graham",
  "email": "Sincere@april.biz",
  "status": "encontrado",
  "empresa": "Romaguera-Crona",
  "cidade": "Gwenborough",
  "telefone": "1-770-736-8031 x56442",
  "processed_at": "2026-04-01T13:56:57.765392"
}
```

## Configuração

O projeto pode ser ajustado por variáveis de ambiente:

- `USER_ENRICHER_INPUT_CSV`
- `USER_ENRICHER_OUTPUT_JSON`
- `USER_ENRICHER_OUTPUT_CSV`
- `USER_ENRICHER_OUTPUT_NOT_FOUND_JSON`
- `USER_ENRICHER_LOG_FILE`
- `USER_ENRICHER_API_URL`
- `USER_ENRICHER_API_TIMEOUT`
- `USER_ENRICHER_API_RETRIES`
- `USER_ENRICHER_API_FALLBACK_FILE`
- `USER_ENRICHER_ALLOW_API_FALLBACK`
- `USER_ENRICHER_HOST`
- `USER_ENRICHER_PORT`

Exemplo:

```bash
export USER_ENRICHER_API_URL="https://jsonplaceholder.typicode.com/users"
export USER_ENRICHER_ALLOW_API_FALLBACK="true"
export USER_ENRICHER_HOST="127.0.0.1"
export USER_ENRICHER_PORT="8000"
```

## Como o Código Está Organizado

- `app/main.py`: ponto de entrada do processamento em lote
- `app/api.py`: aplicação FastAPI
- `app/service.py`: fluxo principal de processamento e persistência
- `app/processor.py`: lógica de consulta, validação e enriquecimento
- `app/reader.py`: leitura e saneamento do CSV
- `app/writer.py`: geração dos arquivos de saída
- `app/config.py`: configurações centralizadas
- `app/logger_config.py`: configuração de logs

## Resiliência Da Integração Externa

Se a API remota falhar por rede, DNS ou indisponibilidade temporária, o projeto:

- tenta novamente
- usa o arquivo `data/api_users_fallback.json` se o fallback estiver habilitado
- registra nos logs qual foi a origem dos dados

Isso permite que a aplicação continue utilizável mesmo em ambientes com restrição de conexão.

## Melhorias Futuras

- adicionar testes automatizados
- criar uma interface web mais amigável além do `/docs`
- permitir upload de CSV pela API
- adicionar suporte a `.env`
- preparar containerização com Docker
