# Email Productivity Agent

A Streamlit-based email management system that uses prompt-driven LLM (Google Gemini) to automatically categorize emails, extract action items, and draft intelligent replies. All processing is local—no emails are sent without explicit user approval.

## Key Features

- **Smart Email Ingestion**: Load a mock inbox or connect to email sources
- **Customizable Prompts**: Create and edit the "agent brain" prompts that control all LLM behavior
- **Automatic Processing**: Categorize emails, extract action items, and generate draft replies in batch or per-email
- **Interactive Agent Chat**: Ask questions about selected emails and request custom drafts with tone control
- **Draft Management**: Edit, save, and export all drafts as JSON—nothing is sent automatically
- **Local Fallback**: Works without API keys using heuristic-based fallbacks for testing

## Quick Start

Requires Python 3.10+

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install --only-binary :all: -r requirements.txt
```

2. Run the application:

```powershell
streamlit run app.py
```


## Usage Workflow

1. **Load Mock Inbox**: Click "Load Mock Inbox" in the sidebar to populate the database with 12 sample emails
2. **Configure Prompts**: Edit categorization, action extraction, and auto-reply prompts in the "Prompt Brain" panel
3. **Process Emails**: Click "Ingest & Process All" to run all emails through the LLM pipeline
4. **Review & Edit**: Click "Open" on any email to view categorization, extracted actions, and the generated draft
5. **Draft Refinement**: Edit draft subject/body and save changes, or use the agent chat to request new versions
6. **Export**: Export all saved drafts to JSON for backup or external use

## Project Structure

- `app.py` - Streamlit UI and main application logic
- `db.py` - SQLite database handlers for emails, prompts, and drafts
- `llm.py` - Google Gemini API integration with local fallback heuristics
- `mock_inbox.json` - Sample emails (meeting requests, newsletters, spam, task requests, etc.)
- `prompts.json` - Default LLM prompt templates
- `requirements.txt` - Python dependencies

## Configuration

The application can call the Google Gemini API when a valid API key is available. For convenience the codebase includes a demo key used for local testing; do not rely on that key for production.

Recommended ways to provide your own key:

- PowerShell (temporary for current session):

```powershell
$env:GEMINI_API_KEY = "your-key-here"
```

- PowerShell (persist for current user):

```powershell
setx GEMINI_API_KEY "your-key-here"
```

- macOS / Linux (bash or zsh):

```bash
export GEMINI_API_KEY="your-key-here"
```

- .env file (project root) — recommended for local development; add `.env` to `.gitignore`:

```
GEMINI_API_KEY=your-key-here
```

Notes and best practices:

- The app reads the `GEMINI_API_KEY` environment variable at runtime. If it is not set or the API call fails, the app automatically falls back to local heuristic behavior so you can still test features.
- Never commit real API keys to source control. Use `.env` (with `.gitignore`) or CI/secrets management for production deployments.
- To remove a persisted Windows environment variable, run `setx GEMINI_API_KEY ""` and restart your shell.


## Database

The app creates `email_agent.db` (SQLite) in the project directory to store:
- Parsed emails with extracted metadata
- User-defined and system prompts
- Generated drafts and processing results

Delete this file to reset the application state.

## Prompts

Three core prompts control agent behavior:

- **Categorization**: Defines email categories (Important, Newsletter, Spam, To-Do)
- **Action Extraction**: Instructs the LLM to parse action items and deadlines
- **Auto-Reply**: Controls draft generation tone and content guidelines

Edit these in the sidebar to change how the agent processes emails. Changes take effect immediately on next processing.

## Notes

- All drafts are stored locally in SQLite; the app never sends emails on your behalf
- The agent uses Google Gemini API (with embedded key); falls back to local heuristics if API is unavailable
- Processing is deterministic based on selected prompts—same email + same prompt = consistent results
- Export drafts regularly to preserve your work outside the database
