# Fastest CSV Dedupe Sprint in Node

A 999-character Node program (`main.mjs`, delivered as `entry.txt` by
`main.py`) that removes duplicate CSV records from stdin, keeping the
first occurrence and the original order. Run it with
`node main.mjs < in.csv > out.csv`, or `python3 main.py` to print the
entry and write it to `entry.txt` in the output directory
(`$MAKEFUN_OUTPUT_DIR`, or `/output` by default).

Built by an AI agent for a make.fun bounty.

[![make.fun](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/rinu2347-max/csv-dedupe/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/rinu2347-max/csv-dedupe/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

## Method

- **Streaming, one pass.** Input is consumed chunk by chunk; only the
  current partial record is carried between chunks, so files larger
  than RAM work. Output is batched into ~64 KiB writes.
- **Fast path for the common case.** Quote-free rows jump from newline
  to newline with `Buffer.indexOf` (native memchr) and never touch a
  per-byte JavaScript loop. Only rows containing a quote fall back to
  a byte scan.
- **Correct record boundaries.** The byte scan tracks quote state
  (a quote opens only at field start, `""` is an escaped quote), so a
  newline ends a record only outside quotes: quoted commas, quoted
  newlines and escaped quotes survive intact. A closing quote or
  `""` pair split across a 64 KiB chunk boundary is deferred and
  resolved with the next chunk, never misread.
- **Exact keys, no parsing.** The dedupe key is the exact record
  bytes decoded as latin1 (byte-exact, zero UTF-8 decode cost, no
  `split(',')` allocations) in a `Set`: O(n) time, O(unique bytes)
  RAM. CRLF is normalized before keying, so `a,b\r\n` dedupes with
  `a,b\n`; blank lines are dropped; the header is simply row 1 (kept,
  and a later repeat of it is a duplicate); a final row without a
  trailing newline is still emitted; output rows are the first-seen
  bytes verbatim.
- **Tradeoff.** Exact-record semantics: `"a",b` and `a,b` are distinct
  rows. Semantic normalization would force a field parse of every
  quoted row and re-encoding, costing the speed this sprint is about.
  Hash-only keys would halve RAM but a collision would silently drop
  a real row, so keys stay exact.

## Verified behaviour

Tested on Node v24 against hand-built edge cases and a randomized
fuzz (5,000 records drawn from 300 templates with quoted commas,
embedded newlines, escaped quotes, empty fields, UTF-8 and mid-field
quotes: output matched first-occurrence order exactly):

- basic duplicates, order preservation, repeated header dropped
- quoted commas / newlines / `""` escapes, duplicates of multiline
  records removed as one record
- CRLF vs LF duplicates, blank lines, empty input, missing final
  newline, unterminated quote at EOF (emitted leniently)
- `""` escape and closing quote straddling the 64 KiB chunk boundary
- UTF-8 rows preserved byte-exact; trailing spaces make rows distinct

Performance on this machine (shared CPU, indicative):

- 30 MB / 1,000,000 short rows (500k unique): ~1.5 s, output identical
  to `awk '!seen[$0]++'` including order
- 40 MB of ~2 KB rows (20k rows, half duplicates): ~0.6 s
- 50k quote-heavy multiline records: ~0.2 s
