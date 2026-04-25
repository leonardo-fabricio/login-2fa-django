# Study Django - Autenticacao com 2 fatores

Aplicacao de exemplo em Django para autenticacao com dois fatores (2FA), usando uma API externa (ex.: Evolution API) para envio do codigo por mensagem.

## Tecnologias

- Python 3
- Django 6
- SQLite
- JWT com `djangorestframework-simplejwt`
- Integracao HTTP com `requests` para envio do codigo 2FA

## Como funciona o fluxo de autenticacao

1. O usuario se cadastra no endpoint de registro.
2. No login, email e senha sao validados.
3. Se as credenciais estiverem corretas, um codigo de 6 digitos e gerado e salvo.
4. O codigo e enviado para o telefone do usuario pela API externa (Evolution API).
5. O usuario envia email + codigo para validacao.
6. Se o codigo for valido e nao estiver expirado, a API retorna os tokens JWT (`access` e `refresh`).

## Estrutura principal

- `user/models.py`
  - `CustomUser`: usuario customizado com email como identificador.
  - `TwoFactorCode`: codigo temporario para 2FA (expira em 5 minutos).
- `user/api/v1/views.py`
  - `register_view`: cria usuario.
  - `login_view`: valida credenciais e envia codigo 2FA.
  - `verify_view`: valida codigo e retorna tokens JWT.
- `user/utils.py`
  - `generate_random_code`: gera codigo de 6 digitos.
  - `send_message_by_evolution_api`: integra com a API externa para envio da mensagem.

## Requisitos

- Python 3.10+ (recomendado)
- Ambiente virtual ativo
- Dependencias instaladas em `requeriments.txt`

## Instalacao e execucao

```bash
# 1) Criar ambiente virtual (opcional, se ainda nao existir)
python -m venv .venv

# 2) Ativar ambiente virtual
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# 3) Instalar dependencias
pip install -r requeriments.txt

# 4) Rodar migracoes
python manage.py makemigrations
python manage.py migrate

# 5) Iniciar servidor
python manage.py runserver
```

Servidor local padrao: `http://127.0.0.1:8000`

## Variaveis de ambiente

Crie um arquivo `.env` na raiz do projeto (ou use o `.env.example` como base):

```env
ALLOWED_HOSTS="localhost,127.0.0.1"
BASE_ROUTE_EVOLUTION_API="http://localhost:8080"
INSTANCE_EVOLUTION_API="bot1"
API_KEY_EVOLUTION_API="123456"
```

### Descricao

- `BASE_ROUTE_EVOLUTION_API`: URL base da API externa.
- `INSTANCE_EVOLUTION_API`: instancia usada no envio de mensagem.
- `API_KEY_EVOLUTION_API`: chave da API externa.
- `ALLOWED_HOSTS`: hosts permitidos pelo Django.

## Endpoints

Base URL: `/api/v1/`

### 1) Registro

- **POST** `/api/v1/register/`

Body:

```json
{
  "name": "Leonardo",
  "email": "leo@email.com",
  "phone": "5511999999999",
  "password": "12345678"
}
```

Resposta de sucesso (`201`):

```json
{
  "detail": "Usuario registrado com sucesso.",
  "user": {
    "id": 1,
    "name": "Leonardo",
    "email": "leo@email.com",
    "phone": "5511999999999"
  }
}
```

### 2) Login (etapa 1 do 2FA)

- **POST** `/api/v1/login/`

Body:

```json
{
  "email": "leo@email.com",
  "password": "12345678"
}
```

Resposta esperada (`200`) quando o codigo for enviado:

```json
{
  "2fa_required": true
}
```

### 3) Verificacao do codigo (etapa 2 do 2FA)

- **POST** `/api/v1/verify_code/`

Body:

```json
{
  "email": "leo@email.com",
  "code": "123456"
}
```

Resposta de sucesso (`200`):

```json
{
  "detail": "Login realizado com sucesso.",
  "tokens": {
    "access": "<jwt_access_token>",
    "refresh": "<jwt_refresh_token>"
  },
  "user": {
    "id": 1,
    "name": "Leonardo",
    "email": "leo@email.com"
  }
}
```

## Observacoes importantes

- Este projeto e um exemplo educacional, nao pronto para producao.
- O endpoint de `login` nao retorna token imediatamente; ele dispara o segundo fator.
- Os tokens sao retornados somente apos validar o codigo em `verify_code`.
- O codigo 2FA expira em 5 minutos.
- Em producao, use HTTPS, segredos seguros, log estruturado, tratamento de excecoes e politicas de rate limit.

## Melhorias sugeridas

- Adicionar DRF `APIView`/`Serializer` para validacao mais robusta.
- Registrar tentativas de codigo invalido e bloqueio temporario.
- Implementar expiracao e limpeza automatica de codigos antigos.
- Adicionar testes automatizados para os fluxos de registro/login/2FA.

