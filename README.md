# Paprika Agent

A hands-on learning project that demonstrates two core AI engineering patterns — **AI Agents** and **RAG (Retrieval-Augmented Generation)** — using a fun, focused domain: bell peppers.

---

## What this project does

The project contains two independent Python scripts that each answer questions about bell peppers in a different way:

| File | Pattern | How it works |
|------|---------|--------------|
| `main.py` | AI Agent | The LLM decides when to call a web search tool (Tavily) to look up live information |
| `rag.py` | RAG Pipeline | Pre-loaded documents are stored in a vector database; the most relevant chunks are retrieved and fed to the LLM |

---

## Key concepts explained

If you are new to AI/LLM development, here is a brief explanation of the techniques and libraries used.

### Large Language Models (LLMs)
An LLM (like OpenAI's GPT) is a model that generates text based on a prompt. You call it via an API and it returns a completion. Think of it as a very smart autocomplete. In this project the model is configured in `main.py` and `rag.py` using the `ChatOpenAI` class from `langchain-openai`.
But feel free to use any other model.

### AI Agents
An agent wraps an LLM and gives it **tools** — functions the model can choose to call. Instead of answering from memory alone, the agent reasons about what tool to use, calls it, reads the result, and then produces a final answer. In `main.py` the agent has one tool: `search_bell_peppers`, which performs a live web search with Tavily.

### RAG — Retrieval-Augmented Generation
RAG is a pattern where you store your own documents in a database and retrieve only the relevant pieces at query time, so the LLM answers based on your data rather than its training data. The steps are:
1. **Embed** — convert text into a numerical vector using an embedding model.
2. **Store** — save vectors in a vector store (ChromaDB here).
3. **Retrieve** — when a question arrives, embed it and find the most similar stored vectors.
4. **Generate** — pass the retrieved text as context to the LLM and ask it to answer.

### LangGraph
LangGraph lets you define an AI workflow as a **graph** of nodes and edges. Each node is a Python function (e.g. `retrieve_documents`, `generate_answer`). The graph controls the order of execution. `rag.py` uses a simple two-node graph: `retrieve → generate`.

### ChromaDB
ChromaDB is a lightweight local vector database. It stores text embeddings on disk and lets you query them by semantic similarity. No server setup is needed — it runs inside your Python process.

### uv
`uv` is a modern Python package manager written in Rust. It replaces `pip`, `venv`, and even the Python installer itself. Key things to know:
- Dependencies are declared in `pyproject.toml` and locked in `uv.lock`.
- `uv sync` installs everything from the lockfile into a local `.venv`.
- `uv run <script>` runs a script inside the managed environment without you having to activate it manually.
- `uv add <package>` adds a dependency, updates `pyproject.toml`, and re-locks automatically.

---

## Prerequisites

Before you start, make sure you have the following installed on your machine.

### 1. Python 3.13
This project requires Python **3.13**. Download and install it from [python.org](https://www.python.org/downloads/).

On Windows, tick **"Add Python to PATH"** during installation. Verify afterwards:
```bash
python --version
```

> **uv will pin the version for you.** The `.python-version` file in this project tells `uv` to always use Python 3.13. If `uv` detects that the correct version is not available, it can also download and manage it for you automatically — so having Python installed system-wide is good practice, but not strictly required.

### 2. uv
Install `uv` by following the [official instructions](https://docs.astral.sh/uv/getting-started/installation/).

On Windows (PowerShell):
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On macOS / Linux:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify:
```bash
uv --version
```

### 3. OpenAI API key (or any other, just check langchain documentation)
The project calls the OpenAI API to run the language model.

1. Create an account at [platform.openai.com](https://platform.openai.com).
2. Go to **API keys** and create a new secret key.
3. Make sure your account has credits (a small amount is enough for testing).

### 4. Tavily API key
Tavily is a search API built for use with AI agents. It is used in `main.py`.

1. Sign up at [app.tavily.com](https://app.tavily.com).
2. Copy your API key from the dashboard. A free tier is available.

---

## Setup

### 1. Clone or download the project

```bash
git clone <repository-url>
cd paprika-agent
```

### 2. Install dependencies

`uv` will automatically create a virtual environment and install all packages listed in `pyproject.toml`:

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root by copying the example below. Fill in your own API keys.

```env
OPENAI_API_KEY="your-openai-api-key-here"
MODEL_NAME="gpt-4o-mini"
TAVILY_API_KEY="your-tavily-api-key-here"
```

> **Never commit your `.env` file.** It is already listed in `.gitignore`.

---

## Running the project

With `uv` you do **not** need to activate the virtual environment. Use `uv run` and it handles the environment automatically.

### Run the agent (main.py)

Runs a single question through the agent and prints the result to the terminal:

```bash
uv run main.py
```

The agent will call the Tavily search tool, retrieve live web results, and produce an answer about bell pepper health benefits.

### Run the RAG pipeline (rag.py)

Runs a question through the retrieve-then-generate graph and prints the answer:

```bash
uv run rag.py
```

The pipeline embeds the two built-in documents into ChromaDB, retrieves the most relevant chunks, and feeds them to the LLM to generate an answer.

> **Manual activation (optional)** — if your IDE or a tool needs the venv to be active in your shell, you can still activate it:
> ```bash
> # Windows (PowerShell)
> .venv\Scripts\Activate.ps1
> # macOS / Linux
> source .venv/bin/activate
> ```
> After activation you can use `python main.py` directly. For day-to-day development, `uv run` is simpler.

---

## Managing packages

All dependencies are tracked in `pyproject.toml` and pinned in `uv.lock`. **Do not edit these files by hand** — use the `uv` commands below instead.

### Add a package

```bash
uv add <package-name>
```

Example — add the `httpx` HTTP library:

```bash
uv add httpx
```

This updates `pyproject.toml`, regenerates `uv.lock`, and installs the package into `.venv`.

### Remove a package

```bash
uv remove <package-name>
```

### Sync the environment

After pulling changes from git (which may include an updated `uv.lock`), run:

```bash
uv sync
```

This installs any new packages and removes any that were deleted, keeping your environment exactly in sync with the lockfile.

---

## Project structure

```
paprika-agent/
├── main.py          # LangChain agent with Tavily web search tool
├── rag.py           # RAG pipeline using ChromaDB + LangGraph
├── pyproject.toml   # Project metadata and dependencies
├── .env             # API keys (not committed to git)
└── .python-version  # Pins Python version to 3.13 for uv
```

---

## How to experiment

Once everything is running, try the following to deepen your understanding:

- **Change the question** — Edit the `content` field in `main.py` or the `question` field in `rag.py` and re-run.
- **Add a document** — In `rag.py`, add a `doc3` string and include it in the `Chroma.from_texts` call. Ask a question about that new content and see if it retrieves the right chunk.
- **Add a tool** — In `main.py`, write a new `@tool` function and add it to the `tools` list in `build_agent()`. The agent will learn to use it automatically.
- **Inspect agent reasoning** — `debug=True` is set in `create_agent()`. Watch the printed output to see which tools the agent chose to call and why.
- **Add a new package** — use `uv add <package-name>`. For example, `uv add langchain-anthropic` to try a different LLM provider.
- **Try a chat UI** — [Chainlit](https://docs.chainlit.io) can wrap your agent in a browser-based chat interface with minimal code. Install it with `uv add chainlit`, then run `uv run chainlit run main.py` and open [http://localhost:8000](http://localhost:8000).

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `ModuleNotFoundError` | Dependencies not installed | Run `uv sync` |
| `AuthenticationError` from OpenAI | Invalid or missing API key | Check your `.env` file |
| `Error` from Tavily | Invalid Tavily key | Check `TAVILY_API_KEY` in `.env` |
| `python` not recognised | Python not on PATH | Reinstall Python and tick "Add to PATH" |
