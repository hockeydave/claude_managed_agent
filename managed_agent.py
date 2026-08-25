## The smallest possible managed agent
# Let's build the smallest managed agent that does something useful: create a file 
# in the temp drive, count its lines, and report back.
# For tools, we'll use the agent toolset — Anthropic's bundled file, bash, and web 
# tools. They work fine for this task, so we don't have to define any tools ourselves.

import anthropic

client = anthropic.Anthropic()

## Step 1: Create the agent:  persona, model, system prompt, and tool set.
agent = client.beta.agents.create(
    name="Line Counter",
    model="claude-opus-4-8",
    system="You are a helpful agent that completes small file tasks.",
    tools=[
        {"type": "agent_toolset_20260401", "default_config": {"enabled": True}}
    ],
)

## Step 2: Create the environment: cloud, local, networking config

environment = client.beta.environments.create(
    name="line-counter-env",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
    },
)

## Step 3: Create the session (a single run of an agent in an environment).
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment.id,
    title="Count lines demo",
)

## Step 4: Open the stream:
with client.beta.sessions.events.stream(session_id=session.id) as stream:
    # Stream is open — now send the kickoff (user message)
    client.beta.sessions.events.send(
        session_id=session.id,
        events=[
            {
                "type": "user.message",
                "content": [
                    {
                        "type": "text",
                        "text": "Create a file in the temp directory, "
                                "count its lines, and report back.",
                    }
                ],
            }
        ],
    )

    ## Step 5: Consume the stream
    # Events — the messages flowing in and out: your prompts in/out, the agent's actions, the tool calls, the results, and the replies.
    for event in stream:
        if event.type == "agent.message":
            for block in event.content:
                if block.type == "text":
                    print(block.text, end="", flush=True)
        elif event.type == "agent.tool_use":
            print(f"\n[tool] {event.name}")
        elif event.type == "session.status_idle":
            print("\n--- Agent done ---")
            break