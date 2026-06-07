# Codyy Bhai 🤖

> A Discord-triggered Deep Agent that autonomously plans, codes, reviews, tests, and reports changes on a real codebase — without you telling it which files to open.

---

## What is Codyy Bhai?

Codyy Bhai is not a chatbot. It is a **Deep Agent** — a multi-step autonomous system built on LangGraph that takes a natural language request from Discord and independently:

1. **Plans** the implementation
2. **Explores** your codebase to gather context
3. **Writes** the code
4. **Reviews** its own work
5. **Runs** your tests
6. **Retries** if something fails
7. **Reports** back to Discord

You just type the task. Codyy Bhai does the rest.

---

## Example

**Discord:**
```
!agent add currency conversion support
```

**Codyy Bhai:**
```
✅ Completed

Files Explored: 8
Files Changed: 4

Changed Files:
• app/Services/CurrencyService.php
• app/Http/Controllers/CurrencyController.php
• resources/views/settings.blade.php
• routes/web.php

Test Results:
Tests: 12 passed (12 assertions)
Time: 0.84s

Review Summary:
APPROVED — Clean implementation following Laravel conventions.
Currency service uses dependency injection, controller is thin,
view uses existing Blade components.
```

---

## Agent Pipeline

```
Discord Message
      ↓
  Planner Agent       → Breaks task into implementation steps
      ↓
  Context Agent       → Explores codebase, reads relevant files
      ↓
  Coder Agent         → Writes and modifies files
      ↓
  Reviewer Agent      → Checks syntax, conventions, logic
      ↓
  Tester Agent        → Runs php artisan test / npm run build / pytest
      ↓
  Discord Report      → Posts result back to channel
```

If tests fail, the agent retries up to **2 times** before reporting failure.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Orchestration | [LangGraph](https://github.com/langchain-ai/langgraph) |
| LLM | [Mistral Large](https://mistral.ai) via `langchain-mistralai` |
| Discord Interface | [discord.py](https://discordpy.readthedocs.io) |
| Package Manager | [uv](https://github.com/astral-sh/uv) |
| Language | Python 3.11+ |

---

## Project Structure

```
codyy-bhai/
├── main.py                        # Entry point
├── pyproject.toml
├── .env
└── src/
    ├── agents/
    │   ├── planner.py             # Breaks task into steps
    │   ├── context.py             # Explores codebase
    │   ├── coder.py               # Writes code
    │   ├── reviewer.py            # Reviews changes
    │   └── tester.py              # Runs tests
    ├── graph/
    │   ├── state.py               # Shared AgentState TypedDict
    │   └── workflow.py            # LangGraph pipeline
    ├── tools/
    │   └── filesystem.py          # list_dir, read_file, write_file, run_command, search
    └── discord_bot/
        └── bot.py                 # Discord bot and command handler
```

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/zoherr/codyy-bhai
cd codyy-bhai
uv install
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
DISCORD_TOKEN=your_discord_bot_token
MISTRAL_API_KEY=your_mistral_api_key
PROJECT_ROOT=/absolute/path/to/your/project
```

### 3. Discord bot setup

1. Go to [discord.com/developers/applications](https://discord.com/developers/applications)
2. Create a new application → add a Bot
3. Enable **Message Content Intent** under Privileged Gateway Intents
4. OAuth2 → URL Generator → select `bot` scope + Send Messages, Read Message History, View Channels permissions
5. Invite bot to your server using the generated URL

### 4. Run

```bash
uv run main.py
```

---

## Usage

In any Discord channel the bot has access to:

```
!agent <your task description>
```

**Examples:**
```
!agent add Shiprocket tracking to the orders module
!agent create a dark mode toggle in the settings page
!agent add input validation to the registration form
!agent write unit tests for the PaymentService class
```

---

## Filesystem Tools

The agent has access to these tools to interact with your codebase:

| Tool | Description |
|---|---|
| `list_directory` | List files and folders at a path |
| `read_file` | Read contents of any file |
| `write_file` | Create or overwrite a file |
| `run_command` | Run `php artisan`, `npm run`, or `pytest` commands |
| `search_in_files` | Search for a pattern across all files |

Commands are sandboxed — only test/build commands are allowed.

---

## Supported Project Types

The tester agent auto-detects your project type:

| Project | Test Command |
|---|---|
| Laravel / PHP | `php artisan test` |
| Node.js | `npm run build` or `npm test` |
| Python | `pytest` |

---

## License

MIT