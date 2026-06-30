# Onboarding App — Database Stage

This stage sets up the PostgreSQL database in Docker, with the schema created
automatically on first run and data persisted via a bind mount.

## Prerequisites

You need Docker and the Docker Compose plugin installed. On Pop!_OS (Ubuntu-based),
if you don't have them yet:

```bash
# Install Docker Engine + Compose plugin
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Let your user run docker without sudo (log out/in after this)
sudo usermod -aG docker $USER
```

Check it worked:

```bash
docker --version
docker compose version
```

## Project setup

```bash
# Go to the project folder
cd /home/bdias/projeto_natixis

# Create your local env file from the template
cp .env.example .env
```

Open `.env` and edit the values if you want different credentials than the
defaults:

```
POSTGRES_USER=onboarding_user
POSTGRES_PASSWORD=onboarding_pass
POSTGRES_DB=onboarding_db
```

`.env` is gitignored — it's local-only and won't be committed.

## Starting the database

```bash
docker compose up -d
```

This will:
- Pull the `postgres:16` image (first run only)
- Create the container `onboarding_db`
- Run `db/init/01_schema.sql` automatically, since the data directory is empty
  on first start, creating the `users`, `pedido_onboarding`, `colaborador`,
  `material_software`, and `conta_sistema` tables
- Persist all data to `./db/data` on your host machine via the bind mount

Check it's healthy:

```bash
docker compose ps
```

You should see `onboarding_db` with status `healthy`.

## Verifying the schema

```bash
docker exec -it onboarding_db psql -U onboarding_user -d onboarding_db -c "\dt"
```

(Replace `onboarding_user` / `onboarding_db` if you changed them in `.env`. Since
this runs *inside* the container, the port mapping doesn't matter here.)

You should see all five tables listed.

To open an interactive SQL shell:

```bash
docker exec -it onboarding_db psql -U onboarding_user -d onboarding_db
```

(`\q` to exit.)

If you ever want to connect from a tool on your host machine (e.g. a DB GUI
client) instead of via `docker exec`, use host port **5433** (mapped from the
container's 5432, since 5432 was already in use on this machine):

```
host: localhost
port: 5433
```

## Stopping / restarting

```bash
# Stop the container (data is preserved in ./db/data)
docker compose down

# Start it again later
docker compose up -d
```

## Resetting the database completely

If you change the schema in `db/init/01_schema.sql` and want it to re-run,
you must wipe the data directory — init scripts only run once, on an empty
volume:

```bash
docker compose down
sudo rm -rf db/data
docker compose up -d
```

⚠️ This deletes all data in the database. Only do this in development.

## Project structure

```
projeto_natixis/
├── docker-compose.yml      # Defines the db service
├── .env                    # Your local credentials (gitignored, not committed)
├── .env.example            # Template for required env vars
├── .gitignore
├── db/
│   ├── init/
│   │   └── 01_schema.sql   # Runs once, on first container startup
│   └── data/                # Postgres data files (gitignored, created automatically)
```

## Next steps

All three stages are now in place:
1. ✅ Database (Postgres in Docker, bind-mounted)
2. ✅ Backend (FastAPI + SQLAlchemy)
3. ✅ Frontend (React + Vite)

---

## Stage 2: Backend (FastAPI)

### Add the JWT secret to your .env

Open `.env` and add a `JWT_SECRET` line (any random string — used to sign login
tokens):

```
JWT_SECRET=some-long-random-string-here
```

### Start everything

```bash
docker compose up -d --build
```

This builds the backend image and starts both `db` and `backend`. The backend
waits for the database to report healthy before starting.

Check both are up:

```bash
docker compose ps
```

### Load sample data

Once both containers are healthy:

```bash
docker compose exec backend python seed.py
```

This inserts 2 users (`admin` / `admin123`, is_admin=True; `hr_user` /
`hr12345`, is_admin=False) and 4 sample onboarding processes with collaborators,
hardware/software entries, and system accounts. Safe to re-run — it clears
those tables first each time.

### Explore the API

FastAPI auto-generates interactive docs at:

```
http://localhost:8000/docs
```

Try it out:
1. `POST /auth/login` with `{"username": "admin", "password": "admin123"}` →
   copy the `access_token` from the response.
2. Click "Authorize" at the top of the `/docs` page, paste the token.
3. Try `GET /processes` or `GET /admin/processes`.

### Route map

| Mockup panel | Endpoint |
|---|---|
| Authentication | `POST /auth/login` |
| Create Process | `POST /processes` |
| Inserting Data | `POST /materials`, `POST /accounts` |
| Process Status / Admin | `GET /admin/processes`, `PATCH /admin/processes/{id}/status` (admin only) |

### Notes

- The backend connects to Postgres using the internal Docker network
  (`db:5432`), not the host-exposed port — so it works regardless of which
  host port you mapped Postgres to.
- `./backend/app` is bind-mounted into the container, and uvicorn runs with
  `--reload`, so code changes on your host are picked up automatically
  without rebuilding.
- Admin-only routes (`/admin/*`) check the `is_admin` flag on the logged-in
  user's JWT and return `403` otherwise.

---

## Stage 3: Frontend (React + Vite)

### Start it

```bash
docker compose up -d --build
```

This builds and starts all three services: `db`, `backend`, `frontend`.

### Open the app

```
http://localhost:5173
```

Log in with one of the seeded accounts:
- `admin` / `admin123` — sees the admin-only status dropdown to change a
  process's stage
- `hr_user` / `hr12345` — sees the same process list, read-only

### What's there

Three views, matching the original mockups:
- **Process Status** (default view after login) — every onboarding process
  with collaborator info, a stage tracker (Initialization → Accounts Created
  → Onboarding Complete), and hardware/software + account allocations with
  status pills. Admins get a dropdown to advance the stage.
- **Create Process** — the form from the Create_Process mockup (name,
  company role, priority, onboarding date).
- **Inserting Data** — the form from the Inserting_Data mockup (process ID,
  category, description) for adding hardware/software entries to an existing
  process.

### Notes

- `./frontend/src` is bind-mounted into the container with Vite's dev server
  running, so code changes on your host hot-reload in the browser.
- The frontend talks to the backend at `http://localhost:8000` (the
  host-mapped port), not the internal Docker network address — because the
  React code runs in your browser, not inside a container, it can only reach
  the backend the same way your `curl` command did.
- There's no `accounts` (VPN/Email/Microsoft) creation form in the UI yet —
  the backend route (`POST /accounts`) exists and the seed data includes
  examples, but no panel was specified in the original mockups for creating
  them. Let me know if you want one added.
