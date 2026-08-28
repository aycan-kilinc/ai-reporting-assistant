# AI Reporting Assistant (Telegram + Generative AI)

A lightweight AI agent skill that turns raw business data into a short,
plain-language report you can read from your phone — delivered straight to
Telegram. Built to automate a recurring manual reporting task: instead of
opening a spreadsheet every morning, a manager just sends `/report` and
gets a 30-second summary.

## Why

Manual reporting is repetitive and easy to automate, but most "automation"
solutions still require someone to open a dashboard. This project explores
a chat-first alternative: the AI agent lives where people already are
(Telegram), and does the summarizing itself instead of just dumping numbers.

## How it works

```
Telegram user
     │  /report
     ▼
bot.py  ─────────►  report_generator.py  ─────────►  LLM (OpenAI)
(Telegram wiring,             (loads sales data,                (writes the
 auth, commands)               computes stats)                   summary)
     ▲                                                              │
     └─────────────────────────────────────────────────────────────────────────────────┘
                         plain-language report sent back
```

1. A user sends `/report` in the Telegram chat.
2. `bot.py` checks the user is authorized, then calls `generate_report()`.
3. `report_generator.py` loads the latest sales data (`data/sample_sales.csv`
   in this demo — swap for a real export or a database query), computes
   grounded numbers (total revenue, units sold, best/worst product), and
   passes those to an LLM with a prompt asking for a short, actionable
   summary rather than a raw numbers dump.
4. The generated summary is sent straight back to the chat.

Keeping the stats computed in Python (rather than trusting the model to
add them up) avoids one of the more common LLM-reporting failure modes:
confidently wrong arithmetic.

## Tech stack

- **Python** — core language
- **python-telegram-bot** — Telegram Bot API wrapper
- **OpenAI API** — Generative AI / LLM summarization
- **pandas** — data loading and aggregation
- **python-dotenv** — local secrets management

## Setup

```bash
git clone https://github.com/aycan-kilinc/ai-reporting-assistant.git
cd ai-reporting-assistant
pip install -r requirements.txt

cp .env.example .env
# then edit .env with your Telegram bot token and OpenAI API key

python bot.py
```

To create a Telegram bot token, message [@BotFather](https://t.me/BotFather)
on Telegram and follow the prompts — it takes about a minute.

## Usage

In the Telegram chat with your bot:

| Command   | What it does                                      |
|-----------|----------------------------------------------------|
| `/start`  | Greeting and short explanation                     |
| `/report` | Generates and sends the latest business report     |
| `/help`   | Lists available commands                           |

## Project structure

```
ai-reporting-assistant/
├── bot.py                  # Telegram wiring: commands, auth, error handling
├── report_generator.py     # Data loading, stats, and LLM prompt/summary logic
├── data/
│   └── sample_sales.csv    # Demo dataset (swap for a real export)
├── requirements.txt
├── .env.example
└── README.md
```

## Possible extensions

- Swap the CSV for a live database or API pull (e.g. a shop's POS system)
- Schedule automatic daily/weekly reports instead of an on-demand command
- Add more skills (e.g. `/forecast`, `/compare-week`) to the same bot
- Swap OpenAI for a locally hosted model for full data privacy

## Background

Built while preparing for Accenture's Agentic & Intelligent Automation
Bootcamp, as a hands-on exercise in agent skill design, workflow
automation, and AI-to-chat-interface integration.
