# podcount: a first Rust tool (backlog B41)

Lab: none needed; works on any `kubectl` output. Free on the M1.
Status: not run. The Rust toolchain on this laptop is broken (`Missing manifest in toolchain`), so `cargo test` and `cargo fmt` did not run here.

## Scenario

Rust is required in 4 of 24 ads (`docs/research/ads.md`), mostly AI infrastructure and trading firms. Write the same small tool you already have in Python (`tools/python/podhealth.py`) and Go (`coding/go` `NotReady`) in Rust, tests first, to learn ownership, `Option`, iterators and the test layout.

## Solution

```bash
cd tools/rust/podcount
cargo test                                   # 5 unit tests in src/lib.rs
kubectl get pods -A --no-headers | cargo run -q
echo $?                                      # 1 when any pod is not ready, so scripts can use it
```

## Explanation

| Rust idea | Where |
| --- | --- |
| `Option` and `?` for parsing without panics | `parse_line` returns `None` on any bad field |
| `split_once`, `split_whitespace`, iterator adaptors | Parsing the kubectl columns |
| `BTreeMap` | Sorted output without a separate sort |
| Ownership: `&str` in, `String` stored | Parsed fields outlive the input line |
| `#[cfg(test)] mod tests` | Unit tests live beside the code |
| Library crate plus a thin binary | Logic tested in `lib.rs`; `main.rs` only reads stdin and prints |

| | Python | Go | Rust |
| --- | --- | --- | --- |
| Lines for this tool | about 40 | about 20 (`NotReady`) | about 60 plus tests |
| Errors | Exceptions | Returned `error` values | `Option` and `Result`, checked by the compiler |
| Binary | Needs Python | One static binary | One static binary |
| Where infra teams use it | Glue, automation | Kubernetes tooling and controllers | Performance-sensitive agents, proxies, CLIs |

## Break it and redo

1. Accept `-o json` input instead, using `serde_json` (your first dependency).
2. Add a `--namespace` flag with `std::env::args`, then with `clap`.
3. Return `Result<Pod, ParseError>` with a reason instead of `Option` and print the reason for skipped lines.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Small, tested CLIs with a clear exit code are how fleet checks get wired into pipelines and SSM runs, whatever the language.

## Sources

- The Rust Programming Language book (chapters on error handling and testing), Rust standard library docs (`str`, `collections::BTreeMap`): not opened this cycle, not checked.
