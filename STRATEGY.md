# Strategy — Draw the Cutest Puppy v3

## Best version so far (live-verified 2026-12-07 00:41 WIB)
- v1 `01a2480d-009e-7128-8f2e-2a2632e77c69`: R1 #961, 0.469891 — BEST.
- v2 `01a24b55-a595-74f0-8308-079814fa8166`: R2 #758, 0.391540 — worse
  score, so v2 (cream-caramel napping puppy in a meadow) is NOT the
  foundation. v3 evolves from v1.

## How the judge decides
An AI judge compares images pairwise and picks the cuter one at first
glance, weighing (1) cuteness at first glance, (2) craft — composition,
colour and detail, (3) originality, (4) fit to the theme. No ties: every
pair gets a verdict and a margin. The whole game is the first 300 ms.

## What v3 keeps from v1 (~90%)
Golden-tan puppy sitting front-on, huge glossy eyes, floppy ears, tiny
nose, blush cheeks, dusty-red collar with golden heart tag, warm cream
background with sun glow and faint pink hearts, dusty-rose rug, curled
tail with cream tip, tiny paws. Same palette, same composition, same
pure-stdlib procedural renderer (2x supersample, hand-written PNG).

## Micro-patches in v3 (the only changes)
- Eyes r 37 -> 42, highlights bigger, extra lower catchlight, 4 lashes
  instead of 3: the strongest "aww" trigger, now stronger.
- Head r 165 -> 172: rounder baby-face proportion.
- Tiny pink tongue peeking out under the mouth: new cute detail.
- Blush alpha 0.50 -> 0.60, r 24 -> 27.
- Ears slightly longer (ry 128 -> 134).

## Engineering
- Pure Python stdlib (`zlib`, `struct`, `math`, `os`): the sandbox
  grader has no third-party packages, so the PNG encoder is written
  by hand. No network, no files read, no randomness.
- Fully deterministic: two runs produce byte-identical output
  (sha256 e6848b9e5f3807fc89cef7ddae2283eb639e7f5e2caf5f87d06659231bec40ce).
- Output: one PNG, 44,734 bytes, 768x768 — inside the gate
  (<= 1 MiB, <= 1024x1024).
