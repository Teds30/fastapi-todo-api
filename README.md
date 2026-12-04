## Setup

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Generate a secret key and paste it into `SECRET_KEY` in `.env`:

   ```bash
   openssl rand -hex 32
   ```

3. Set `POSTGRES_PASSWORD` in `.env` (you can generate one with `openssl rand -hex 16`),
   then update `DATABASE_URL` so it uses the same user, password, and database name.

4. Start the API:

   ```bash
   docker compose up --build
   ```