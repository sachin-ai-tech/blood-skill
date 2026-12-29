# Traps and AI mistakes (v0.0.26)

Sources: upstream `docs/guide/traps.md` and the other guide cards.
Run `blood guide traps` for the live card.

## The AI-mistake table (Rust/Go/C habit → Blood)

| Wrong | Right in Blood |
|---|---|
| `let mut x` | `let x` (already mutable) |
| `use std::fs;` / `std::thing` | no imports; `std.sys.Fs.read_text(...)` |
| bare `Some(x)` / `Ok(x)` / `None` | `.Some(x)` / `.Ok(v)` / `.None` |
| semicolons everywhere | omit `;` |
| `/* block */` comments | only `//` and `///` |
| `String`, `&str`, lifetimes | `str` owns, `view str` borrows, no lifetime syntax |
| `"a" + "b"` | `s.push(t)`, interpolation `"$name"` / `"${expr}"` |
| `x as u64` | `x.to_u64()` (conversions wrap, never trap) |
| assuming overflow wraps | checked arithmetic traps; `@overflow(wrap)` opts in |
| `v.get(i)?` expecting Option | `Vec.get` fails `NotFound` and clones; `v.get_view(i)`, `v[i]` traps |
| `map.iter()` / `vec.iter()` | no `iter()`; `for`, `for_each`, `map`/`filter`/`fold`, `keys_view()` |
| stored capturing closure, `dyn Trait` | closures go into calls; enum / `<T: Trait>` / service+layer |
| forgetting `needs`/`fails`, wrong order | `-> U needs { S } fails { E }`, return type first |
| `println!` / `printf` habits | `std.sys.Stdio.write_out(s)?` + `needs { std.sys.Stdio }`; `dbg(expr)` in tests |
| `let x = 5` | `let x: u64 = 5` or `5u64` (`untyped_literal`) |
| `s.len` field | `s.len()` method |

## Refusals worth knowing

| Refusal | Fix |
|---|---|
| `untyped_literal` | annotate or suffix the literal |
| `unbound_name`, `dot_call` | check spelling; `.Some(x)`/`.None` for values |
| `syntax_error` | no `/* */`; `region`/`recur`/`test` are keywords (`r#region`) |
| `moved_read_param` | read params need `move`/clone at the call site |
| `view_escapes`, `live_view` | views cannot outlive their lender; end the loan before writing |
| `use_after_move` | reassign before reuse |
| `linear_not_consumed` | release linear values exactly once |
| `unhandled_failure` | catch it or add it to `fails` |
| `service_wiring` | declare `needs`, or `provide` at the root |
| `missing_provider` | add the layer to the same `provide`, or `needs` one level up |

`blood --json check` prints `{ ok, diagnostics }`. Outside a
`package.blood`/`workspace.blood` tree, check/test/build exit 2.

## Runtime traps

Native `blood test` prints `blood trap: <code>` and exits 1; built
programs exit 101 on traps, 1 on uncaught failures.

- Checked `+ - *`, unary `-` (`integer_overflow`), shifts, division by
  zero. `@overflow(wrap)` wraps arithmetic; `/ 0` still traps.
- Integer conversions wrap silently: clamp first
  (`std.num.clamp(n, 0, 255).to_u8()`).
- `utf8_boundary`: `s[a..b]` cutting a character. For outside text,
  collect `std.bytes.Bytes`, then `bytes.to_str()?`.
- Bounds: `v[i]` traps; `v.get_view(i)` returns `Option<view T>`.
- No guaranteed tail calls; use `loop` + `continue(...)`.
- Clone traps: `Map.get`/`Vec.get` clone — prefer `get_view`,
  `keys_view`, `for_each`. `let tail: view str = s[a..b]` avoids copying.

## Not in Blood yet

No imports (only `@prelude` bare), no `dyn`/associated types/generic
trait methods, no implicit sharing, no arithmetic overloads, no `as`,
no `Map.iter()`/`Vec.iter()`, no `String`/`Substring`.

## Changed in v0.0.26 (29 Dec 2026)

From the upstream v0.0.26 release notes; the cookbook examples in this
repo were re-run on v0.0.26 (`blood test` → 6 passed).

- Pattern shorthand `{ CONST }` now always binds a new local named
  `CONST`; to match a constant/unit variant write `{ CONST: CONST }`.
  This silently changes meaning of older code.
- Untyped literals are rejected where no slot gives a type, e.g.
  `"${2 + 3}"` fails with `untyped_literal`; write `"${2u64 + 3u64}"`
  or annotate the binding.
- `bytes.Writer` is dropped (use `Vec<u8>`); `Compression.None` is
  renamed `Identity`; `blood daemon` is dropped. Minimum toolchain
  pin rises to 0.0.26, and caches/stores from older versions may be
  invalidated.
