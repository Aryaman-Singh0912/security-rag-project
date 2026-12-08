import time                                            # lets us pause between Gemini calls
from app.pipeline import build_report                  # the one function that does the whole review
from safe_snippets import SAFE_SNIPPETS                # the safe examples from the file you just made

false_alarms = 0                                       # a counter that starts at zero

for snippet in SAFE_SNIPPETS:                          # take the safe examples one at a time
    report = build_report(snippet["code"])             # run the full pipeline on this snippet's code
    found = report["findings"]                         # pull out the list of findings from the report

    if len(found) == 0:                                # no findings means the tool stayed quiet, which is correct
        print("PASS", snippet["name"])
    else:                                              # any finding on safe code is a false alarm
        false_alarms += 1                              # add 1 to the counter
        print("FALSE ALARM", snippet["name"])
        for f in found:                                # show what the tool wrongly reported
            print("   ", f["card_id"], "line", f["line_number"], f["line_text"])

    time.sleep(4)                                      # wait 4 seconds so we don't hit Gemini's rate limit

print(false_alarms, "false alarms out of", len(SAFE_SNIPPETS))   # final score