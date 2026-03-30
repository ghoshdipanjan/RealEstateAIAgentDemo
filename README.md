# Real Estate Demo Agent

Minimal Python demo for a real estate chat assistant backed by two Azure Function APIs.

## Python version

Use Python 3.13 for local development. Avoid Python 3.15 alpha for this project because Azure Functions and package compatibility are more predictable on a stable release.

## Current scope

- `GET /api/listings` returns hardcoded Australian property listings.
- `POST /api/mortgage` returns a fixed-rate mortgage estimate for a selected property or custom home price.
- `clients/terminal_chat.py` runs the same agent in a terminal.
- `web/app.py` runs a simple local web chat that uses the same agent logic.

## Property shape

Each listing contains:

- `id`
- `title`
- `address`
- `suburb`
- `city`
- `price`
- `beds`
- `baths`
- `sqft`
- `description`
- `image_url`

## Mortgage request shape

```json
{
  "property_id": "house-101",
  "down_payment": 197000,
  "annual_interest_rate": 6.2,
  "term_years": 30
}
```

## Local run

1. Install Python 3.13.
2. Create and activate a Python 3.13 virtual environment.
3. Point VS Code to that interpreter.
4. Install dependencies with `pip install -r requirements.txt`.
5. Keep your Azure AI settings in `.env` or `.env.example`.
6. Start the Azure Functions host with `func start`.
7. Run terminal chat with `python clients/terminal_chat.py`.
8. Run the web app with `python web/app.py` and open `http://localhost:8000`.

If `func` is not found immediately after installing Core Tools, reopen the terminal or run `"C:\Program Files\Microsoft\Azure Functions Core Tools\func.exe" start`.

## Azure deployment

Recommended deployment shape:

- Azure Function App for the two APIs
- Azure App Service Web App for the Flask chat UI

The terminal client stays local-only and is not deployed.

### 1. Prepare secrets

Do not keep real secrets in `.env.example`.

- Put real local secrets in `.env`
- Keep `.env.example` as placeholders only
- In Azure, store all secrets as App Settings

Required settings for both Azure apps:

- `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT`
- `AZURE_AI_FOUNDRY_MODEL`
- `AZURE_AI_FOUNDRY_API_KEY`

Additional setting for the web app:

- `FUNCTION_APP_BASE_URL`

### 2. Deploy the Function App

Create a Python Function App in Azure and deploy this codebase to it.

Required app settings for the Function App:

- `FUNCTIONS_WORKER_RUNTIME=python`

After deployment, note the API base URL, which will look like:

`https://<your-function-app>.azurewebsites.net/api`

### 3. Deploy the web app

Create a Python Web App in Azure App Service and deploy the same repo.

Use this startup command:

`gunicorn --bind=0.0.0.0 --timeout 600 web.app:app`

Set `FUNCTION_APP_BASE_URL` in the Web App App Settings to the deployed Function App URL.

### 4. Validate in Azure

Check these first:

- `GET https://<function-app>.azurewebsites.net/api/listings`
- `POST https://<function-app>.azurewebsites.net/api/mortgage`

Then open the Web App URL and verify that chat can:

- show listings
- filter by city or suburb
- calculate a mortgage estimate

### 5. Recommended CLI flow

If you want to use Azure CLI, the rough flow is:

1. `az login`
2. Create a resource group
3. Create a storage account for the Function App
4. Create the Function App
5. Publish the Function App from VS Code or Azure Functions Core Tools
6. Create an App Service plan and Web App
7. Configure App Settings for both apps
8. Deploy the web app code

If you want, the next step is for me to give you the exact Azure CLI commands with your resource names filled in.