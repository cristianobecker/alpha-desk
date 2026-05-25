# alpha-desk — first dump MVP

MVP para rodar o **primeiro dump manual** de dados em um servidor simples com PostgreSQL.

## O que este dump coleta
- Snapshot de mercado cripto (CoinGecko top 100).
- Snapshot de perfis dos seguidores no X/Twitter (quando credenciais estiverem configuradas).

## Stack
- Python scripts
- PostgreSQL
- Trigger manual via CLI

## Setup rápido
1. Suba o banco:
   ```bash
   docker compose up -d postgres
   ```
2. Crie e ative ambiente Python, depois instale dependências:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Configure variáveis:
   ```bash
   cp .env.example .env
   # editar .env com DATABASE_URL e opcionalmente X_BEARER_TOKEN + X_USER_ID
   ```
4. Inicialize schema:
   ```bash
   set -a; source .env; set +a
   python scripts/init_db.py
   ```

## Rodar primeiro dump manualmente
```bash
set -a; source .env; set +a
python scripts/first_dump.py
```

## Observações importantes sobre X/Twitter
- O script já pagina seguidores e salva snapshot de perfil para qualificação inicial.
- A API do X não expõe de forma direta a data em que cada usuário começou a seguir sua conta.
- Para recorte de 4 anos, o próximo passo é enriquecer com histórico de tweets/temas por follower e score de aderência em AI.
