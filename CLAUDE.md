# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A small learning repo for Anthropic's **Managed Agents** beta — agent loops that run on Anthropic's
infrastructure instead of yours. It is not a library or an app; there is no package config, no tests,
and no build step. Three files carry the whole project:

- `README.md` — the tutorial prose ("Building your first managed agent"), written as the narrative
  source of truth. Every code block in it appears verbatim in the other two files.
- `managed_agent.py` — the same five steps as a runnable script.
- `managed_agent.ipynb` — the same five steps as one cell per step, with saved output from a real run.

**Keep all three in sync.** A change to the flow in one is a change in the other two, including the
prose in `README.md` that explains it.

`weather.py` is an unrelated, unfinished scaffold — see below.

## Setup and running

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install anthropic python-dotenv

python managed_agent.py          # runs all five steps end to end
jupyter lab managed_agent.ipynb  # step-by-step, cell per step
python weather.py                # the unrelated Tool Runner demo (see below)
```

Every run makes live, billable API calls — and the managed-agent files also provision a cloud
container. There is no dry-run or mock path. Auth: the zero-arg `anthropic.Anthropic()` resolves `ANTHROPIC_API_KEY`, then
`ANTHROPIC_AUTH_TOKEN`, then an `ant auth login` profile. There is no `.env` in the repo (`.gitignore`
excludes it) and nothing calls `load_dotenv()` yet, despite `python-dotenv` being installed.

The venv has `anthropic` **1.x**, which is built on `httpx2`, not `httpx`. If HTTP-layer code is ever
added here, `import httpx2 as httpx` — passing an object from the `httpx` package fails at request time.

## The managed-agent flow

Four primitives, created in order. The first three are separate API objects; the fourth is the wire
format for everything else:

1. `client.beta.agents.create(...)` — the **persona**: model, system prompt, toolset. Reusable across
   many runs; in real code you create it once and store the ID, never in the request path.
2. `client.beta.environments.create(...)` — **where it runs**: `{"type": "cloud", "networking": {...}}`.
3. `client.beta.sessions.create(agent=..., environment_id=...)` — one **run**. The unit of work.
4. `client.beta.sessions.events.{stream,send}` — **events** in and out.

The demo script creates all three objects on every run, which is fine for a tutorial but is the thing
to change first if this ever grows into an app.

### Ordering constraint

Open the stream **before** sending the kickoff message — the stream only delivers events that occur
after it opens, so `events.send(...)` goes *inside* the `with ...stream(...) as stream:` block. This is
the single easiest thing to get wrong here, and both files are deliberately written that way.

### Events the demo handles

`agent.message` (text blocks), `agent.tool_use` (which tool was picked), `session.status_idle` (done —
break out of the loop). Other event types stream by and are ignored.

### Tools

`{"type": "agent_toolset_20260401", "default_config": {"enabled": True}}` is Anthropic's bundled
file/bash/web toolset, so the demo defines no tools of its own.

### Where files actually go

The kickoff asks the agent to write a file "in the temp directory." That is `/tmp` **inside Anthropic's
container**, not the empty local `temp/` directory in this repo. Nothing the agent writes appears on
this machine unless it is streamed back out.

### Beta header

The SDK sets `managed-agents-2026-04-01` automatically for all `client.beta.{agents,environments,sessions,...}`
calls. The notebook passes `betas=["managed-agents-2026-04-01"]` explicitly on `environments.create`
and the `.py` does not — both work; the explicit form is redundant.

## Model IDs

The tutorial pins `claude-opus-4-8`. That is a real, current model ID — leave it alone in the tutorial
files unless the user asks to update it, since the prose and the saved notebook output both reflect
that run. For *new* code in this repo, default to `claude-opus-5`.

## weather.py

Unrelated to managed agents — it demonstrates the *other* agent-building approach: a **Tool Runner**
agent (`client.beta.messages.tool_runner`), where the SDK drives the loop but you host the compute and
supply every tool. Contrast with `managed_agent.py`, where Anthropic supplies both the loop and the
sandbox. Implemented and verified end to end; `python weather.py` runs a demo question.

Three pieces:

- `getWeather(city)` → `tuple[int, str]` — mock `(celsius, conditions)` from the `WEATHER` dict (five
  cities), falling back to `DEFAULT_WEATHER`. Lookup lowercases and strips, so `"  LONDON "` hits.
- `getWeatherTool` — a thin `@beta_async_tool` wrapper that calls `getWeather` and formats the tuple as
  a string. It exists because the decorator needs an `async` function returning a string, while
  `getWeather` is deliberately sync and returns a tuple. The tool's JSON schema is generated from the
  wrapper's signature and docstring — **the docstring is part of the API contract**, not a comment;
  editing it changes what Claude sees.
- `run(userQuestion)` — builds the runner on `claude-opus-5`, `await runner.until_done()`, joins the
  text blocks of the final message.

The module-level client is `AsyncAnthropic()`, not `Anthropic()`, because `run` is async and the runner
is awaited — don't "fix" it back to match the managed-agent files.

This file uses camelCase, unlike the rest of the repo — match the file you are editing.
