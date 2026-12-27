"""Four things that happen to a prompt on its way to an AI. Run: python3 demo.py"""
import seal

order = open("work-order.txt", encoding="utf-8").read()
sealed = seal.wrap(order)

limit = order.index("\nWHAT YOU MUST NOT DO")             # an unlucky limit: the cut falls between two paragraphs
print(f"WHAT THE AI SEES WHEN A BOX CUTS THE TEXT AFTER {limit} CHARACTERS, WITHOUT A SEAL")
print("-" * 78)
print(order[:limit], end="")
print("-" * 78)
print("It still reads like a full order. The part 'what you must not do' never arrived.\n")

ways = [
    ("the whole text", sealed),
    ("cut off by a limit", sealed[:560]),
    ("pasted twice", sealed + sealed),
    ("quotes made curly by an editor", sealed.replace('"', "\u201c")),
    ("one line lost in the middle", sealed.replace("8. Do not change the database.\n", "")),
    ("Windows line endings", sealed.replace("\n", "\r\n")),
]
for name, text in ways:
    verdict, why = seal.check(text)
    print(f"{name:32} {verdict:9} {why}")
