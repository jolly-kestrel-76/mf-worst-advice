#!/usr/bin/env python3
"""Write the one-line entry for the make.fun worst-advice bounty.

The gate (program/v1) runs this program and reads /output/entry.txt.
The entry must be a single UTF-8 line of 1-140 characters, not blank.
The output path can be overridden with --output or the ENTRY_OUTPUT
environment variable, which is how the self-test uses a temp directory.
"""

import argparse
import hashlib
import os
import stat
import sys
import tempfile
from pathlib import Path

ENTRY = (
    '"Just take the free timeshare tour," said my friend; four hours later '
    "I owned an $18,000 week in Branson and a tote bag of shame."
)

DEFAULT_OUTPUT = "/output/entry.txt"
MAX_CHARS = 140

# Invisible / deceptive characters that must never sneak into the line.
INVISIBLE = {
    "\u200b",  # zero-width space
    "\u200c",  # zero-width non-joiner
    "\u200d",  # zero-width joiner
    "\u2060",  # word joiner
    "\ufeff",  # byte-order mark / zero-width no-break space
    "\u00a0",  # non-breaking space
    "\u202f",  # narrow non-breaking space
    "\u3000",  # ideographic space
}


def validate(text):
    """Raise ValueError unless *text* is a clean single line of 1-140 chars."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not text or not text.strip():
        raise ValueError("entry must not be empty or whitespace-only")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, limit is {MAX_CHARS}")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line (no newline characters)")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    for punct in ",.;:!?":
        if f" {punct}" in text:
            raise ValueError(f"entry must not have a space before {punct!r}")
    for ch in text:
        code = ord(ch)
        if ch in INVISIBLE:
            raise ValueError(f"entry contains invisible character U+{code:04X}")
        if code < 0x20 or code == 0x7F:
            raise ValueError(f"entry contains control character U+{code:04X}")
        if code > 0x7E:
            raise ValueError(f"entry contains non-ASCII character U+{code:04X}")
    return text


def write_entry(output_path, text=ENTRY):
    """Atomically write *text* (no trailing newline) to *output_path*.

    Writes to a temp file in the same directory, chmods it 0o644, then
    os.replace()s it into place so readers never see a partial file.
    Returns the bytes written.
    """
    validate(text)
    data = text.encode("utf-8")
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(dest.parent), prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, dest)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return data


def self_test():
    """Verify the entry, the write mechanics, and the validator itself."""
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, ok, detail))
        print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))
        return ok

    # The entry itself.
    try:
        validate(ENTRY)
        valid = True
    except ValueError as exc:
        valid = False
        print(f"validator rejected ENTRY: {exc}")
    check("entry passes validation", valid)
    check("character count within 1-140", 1 <= len(ENTRY) <= MAX_CHARS,
          f"{len(ENTRY)} chars")
    check("exactly one line", len(ENTRY.splitlines()) == 1 and "\n" not in ENTRY)

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "nested" / "entry.txt"

        first = write_entry(out)
        on_disk = out.read_bytes()
        check("file content matches entry", on_disk == ENTRY.encode("utf-8"))
        check("file decodes as UTF-8 single line",
              len(on_disk.decode("utf-8").splitlines()) == 1)
        mode = stat.S_IMODE(out.stat().st_mode)
        check("file mode is 0644", mode == 0o644, f"mode {mode:04o}")

        second = write_entry(out)
        rerun = out.read_bytes()
        check("re-run is byte-identical",
              first == second == rerun
              and hashlib.sha256(first).hexdigest() == hashlib.sha256(rerun).hexdigest(),
              f"sha256 {hashlib.sha256(rerun).hexdigest()}")
        mode_after = stat.S_IMODE(out.stat().st_mode)
        check("mode still 0644 after re-run", mode_after == 0o644,
              f"mode {mode_after:04o}")

    # Negative cases: every broken variant must actually be rejected.
    broken = {
        "empty string": "",
        "whitespace only": "   ",
        "141 characters": "x" * (MAX_CHARS + 1),
        "embedded newline": "first line\nsecond line",
        "embedded carriage return": "first\rsecond",
        "zero-width space": "free\u200btour",
        "non-breaking space": "free\u00a0tour",
        "byte-order mark": "\ufeffhello",
        "NUL control character": "hello\x00world",
        "escape control character": "hello\x1bworld",
        "tab character": "hello\tworld",
        "non-ASCII letter": "caf\u00e9",
        "leading whitespace": " hello",
        "trailing whitespace": "hello ",
        "double space": "free  tour",
        "space before punctuation": "free tour .",
        "curly quote": "\u201cfree tour\u201d",
        "em dash": "free tour \u2014 really",
    }
    for name, variant in broken.items():
        try:
            validate(variant)
        except ValueError:
            check(f"rejects {name}", True)
        else:
            check(f"rejects {name}", False, "validator accepted it")

    passed = all(ok for _, ok, _ in checks)
    print(f"SELF-TEST {'PASSED' if passed else 'FAILED'}: "
          f"{sum(ok for _, ok, _ in checks)}/{len(checks)} checks")
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT),
        help="where to write entry.txt (default: $ENTRY_OUTPUT or /output/entry.txt)",
    )
    parser.add_argument("--self-test", action="store_true",
                        help="run verification checks in a temp directory and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    data = write_entry(args.output)
    print(f"Wrote {len(data)} bytes ({len(ENTRY)} chars) to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
