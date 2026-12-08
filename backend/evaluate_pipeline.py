import time                                                     # lets us pause between Gemini calls
from app.pipeline import build_report                           # the full pipeline, with all verification layers
from test_snippets import SNIPPETS                              # the vulnerable examples, now with "lines"

card_hits = 0                                                   # how many snippets got the right card
line_hits = 0                                                   # how many snippets got the right line
extra_cards = 0                                                 # how many snippets had unexpected cards reported

for snippet in SNIPPETS:                                        # one snippet at a time
    report = build_report(snippet["code"])                      # run the full pipeline on the code
    found = report["findings"]                                  # the list of finding dictionaries

    ids = [f["card_id"] for f in found]                         # just the card ids Gemini reported
    lines = [f["line_number"] for f in found                    # line numbers of findings...
             if f["card_id"] == snippet["expected"]]            # ...but only those for the expected card
    extras = [i for i in ids if i != snippet["expected"]]       # any card id that is NOT the expected one

    card_ok = snippet["expected"] in ids                        # True if the expected card was found
    line_ok = len(lines) > 0 and all(n in snippet["lines"] for n in lines)   # found, and every line is an allowed one

    if card_ok:                                                 # only add to the score when it is True
        card_hits += 1
    if line_ok:
        line_hits += 1
    if len(extras) > 0:
        extra_cards += 1

    print(snippet["expected"], "| card:", card_ok, "| line:", line_ok, "| lines found:", lines, "| extras:", extras)

    time.sleep(4)                                               # pause so we don't hit Gemini's rate limit

print("Right card:", card_hits, "/", len(SNIPPETS))             # final scores
print("Right line:", line_hits, "/", len(SNIPPETS))
print("Snippets with extra cards:", extra_cards)