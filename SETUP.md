# CrypToCare — Complete Development & Setup Document

> **Last updated:** April 20, 2026
> **Branch:** `dApp` — Latest commit: `5e66697 Payout Status`
> **Repository:** `https://github.com/scibizinformatics/cryptocare.git`

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Tech Stack](#2-tech-stack)
3. [Architecture](#3-architecture)
4. [Getting Started](#4-getting-started)
5. [Docker Compose Setup](#5-docker-compose-setup)
6. [Backend (Django REST API)](#6-backend-django-rest-api)
7. [Frontend (Quasar / Vue 3)](#7-frontend-quasar--vue-3)
8. [Smart Contract (CashScript)](#8-smart-contract-cashscript)
9. [Database Schema](#9-database-schema)
10. [API Endpoints](#10-api-endpoints)
11. [Frontend Routes & Pages](#11-frontend-routes--pages)
12. [Services Layer](#12-services-layer)
13. [Deployment (Render)](#13-deployment-render)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Project Overview

CrypToCare is a blockchain-powered charitable donation platform that connects donors with nonprofits using Bitcoin Cash (BCH). It supports:

- **One-time and recurring donations** via CashScript smart contracts
- **Automated payout scheduling** with email-based approval workflows
- **Vault-based fund management** — donor funds are locked in on-chain vaults with configurable withdrawal intervals
- **Donor reclaim** — donors can reclaim funds from vaults with 3+ missed withdrawal cycles
- **Real-time analytics** and transparent donation tracking
- **AI-powered chatbot** for donor/nonprofit support

---

## 2. Tech Stack

| Layer               | Technology                                    | Version                    |
| ------------------- | --------------------------------------------- | -------------------------- |
| **Frontend**        | Quasar Framework (Vue 3 + Vite)               | 2.16+ / Vue 3.5            |
| **Backend**         | Django REST Framework                         | Django 5.2.11 / DRF 3.16.1 |
| **Database**        | PostgreSQL (Docker) / SQLite (fallback)       | PostgreSQL 16-alpine       |
| **Blockchain**      | Bitcoin Cash (BCH) via CashScript             | CashScript 0.12.1          |
| **Package Manager** | pnpm                                          | Latest via corepack        |
| **Runtime**         | Node.js 22 (frontend) / Python 3.12 (backend) |                            |
| **Container**       | Docker Compose                                |                            |
| **Deployment**      | Render (static + web service)                 |                            |
| **CSS**             | Quasar components + custom CSS                |                            |
| **Charts**          | Chart.js + vue-chartjs, Plotly.js             |                            |
| **Wallet**          | WalletConnect v2, mainnet-js                  |                            |

---

## 3. Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Compose                        │
│                                                         │
│  ┌──────────┐   ┌──────────────┐   ┌────────────────┐  │
│  │ PostgreSQL│   │ Django API   │   │ Quasar/Vite    │  │
│  │ :5432     │◄──│ :8000→:8001  │   │ :9000          │  │
│  │ (db)      │   │ (backend)    │   │ (frontend)     │  │
│  └──────────┘   └──────┬───────┘   └───────┬────────┘  │
│                         │                    │           │
└─────────────────────────┼────────────────────┼──────────┘
                          │                    │
                   REST API calls       Browser ←→ BCH
                   (localhost:8001)      blockchain (Chipnet)
```

**Data flow:**

1. **Donor** connects wallet (WalletConnect / mainnet-js) via the Quasar frontend
2. **Donation** creates a CashScript vault contract on-chain + records in Django backend
3. **Payouts** are scheduled per cycle — charity withdraws via smart contract or email-approval
4. **Reclaim** — if charity misses 3+ cycles, donor can reclaim remaining funds

---

## 4. Getting Started

### Prerequisites

- **Docker Desktop** (Windows/Mac) — for the containerized setup
- **Git** — to clone the repository
- **Node.js 22+** and **pnpm** — only needed for local (non-Docker) development
- **Python 3.12+** — only needed for local (non-Docker) development

### Clone

```bash
git clone https://github.com/scibizinformatics/cryptocare.git
cd cryptocare
git checkout dApp
```

### Environment Variables

Create `backend/.env` with:

```env
OPENAI_API_KEY=sk-...          # For chatbot functionality
DJANGO_SECRET_KEY=...          # Optional — defaults to dev key
GMAIL_APP_PASSWORD=...         # For payout email approval
GMAIL_SENDER=...               # Sender email address
```

---

## 5. Docker Compose Setup

### Services

| Service    | Image / Build          | Host Port | Container Port | Purpose                              |
| ---------- | ---------------------- | --------- | -------------- | ------------------------------------ |
| `db`       | `postgres:16-alpine`   | 5432      | 5432           | PostgreSQL database                  |
| `backend`  | `./backend/Dockerfile` | 8001      | 8000           | Django REST API (gunicorn/runserver) |
| `frontend` | `./Dockerfile`         | 9000      | 9000           | Quasar Vite dev server               |

### Volumes

| Volume                                 | Type      | Purpose                              |
| -------------------------------------- | --------- | ------------------------------------ |
| `pgdata`                               | Named     | Persistent PostgreSQL data           |
| `./backend:/app`                       | Bind      | Live-reload backend code             |
| `./backend/db.sqlite3:/app/db.sqlite3` | Bind      | SQLite fallback persistence          |
| `.:/app` (frontend)                    | Bind      | Live-reload frontend code (Vite HMR) |
| `/app/node_modules`                    | Anonymous | Preserve container's node_modules    |

### Commands

```bash
# Start everything (first time — builds images)
docker compose up --build -d

# Start (subsequent runs)
docker compose up -d

# Stop without removing containers
docker compose stop

# Stop and remove containers + networks
docker compose down

# View logs
docker compose logs -f backend
docker compose logs -f frontend

# Run Django management commands
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
docker compose exec backend python manage.py showmigrations

# Rebuild a single service
docker compose up --build -d backend
```

### Access Points

| Service       | URL                                  |
| ------------- | ------------------------------------ |
| Frontend      | http://localhost:9000                |
| Backend API   | http://localhost:8001/api/           |
| Django Admin  | http://localhost:8001/admin/         |
| Browsable API | http://localhost:8001/api/donations/ |

---

## 6. Backend (Django REST API)

### Project Structure

```
backend/
├── bitohelp_api/          # Django project config
│   ├── settings.py        # Database, CORS, REST framework config
│   ├── urls.py            # Root URL routing
│   ├── email_backend.py   # Gmail SMTP for payout approvals
│   └── views.py           # api_root view
├── donations/             # Donation records (CRUD + reclaim)
├── nonprofits/            # Nonprofit profiles (CRUD)
├── users/                 # WalletUser identity management
├── payouts/               # Payout approval workflow + scheduling
├── vaults/                # On-chain vault state tracking
├── chatbot/               # AI chatbot (OpenAI)
├── manage.py
├── requirements.txt
└── Dockerfile
```

### Django Apps

| App          | Purpose                                                         |
| ------------ | --------------------------------------------------------------- |
| `donations`  | Records all BCH donations — one-time and recurring              |
| `nonprofits` | Nonprofit/charity profiles with categories and verification     |
| `users`      | Wallet-based user identity (WalletUser model)                   |
| `payouts`    | Payout approval cycles, email workflow, missed/reclaim tracking |
| `vaults`     | On-chain vault state, withdrawal cycles, contract params        |
| `chatbot`    | AI-powered support chatbot                                      |

### Key Settings

```python
# Database: PostgreSQL via DATABASE_URL, SQLite fallback
DATABASE_URL=postgres://postgres:postgres@db:5432/cryptocare

# CORS: Allows localhost:9000-9002, :8080 + env overrides
CORS_ALLOW_ALL_ORIGINS = True  # in DEBUG mode

# REST Framework: AllowAny permissions (dev), JSON + Browsable renderers
```

### Admin

- URL: http://localhost:8001/admin/
- Superuser: created via `docker compose exec backend python manage.py createsuperuser`
- All models registered with custom admin views (status badges, filters, search)

### Migration Status (current)

```
payouts:    0001–0007 (includes vault_id + missed status)
vaults:     0001–0002
donations:  0001–0003
nonprofits: 0001
users:      0001
```

---

## 7. Frontend (Quasar / Vue 3)

### Project Structure

```
src/
├── App.vue
├── boot/
│   └── axios.js               # API client (baseURL, interceptors)
├── components/
│   ├── EssentialLink.vue
│   └── KryptoChatHead.vue      # Floating AI chatbot widget
├── contracts/
│   ├── RecurringDonation.cash   # CashScript source (DO NOT MODIFY)
│   ├── recurringDonation.js     # Compiled contract artifact
│   └── VaultDonation.json       # Contract ABI (DO NOT MODIFY)
├── css/
│   └── app.css
├── layouts/
│   └── MainLayout.vue           # App shell — sidebar, toolbar, dark mode
├── pages/
│   ├── IndexPage.vue            # Landing page
│   ├── DonatePage.vue           # Donation flow (wallet → vault creation)
│   ├── DonorPage.vue            # Donor view — donations, analytics, reclaim
│   ├── DashboardPage.vue        # Charity dashboard — withdrawals, pending, history
│   ├── CharityPage.vue          # Browse charities
│   ├── ProjectPage.vue          # Charity listing (/charities)
│   ├── UserPage.vue             # User profile
│   ├── WalletUsersPage.vue      # Admin wallet users list
│   ├── WalletUserDetailPage.vue # Individual wallet user detail
│   ├── MissionPage.vue          # Mission statement
│   ├── AboutPage.vue            # About page
│   ├── ContactPage.vue          # Contact form
│   └── ErrorNotFound.vue        # 404 page
├── router/
│   ├── index.js
│   └── routes.js
├── services/
│   ├── vaultDonation.js         # Vault CRUD, contract interaction, auto-withdraw
│   ├── bchChipnet.js            # BCH address utils, UTXO, broadcasting
│   ├── donorAnalytics.js        # Donor stats API
│   └── electrumClient.js        # Electrum protocol client
├── stores/
│   ├── donation-store.js        # Pinia donation state
│   └── network-store.js         # Pinia network state (mainnet/chipnet)
└── utils/
    └── bchUtils.js              # BCH formatting helpers
```

### Key Pages

| Page              | Description                                                                                                                   |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **DonatePage**    | Full donation flow — select nonprofit, connect wallet, set amount/interval, create vault contract, fund on-chain              |
| **DonorPage**     | Donor dashboard — donation history, analytics charts, vault reclaim (with missed cycle detection)                             |
| **DashboardPage** | Charity dashboard — account cards, pending withdrawals (with missed badges), executed withdrawal history, grouped by contract |
| **CharityPage**   | Browse & filter nonprofits by category                                                                                        |

---

## 8. Smart Contract (CashScript)

### RecurringDonation.cash

The immutable CashScript contract manages vault funds on-chain:

```cashscript
contract RecurringDonation(
    bytes20 donor,         // donor's address hash
    bytes20 recipient,     // charity's address hash
    int interval,          // blocks between withdrawals
    int amount             // satoshis per withdrawal
)
```

**Functions:**

- `withdraw()` — charity withdraws one cycle payment. Requires `tx.age >= interval`
- `reclaim()` — donor reclaims all remaining funds. Requires `tx.age >= interval * 3`

> **WARNING:** The contract files (`RecurringDonation.cash`, `VaultDonation.json`, `recurringDonation.js`) are immutable and must NOT be modified.

---

## 9. Database Schema

### Donation

| Field                    | Type              | Notes                                     |
| ------------------------ | ----------------- | ----------------------------------------- |
| txid                     | CharField(255)    | Unique, indexed — on-chain transaction ID |
| recipient                | CharField(255)    | Recipient BCH address                     |
| amount                   | Decimal(16,8)     | BCH amount                                |
| coin                     | CharField(20)     | Default `'BCH'`                           |
| cause                    | CharField(255)    | Donation cause/category                   |
| donor_name / donor_email | CharField / Email | Donor identity                            |
| nonprofit                | FK → Nonprofit    | Nullable                                  |
| contract                 | CharField(255)    | Contract type identifier                  |
| interval                 | CharField(50)     | Human-readable interval                   |
| interval_blocks          | Integer           | Block interval for recurring              |
| payout_mode              | CharField(20)     | `'smart'` or `'inbox_approval'`           |
| wallet_user              | FK → WalletUser   | Nullable                                  |
| wallet_address           | CharField(255)    | Donor's wallet address                    |
| reclaim_txid             | CharField(255)    | Reclaim transaction ID                    |

### Nonprofit

| Field             | Type            | Notes                                                               |
| ----------------- | --------------- | ------------------------------------------------------------------- |
| name              | CharField(255)  |                                                                     |
| description       | TextField       |                                                                     |
| bch_address       | CharField(255)  | Unique, indexed                                                     |
| category          | CharField(50)   | animals, poverty, children_youth, housing_humanitarian, environment |
| verified / active | Boolean         |                                                                     |
| total_donations   | Decimal(20,8)   | Aggregated                                                          |
| donation_count    | PositiveInteger |                                                                     |

### WalletUser

| Field                                             | Type           | Notes           |
| ------------------------------------------------- | -------------- | --------------- |
| wallet_address                                    | CharField(255) | Unique, indexed |
| display_name                                      | CharField(255) |                 |
| email                                             | EmailField     |                 |
| names_history / emails_history / contacts_history | JSONField      | History arrays  |
| chain / namespace                                 | CharField      | Network info    |
| balance                                           | Decimal(20,8)  | Cached balance  |

### PayoutApproval

| Field                             | Type              | Notes                                                                 |
| --------------------------------- | ----------------- | --------------------------------------------------------------------- |
| donation_ref                      | CharField(128)    | Links to donation                                                     |
| vault_id                          | CharField(20)     | Auto-assigned `VLT-0001` format                                       |
| donation                          | FK → Donation     | Nullable                                                              |
| donor_email / donor_name          | Email / CharField |                                                                       |
| recipient_address / vault_address | CharField(255)    |                                                                       |
| payout_amount_satoshis            | BigInteger        | Per-cycle amount                                                      |
| cycle_number / total_cycles       | PositiveInteger   |                                                                       |
| due_at                            | DateTime          | When cycle is due                                                     |
| status                            | CharField(20)     | `pending` / `approved` / `executed` / `expired` / `failed` / `missed` |
| approval_token_hash               | CharField(128)    | Unique — email approval token                                         |
| txid                              | CharField(64)     | Execution transaction ID                                              |
| idempotency_key                   | CharField(255)    | Unique, indexed                                                       |

### Vault

| Field                                            | Type            | Notes                                                           |
| ------------------------------------------------ | --------------- | --------------------------------------------------------------- |
| donation_id_ref                                  | CharField(128)  | Unique, indexed                                                 |
| vault_address                                    | CharField(255)  | On-chain P2SH address                                           |
| recipient_address / funder_address               | CharField(255)  |                                                                 |
| withdrawal_satoshis / deposit_satoshis           | BigInteger      |                                                                 |
| interval_blocks                                  | PositiveInteger |                                                                 |
| contract_params                                  | JSONField       | CashScript constructor args                                     |
| payout_mode                                      | CharField(20)   | `'smart'` default                                               |
| status                                           | CharField(20)   | active / funded / withdrawing / drained / completed / reclaimed |
| cycles_completed / total_cycles                  | PositiveInteger |                                                                 |
| funding_txid / last_withdraw_txid / reclaim_txid | CharField(64)   |                                                                 |

### WithdrawalCycle

| Field           | Type            | Notes |
| --------------- | --------------- | ----- |
| vault           | FK → Vault      |       |
| cycle_number    | PositiveInteger |       |
| txid            | CharField(64)   |       |
| amount_satoshis | BigInteger      |       |
| drained         | Boolean         |       |
| executed_at     | DateTime        |       |

---

## 10. API Endpoints

### Donations (`/api/donations/`)

| Method | Path                      | Description                  |
| ------ | ------------------------- | ---------------------------- |
| GET    | `/api/donations/`         | List all donations           |
| POST   | `/api/donations/`         | Create donation record       |
| GET    | `/api/donations/{id}/`    | Get donation detail          |
| POST   | `/api/donations/reclaim/` | Record a reclaim transaction |

### Nonprofits (`/api/nonprofits/`)

| Method | Path                    | Description                  |
| ------ | ----------------------- | ---------------------------- |
| GET    | `/api/nonprofits/`      | List nonprofits (filterable) |
| POST   | `/api/nonprofits/`      | Create nonprofit             |
| GET    | `/api/nonprofits/{id}/` | Get nonprofit detail         |

### Payouts (`/api/payouts/`)

| Method | Path                                      | Description                                   |
| ------ | ----------------------------------------- | --------------------------------------------- |
| GET    | `/api/payouts/`                           | List payout approvals                         |
| POST   | `/api/payouts/request-approval/`          | Request payout approval (sends email)         |
| POST   | `/api/payouts/trigger-approval/`          | Trigger approval flow                         |
| GET    | `/api/payouts/gmail-approve/`             | Email approval callback                       |
| GET    | `/api/payouts/status/{token}/`            | Check approval status                         |
| POST   | `/api/payouts/report-execution/`          | Report successful execution                   |
| POST   | `/api/payouts/report-execution-by-vault/` | Report execution by vault address             |
| POST   | `/api/payouts/record-smart-withdrawal/`   | Record smart contract withdrawal              |
| POST   | `/api/payouts/notify-reclaim-warning/`    | Send reclaim warning email                    |
| POST   | `/api/payouts/mark-missed/`               | Mark past-due cycles as missed                |
| POST   | `/api/payouts/mark-reclaimed/`            | Mark remaining cycles as failed after reclaim |

### Users (`/api/users/`)

| Method | Path                            | Description               |
| ------ | ------------------------------- | ------------------------- |
| GET    | `/api/users/wallet-users/`      | List wallet users         |
| POST   | `/api/users/wallet-users/`      | Create/update wallet user |
| GET    | `/api/users/wallet-users/{id}/` | Get wallet user detail    |

### Vaults (`/api/vaults/`)

| Method | Path                | Description         |
| ------ | ------------------- | ------------------- |
| GET    | `/api/vaults/`      | List vaults         |
| POST   | `/api/vaults/`      | Create vault record |
| GET    | `/api/vaults/{id}/` | Get vault detail    |

### Chatbot (`/api/chatbot/`)

| Method | Path                 | Description                |
| ------ | -------------------- | -------------------------- |
| POST   | `/api/chatbot/chat/` | Send message to AI chatbot |

---

## 11. Frontend Routes & Pages

| Path                | Page Component       | Description                  |
| ------------------- | -------------------- | ---------------------------- |
| `/`                 | IndexPage            | Landing page                 |
| `/donate`           | DonatePage           | Donation creation flow       |
| `/donor`            | DonorPage            | Donor dashboard + reclaim    |
| `/charity`          | CharityPage          | Browse charities             |
| `/dashboard`        | DashboardPage        | Charity withdrawal dashboard |
| `/charities`        | ProjectPage          | Charity project listings     |
| `/user`             | UserPage             | User profile                 |
| `/mission`          | MissionPage          | Mission statement            |
| `/about`            | AboutPage            | About page                   |
| `/contact`          | ContactPage          | Contact form                 |
| `/wallet-users`     | WalletUsersPage      | Admin: wallet users list     |
| `/wallet-users/:id` | WalletUserDetailPage | Admin: wallet user detail    |

---

## 12. Services Layer

### vaultDonation.js — Vault Operations

| Function                        | Purpose                                                |
| ------------------------------- | ------------------------------------------------------ |
| `createVaultContract()`         | Instantiate CashScript vault, return P2SH20 address    |
| `saveVaultRecord()`             | Persist vault to localStorage                          |
| `getStoredVaults()`             | Get vaults for active network                          |
| `updateVaultRecord()`           | Partial update a stored vault                          |
| `checkVaultUtxo()`              | Check if vault UTXO is mature for withdrawal           |
| `checkReclaimEligibility()`     | Check if vault age ≥ 3× interval (reclaimable)         |
| `executeWithdraw()`             | Execute `withdraw()` — send cycle payment to recipient |
| `executeReclaim()`              | Execute `reclaim()` — return all funds to donor        |
| `startAutoWithdraw()`           | Schedule automatic withdrawals on timer                |
| `resumeAllAutoWithdraws()`      | Resume all pending auto-withdraw timers on page load   |
| `syncCachedWithdrawalHistory()` | Sync local withdrawal history with backend             |
| `buildVaultRecordFromBackend()` | Build vault record from backend payout data            |

### bchChipnet.js — BCH Utilities

| Function                                           | Purpose                                  |
| -------------------------------------------------- | ---------------------------------------- |
| `getBchRuntimeConfig()`                            | Get BCH network config (mainnet/chipnet) |
| `normalizeAddress()` / `normalizeChipnetAddress()` | Address format normalization             |
| `isValidAddress()` / `isValidChipnetAddress()`     | Address validation                       |
| `getAddressHash160()`                              | Extract hash160 from address             |
| `decimalBchToSatoshis()`                           | BCH → satoshis conversion                |
| `fetchAddressUtxos()`                              | Fetch UTXOs for an address               |
| `fetchAddressBalance()`                            | Fetch balance for an address             |
| `broadcastRawTransaction()`                        | Broadcast signed transaction             |
| `fetchTransactionConfirmations()`                  | Get confirmation count                   |
| `waitForConfirmations()`                           | Poll until N confirmations               |

### donorAnalytics.js — Analytics

| Function                | Purpose                               |
| ----------------------- | ------------------------------------- |
| `fetchDonorDonations()` | Get donations for a wallet address    |
| `fetchDonorProfile()`   | Get donor profile + aggregated stats  |
| `fetchGlobalStats()`    | Get platform-wide donation statistics |

### axios.js — API Client

- Base URL: `VITE_API_URL` env var → fallback `http://{hostname}:8000/api/`
- Timeout: 10 seconds
- Request/response interceptors for debug logging

---

## 13. Deployment (Render)

Configured via `render.yaml`:

### Backend (Web Service)

- **Runtime:** Python 3.12.3
- **Build:** `pip install -r requirements.txt && collectstatic && migrate`
- **Start:** `gunicorn bitohelp_api.wsgi:application --bind 0.0.0.0:$PORT`
- **Plan:** Free

### Frontend (Static Site)

- **Runtime:** Static (Node 22)
- **Build:** `corepack enable && pnpm install && pnpm build`
- **Publish:** `dist/spa`
- **Routing:** SPA rewrite (`/* → /index.html`)
- **Plan:** Free

---

## 14. Troubleshooting

### Port Conflicts

If you see `Bind for 0.0.0.0:8001 failed: port is already allocated`:

```bash
# Check what's using the port
docker ps --format "table {{.Names}}\t{{.Ports}}"

# Stop conflicting containers
docker compose -f /path/to/other/docker-compose.yml stop

# Then start CrypToCare
docker compose up -d
```

### Docker Daemon Not Running

```powershell
# Start Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"

# Wait for daemon
docker info  # Retry until it responds

# Then start services
docker compose up -d
```

### Database Connection Errors (`could not translate host name "db"`)

This means containers aren't on the same Docker network:

```bash
docker compose down   # Fully tear down
docker compose up -d  # Recreate with fresh network
```

### Migration Errors

```bash
# Check current state
docker compose exec backend python manage.py showmigrations

# Apply all pending
docker compose exec backend python manage.py migrate

# Apply specific app
docker compose exec backend python manage.py migrate payouts
```

### Local Development (Without Docker)

```powershell
# Option 1: Use the helper script
.\start-dev.ps1

# Option 2: Manual
# Terminal 1 — Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8001

# Terminal 2 — Frontend
pnpm install
pnpm dev
```

### Frontend: `VITE_API_URL` Not Working

The browser (not the container) makes API calls. The URL must point to the **host-published** port:

```env
VITE_API_URL=http://localhost:8001/api/   # Correct
VITE_API_URL=http://backend:8000/api/     # Wrong — browser can't resolve Docker service names
```
