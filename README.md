<div align="center">

<img src="assets/banner.png" alt="blood-skill — teach any AI agent to write correct Blood code" width="100%">

# blood-skill

**Teach any AI coding agent to write correct [Blood](https://blood-lang.org) code.**

[![License: MIT](https://img.shields.io/badge/license-MIT-red.svg)](LICENSE)
[![Blood version](https://img.shields.io/badge/Blood-v0.0.30%20verified-red.svg)](https://github.com/anomalyco/blood/releases/tag/v0.0.30)
[![Install](https://img.shields.io/badge/install-npx%20skills%20add-black.svg)](#install)
[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Gemini%20CLI%20%C2%B7%20OpenCode-blue.svg)](#install)

</div>

Blood is a new programming language — native + WebAssembly, no GC, no
lifetime syntax, structured concurrency, compile-time ownership checks —
and it is rising fast on GitHub. It is also so new that AI models do not
know it from training. Ask a coding agent for Blood code today and you
mostly get Rust/Go/C habits in red paint: `let mut`, `std::`, bare
`Some(x)`, semicolons — code that does not compile.

**blood-skill** is an open-source [Agent Skill](https://skills.sh) that
teaches any agent the real language: syntax, ownership/borrowing,
effects (`needs`/`fails`/`provide`), packages, concurrency, testing,
the traps agents fall into, and a compile-test-fix loop so the agent
verifies its own output instead of guessing.

<img src="assets/how-it-works.png" alt="How it works: install the skill, your agent reads it, writes Blood, compiles and tests" width="100%">

## Install

One command, works with Claude Code, Codex, Cursor, Gemini CLI, OpenCode
and other agents that support Agent Skills:

```sh
npx skills add sachin-ai-tech/blood-skill --skill blood
```

No skill support in your agent? This repo also ships adapters you can
copy into your project: [`AGENTS.md`](AGENTS.md) (Codex/OpenCode),
[`GEMINI.md`](GEMINI.md) (Gemini CLI), [`.cursor/rules/blood.mdc`](.cursor/rules/blood.mdc)
(Cursor). They point your agent at the same skill files.

You also need Blood itself:

> This runs Blood's official installer script. If you prefer, download `install.sh` first, read it, then run it.

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
```

## Use

Ask your agent in plain words:

> Write a Blood program that reads a config file, with a test that swaps
> the file system for an in-memory one.

> This Blood code fails with `live_view` — fix it.

> Port this Go function to Blood, with property tests.

The skill makes the agent check your Blood version, read the official
guide cards (`blood guide language`, `blood guide ownership`, …), write
code with a test, and iterate with `blood test` until it passes — then
finish with `blood check` and `blood lint`.

## What's inside

| Path | What |
|---|---|
| [`skills/blood/SKILL.md`](skills/blood/SKILL.md) | The core skill: workflow, rules, AI-mistake list |
| [`skills/blood/references/syntax.md`](skills/blood/references/syntax.md) | Syntax, types, enums, patterns, loops, closures |
| [`skills/blood/references/ownership-effects.md`](skills/blood/references/ownership-effects.md) | Borrowing, views, linear types, services, failures |
| [`skills/blood/references/packages-testing.md`](skills/blood/references/packages-testing.md) | Manifests, capabilities, toolchain pinning, tests, concurrency |
| [`skills/blood/references/traps.md`](skills/blood/references/traps.md) | Diagnostic codes, runtime traps, mistake table |
| [`skills/blood/references/cookbook.md`](skills/blood/references/cookbook.md) | Verified examples, explained |
| [`examples/cookbook/`](examples/cookbook/) | Runnable Blood package — `blood test` it yourself |

## Verified, not vibes

Every example in the cookbook was run with the real compiler before
publishing: **Blood v0.0.30, `blood test` → 6 passed, 0 failed**, and
`blood run` printed `total=12 status=paid at 7 evens=6`
(30 Dec 2026, Linux x86-64). The teaching content is written from the
official guide cards in [anomalyco/blood](https://github.com/anomalyco/blood)
(`docs/guide/`), not from model memory.

## Honest limits

- **Blood is early pre-alpha.** It changes fast, promises no backward
  compatibility before 1.0, its ownership checker has known gaps, and
  its crypto/TLS are unaudited — upstream says do not use them in
  production. Windows support is experimental.
- This skill is pinned to **v0.0.30**. When your compiler and this skill
  disagree, the compiler and `blood guide` win. The skill tells your
  agent exactly that.
- This is an independent community skill, not affiliated with the Blood
  project. Upstream ships its own official skill inside its repo
  (`skills/blood/`) — if you have Blood checked out, read that too.
  Other community efforts exist as well; this one focuses on a
  professional, install-anywhere skill with compiler-verified examples
  and a cookbook.

## Contributing

Corrections are gold, especially where your agent still writes wrong
Blood. Open an issue with: your Blood version (`blood --version`), the
code your agent produced, the compiler diagnostic, and what correct
Blood looks like. PRs that add cookbook examples must pass `blood test`
on the pinned version — say which version you ran.

## License

[MIT](LICENSE) © 2026 Sachin. Blood itself is MIT-licensed by its
authors; this repo contains no upstream code, logos or branding — the
banner and diagram are original artwork made for this project.
