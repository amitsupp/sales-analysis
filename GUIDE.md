# Step-by-step guide

Do the parts in order. Type every command in the VS Code terminal
(**Terminal > New Terminal**), one at a time.

## Part 1: Install the tools

You already have Python and VS Code. You still need:

| Tool | What it is for |
|---|---|
| MySQL Server | The database itself. It runs in the background. |
| MySQL Workbench | A window where you write SQL and see results. |
| Git | Records versions of your code and sends them to GitHub. |

```powershell
winget install --id Oracle.MySQL -e
```
```powershell
winget install --id Oracle.MySQLWorkbench -e
```
```powershell
winget install --id Git.Git -e
```

**Set up MySQL:** open **MySQL Configurator** from the Start menu. Keep the default
options (port 3306, run as a Windows service) and choose a **root password**.
Write this password down; you need it in Part 3.

**Check it works:** open MySQL Workbench. If there is no "Local instance" box, click **+**
and create a connection with host `localhost`, port `3306`, user `root`. Open it and enter
your password.

Now **close VS Code and open it again** so it notices Git.

## Part 2: Prepare Python

1. In VS Code: **File > Open Folder**, and choose the `sales-analysis` folder.
2. Install the **Python** extension by Microsoft from the Extensions icon on the left.
3. Create a virtual environment, a private place for this project's packages:

```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Press **Ctrl+Shift+P**, choose **Python: Select Interpreter**, and pick the one with `.venv`.

**Quick win:** the dashboard already works without MySQL, using the CSV files:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

It opens at http://localhost:8501. If the terminal asks for an email, just press Enter.
Press **Ctrl+C** in the terminal to stop it.

## Part 3: Load the data into MySQL

1. Copy the settings file:

```powershell
Copy-Item .env.example .env
```

2. Open `.env` and replace `your_mysql_password` with your root password (keep the quotes). Save.
3. Load the data:

```powershell
.\.venv\Scripts\python.exe load_data.py
```

You should see 250 customers, 20 products, 2000 orders and 4024 order_items.

4. Start the dashboard again. Under the title it should now say **Source: MySQL**.

> `load_data.py` deletes and recreates its four tables in `sales_db` each time it runs.

## Part 4: Practise the SQL

In MySQL Workbench choose **File > Open SQL Script** and open `sql/02_analysis.sql`.
Click inside a query and press **Ctrl+Enter** to run it.

| Query | Question | What you learn |
|---|---|---|
| Q1 | Total orders, revenue, profit? | `JOIN`, `SUM`, `COUNT` |
| Q2 | How do sales change each month? | `GROUP BY`, dates |
| Q3 | Which categories are most profitable? | Calculated columns |
| Q4 | Who are the top 10 customers? | `ORDER BY`, `LIMIT` |
| Q5 | Best product in each category? | CTE (`WITH`), `RANK()` |
| Q6 | Which region returns the most orders? | `CASE WHEN` |

Q1 should give 1802 orders, 496775.40 revenue and 139799.40 profit.

## Part 5: Put it on GitHub

1. Create a free account at https://github.com.
2. Tell Git who you are (once per computer). To keep your email private, use the "noreply"
   address shown in GitHub under **Settings > Emails**.

```powershell
git config --global user.name "Your Name"
```
```powershell
git config --global user.email "your-email-or-noreply-address"
```

3. In VS Code, click the **Source Control** icon on the left, then **Initialize Repository**.
4. **Check that `.env` is NOT in the list of changes.** It holds your password; `.gitignore` hides it.
5. Type the message `First version of sales analysis`, click **Commit**, and say Yes if asked to
   stage all changes.
6. Click **Publish Branch**, sign in to GitHub, and choose **public repository**.

Later, after any change: write a message, click **Commit**, then **Sync Changes**.

## Part 6: Deploy it for free

Streamlit Community Cloud hosts the dashboard for free, straight from GitHub.

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** and choose the option that says you already have an app.
3. Repository: `your-username/sales-analysis`. Branch: `main`. Main file path: `app.py`.
4. In **Advanced settings** keep Python 3.12. Leave **Secrets** empty. Save, then deploy.

After a few minutes you get a public link to share. It will say **Source: CSV files (demo mode)**.
This is expected: a website cannot reach the MySQL on your PC. The same dashboard SQL runs there
on SQLite, a small database built into Python.

When you push changes to GitHub, the live app updates itself.

### Optional: use an online MySQL database

Skip this until everything else works. TiDB Cloud Starter is compatible with MySQL and has a free
quota with no credit card. (Many tutorials suggest Aiven's free MySQL, but it ended in December 2026.)

1. Create a **Starter** instance at https://tidbcloud.com. Click **Connect**, then **Generate
   Password**, and save the password because it is shown only once.
2. In `.env`, enter the host, port (usually 4000), user (it looks like `abc123.root`) and password
   it gives you. Set `DB_SSL=true`.
3. Run `load_data.py` again. This fills the online database.
4. In Streamlit, open your app's **Settings > Secrets**, paste this with your values, and save:

```toml
DB_HOST = "your-host"
DB_PORT = "4000"
DB_USER = "abc123.root"
DB_PASSWORD = "your-password"
DB_NAME = "sales_db"
DB_SSL = "true"
```

## Part 7: Make it your own

A project you can explain is worth more than a perfect one.

1. Write your own Q7 in `02_analysis.sql`, such as "Which customer segment spends the most?"
2. Add a chart of revenue by segment (add `c.segment` to `sql/dashboard.sql` first).
3. Put your live link and a screenshot in `README.md`.
4. Next project: repeat this with a real dataset from https://www.kaggle.com/datasets.

## If something goes wrong

| Message | Fix |
|---|---|
| `Could not connect to MySQL` | Press Start, open **Services**, find MySQL and start it. |
| `Access denied for user 'root'` | The password in `.env` is wrong. |
| `Unknown database 'sales_db'` or `Table ... doesn't exist` | Run `load_data.py` first. |
| `ModuleNotFoundError` | Use `.\.venv\Scripts\python.exe`, and repeat the install in Part 2. |
| `git is not recognized` | Close and reopen VS Code after installing Git. |
| Deployed app shows an error | Click **Manage app** at the bottom right to read the log. |
| You uploaded `.env` by accident | Change the password straight away. Deleting the file is not enough, because Git keeps history. |
