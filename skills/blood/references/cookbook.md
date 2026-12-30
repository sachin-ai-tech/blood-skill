# Cookbook — compiler-verified examples

Every example below is in `examples/cookbook/` at the repo root and was
run with the real compiler: **Blood v0.0.28, `blood test` → 6 passed,
0 failed**, and `blood run` printed `total=12 status=paid at 7 evens=6`
(30 Dec 2026, Linux x86-64). Copy these shapes; then re-verify with
`blood test` on your version.

## Structs, enums, methods, match

```blood
namespace cook

pub struct Line { sku: str, qty: u64 = 1 }

@derive(Copy, Eq, Show) pub enum Status { Open, Paid { at: u64 } }

pub fn Line.total(l: Line) -> u64 { l.qty * 3 }

pub fn describe(s: Status) -> str {
    match s {
        .Open => "open"
        .Paid { at } => "paid at $at"
    }
}
```

## Failures: fails, try/catch, ??

```blood
@derive(Copy, Show) struct TooBig { n: u64 }

fn checked(n: u64) -> u64 fails { TooBig } {
    if n > 100 { fail TooBig { n } } else { n }
}

test "fails, try/catch, ??" {
    let a = try { checked(200)? } catch { TooBig { .. } => 100 }
    assert a == 100
    assert (checked(5) ?? 100) == 5
}
```

## Effects: swap a service in a test

```blood
fn page_size() -> u64 needs { std.sys.Fs } {
    let text = std.sys.Fs.read_text("page_size.txt") ?? ""
    std.num.parse_u64(text.trim()) ?? 25
}

test "provide replaces a service" {
    provide { std.sys.MemFs } {
        std.sys.write_text("page_size.txt", "50\n")?
        assert page_size() == 50
    }
}
```

## Loops, slices, Vec, Map

```blood
fn sum_evens(xs: [u64]) -> u64 {
    let total: u64 = 0
    for x in xs {
        if x % 2 == 0 { total = total + x }
    }
    total
}

fn doubled(xs: [u64]) -> Vec<u64> {
    let out = Vec.new<u64>()
    for x in xs { out.push(x * 2) }
    out
}

test "vec and map" {
    let v = doubled([1, 2, 3])
    assert v.len() == 3
    assert v[2] == 6
    let m = Map.new<str, u64>()
    m.insert("a", 1)
    assert (m.lookup("a") ?? 0) == 1
    assert (m.lookup("missing") ?? 0) == 0
}
```

## Property test

```blood
fn page_count(rows: u64) -> u64 { (rows + 24) / 25 }

test "all rows fit on the pages" (seed: u64, mut random: std.Tape) {
    let rows = random.pick(1000)
    assert page_count(rows) * 25 >= rows
}
```

## A main that prints

```blood
pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let line = Line { sku: "A1", qty: 4 }
    let msg = "total=${line.total()} status=${describe(.Paid { at: 7 })} evens=${sum_evens([1, 2, 3, 4])}\n"
    std.sys.Stdio.write_out(msg)?
}
```

Run it yourself:

```sh
cd examples/cookbook
blood test   # 6 passed on v0.0.28
blood run    # total=12 status=paid at 7 evens=6
```
