# TrolleyMuse

TrolleyMuse is a shopping assistant that searches a sample PostgreSQL catalog. You can filter products through the catalog API or ask a question in the terminal and let Gemini choose the search filters.

A Python loop handles tool calls between Gemini and the catalog. Each run currently handles one question. The next step is to expose the agent through a chat endpoint, then carry context across requests.

## Planned follow-up questions

> **Shopper:** Show me wireless headphones under ₹5,000.
>
> **TrolleyMuse:** Three pairs match your budget. The Drift costs ₹3,200, the Echo costs ₹4,100 and the Solo costs ₹4,800.
>
> **Shopper:** Compare the first two.

The shopper means the Drift and the Echo. Suppose the Solo goes on sale and moves to the top of the search results. A fresh search might put the Solo and the Drift first. To compare the two models the shopper actually saw first, TrolleyMuse will save the product IDs in the order it displayed them and use the first two IDs to look up the latest details.

## Local setup

You'll need Docker with Compose, uv and Python 3.12.

Start PostgreSQL from the repository root, then switch to the backend directory for the remaining commands.

```bash
docker compose up -d --wait postgres
cd backend
uv sync --locked
cp -n .env.example .env
```

Open `backend/.env` and check these settings.

- `DATABASE_URL` points to the local PostgreSQL container on port 5434.
- `GEMINI_API_KEY` can stay blank for the catalog API. Add your own key to run the examples.
- `GEMINI_MODEL` selects the model used by both examples.

Apply the migrations and load the sample catalog.

```bash
uv run alembic upgrade head
uv run python -m scripts.seed_catalog
```

The seed script skips existing entries. If you run it again, seeing zero new categories and products is expected.

## Search the catalog

```bash
uv run uvicorn app.main:app --reload
```

Open the [API docs](http://localhost:8000/docs) or try [wireless headphones priced at ₹5,000 or less](http://localhost:8000/products?category=headphones&wireless=true&max_price=5000). The maximum price includes products priced at exactly ₹5,000.

Use [GET /health](http://localhost:8000/health) to check that the API is running and [GET /ready](http://localhost:8000/ready) to check its database connection.

## Run the agent examples

Both examples call Gemini and query PostgreSQL directly. You can stop Uvicorn with Ctrl+C or open another terminal in `backend`. Leave PostgreSQL running.

### Follow a single tool call

```bash
uv run python -m examples.manual_tool_calling
```

This example asks a fixed question about wireless headphones. It prints the search arguments and shows how the catalog results go back to Gemini.

### Ask your own question

```bash
uv run python -m examples.agent_loop
```

At the prompt, try asking "Which wireless headphones cost ₹3,000 or less?"

The agent can answer directly or request a tool call. The loop allows up to five Gemini requests per question. Run the command again for a new question.
