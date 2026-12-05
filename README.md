# Subtle for Makoto

The Kamotsu `subtle` package implements byte choices, equality and conditional selection for the authentication-tag checks used by Iroha. It compares a public number of bytes and accumulates the XOR differences across the whole range. The scalar equality and selection expressions use bitwise arithmetic. No byte value selects an array index or an early return. Timing behavior of optimized machine code depends on its compiler and target. No platform side-channel certification has been performed.

Declare the package in a sibling Makoto project.

```toml
[dependencies]
subtle = { path = "../subtle" }
```

`subtle::byte_equal` and `subtle::equal` return a `Choice`. `equal_range` takes two byte slices, a public start offset for each, and the number of bytes to check. An out-of-bounds range returns a false choice. A zero-length range is valid at the end of either slice. `from_byte` accepts exactly 0 and 1. `select_byte(a, b, choice)` returns the first operand for zero and the second for one. Call `reveal` at the point where the Boolean result may be observed.

## Verification

Both the interpreter and checked native backend match Rust subtle 2.6.1 on all 65,536 byte pairs, 896 single-bit tag changes across seven lengths, and 216 public extent boundary combinations. Each of the 66,648 records checks scalar equality, selection, range equality and full-slice equality. The corpus includes invalid starts and lengths.

```sh
kamotsu test --native
python3 conformance/compare.py --kamotsu "$(command -v kamotsu)"
```

Licensed under the [Apache License 2.0](LICENSE).
