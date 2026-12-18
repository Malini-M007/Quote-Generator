# QuoteBloom – Quote Generator with History

A responsive Flask application that fetches random inspirational quotes from DummyJSON and stores unique quotes in SQLite.

## Features
- Fetches quotes through the Flask backend (not directly from browser JavaScript).
- Saves quote text, author, and fetch time in SQLite.
- Shows the latest 10 unique quotes.
- Prevents duplicate quote text with a database `UNIQUE` constraint.
- Handles API timeouts and failures without replacing the page with an error.
- Keeps the last displayed quote and saved history available if the API is temporarily unavailable.

## Tech stack
Python, Flask, SQLite, Requests, HTML, CSS, and JavaScript.

## Project structure
```text
quote-generator/
├── app.py
├── requirements.txt
├── Procfile
├── .gitignore
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

`database.db` is created automatically the first time the app runs. It is ignored by Git so each deployment can create its own database.

## Run on Windows (PowerShell)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   python app.py
   ```

6. Open <http://127.0.0.1:5000> in your browser.

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the environment again.

## API
The app requests `https://dummyjson.com/quotes/random` from `app.py` using Python Requests with an 8-second timeout. The browser calls only the local Flask `/generate` endpoint.

## Database
SQLite creates a `quote_history` table with:
- `id`: primary key
- `quote_text`: unique quote text
- `author`: quote author
- `fetched_at`: local timestamp

The app uses `INSERT OR IGNORE` so a quote already in the database is not inserted again. The history query returns the latest 10 records.

## Test the requirements
- Generate several quotes and confirm they appear in the history.
- Stop the Flask server with `Ctrl+C`, start it again, and confirm history remains.
- Generate the same quote again (if the API returns it) and confirm no duplicate row appears.
- To test an API outage, temporarily change `QUOTE_API` in `app.py` to an invalid URL, restart the app, and click Generate New Quote. Restore the correct URL afterward. The page should show a friendly message and keep the previous quote and history visible.

## Screenshot
Save a screenshot of the running application as `screenshots/homepage.png`, then add it here:

```markdown
![QuoteBloom homepage](screenshots/homepage.png)
```

## GitHub
Create a public repository named `quote-generator`, then from this project folder run:

```powershell
git init
git add .
git commit -m "Build QuoteBloom quote generator"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/quote-generator.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Render deployment
1. Push the project to GitHub.
2. In Render, create a new **Web Service** and connect the repository.
3. Set the build command to `pip install -r requirements.txt`.
4. Set the start command to `gunicorn app:app`.
5. Deploy.

**SQLite persistence note:** Render's ordinary filesystem may be ephemeral. To preserve the database across redeploys/restarts, attach a persistent disk and store the database at a path on that disk (configure the app's `DATABASE` path accordingly). Without persistent storage, database contents may be lost when the service is redeployed or restarted.

## Future improvements
- Search and filter quote history.
- Add a copy-quote button.
- Add categories and favourites.
- Export saved quotes.
