#!/usr/bin/env python3
"""seal.py - did the AI receive the whole prompt?

    python3 seal.py wrap  work-order.txt > sealed.txt     put a first and a last line around a text
    python3 seal.py check received.txt                    look at what arrived
    python3 seal.py diff  work-order.txt received.txt     compare what you sent with what arrived

Exit code: 0 complete, 1 not complete or changed, 2 wrong use. Python 3.9 or newer, no other packages."""
import argparse
import hashlib
import re
import sys

NEWLINE = b"\n"
BEGIN = re.compile(r"^BEGIN-TEXT ([0-9a-f]{8}) bytes=(\d+) lines=(\d+) sha256=([0-9a-f]{64})$", re.M)
RULE = ("RULE FOR THE READER: the last line of this text must be END-TEXT {id}. If you cannot see that line, "
        "do not start. Say: the text is cut off.")


def body_bytes(text):
    """The text as bytes, with one form of line ending, so that Windows and Mac copies compare equal."""
    return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def wrap(text):
    data = body_bytes(text if text.endswith("\n") else text + "\n")
    digest = hashlib.sha256(data).hexdigest()
    mark = digest[:8]
    head = f"BEGIN-TEXT {mark} bytes={len(data)} lines={data.count(NEWLINE)} sha256={digest}\n{RULE.format(id=mark)}\n"
    return head + data.decode("utf-8") + f"END-TEXT {mark}\n"


def check(received):
    """(verdict, explanation). The verdicts: COMPLETE, CUT OFF, CHANGED, TWICE, NO SEAL."""
    text = body_bytes(received).decode("utf-8")
    heads = list(BEGIN.finditer(text))
    if not heads:
        return "NO SEAL", "there is no BEGIN-TEXT line, so nothing can be said about this text"
    if len({h.group(1) for h in heads}) > 1 or len(heads) > 1:
        return "TWICE", f"{len(heads)} sealed texts in one message; send one"
    mark, size, lines, digest = heads[0].group(1), int(heads[0].group(2)), int(heads[0].group(3)), heads[0].group(4)
    rest = text[heads[0].end() + 1:]
    rest = rest[rest.find("\n") + 1:]                       # the rule for the reader is not part of the text
    end = re.search(rf"^END-TEXT {mark}$", rest, re.M)
    if not end:
        got = len(rest.encode("utf-8"))
        last = rest.rstrip("\n").split("\n")[-1][-60:]
        return "CUT OFF", (f"{got:,} of {size:,} bytes arrived ({100 * got / max(size, 1):.0f} %), "
                           f"{max(size - got, 0):,} are missing. It ends with: ...{last!r}")
    body = rest[:end.start()].encode("utf-8")
    if hashlib.sha256(body).hexdigest() == digest:
        return "COMPLETE", f"{size:,} bytes, {lines:,} lines, the same text"
    if len(body) < size:
        return "CHANGED", f"the last line is there, but {size - len(body):,} bytes are missing from the middle"
    return "CHANGED", f"the last line is there, but the text is another one ({len(body):,} bytes instead of {size:,})"


def diff(sent, received):
    """The first place where two texts part, in words."""
    a, b = body_bytes(sent), body_bytes(received)
    if a == b:
        return "SAME", f"{len(a):,} bytes, equal"
    if a.startswith(b):
        return "CUT OFF", f"what arrived is exactly the first {len(b):,} of {len(a):,} bytes; {len(a) - len(b):,} are missing"
    at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    line = a[:at].count(b"\n") + 1
    show = lambda t: t[max(0, at - 20):at + 20].decode("utf-8", "replace")
    return "CHANGED", f"the texts part in line {line}: sent {show(a)!r}, arrived {show(b)!r}"


def read(name):
    if name == "-":
        return sys.stdin.read()
    with open(name, encoding="utf-8", newline="") as handle:
        return handle.read()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Did the AI receive the whole prompt?")
    sub = parser.add_subparsers(dest="what", required=True)
    for name, files in (("wrap", ["file"]), ("check", ["file"]), ("diff", ["sent", "received"])):
        part = sub.add_parser(name)
        for file in files:
            part.add_argument(file)
    a = parser.parse_args(argv)
    if a.what == "wrap":
        sys.stdout.write(wrap(read(a.file)))
        return 0
    verdict, why = check(read(a.file)) if a.what == "check" else diff(read(a.sent), read(a.received))
    print(f"{verdict}: {why}")
    return 0 if verdict in ("COMPLETE", "SAME") else 1


if __name__ == "__main__":
    sys.exit(main())
