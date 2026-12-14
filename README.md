# SpendLens

SpendLens is a self-hosted personal finance application built with Python and Flask. It turns photographs of shopping receipts and payment screenshots into editable expense records. The aim is to understand both how much money was spent and what was purchased, without manually typing every receipt.

## Features

- Batch upload receipt photos and UPI screenshots.
- Extract merchant, date, amount, payment reference and purchased items using a vision model.
- Review and correct extracted records before they affect the dashboard.
- Detect identical uploads and flag possible duplicate payments with the same amount and date.
- Track monthly income, approved expenses, reserved savings and remaining budget.
- Create trip budgets and assign expenses to trips.
- Calculate EMI, SIP, FD and simple or compound interest estimates.
- Export approved transactions as CSV.
- Run locally with SQLite or connect to PostgreSQL.

## Requirements

Python 3.11 or 3.12 is recommended. Internet access is needed to download Python dependencies. Docker, Node.js, npm and a separate database server are not required for the default installation. NVIDIA NIM requires an API key and internet access; Ollama requires a running Ollama server and a compatible vision model. Demo mode supports manual expense entry without AI.

## Quick start

Download and extract the repository or clone it with Git. Open the extracted SpendLens directory.

### Windows

Install Python from https://www.python.org/downloads/ if it is not already installed. Enable the Python launcher or PATH option in the installer. Double-click `install.bat`, or run it from a terminal:

```powershell
.\install.bat
```

The installer creates an isolated virtual environment, installs Python dependencies, prompts for AI and database settings, and starts the application. No administrator privileges are normally required. On subsequent launches use `start.bat`.

### Linux

Install Python and its virtual environment package using your distribution's package manager. For example, on Ubuntu or Debian:

```bash
sudo apt install python3 python3-venv
bash install.sh
```

On subsequent launches run `bash start.sh`.

### Manual installation

```bash
python -m venv .venv
```

Activate the environment using `.venv\Scripts\activate` on Windows Command Prompt or `source .venv/bin/activate` on Linux. Then run:

```bash
python -m pip install -r requirements.txt
python setup.py
python run.py
```

Open http://127.0.0.1:8000 and create the first administrator account. Choose a password of at least 12 characters. The server binds to localhost by default. Stop it with Ctrl+C.

## AI configuration

The setup script offers three providers. Settings are saved locally in `.env`, which must not be committed to GitHub.

| Provider | Suggested model | Requirements |
| --- | --- | --- |
| NVIDIA NIM | `nvidia/nemotron-nano-12b-v2-vl` | API key and internet |
| Ollama | `qwen2.5vl:7b` | Running Ollama server and sufficient RAM or VRAM |
| Demo | None | Manual transactions only |

These are configurable suggested model identifiers, not guaranteed available endpoints. Verify current model availability and image-input support before using them.

### NVIDIA NIM

Create an API key at https://build.nvidia.com/. Choose `nvidia` during setup, enter the key at the hidden prompt, and accept or change the model. The setup checks access to the model-list endpoint, not actual receipt inference. Test with a fictional receipt before uploading personal data. Cloud inference sends document images to the provider and may incur charges or rate limits.

### Ollama

Install Ollama from https://ollama.com/download. Start its service (or run `ollama serve` if it is not already running). Choose `ollama` during setup. The default host is `http://127.0.0.1:11434`. A remote server URL can also be supplied. The installer offers to pull a missing model when a local CLI and server are available. Otherwise run the following on the Ollama host:

```bash
ollama pull qwen2.5vl:7b
```

A vision-capable model is required; a text-only coding model cannot read receipt images. Model downloads can be several gigabytes. Remote Ollama servers should be protected from unauthorised access.

### Change provider or model

Stop the application, then run:

```powershell
.\.venv\Scripts\python.exe setup.py --reconfigure
```

On Linux use `.venv/bin/python setup.py --reconfigure`. Existing application secrets and database settings are retained unless explicitly changed. Restart the application afterwards.

## Database

SQLite is the default and requires no additional installation. Flask stores the database in `instance/spendlens.sqlite3`. Tables are created on first launch. For a backup, stop the application and copy the instance directory and the private `.env` file to a secure location.

For PostgreSQL, install and start PostgreSQL separately, then create a dedicated database and role using an administrator session:

```sql
CREATE ROLE spendlens LOGIN;
\password spendlens
CREATE DATABASE spendlens OWNER spendlens;
```

Enter a connection URL during setup, such as `postgresql+psycopg://spendlens:PASSWORD@localhost:5432/spendlens`. URL-encode special characters in the password. Changing the connection does not migrate existing records; back up and migrate data separately. The application does not currently include schema migration tooling.

## Optional Docker deployment

Docker is only an alternative for users who already have it. Configure `.env` with the native setup script first, then run `docker compose up -d --build`. Compose provisions its own PostgreSQL database and publishes the application on localhost port 8000. It does not reuse the native SQLite database. For Ollama, the container defaults to `http://host.docker.internal:11434`; set `DOCKER_OLLAMA_URL` if needed and ensure the server is reachable from the container. Stop with `docker compose down`. Do not use `-v` unless you intend to delete the database volume.

## Using the application

1. Set monthly income and reserved savings on the dashboard.
2. Upload one or more receipt or payment images. Supported input is image files readable by Pillow, not PDF statements.
3. Inspect extracted records and product details. Correct merchant, amount, date and category.
4. Approve valid expenses. If a receipt and UPI screenshot describe the same payment, approve the receipt and mark the other record as a duplicate.
5. Create trip budgets if needed and assign transactions during review.
6. Export approved records or open the financial calculators.

The dashboard counts approved transactions dated in the current calendar month. Reserved savings are an allocation rather than an expense. Remaining budget is income minus savings minus approved monthly expenses; it is not a verified bank balance. Calculators are illustrative and exclude taxes and fees unless stated.

## Architecture

```text
Browser (HTML, CSS)
        |
Flask routes / authentication / CSRF
        |
Image validation and preprocessing (Pillow)
        |
NVIDIA NIM or Ollama -> JSON extraction
        |
Review / duplicate checks / approval
        |
SQLAlchemy -> SQLite or PostgreSQL
        |
Dashboard / trip budgets / CSV export
```

`app.py` contains application routes, database models and extraction logic. `finance.py` contains calculator functions. `setup.py` manages configuration, `run.py` starts the local Waitress server, and `templates/` and `static/` contain the interface. `tests/` contains calculator tests. `.github/workflows/ci.yml` runs checks on GitHub.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Python not found | Install Python and reopen the terminal. |
| Linux venv creation fails | Install the distribution's python3-venv package. |
| Port 8000 already in use | Stop the other application using that port. |
| NVIDIA extraction fails | Check key, quota, model availability and vision support. |
| Ollama connection fails | Start Ollama and verify the host URL and downloaded model. |
| PostgreSQL connection fails | Check service, credentials, database and connection URL. |
| Wrong receipt values | Use a clearer image and correct the review record manually. |
| Installer asks no questions | Existing configuration is preserved; use reconfigure. |

## Security and privacy

Passwords are hashed, forms use CSRF protection, and transaction queries are scoped to the signed-in account. The application is intended for local use, not public internet exposure. The API key is stored in a local configuration file, not encrypted by the application. Keep that file and database private. Uploaded images are processed in memory rather than retained as an image archive. NVIDIA receives images when selected; Ollama processes them on the configured host. Use fictional receipts for screenshots, tests and public GitHub examples. Never commit real financial data or API keys.

## Development and testing

```bash
python -m pip install -r requirements.txt pytest
python -m pytest -q
python -m compileall -q app.py finance.py setup.py run.py
```

The current automated tests cover financial calculations. Live provider inference, PostgreSQL and cross-platform installation require additional integration testing.

## Current limitations and roadmap

This is a development preview. Receipt extraction is not guaranteed accurate. Duplicate warnings use exact file hashes and matching amount/date; automatic reconciliation and linking of supporting documents are not implemented. Product details are displayed as extracted JSON rather than aggregated inventory analytics. PDF bank statements, monthly history controls, AI chat, browser-based provider settings, multi-user registration, automated backups and production deployment hardening remain future work. Python and optional Ollama/PostgreSQL must be installed separately. No paid service is necessary for manual local use; AI provider usage and hosting may have costs.

## Contributing

Report reproducible issues with the operating system, Python version and redacted error details. Use a separate branch for changes and include tests where practical. Do not include secrets or personal receipts in issues or pull requests.

No software license has been selected yet. The repository owner should choose a license before distributing it as open-source software.

## Workspace interface

The native edition uses a responsive sidebar with separate Overview, Transactions, Document Studio, Purchase Insights, Budget, Trips, Financial Tools and Settings screens. No npm build or CDN is required. The overview includes category bars and daily spending. Use the month selector to inspect approved expenses for a reporting period. Income and savings are current plan values, not historical snapshots. Purchase quantities are grouped by exact item name and unit; spelling variants and unit conversions are not automatically merged.

The transaction screen supports text search, manual entry, approval, editing, duplicate marking and CSV export. The document studio accepts multiple images with drag and drop. Possible duplicates are flagged by reference or matching date and amount; they require manual review. The settings screen shows the configured provider and model without exposing secrets. To change AI settings, stop the server and run the reconfiguration command described above.

### Updating an existing native installation

Stop SpendLens. Back up the entire existing project, especially `.env` and `instance/` (or the external PostgreSQL database). Extract the new release over the existing project directory, preserving those files and `.venv`. Run `install.bat` or `bash install.sh` to refresh dependencies, then use the normal start script. This interface update does not change the database schema. Do not publish your `.env`, database, receipts or virtual environment to GitHub.

### Validation and limitations

The redesigned templates have been syntax-parsed and the financial calculation unit tests pass. Live OCR, Windows installation and browser rendering have not been verified for this release. PDF imports, automatic reconciliation, historical budget snapshots and AI chat are not implemented. The NVIDIA default is a suggested vision model, not a guaranteed available endpoint. The dedicated Parse model may need a different request adapter.
