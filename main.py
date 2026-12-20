#!/usr/bin/env python3
"""One Packet, One Genius Upgrade entry.

Design reasoning: whisking one egg yolk into hot broth off the heat
creates an emulsion that changes the texture of the whole bowl, not
just a topping. The silky, golden sauce coating every strand reads
immediately as restaurant technique, while the ingredient is one
cheap, universal item and the action is a single step any home cook
can repeat. The phrase "off the heat" is the chef signal: it keeps
the yolk as a glossy emulsion instead of scrambled curds. Rich,
savory, and gloss hit three sensory channels -- taste, depth, and
the visual sheen a food writer would notice first -- without adding
a shopping list or a second cooking process.

Measured validation (first run, two separate output directories):
the sentence is 161 characters and 161 UTF-8 bytes, both outputs
were byte-identical, and neither file ended with a newline. That
leaves 19 characters of headroom under the 180-character gate, so
the sentence stays complete without crowding the limit.
"""

import os
import sys

SENTENCE = (
    "Whisk one egg yolk into the hot broth off the heat and toss "
    "the noodles until the silky, golden sauce coats every strand "
    "in rich, savory, restaurant-grade gloss."
)


def validate(sentence: str) -> None:
    """Raise ValueError unless the sentence satisfies every gate rule."""
    if not 1 <= len(sentence) <= 180:
        raise ValueError(f"length {len(sentence)} outside 1..180")
    if not sentence.isascii():
        raise ValueError("sentence must be ASCII")
    if "\n" in sentence or "\r" in sentence:
        raise ValueError("sentence must not contain a newline")
    if sentence != sentence.strip():
        raise ValueError("sentence must not have surrounding whitespace")
    if not sentence.endswith("."):
        raise ValueError("sentence must end with a period")
    if sentence.count(".") != 1:
        raise ValueError("sentence must be exactly one sentence")
    if any(mark in sentence for mark in "!?;"):
        raise ValueError("sentence must not contain extra end marks")


def output_dir(argv: list[str]) -> str:
    """Resolve output directory: argv[1], else env, else /output."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    return "/output"


def main(argv: list[str]) -> int:
    try:
        validate(SENTENCE)
    except ValueError as exc:
        print(f"validation failed: {exc}", file=sys.stderr)
        return 1

    target_dir = output_dir(argv)
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, "entry.txt")

    # Write UTF-8 with no trailing newline, exactly the sentence.
    with open(target_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(SENTENCE)

    # Read-back self-check: bytes on disk must match exactly.
    with open(target_path, "rb") as handle:
        written = handle.read()
    expected = SENTENCE.encode("utf-8")
    if written != expected:
        print("read-back mismatch: entry.txt differs from sentence",
              file=sys.stderr)
        return 1
    if written.endswith(b"\n"):
        print("read-back mismatch: trailing newline present",
              file=sys.stderr)
        return 1
    # Stronger read-back guard: re-validate the decoded file content
    # itself, not only the in-memory constant, so a truncated or
    # re-encoded write can never pass silently.
    try:
        decoded = written.decode("utf-8")
        validate(decoded)
    except (UnicodeDecodeError, ValueError) as exc:
        print(f"read-back validation failed: {exc}", file=sys.stderr)
        return 1
    if len(decoded) != len(written):
        print("read-back mismatch: byte/character length differs",
              file=sys.stderr)
        return 1

    print(f"wrote {len(SENTENCE)} characters to {target_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
