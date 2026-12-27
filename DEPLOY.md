# Publish your helpdesk from Windows

Use the clean folder from this archive. Keep the original working folder separate. This version starts a new online database. It does not transfer your local users or tickets.

## 1. Create the GitHub repository

1. Extract the ZIP and open the inner **ai-it-helpdesk** folder. Confirm that **render.yaml** and **manage.py** are visible together. Upload this fresh copy before running any local setup.
2. Sign into [GitHub](https://github.com/new). Set the name to **ai-it-helpdesk**. Use Private while setting up or Public for a portfolio. Leave README, .gitignore and license initialization off. Click **Create repository**.
3. In the empty repository click **uploading an existing file**. If files already exist in your new repo, use **Add file → Upload files**.
4. In File Explorer select everything **inside** the ai-it-helpdesk folder with Ctrl+A. Drag the selected files and folders into the GitHub upload area. Include config, desk, frontend and the files next to them. Keep their folder structure. Never upload .env, .local-secret, .venv, node_modules, database files or SQL exports. The web uploader does not apply local Git ignore rules.
5. Enter the commit message **Add IT helpdesk and Render deployment** and click **Commit changes**. Confirm that render.yaml is at the repository root and frontend/dist contains index.html and assets.
6. Suggested repository description — AI-assisted support desk with role-based workflows, ticket triage, conversations and SLA tracking, built with Django REST Framework and React.

## 2. Make a dedicated PostgreSQL database

1. Sign in at [Neon](https://console.neon.tech/) and create a new project. Choose a free option if available and a region near Singapore, where the web service is configured. Check the displayed price before continuing.
2. Click **Connect**, select the default database and turn **Connection pooling** off for a direct connection.
3. Copy the complete PostgreSQL URL, including the query string. It starts with postgresql:// or postgres://. Do not include psql, quotes or DATABASE_URL=. It contains a password. Keep it out of GitHub, screenshots and chat.

## 3. Deploy on Render

1. Sign in at [Render](https://dashboard.render.com/). Select **New → Blueprint** and connect GitHub. Grant repository access to ai-it-helpdesk.
2. Select your repository and the branch holding render.yaml, usually main. Keep the Blueprint path as render.yaml. Name the Blueprint **ai-it-helpdesk**.
3. Enter the two **secret values** when prompted. Use the full Neon connection string for DATABASE_URL. For ADMIN_PASSWORD, use a new random 20+ character password and save it in your password manager. The app accepts 16–128 characters with no surrounding spaces. The Blueprint generates SECRET_KEY separately.
4. Review the preview. It should list one Free web service, with no new Render database. Click **Deploy Blueprint**. Wait for the web service to show **Live** and open the exact HTTPS URL shown on its page.
5. If the service name is unavailable, edit the name field in render.yaml on GitHub to a unique lowercase slug and retry. The Blueprint name does not determine the URL.

## 4. Test the public link

- Open the HTTPS URL in a private window. Create a customer account with fictional details and submit a request. Avoid personal, billing and real company data.
- In another browser window, sign in as **deskadmin** using ADMIN_PASSWORD. In Requests, open the request and click **Accept & open ticket**. Send a reply. Refresh the customer view to verify it.
- After successful sign-in, remove only ADMIN_PASSWORD from the web service environment and redeploy. The existing database account keeps its password. Do not delete SECRET_KEY or DATABASE_URL. Verify that the same account and ticket remain after restart.
- To add a support agent, have them register as a customer. As deskadmin, open /admin/ on the same domain and sign in separately. Under Users select their account, enable Staff status only and save. Do not grant superuser access. Have them sign in again.
- Add your live link to GitHub under **About → Website**. You can share the live URL even if the repository is private. Make the repository public only if you want to share the source code.
- A free Render service can take around a minute to wake after 15 idle minutes. Open it before an interview. Free-tier limits and availability can change.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Blueprint missing | Move render.yaml and its sibling files to the repository root. Check the branch. |
| Database error | Use a fresh Neon project and copy the full direct URL including SSL parameters. Remove shell syntax and whitespace. Save the updated environment and redeploy. |
| Admin login fails | Use deskadmin. The original password is set only once. Changing ADMIN_PASSWORD will not reset an existing account. If signed in, use the password change page in Django admin. |
| Blank screen | Confirm frontend/dist/index.html and the exact hashed JS and CSS files under frontend/dist/assets are in the same commit. |
| App health | Open /health/ on the live domain. A status of ok checks the web server. Sign in to check database access. |
| Build failure | Check the first error in Render Logs. Remove passwords, connection strings, keys and personal data before sharing a log excerpt. |
| Updated UI is missing | Rebuild the frontend and commit the updated frontend/dist files together with the source changes. |

## Official references

- [GitHub file upload](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [Render Blueprints](https://render.com/docs/infrastructure-as-code)
- [Render free service limits](https://render.com/docs/free)
- [Neon connection strings](https://neon.com/docs/connect/connect-from-any-app)
