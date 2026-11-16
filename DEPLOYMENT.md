# Deployment walkthrough: Windows → Linux VM → ngrok

The steps below reproduce the **general workflow described for the project**; the original terminal history, VM platform and transfer mechanism were not contained in the ZIP, so specific commands are examples, not claims about the exact historical steps.

## A. Build on Windows (PowerShell)

From the project root, after installing Docker Desktop:

```powershell
docker build -t academic-resource-hub:local .
docker save -o academic-resource-hub.tar academic-resource-hub:local
```

Move the generated tar file to the Linux VM via a shared folder, SCP, or a removable drive. **Do not commit this large image export to GitHub.**

## B. Load and run on the Linux VM

After installing Docker Engine on the Linux VM and copying the image tar there:

```bash
docker load -i academic-resource-hub.tar
cp .env.example .env    # if running from the repository directory
# Set SECRET_KEY, ADMIN_USERNAME and ADMIN_PASSWORD in .env

docker run -d --name academic-resource-hub \
  --env-file .env -p 5000:5000 \
  -v academic-hub-db:/app/instance \
  -v academic-hub-uploads:/app/uploads \
  academic-resource-hub:local

docker ps
docker logs academic-resource-hub
```

If you're transferring only the image tar, create a local `.env` on Linux manually with the three values in `.env.example` (do not copy the real one into GitHub).

**Check local access:** `curl http://127.0.0.1:5000/login`

**Host-to-VM access:** If the VM network allows it, visit `http://<VM-IP>:5000` from the Windows host. Bridged networking or NAT port forwarding may be needed, depending on your VM setup. Do not assume external accessibility by default.

## C. ngrok demo tunnel (optional)

Once ngrok is installed and authenticated following its official documentation, run it **on a machine that can reach the Docker-published port**. For example, on the Linux VM:

```bash
ngrok http 5000
```

ngrok displays a temporary HTTPS public forwarding URL. Use that URL to test remote access. Treat the URL as publicly reachable, not as authentication. Do **not** copy ngrok authtokens or private access URLs into GitHub.

## D. Debugging

```bash
docker ps -a
docker logs --tail 100 academic-resource-hub
sudo ss -lntp | grep 5000
```

For Docker data persistence, the command above uses two **named volumes**: one for SQLite (`/app/instance`) and one for user uploads (`/app/uploads`). Without persistence, container removal may erase data.

## E. Security note

This project still needs security hardening for persistent public exposure (including proper validation of uploaded files, CSRF protection, rate limits, authorization review, HTTPS configuration, and a production web server). Prefer local/private demonstrations; avoid public ngrok exposure with personal data.
