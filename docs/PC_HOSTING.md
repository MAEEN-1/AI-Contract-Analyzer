# Host MAEEN on the desktop PC

This setup serves the website and FastAPI on one local port and publishes it
through an ngrok development domain. The domain remains the same when the
tunnel restarts. The site is reachable only while the PC, Docker Desktop, and
the containers are running.

1. Install Docker Desktop and Git on the PC. Clone the repository and select
   `feature/maeen-delivery-updates`.
2. Create a free ngrok account. Copy the assigned development domain from
   **Domains** and the agent authtoken from the ngrok dashboard. The free
   plan shows visitors a one-time warning page and has traffic limits.
3. Copy `.env.pc.example` to `.env.pc`. Fill in the existing MAEEN server
   credentials, the ngrok authtoken, and the assigned domain. Use a Supabase
   **session pooler** URL for `SUPABASE_DB_URL`. Do not send `.env.pc` to GitHub.
4. In PowerShell, from the repository root, run:

   ```powershell
   docker compose --env-file .env.pc -f compose.pc.yml up -d --build
   docker compose --env-file .env.pc -f compose.pc.yml ps
   git rev-parse HEAD
   ```

5. Open `http://localhost:3001/` on the PC and
   `https://<your-ngrok-domain>/` on another device. Test sign-in, upload,
   analysis, and questions. Record the commit from step 4 and the actual
   browser and device used in the report.
6. Keep the PC awake, Docker Desktop running, and the containers started.
   `restart: unless-stopped` restarts the containers after Docker restarts,
   unless they were stopped manually.

To check errors:

```powershell
docker compose --env-file .env.pc -f compose.pc.yml logs --tail=100 maeen
docker compose --env-file .env.pc -f compose.pc.yml logs --tail=100 tunnel
```

The frontend uses the same origin for all API calls. The backend alone holds
the Supabase and OpenAI keys. The ngrok domain is stable, but this PC setup is
not an always-on cloud host and has no availability guarantee.
