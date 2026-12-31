# DataCore KS Automation

## Overview

DataCore KS Automation is a Python/Jupyter-based workspace for API, SQL Server, and MongoDB validation related to DataCore services. The notebooks help with:

- Loading UAT and production configuration values.
- Connecting to SQL Server through Windows Authentication.
- Connecting to MongoDB for UAT and production environments.
- Retrieving database records into Pandas DataFrames for validation and comparison.
- Supporting API response, input, and database consistency checks.

The repository also contains sample cURL API paths and configuration templates under `Curls/`, `individualConfigs/`, and `Sample outputs/`.

## Repository Structure

- `Notebooks/dqa_automation.ipynb` - main orchestration notebook.
- `Notebooks/config.json` - UAT and production connection configuration.
- `Notebooks/requirements.ipynb` - notebook that installs missing Python packages.
- `Notebooks/requirement.txt` - core Python packages.
- `Notebooks/ssms_connection.ipynb` - SQL Server connections and `run_uat()` / `run_prod()` helpers.
- `Notebooks/mongo_connections.ipynb` - MongoDB connector and `find_to_df()` helper.
- `MCP API Automation list.txt` - API paths included in the automation scope.
- `Curls/` - cURL request examples.
- `individualConfigs/` - MongoDB Compass connection configuration examples.
- `Sample outputs/` - sample generated or captured output.

## Prerequisites

- Windows
- Python 3.11 or later
- Jupyter Notebook or JupyterLab
- Microsoft ODBC Driver 17 for SQL Server
- Network and VPN/access to the UAT and production SQL Server and MongoDB endpoints
- Valid DataCore, SQL Server, and MongoDB credentials where required

## Installation

1. Clone or download this repository.

2. Open a terminal in the repository folder:

   ```powershell
   cd "C:\path\to\DataCore KS Automation"
   ```

3. Install Jupyter and the required Python packages:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install jupyter pandas sqlalchemy pyodbc pymongo requests openpyxl
   ```

   Alternatively, install the core packages from the repository file:

   ```powershell
   python -m pip install -r Notebooks\requirement.txt
   python -m pip install jupyter pyodbc requests openpyxl
   ```

4. Verify that **ODBC Driver 17 for SQL Server** is installed. It is referenced by the SQL Server notebooks for Windows Authentication.

## Preventing Notebook Outputs in Commits

This repository configures `nbstripout` as a **pre-commit hook**. From **Git Bash**, navigate to the repository root and install/register the hook:

```bash
python -m pip install pre-commit
pre-commit install
```

The hook configuration is in `.pre-commit-config.yaml`. `pre-commit install` registers it in the local clone's `.git/hooks/pre-commit`; repeat these setup commands after cloning on another machine. On commit, the hook strips notebook outputs and execution counts from staged `.ipynb` files. If it updates a notebook, Git may stop that commit; stage the cleaned notebook and commit again:

```bash
git add Notebooks/dqa_automation.ipynb
git commit -m "Describe your change"
```

## Configuration

The connection settings are stored in `Notebooks/config.json`.

Before running the MongoDB notebook, replace the placeholders in both MongoDB connection strings:

```json
"MONGO_CONNECTION_STRING": "mongodb://{userName}:{password}@..."
```

Use approved UAT or production credentials. Do not commit real passwords or credentials to Git.

The SQL Server notebooks currently use Windows Authentication and predefined UAT/production server and database values. Update those values only if your environment requires different endpoints.

## Running the Automation

1. Open Jupyter from the repository root:

   ```powershell
   jupyter notebook
   ```

2. Navigate to `Notebooks/dqa_automation.ipynb`.

3. Run the notebook cells from top to bottom.

The main notebook performs the following actions:

- Loads `config.json`.
- Runs `requirements.ipynb` to ensure required Python packages are available.
- Sets up SQL Server UAT and production helpers.
- Sets up MongoDB connections after credentials are configured.

## Available Data Helpers

After the connection setup notebooks are loaded, SQL queries can be run with:

```python
uat_df = run_uat("SELECT TOP 10 * FROM your_table")
prod_df = run_prod("SELECT TOP 10 * FROM your_table")
```

MongoDB collections can be retrieved as Pandas DataFrames with:

```python
df = uatMongo.find_to_df(
    "CMAS",
    "Documents",
    {"filter": {}, "sort": [], "limit": 5, "maxTimeMS": 60000},
)
```

## Security Notes

- Keep credentials in local configuration or approved secret-management mechanisms.
- Use read-only database access for validation where possible.
- Do not share screenshots or exported files containing sensitive production data.
- Review API responses and database exports before adding them to the repository.