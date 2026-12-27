# prompt-delivery-check

Did the AI receive your whole prompt? A first line, a last line and a small check that finds out.

## The problem

You paste a long order into a chat box, a terminal or a tool. Somewhere on the way it is cut. No error comes, because half an order still reads like an order. The AI starts to work, and the part that never arrived is often the last one: what it must **not** do.

It happened to me. I sent an order of 33,785 bytes, and 30,114 bytes arrived. The AI saw that the text broke off, filled the gap by itself from an older order, wrote that into its record, and worked on. The missing end reached it only later.

## See it happen

```
python3 demo.py
```

```
WHAT THE AI SEES WHEN A BOX CUTS THE TEXT AFTER 403 CHARACTERS, WITHOUT A SEAL
------------------------------------------------------------------------------
WORK ORDER: add a CSV export to the report page

1. Add a button "Export as CSV" under the table.
2. The file has the same columns as the table, in the same order.
3. Dates are written as year-month-day.
4. Text that holds a comma or a quote is put in quotes.
5. An empty table gives a file with the header line only.
6. Write a test for each of the points 2 to 5.
7. Run all tests and show the output.
------------------------------------------------------------------------------
It still reads like a full order. The part 'what you must not do' never arrived.

the whole text                   COMPLETE  631 bytes, 15 lines, the same text
cut off by a limit               CUT OFF   305 of 631 bytes arrived (48 %), 326 are missing. It ends with: ...'5. An empty table gives a file with the heade'
pasted twice                     TWICE     2 sealed texts in one message; send one
quotes made curly by an editor   CHANGED   the last line is there, but the text is another one (635 bytes instead of 631)
one line lost in the middle      CHANGED   the last line is there, but 31 bytes are missing from the middle
Windows line endings             COMPLETE  631 bytes, 15 lines, the same text
```

## Use it

```
python3 seal.py wrap  my-prompt.txt > sealed.txt     # paste sealed.txt instead of my-prompt.txt
python3 seal.py check received.txt                   # on the other side, where a file arrived
python3 seal.py diff  my-prompt.txt received.txt     # where do the two part?
```

The sealed text begins like this:

```
BEGIN-TEXT 2519e87e bytes=631 lines=15 sha256=2519e87e1d506aa8263553c7f2bcc48f562fba1ccb4c4eb178067fe678359f64
RULE FOR THE READER: the last line of this text must be END-TEXT 2519e87e. If you cannot see that line, do not start. Say: the text is cut off.
```

The second line is for the AI. It can see whether the last line is there, also in a chat where no program can run. An agent that can run a program can do more: it checks the size and the SHA-256.

Put this into the rule file of your agent (`CLAUDE.md`, `AGENTS.md`):

```
When a message begins with BEGIN-TEXT, look for the END-TEXT line with the same mark before you do anything else.
If it is missing, do not start. Say how the text ends, and ask for it again.
```

## Files

| File | What it is |
|---|---|
| `seal.py` | The tool: wrap, check, diff |
| `demo.py`, `work-order.txt` | Six things that happen to a prompt on its way |
| `test_seal.py` | Tests. One of them cuts a sealed text at every single character |

Python 3.9 or newer, no other packages. Tests: `python3 -m unittest`

## Limits

- A model that only reads can miss a missing line. The rule makes it much more likely that it looks; the program makes it certain.
- The seal shows that the text arrived. It does not show that the AI follows it.
- It protects against accidents and not against somebody who changes your text on purpose: he can seal it again.

## Who wrote it

Thomas Lee, United Kingdom, with the help of AI tools. I build software with AI coding agents and write down what goes wrong on the way. Videos: YouTube, [@tomforce](https://www.youtube.com/@tomforce). More small tools from the same work: [github.com/tforcepower](https://github.com/tforcepower?tab=repositories).

MIT licence.
