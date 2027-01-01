# Blood syntax cheatsheet (verified against v0.0.30 guide cards)

Source: upstream `docs/guide/language.md` in anomalyco/blood. When in doubt
run `blood guide language`.

## Files, namespaces, visibility

- Each `.blood` file belongs to one package. `namespace a.b` runs to the
  next `namespace` or the file's end.
- No imports: write `p.thing`, or a bare `@prelude` name (`Vec`, `Option`,
  `Result`, `Map`, `Eq`). `//` and `///` comments only; omit `;`.
  Dot paths, never `::`.
- `pub` exports an item or field. `priv` is for its file and, by bare name,
  other files of its namespace/package. With neither, public for now.
- A `T.f` that takes a `T` first is a method. Constructors: `T.new`,
  `T.from_*`, `T.open`.

```blood
namespace shop.cart
pub struct Line { sku: str, qty: u64 = 1 }
@derive(Copy, Eq, Show) pub enum Status { Open, Paid { at: u64 } }
pub fn Line.total(l: Line) -> u64 { l.qty * 3 }
```

## Types

- `u8..u64`, `i8..i64`, `f32`, `f64`, `bool`, `str`, `[T]`, `[T; N]`,
  `Vec<T>`, `Option<T>`, `Box<T>`, tuples `(A, B)` (`.0`/`.1`), `view T`.
- Float `*` and `+` are never fused; call `std.f64.fma` for one rounding.
- Strings: `"$name"`, `"${user.name}"` for anything longer; interpolated
  types need `Show` (a derived one writes `Status.Open`). `$$` is a dollar,
  `r#".."#` is raw, `s.push(t)` appends (no `+`).
- Struct fields may have defaults; `Row { n: 6, ..old }` takes the rest
  from `old`; `Row { next, n: 0 }` shorthands a local. Recursive structs
  use `Vec`/`Box`; enums can recurse.
- Call labels after other arguments fill one struct parameter:
  `list("ab", offset: 5)`. A label never names a parameter.
- Enums: `Shape.Pt(3, 4)` or `.Pt(3, 4)`; sole named field at position 0
  (`.Some(x)`, `.Ok(v)`, `.Err(e)`); multi-field braces `.Note { tag: "ok" }`;
  units `.None`. No bare `Some(x)`/`Ok(x)`.
- Refined types: `type Percent = u64 where self <= 100` traps on violation;
  `Percent.check(n)` returns `Option`.
- `let` is mutable (no `mut`). Params are read borrows unless `mut`/`move`;
  repeat at call sites. `@derive(Copy)` copies; `linear` consumes once;
  others are affine (move or `.clone()`).

## Pattern matching

```blood
if x is .Some(v) { }
let .Some(v) = x else { return }
match x { .Some(v) if v > 0 => v, .Some(_) => 0, .None => 0 }
match (a, b) { (.Some(x), .Some(y)) => x + y, _ => 0 }
```

`match` is exhaustive; `Row { a, .. }` skips the rest; no range/slice
patterns; guards only read. `is` binds tighter than `??`.

## Loops

```blood
for i in 0..n { }      // or 1..=n
for x in xs { }        // borrow
for x in mut xs { }    // edit in place
for x in move xs { }   // consume Vec
loop (i: u64 = 0, acc: u64 = 0) {
    if i > n { break acc }
    continue(i + 1, acc + i)
}
```

`for` walks ranges, arrays, slices, `Vec`s and `std.Iter`s; otherwise
`text.chars()`, `map.entries()` (clones), `map.keys_view()`,
`set.items_view()`, `bytes.view_of()`. `if`/`match` are expressions;
`break val` is the loop value.

## Generics, traits, closures

- `fn twice<T>(x: T, f: T -> T from { f }) -> T { f(f(x)) }`.
- Plain `<T>` on `fn`/`impl`/`trait` requires `Discard`; `?Discard`
  accepts linear values.
- `@derive(...)` writes impls; `==`/`!=` via `std.Eq`, ordering via
  `std.Ord`. `.clone()` is built in: never derive it, never `impl` a
  structural trait. No `as`: write `x.to_u64()`.
- Closures go straight into calls: `xs.filter { x => x.ok }`,
  `{ (a: T, b: T) -> Ordering => b.n.cmp(a.n) }`.
  A stored closure (`fn(T) -> R`) can't capture.

## Functions and failures

`fn f(x: T) -> U needs { S } fails { E }` — return type precedes
`needs`/`fails`; optional `requires cond`, `ensures { r => cond }`.
`fail .Bad { code: 42 }` picks the unique `fails` variant. `?` propagates,
`??` defaults, `catch { E { .. } => v }` handles. See
ownership-effects.md for the full effects model.
