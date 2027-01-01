# Traps and AI mistakes (v0.0.30)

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

## Changed in v0.0.27 (30 Dec 2026)

From the upstream v0.0.27 release notes and `UPGRADE.md`; the cookbook
examples in this repo were re-run on v0.0.27 (`blood test` → 6 passed,
no example changes needed).

- TLS and crypto are explicit capabilities now: networking/auth code
  declares `needs { tls.Tls }` / `needs { crypto.Crypto }` and you
  provide a layer once at `main`/`test` (`tls.Unaudited`, `tls.openssl`
  where enabled, or fail-closed `tls.Disabled` for plaintext-only).
  `http.ClientTls` and `tls.UnauditedStore` are removed; `jwt` sign/verify
  and `pg` SCRAM need `crypto.Crypto`. TLS/crypto stay unaudited.
- Root `Grant` entries in `package.blood`/`workspace.blood` now require
  `source: .Blood` or `source: .Git { url, path? }`. Add it by hand
  before bumping a `toolchain: "0.0.26"` pin (0.0.26 rejects `source`,
  0.0.27 rejects its absence). `bsqlite`/`sql.sqlite` also need the
  `.Random` capability (per-connection seeded SQL `random()`).
- Repeat-fill constructors (`std.Vec.filled`, `std.slice.new`, arena/buf
  variants) now require `T: std.Clone` at every length; use
  `std.Vec.from_fn` or `with_capacity` + `push` otherwise.
- Ownership got stricter: implicit copies/acquires of owned
  interior-mutable values are rejected (move explicitly or share via
  `std.sync.Shared`), and mutated literal/constant owning locals settle
  as owned — a borrowed `str` local later reassigned needs `.clone()`.
  `fork` also rejects inner stateful/cleanup-bearing `provide` layers.
- Silent behavior: `http` static file serving 404s dot-prefixed paths
  by default (`dotfiles: .WellKnown` / `.Allow` to opt in), cross-origin
  redirects no longer re-attach stripped auth headers, and caches/stores
  from older versions are invalidated (cache format 43 → 47).
- New and compatible: service operations can declare default parameter
  values, `std.Box` accepts linear values (`std.Box.into_inner` moves
  one out), MCP packages grew (catalog 119 → 128), plus `pkg/parquet`
  and a pure-Blood font parser. Upgrade path: `blood update`,
  `blood rewrite --to 0.0.27 --from 0.0.26 --apply`, then
  `blood check && blood lint && blood test`.

## Changed in v0.0.28 (30 Dec 2026)

From the upstream v0.0.28 release notes; the cookbook examples in this
repo were re-run on v0.0.28 (`blood test` → 6 passed, no example
changes needed).

- OpenSSL backends are removed: `crypto.openssl.Live`/`Sys` and
  `tls.openssl.Live`/`Sys` (and `pkg/crypto/openssl`,
  `pkg/tls/openssl`) are gone. Switch dependencies and `provide`
  sites to `crypto.awslc` and `tls.awslc` (cross-platform, statically
  linked AWS-LC + Argon2; TLS 1.3 client and server). AWS-LC rejects
  `RsaPssPss*` if passed explicitly. TLS/crypto stay unaudited.
- `ui.Input.Wheel` gains defaulted `notch`/`page` fields,
  `ui.engine.Ephemera` gains `wheel_kind`, and `ui.engine.ScrollAt`
  gains `wheel`/`wheel_last_ns`/`wheel_most` — update exhaustive
  patterns without `..`.
- Silent behavior: `pkg/otel` sends a default
  `User-Agent: OTel-OTLP-Exporter-blood/0.0.28` when omitted,
  `std.cli.report` exits `1` on non-`BrokenPipe` stdout errors, and
  `crypto.awslc` computes Argon2 instead of failing `Unsupported`.
- Upgrade path: `blood update`, `blood pkg update`,
  `blood rewrite --to 0.0.28 --from 0.0.27 --apply`, then
  `blood check && blood lint && blood test`.


## Changed in v0.0.29 (1 Jan 2027)

- `@sealed` closes trait/service/struct: outside the home package, you cannot implement, provide, or construct them.
- Impl visibility tightened: `pub impl` is rejected (`syntax_error`); a `priv impl` with an all-public head is rejected (`privacy_violation`).
- `blood check`/`test`/`build` are scoped to the target package's dependency closure.
- New: `std.Log.Sim`, per-target `Ffi.links`, `pkg/s3/sigv4`, `pkg/epub`, `pkg/bibtex`, and RSA/ECDSA on `crypto.Crypto` (unaudited).

## Changed in v0.0.30 (1 Jan 2027)

- Point release: no `std`/`pkg` signature changes.
- Ownership: rebinding a borrowed local with a live slot borrow is rejected; a `view buf<T>` from a lent local is rejected (`view_escapes`).
- Non-Windows AArch64 needs Clang 18+ / Apple Clang 17+; checkout-pin floor is 0.0.30.
- `pkg/grammar` limits return `ERR_LIMIT`.
- Cookbook re-run: 6 passed.
