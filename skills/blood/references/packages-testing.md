# Packages, testing, concurrency (v0.0.27)

Sources: upstream `docs/guide/packages.md`, `testing.md`, `concurrency.md`.

## Packages

One `package.blood` per package; `workspace.blood` groups members.
Only `name` is required in the manifest.

```blood
Package {
    name: "app"
    entry: "app.main" // `blood run` starts this
    deps: [
        Dep { name: "regex", source: .Blood }
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net] }
    ]
    test_deps: [Dep { name: "verify", source: .Blood }]
}
```

- Sources: `.Blood` (Blood's own packages at your compiler's tag),
  `.Path { path: "../shared" }`, `.Git { url, tag | branch | rev, path? }`.
  `package.lock` pins contents.
- Capabilities: `caps` limits host access (`.Fs .Net .Process .Env .Stdio
  .Tty .Clock .Random .Db .Scheduler`, or `[]` for none). Transitive deps
  need a `Grant`. `blood pkg add http` prints the lines you need, then
  `blood pkg lock`.
- Publishing: no central registry. `blood new mylib --lib`, push to Git,
  tag it; others add `github:owner/mylib@v0.1.0`.
- Pin the compiler: `toolchain: "0.0.27"` in `workspace.blood` or a
  standalone `package.blood`; `blood toolchain use|install|list`.
  `BLOOD_TOOLCHAIN=X.Y.Z` overrides the pin.

```sh
blood new hello && cd hello
blood check && blood test && blood run
blood pkg add csv
blood pkg add github:owner/repo@v1.0.0
```

## Testing

```blood
test "greets" { assert greet("blood") == "hello, blood" }
test "rt" (seed: u64) { provide { std.sys.MemFs } { assert round_trip()? == "hi" } }
```

- Tests live in sibling `foo_tests.blood` files or inline `test` blocks;
  they allow `provide` and `?`.
- Property tests: `(seed: u64, mut random: std.Tape)` with
  `random.pick(1000)`; failures shrink, `--replay TOKEN` reproduces.
- Fakes: `provide { std.sys.MemFs }`, `std.sys.Clock.Fixed`,
  `Clock.Test`/`Env.Test`/`Stdio.Capture` with control handles,
  `std.r#test.TempDir`.
- `blood test` flags: `-k TEXT`, `--list`, `--tag`, `--seeds`, `--fuzz`,
  `--engine vm|native`, `--release`, `--trace`, `--failed`. No matching
  test exits 2. `dbg(expr)` prints to stderr in tests/dev builds.
- `pkg/verify` adds property/model checking: `blood pkg add verify --test`.

## Concurrency

Task code `needs { std.tasks.Tasks }`; provide `std.tasks.PoolTasks` at
the root (`main` omits `Tasks` from `needs`). Deterministic tests use
`std.tasks.Tasks.Deterministic` with `blood test --engine vm`.

- `scope { ... }` joins on exit; `scope(max_concurrency = N)` bounds it.
- `fork { expr }` returns a linear `Task<T, E>`; `Task.join(move t)`,
  `Task.cancel(move t)`.
- `all { a(), b() }` cancels siblings on failure; `race` takes the first
  result; `race_ok` the first success; `with_timeout(d) { ... }` fails
  `std.tasks.Timeout`.
- Parallel CPU: `par_map(items, f)` (order preserved), `par_for`,
  `par_map_dynamic` (work-stealing). Workers reach only `shareable`
  services/state (`Mutex`, `Atomic`).
- `std.sync.Channel<T>` is a linear MPMC FIFO; close inputs before
  joining. `std.sync.Mutex<T>` via `m.with { mut v => ... }`;
  `Shared<T>` is linear atomic-RC (`new`/`share`/`release`).
