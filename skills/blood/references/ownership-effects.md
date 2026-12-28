# Ownership, effects and failures (v0.0.25)

Sources: upstream `docs/guide/ownership.md` and `docs/guide/effects.md`.
Run `blood guide ownership` / `blood guide effects` for the live cards.

## Ownership

One writer or many readers, **no lifetime syntax**: the checker tracks
where each view came from (its origins). No hidden reference counting;
copy with `.clone()`. A slice `s[a..b]` is a view even as `str`; to keep
an owned copy write `s[a..b].clone()`.

- **Owner** frees; `.clone()` duplicates; `.to_owned()` turns a view into
  an owner; a slice uses `.to_vec()`.
- **View** is a read-only borrow; `view str`/`[T]` borrow storage, plain
  `str` owns, `-> view str` lends.
- **Holder** holds a view; the loan ends at its last use.

| Param | Meaning |
|---|---|
| `x: T` | read borrow |
| `mut x: T` | exclusive borrow; may write |
| `move x: T` | takes ownership |

Rules that bite agents most:

- `move s` is gone until reassigned (`use_after_move`). A field can move
  out alone; refill it before using the whole struct.
- A live view blocks writes to its place; sibling fields stay writable
  (`live_view`). `rows[i].n = ..` writes in place; `let r = rows[i]` views.
- Copy out of an element, never move (`move_from_index`); use
  `std.Vec.replace(mut v, i, move x)` / `std.Vec.take(mut v, i)`.
- Returned views carry their sources' origins; locals cannot escape
  (`view_escapes`).
- `Vec`/`str` are 24-byte buffers (str inline up to 23 bytes); `Box<T>`
  is 8 bytes. `v[i]`, `for x in v`, `Map.get_view` view; `Map.get` and
  `Vec.get` **clone** — prefer the `_view` forms.
- Clone ladder: borrow (`view`, `get_view`) → `move` into a sink →
  `.to_owned()`/`.to_vec()`/`.clone()`. Naming: `as_*` borrows, `to_*`
  copies, `into_*` consumes, `from_*` constructs.

## Linear types

`linear` values release exactly once (`linear_not_consumed`):
`Shared<T>`, `std.os.Fd`, `Task<T, E>`, `kv.KvDb`. `defer`/`errdefer`
unwind in reverse on structured exits; traps skip defers.

```blood
fn write_line(path: str, line: str) -> () needs { std.sys.Fs } fails { std.sys.IoError } {
    let fd: std.os.Fd = std.sys.Fs.open(path, std.sys.OpenHow.Truncate)?
    defer std.sys.Fs.close_quiet(move fd)
    std.sys.Fs.write_all(fd, line)?
}
```

## Effects: needs / fails / provide

`fn f(x: T) -> U needs { S } fails { E }` — return type first.

- `needs { .. }`: services the body uses. `fails { .. }`: error types.
- Roots (`main`, tests) wire `provide { L } { .. }`; `main` leaves what it
  provides itself out of its `needs`. Helpers need authority for host
  services (`service_wiring` refusal).
- A service is an open interface: a library asks with `needs { S }`, any
  package can write a `layer`. Tests swap in fakes:

```blood
test "clock" {
    provide { std.sys.Clock.Fixed } { assert std.sys.Clock.now() == 0 }
}
```

## Failures, ?, ??, try/catch

```blood
@derive(Copy, Show) struct TooBig { n: u64 }

fn checked(n: u64) -> u64 fails { TooBig } {
    if n > 100 { fail TooBig { n } } else { n }
}

fn use(x: u64) -> u64 {
    let a = try { checked(x)? } catch { TooBig { .. } => 100 }
    a + (checked(x) ?? 100)
}
```

- `?` propagates: on `Result<T, E>` it returns `.Err(e)` if the function
  returns a `Result` with the same `E`; otherwise it raises. On `Option`
  it works only in an `Option`-returning function. `??` defaults a failure
  or `.None`.
- `try { .. } catch { .. }` must cover every failure or end `_ => ?`.
  Catch guards are pure read-only.
- `main` returns `()` or a `u8` exit status. Uncaught failures print
  `blood failure:` and exit 1; traps exit 101 in built programs.
