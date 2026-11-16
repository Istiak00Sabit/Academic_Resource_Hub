# Academic Resource Hub

A Flask-based academic resource management portal for students, teachers, and administrators. This repository also demonstrates **containerizing a Python web application with Docker, deploying it to a Linux virtual machine, and providing optional remote access with ngrok**.

> **Project type:** Educational / portfolio demonstration. The original deployment used a Windows development machine and a Linux VM acting as an application server. The remote-access demo used an ngrok tunnel. **This is not a production or managed public-cloud deployment.**

## Contents

1. [Features](#features)
2. [Tech stack and architecture](#tech-stack-and-architecture)
3. [Prerequisites](#prerequisites)
4. [Option A: Run with Docker on Windows](#option-a-run-with-docker-on-windows)
5. [Option B: Run with Docker on Linux](#option-b-run-with-docker-on-linux)
6. [Option C: Build on Windows and deploy on a Linux VM](#option-c-build-on-windows-and-deploy-on-a-linux-vm)
7. [Optional: Remote access using ngrok](#optional-remote-access-using-ngrok)
8. [Option D: Run directly with Python](#option-d-run-directly-with-python)
9. [First-time use and accounts](#first-time-use-and-accounts)
10. [Troubleshooting and useful commands](#troubleshooting-and-useful-commands)
11. [Project structure and security notes](#project-structure-and-security-notes)

## Features

- Student and teacher registration
- Administrator approval of new accounts
- Separate user dashboards, including an administrator dashboard
- Academic resource uploads, browsing, searching, and downloads
- Resource and user management
- SQLite database for this educational deployment

## Tech stack and architecture

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask, Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript, Jinja2 templates |
| Database | SQLite |
| Containerization | Docker |
| Server environment | Linux running in a virtual machine |
| Remote access (optional) | ngrok HTTP tunnel |
| Source control | Git / GitHub |

```text
Windows development computer
  | Flask project + Dockerfile
  | docker build + docker save
  v
Docker image exported as .tar
  | file transfer to a Linux VM
  | docker load + docker run
  v
Linux virtual machine (application server)
  | Docker container running Flask on port 5000
  +--> Local access: http://localhost:5000
  +--> Optional ngrok tunnel --> Remote HTTPS browser access
```

**Important concepts:** A Docker **image** is a packaged application; a **container** is its running instance. The Linux VM acts as the host for Docker. ngrok provides a public tunnel to the running app; it does not move the app to a public cloud.

## Prerequisites

To run with Docker, you need:

- Git (or download and extract the repository ZIP)
- Docker Desktop with Linux containers (Windows), **or** Docker Engine (Linux)
- A free local TCP port **5000** (or change the published host port)

For the original cross-machine workflow, additionally have:

- A Linux VM in VirtualBox, VMware, or another hypervisor
- Docker Engine installed **inside the Linux VM**
- A way to transfer a `.tar` image file to the VM (shared folder, SSH/SCP, or removable media)
- Internet connectivity on the machine running ngrok, if using remote access

Install Docker using the official [Docker documentation](https://docs.docker.com/get-docker/). On Linux, commands shown as `docker` assume your user can run Docker; if not, use the appropriate `sudo` configuration.

### Get the code

If the repository has already been published to GitHub:

```bash
git clone https://github.com/istiak00sabit/AcademicResourceHub.git
cd AcademicResourceHub
```

This clone command will work **after** the `AcademicResourceHub` repository is published under the `istiak00sabit` GitHub account. If using a downloaded ZIP instead, extract it and open a terminal **inside the folder containing `Dockerfile`**.

### Set up configuration (`.env`)

The app reads three important environment variables:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Signs Flask sessions; use a long random value |
| `ADMIN_USERNAME` | Username for administrator login |
| `ADMIN_PASSWORD` | Password for administrator login |

Generate a strong secret (Python installed on your machine):

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Then copy `.env.example` to `.env`, and **edit** these values:

```dotenv
SECRET_KEY=PASTE_YOUR_RANDOM_SECRET_HERE
ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=choose_a_strong_unique_password
```

Never commit `.env`, passwords, ngrok auth tokens, or real student data. `.gitignore` excludes `.env`.

## Option A: Run with Docker on Windows

Use **PowerShell**, with Docker Desktop running.

**1.** From the project folder, create and edit your configuration:

```powershell
Copy-Item .env.example .env
notepad .env
```

**2.** Build the Docker image:

```powershell
docker build -t academic-resource-hub:local .
```

**3.** Start the container (PowerShell syntax; copy exactly):

```powershell
docker run -d --name academic-resource-hub --env-file .env -p 5000:5000 -v academic-hub-db:/app/instance -v academic-hub-uploads:/app/uploads academic-resource-hub:local
```

**4.** Open **http://localhost:5000** or **http://localhost:5000/login** in your browser.

**5.** Check that it is running:

```powershell
docker ps
docker logs academic-resource-hub
```

If the container already exists, use `docker start academic-resource-hub` rather than creating another container with the same name.

## Option B: Run with Docker on Linux

Use an Ubuntu/Debian-style Linux terminal with Docker Engine available.

**1.** Configure the app:

```bash
cp .env.example .env
nano .env
```

**2.** Build and start:

```bash
docker build -t academic-resource-hub:local .
docker run -d --name academic-resource-hub \
  --env-file .env \
  -p 5000:5000 \
  -v academic-hub-db:/app/instance \
  -v academic-hub-uploads:/app/uploads \
  academic-resource-hub:local
```

**3.** Verify:

```bash
docker ps
docker logs academic-resource-hub
curl -I http://localhost:5000/login
```

**4.** Browse to `http://localhost:5000/login` on that Linux computer. From another computer on the same reachable network, use `http://LINUX_IP:5000/login` (replace `LINUX_IP` with the machine's address). VM network mode, firewall rules, and port forwarding may require configuration.

## Option C: Build on Windows and deploy on a Linux VM

This is the workflow closest to the original hands-on project.

### Step 1 — Build and export on Windows

In **PowerShell** from the project directory:

```powershell
docker build -t academic-resource-hub:local .
docker save -o academic-resource-hub.tar academic-resource-hub:local
```

The output is a Docker image archive (`academic-resource-hub.tar`). **Do not upload this large binary file to GitHub**; publish the `Dockerfile` and source instead.

### Step 2 — Transfer the image to the Linux VM

Use a VM shared folder, removable drive, or SCP. Example **only if SSH is enabled and reachable** on the Linux VM:

```powershell
scp .\academic-resource-hub.tar username@LINUX_VM_IP:/home/username/
```

Replace `username` and `LINUX_VM_IP`. Transfer `.env.example` as well, or make a new `.env` manually on the VM (never share an actual secret in GitHub).

### Step 3 — Load the image and run the app inside the Linux VM

In the **Linux VM terminal**, from the directory containing the transferred image:

```bash
docker load -i academic-resource-hub.tar
```

Create an `.env` file locally on the VM with the values described in [Set up configuration](#set-up-configuration-env). Then run:

```bash
docker run -d --name academic-resource-hub \
  --env-file .env \
  -p 5000:5000 \
  -v academic-hub-db:/app/instance \
  -v academic-hub-uploads:/app/uploads \
  academic-resource-hub:local

docker ps
docker logs academic-resource-hub
curl http://127.0.0.1:5000/login
```

On the VM, `http://localhost:5000/login` should now reach the running app. To reach it from Windows, you may need VM bridged networking or NAT port forwarding. For example, if the VM has a reachable address, open `http://LINUX_VM_IP:5000/login` from Windows.

## Optional: Remote access using ngrok

**Only do this for a disposable demonstration with test data.** This project has **not** been security-audited for exposure to the public internet.

1. Confirm that the app already responds at `http://localhost:5000/login` **from the Linux VM**.
2. Install ngrok and configure your account's auth token using the [official ngrok instructions](https://ngrok.com/docs/getting-started/).
3. From a terminal on the Linux VM, run:

```bash
ngrok http 5000
```

4. ngrok shows a public **HTTPS forwarding URL**. Open that URL from another device to verify access.
5. Stop the tunnel with **Ctrl+C** after testing.

ngrok can also run on another machine, but that machine must be able to reach the app's exposed port. The ngrok URL is **not a password**; do not publish real student or teacher records through an unsecured demo, and never commit an ngrok auth token.

## Option D: Run directly with Python

Docker is recommended for reproducing the portfolio deployment, but a local developer can run Flask directly.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = "replace-with-a-long-random-string"
$env:ADMIN_USERNAME = "admin_local"
$env:ADMIN_PASSWORD = "replace-with-a-strong-password"
python app.py
```

### Linux (bash)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="replace-with-a-long-random-string"
export ADMIN_USERNAME="admin_local"
export ADMIN_PASSWORD="replace-with-a-strong-password"
python app.py
```

Then open **http://localhost:5000/login**. The Python commands set environment variables for the current terminal session only. The app does **not** automatically load `.env` when run directly with `python app.py`.

## First-time use and accounts

1. Open `/login`.
2. Choose **Admin** and sign in using the `ADMIN_USERNAME` and `ADMIN_PASSWORD` values from your environment. No public default admin password is included.
3. Create a test student or teacher account using the registration pages.
4. As admin, approve the pending account.
5. Sign in with the approved account to access its features. Teachers and approved class representatives can use the resource-upload workflow.

The SQLite database is created automatically on initial startup in Flask's `instance/` directory. Uploaded resources are stored under `uploads/`. In the Docker examples, **named volumes** persist both locations across ordinary container replacement.

## Troubleshooting and useful commands

| Issue | What to check |
| --- | --- |
| Browser cannot load `localhost:5000` | Run `docker ps` and `docker logs academic-resource-hub` |
| Port 5000 already in use | Use `-p 5001:5000`, then visit `http://localhost:5001` |
| `docker: command not found` | Install/start Docker Desktop or Docker Engine |
| `permission denied` accessing Docker on Linux | Check Docker group/daemon permissions or use `sudo` appropriately |
| `container name already in use` | Use `docker start academic-resource-hub`, or stop/remove it before recreating |
| Admin cannot sign in | Check `ADMIN_USERNAME`/`ADMIN_PASSWORD` in `.env`; changes require a **new container**, not just `docker restart` |
| Student or teacher login denied | New accounts require admin approval |
| App works inside VM but not on Windows | Check VM networking, firewall, guest IP, and published port |
| ngrok URL does not load | Confirm local service on port 5000, check ngrok forwarding output and tunnel status |
| Files disappear after container removal | Use the named volumes shown in the commands |

Useful Docker commands:

```bash
docker ps -a                       # all containers
docker logs -f academic-resource-hub  # follow logs
docker stop academic-resource-hub     # stop
docker start academic-resource-hub    # restart existing
docker rm academic-resource-hub       # remove STOPPED container; volumes remain
```

To apply changed `.env` values to the existing container, stop it, remove it, and run the original `docker run --env-file .env ...` command again. The named volumes remain intact unless separately deleted.

## Project structure

```text
AcademicResourceHub/
├── app.py                 # Flask routes and business logic
├── models.py              # SQLAlchemy models
├── Dockerfile             # Container image definition
├── requirements.txt       # Python dependencies
├── .env.example           # Configuration template (safe to publish)
├── .dockerignore
├── .gitignore
├── templates/             # HTML/Jinja2 views
├── static/                # CSS and JavaScript
├── docs/                  # Optional redacted deployment screenshots
├── DEPLOYMENT.md          # Additional VM deployment notes
└── README.md              # This guide
```

## Security notes and limitations

- This is an **educational prototype**, not production-ready hosting. The container currently starts Flask's built-in server, not a production WSGI deployment.
- Before any real public deployment, review authentication/authorization, add CSRF protection, rate limiting, secure file upload validation, and appropriate HTTPS/session protections.
- Use test accounts and non-sensitive sample data for ngrok demonstrations.
- Do not push `.env`, actual databases, uploaded course files containing private information, ngrok tokens, Docker image archives, or virtual environments to GitHub.
- The repository does not include prepopulated users, test credentials, or fabricated server screenshots. Add **real, redacted** screenshots under `docs/` if available.

## Internship-relevant experience

This project demonstrates a practical development-to-deployment workflow: **Flask development on Windows → Docker image build → transfer to Linux VM → containerized application hosting → optional remote HTTP access with ngrok**.
