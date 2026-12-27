# AI-Powered IT Ticket Management System

AI-Powered IT Ticket Management System lets a customer report an IT issue and follow it through support review, assignment, conversation and resolution. The dashboard reports ticket activity, categories, workload and missed deadlines. The hosted version starts with a new PostgreSQL database, one private administrator and five knowledge base articles.

**[Follow the GitHub and Render deployment guide](DEPLOY.md)**

This is an independent educational implementation inspired by the publicly documented workflow in [Anjali Patharla’s AI Ticket Management System](https://github.com/anjalipatharla/AI-Ticket-Management-System). It has its own interface, code, data model, endpoints and classifier. It is a portfolio demo intended for synthetic data. It has no affiliation with Infosys.

## Start on Windows

1. Install Python 3.12 from [python.org](https://www.python.org/downloads/). Enable the PATH option if offered.
2. Extract the **whole ZIP** to a writable folder. Open the ai-it-helpdesk folder and double-click **START-WINDOWS.bat**.
3. The first run needs internet to install Python libraries in a private virtual environment. It sets up the database and opens a browser. If a tab does not appear, open the address printed in the terminal, usually http://127.0.0.1:8000/.
4. The first local setup prompts for a private demo password in the terminal. Type at least 10 characters and press Enter. The characters are hidden. Sign in with admin, agent or customer using that password. Keep the terminal open while working. Press Ctrl+C in that terminal to stop. Start the same launcher next time. Your changes stay in desk.sqlite3.

The built React client is included. Node.js, a cloud key and a separate database server are optional. Opening frontend/index.html directly will not work.

### Alternative start

Run these commands from the directory containing manage.py.

Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe start.py
```

macOS or Linux

```sh
python3 -m venv .venv
.venv/bin/python start.py
```

If installing packages was interrupted, run the virtual environment's Python with `-m pip install -r requirements.txt`, then run start.py again. If moving the project to a new directory, recreate the virtual environment there. The launcher checks for occupied port 8000 and can select another local port.

## Accounts

The hosted service uses **deskadmin** and the password supplied privately during deployment. It does not seed the local demo roles. Customers can register on the sign-in screen. The administrator can accept requests or enable staff status for a registered agent at /admin/. Local examples are available only on a fresh, local database.

## A two-minute local demo

1. Choose **Customer → New request**. Use the subject “Urgent laptop battery issue” and the description “Laptop charger is broken, cannot work.” The preview should show Hardware and High. Submit it. Note the REQ number in Requests.
2. Sign out and choose **Agent → Requests**. Open the request. Review priority and category, then click **Accept & open ticket**. The same record now has an IT number with the same numeric suffix.
3. Click **Suggest reply**, edit the draft and click **Send**. Select **In progress** and save. Mark it **Resolved** once the issue is fixed.
4. Use **Customer → Tickets** to check the conversation. If a second browser tab is open, refresh the ticket to see changes.
5. Choose **Admin → Team** to see workload. Open a ticket from Tickets, change its assignee and save. Search by subject, owner, agent, category or ticket number. Click the overview cards to filter open work.

## How it works

- **React** calls a same-origin Django REST API. JWT access and refresh tokens stay in the current browser tab. Signing out blacklists the refresh token. Access tokens expire after 20 minutes.
- **Django** applies owner and agent permissions on the server. The change endpoint locks a record during updates and checks a version number. If two agents act on one pending request, only the first acceptance succeeds. A stale view must be reopened.
- **Ticket** stores one request through its entire lifecycle. **Event** stores chat messages and a timeline of assignment, status and deadline changes. **Article** stores knowledge base entries. All reference Django users as needed.
- **Local classification** uses a small multinomial Naive Bayes model with a hand-written English training vocabulary and equal class priors. Words in the title count twice. Unseen words are ignored. An issue with no known words is classified as Other. Priority uses ordered phrase rules. Local drafts use category templates. No training accuracy has been established for real support data.
- **Deadlines** run from initial submission using a 24-hour clock. The first staff message counts as the first response. Changing priority recalculates both deadlines. Reopening keeps the original submission time. Dashboard counts exclude pending requests. Active includes Open and In progress. Resolved includes closed tickets. Overdue includes active records waiting past a response or resolution deadline.
- **Escalations** are written to the timeline on startup or when you run `python manage.py check_sla`. Level 1 records a missed first response and level 2 records a late resolution. A repeated run skips previously logged levels. For periodic logs, schedule that command from the project folder using the virtual environment. No background scheduler or email delivery is included. Workspace data refreshes every minute on visible tabs. Use the refresh icon in an open conversation to reload its history.

| Priority | First response | Resolution |
| --- | --- | --- |
| Critical | 30 min | 4 h |
| High | 2 h | 12 h |
| Medium | 6 h | 24 h |
| Low | 12 h | 72 h |

## Optional services

**Gemini** is off by default. To opt in, set GEMINI_API_KEY in the server process environment before startup. GEMINI_MODEL defaults to gemini-2.5-flash and can be set to another generateContent-compatible model available in your account. When enabled, submission and draft requests send the ticket title and description to Google. Use synthetic text. Provider costs and quotas can apply. The preview stays local. Invalid or unavailable Gemini responses fall back to local classification or a reply template. Review every suggestion before sending. Never put credentials in the React code or a Git commit.

**MySQL** is optional. Use an empty, dedicated MySQL 8 database with utf8mb4 encoding and a separate user with schema and data privileges only for that database. Set MYSQL_DATABASE, MYSQL_USER and MYSQL_PASSWORD in the shell before launching. MYSQL_HOST defaults to 127.0.0.1 and MYSQL_PORT to 3306. The launcher installs requirements-mysql.txt and applies migrations. Set SEED_DEMO=1 only for a dedicated empty local demo database if you want the sample logins. Otherwise create an administrator with `python manage.py createsuperuser`. Changing database settings does not transfer existing SQLite data. Variables are read from the process environment. No .env loader is used.

## Development

For manual commands activate the environment with `.venv\Scripts\activate.bat` in Windows Command Prompt or `source .venv/bin/activate` on Linux/macOS.

```sh
python manage.py check
python manage.py test
python manage.py makemigrations --check
```

The 13 backend tests cover local classification, invalid provider output, authentication, permissions, reassignment, duplicate acceptance, status transitions, messaging, deadlines and registration. Run them in the default SQLite configuration.

To edit the client, use Node 22.12+ or 24 and run the following inside frontend. Keep Django running on port 8000 for the dev proxy.

```sh
npm ci
npm run dev
```

Run `npm run build` after frontend changes to replace the compiled client served by Django. Keep the built dist folder in the project if you want users to start without Node.

| File | Purpose |
| --- | --- |
| desk/api.py | Validation, permissions and workflow |
| desk/triage.py | Classifier, priority rules and optional Gemini calls |
| desk/models.py | Tables, numbers and timing rules |
| desk/management/commands/ | Sample data and escalation checks |
| desk/tests.py | API and workflow tests |
| frontend/src/main.jsx | React screens and components |
| frontend/src/http.js | API client and token refresh |
| frontend/src/style.css | Desktop and mobile styles |

## API outline

Use JSON. Protected endpoints require an Authorization header with a Bearer access token.

| Method | Path | Action |
| --- | --- | --- |
| POST | /api/register/ | Create customer with name, username and password |
| POST | /api/login/ | Submit username and password for a token pair |
| POST | /api/refresh/ or /api/logout/ | Renew access or revoke refresh token |
| GET | /api/workspace/ | Current user, visible tickets, staff options and published articles |
| POST | /api/preview/ | Classify title and description locally |
| GET, POST | /api/tickets/ | List visible records or create with title and description |
| GET, PATCH | /api/tickets/{id}/ | View history or update using the current version |
| POST | /api/tickets/{id}/messages/ | Send a message with text |
| POST | /api/tickets/{id}/draft/ | Generate an editable staff reply |

## Hosting notes

The supplied Render Blueprint runs the Django API and compiled React app together using Gunicorn and WhiteNoise. The hosted database uses TLS and is independent of the web host filesystem. The application never seeds the local password or user records online. The sample dashboard records are local only.

The hosted copy is for portfolio testing with fictional information. Registration is open to visitors. Public visitors can create accounts and submit requests. The application uses an in-process throttle. Keep optional Gemini integration off for public testing to avoid external processing and unexpected API costs. Review abuse prevention, monitoring, backups, data retention and access controls before any real business use. There is no automatic email delivery or recurring background worker.

React, Lucide and other bundled libraries have notices in frontend/THIRD-PARTY.md. The Inter font license is in frontend/Inter-LICENSE.txt.
