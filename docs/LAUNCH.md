# blood-skill — launch copy inputs

Honest-claims rule: Blood is new and pre-alpha; AI models largely don't know it yet;
examples in the skill are verified against official docs. Never claim first/only/best.
Sachin posts these himself, under his own name. No spam, one post per venue.

## GitHub description (<=350 chars)
Teach any AI coding agent to write correct Blood code. An open-source Agent Skill with verified examples, ownership/effects rules, and a compile-test loop for Claude Code, Codex, Cursor, Gemini CLI and OpenCode. Blood is new and pre-alpha — models don't know it yet, this skill does the teaching.

## Topics
blood-lang, agent-skills, ai-agents, claude-code, codex, cursor, gemini-cli,
opencode, skills-sh, programming-language, developer-tools, open-source

## Install line
npx skills add sachin-ai-tech/blood-skill --skill blood

## X post
Blood is 2 weeks old and already one of the fastest-rising languages on GitHub.

Problem: AI models don't know it yet. Ask Claude Code/Codex/Cursor for Blood code and you get Rust/Go habits in red paint.

So I built blood-skill — an open-source Agent Skill that teaches any AI agent real Blood: syntax, ownership, effects, verified examples, compile-test loop.

npx skills add sachin-ai-tech/blood-skill --skill blood

MIT, free. Blood is pre-alpha and moving fast, so the skill pins a version and verifies against official docs. Feedback and PRs welcome.

## Reddit post (r/programminglanguages or r/ClaudeAI style)
Title: I made an open-source skill that teaches AI coding agents to write Blood

Blood (anomalyco/blood) launched this month and is growing fast, but it's so new that AI models mostly hallucinate its syntax — they fall back to Rust/Go/C patterns that don't compile.

blood-skill is an Agent Skill (works with Claude Code, Codex, Cursor, Gemini CLI, OpenCode) that gives the agent Blood's actual rules: syntax, ownership/borrowing, effects, packages, testing — with examples verified against the official docs, plus a compile-and-fix loop.

Install: npx skills add sachin-ai-tech/blood-skill --skill blood

Honest limits: Blood is pre-alpha (no backward compatibility promised before 1.0), so the skill pins the version it was verified against and tells the agent to check official docs. It's MIT and free. I'd love corrections from people actually writing Blood — what does your agent still get wrong?

## Show HN post
Title: Show HN: blood-skill – teach AI coding agents to write correct Blood code

Blood is a new systems language (launched this month, pre-alpha) that's rising fast on GitHub. Because it's new, LLMs don't know it: coding agents produce plausible-looking Rust/Go-flavoured code that doesn't compile.

blood-skill is an open-source Agent Skill that teaches any agent (Claude Code, Codex, Cursor, Gemini CLI, OpenCode) Blood's real syntax, ownership model, effects system and testing workflow, with examples verified against the official documentation and a compile-test-fix loop.

Install: npx skills add sachin-ai-tech/blood-skill --skill blood

Caveats: Blood is pre-alpha and changes quickly; the skill pins a verified version and instructs agents to re-check official docs. MIT licensed. Feedback welcome, especially examples where your agent still fails.

## README badges (suggested)
- License: MIT
- Install: npx skills add sachin-ai-tech/blood-skill
- Blood version: pinned (builder fills exact verified version)
- Works with: Claude Code · Codex · Cursor · Gemini CLI · OpenCode
