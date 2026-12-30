---
name: blood
description: Write, fix, test and review code in the Blood programming language (anomalyco/blood, blood-lang.org). Use whenever the user asks for Blood code, a .blood file, blood check/test/build errors, Blood ownership/effects/packages/concurrency/testing, or porting code to Blood. Blood is new and pre-alpha, so models do not know it from training — follow this skill instead of Rust/Go/C habits.
---

# Blood

Blood is a general-purpose language (native + WebAssembly, no GC, no lifetime
syntax, structured concurrency, compile-time ownership checks). It is
**early pre-alpha**: it changes fast and promises no backward compatibility
before 1.0. This skill was verified against **Blood v0.0.28** (30 Dec 2026):
every example in `examples/cookbook/` compiled and passed `blood test` with
that compiler. If the user's Blood version differs, trust the compiler and
the official guide over this file.

Official sources (always prefer these when in doubt):
- Repo: https://github.com/anomalyco/blood — docs in `docs/guide/`
- Offline guide cards: `blood guide`, `blood guide std`, `blood guide <topic>`
- Upstream also ships an official skill in its repo (`skills/blood/`); if the
  user has the Blood repo checked out, read that too. This skill is an
  independent, install-anywhere teaching skill, not a copy of upstream.

## Workflow (do this every time)

1. Check the version: `blood --version`. Note it; syntax may differ.
2. Before writing non-trivial code, run `blood guide language` and the topic
   card you need (`ownership`, `effects`, `packages`, `testing`,
   `concurrency`, `traps`). For stdlib signatures: `blood guide std`,
   `blood map --sig '<pattern>'`, `blood show <symbol>`.
3. Write the smallest program that proves the idea, with a `test` block.
4. Inner loop: `blood test` (add `-k 'name'` to filter). Fix diagnostics by
   reading the refusal code, not by guessing (see references/traps.md).
5. Finish gate: `blood check` and `blood lint`; `blood build` for binaries.
6. Never claim Blood code works unless `blood test`/`blood check` passed.
   If you cannot run the compiler, say the code is unverified.

New project: `blood new hello && cd hello && blood test && blood run`.
Install Blood: `curl -fsSL https://blood-lang.org/install.sh | sh`
(Windows is experimental; see upstream `docs/windows-bootstrap.md`).

## The rules that matter most

Full detail in `references/`. The short version:

- **No imports, no `::`, no semicolons, no `/* */`.** Dot paths only:
  `std.sys.Fs.read_text(...)`. Bare names only for `@prelude` items
  (`Vec`, `Option`, `Result`, `Map`, `Eq`). Comments are `//` and `///`.
- **Files and namespaces:** each `.blood` file belongs to one package;
  `namespace a.b` runs to the next `namespace` or end of file.
- **`let` is already mutable.** There is no `let mut`.
- **Params borrow by default.** `x: T` read borrow, `mut x: T` exclusive,
  `move x: T` takes ownership — and you repeat `mut`/`move` at call sites
  (dot-receiver `mut` is automatic). No lifetime syntax; the checker tracks
  view origins. Copy explicitly with `.clone()`.
- **Enums:** `.Some(x)`, `.Ok(v)`, `.Err(e)`, `.None` — never bare
  `Some(x)`/`Ok(x)`. Multi-field variants use braces: `.Paid { at: 7 }`.
  `match` is exhaustive; `if x is .Some(v)` and
  `let .Some(v) = x else { return }` also work.
- **Effects in the signature, return type first:**
  `fn f(x: T) -> U needs { S } fails { E }`.
  `needs` = services used, `fails` = error types. Roots (`main`, tests)
  wire services with `provide { L } { ... }`; tests swap real services for
  fakes (`provide { std.sys.MemFs }`, `std.sys.Clock.Fixed`).
- **Failures:** `fail .Bad { code: 42 }`, `?` propagates, `??` supplies a
  default, `try { ... } catch { E { .. } => v, _ => ? }` handles.
- **Strings:** `str` owns, `view str` borrows. Interpolation `"$name"` and
  `"${expr}"`. Append with `s.push(t)` — there is no `+` concat and no
  `String` type.
- **Numbers:** `u8..u64`, `i8..i64`, `f32`, `f64`. Arithmetic is checked
  and traps on overflow (`@overflow(wrap)` opts out). No `as` casts:
  `x.to_u64()`. Untyped literals are refused: `let x: u64 = 5` or `5u64`.
- **Collections:** `Vec<T>`, `Map<K, V>`, `Set<T>`, slices `[T]`.
  `v[i]` views and traps out of bounds; `v.get(i)` fails `NotFound` and
  clones — prefer `v.get_view(i)`. There is no `.iter()`; use `for`,
  `for_each`, `map`/`filter`/`fold`, `keys_view()`.
- **Loops:** `for i in 0..n`, `for x in xs` (borrow), `for x in mut xs`,
  `for x in move xs`; stateful `loop (i: u64 = 0) { continue(i + 1) }`
  with `break val`. `if`/`match` are expressions.
- **Closures** go straight into calls: `xs.filter { x => x.ok }`.
  A stored closure `fn(T) -> R` cannot capture. No `dyn`, no associated
  types, no generic trait methods — use an `enum`, `<T: Trait>`, or a
  `service` with a `layer` per case.
- **Concurrency:** task code `needs { std.tasks.Tasks }`; `scope { }`
  joins on exit, `fork { }` returns a linear `Task`, `all`/`race`/
  `with_timeout` cancel and join siblings.
- **Packages:** one `package.blood` per package (only `name` required),
  `workspace.blood` groups members, deps carry capability grants
  (`caps: [.Fs, .Net, ...]`). `blood pkg add <name>`, `blood pkg lock`.
  Pin the compiler with `toolchain: "0.0.28"` / `blood toolchain use`.
- **Testing:** `test "name" { assert ... }`, property tests with
  `(seed: u64, mut random: std.Tape)`, service fakes via `provide`.

## Common AI mistakes (do not write these)

Rust/Go/C habits that do not compile in Blood — full table with fixes in
`references/traps.md`: `let mut`, `use`/`std::`, bare `Some(x)`,
semicolons, `/* */`, `String`/`&str`/lifetimes, `"a" + "b"`, `x as u64`,
assuming overflow wraps, `v.get(i)?` expecting an Option, `.iter()`,
stored capturing closures, `dyn Trait`, forgetting `needs`/`fails`,
`println!`-style printing (use `std.sys.Stdio.write_out(s)?` with
`needs { std.sys.Stdio }`, or `dbg(expr)` in tests), untyped literals,
`s.len` instead of `s.len()`.

## References in this skill

- `references/syntax.md` — syntax, types, structs/enums, patterns, loops,
  generics/traits, closures.
- `references/ownership-effects.md` — borrowing, views, linear types,
  services/`provide`, failures, `defer`.
- `references/packages-testing.md` — manifests, capabilities, toolchain
  pinning, tests, property tests, concurrency.
- `references/traps.md` — diagnostic codes, runtime traps, AI-mistake table.
- `references/cookbook.md` — verified examples (also runnable in
  `examples/cookbook/` at the repo root; 6 tests, all passing on v0.0.28).

## Honest limits

- Blood is pre-alpha; crypto/TLS are unaudited — do not recommend Blood for
  production security-sensitive code. Windows support is experimental.
- This skill teaches the language as of v0.0.28. When the compiler and this
  skill disagree, the compiler and `blood guide` win — update your code,
  and tell the user what changed.
