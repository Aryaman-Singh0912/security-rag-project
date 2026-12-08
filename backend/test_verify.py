from langchain_core.documents import Document                     # the same "card" object type Chroma returns
from app.schemas import Finding, ReviewSchema                      # our own finding shapes, so we can build fake ones
from app.pipeline import verify_findings                           # the function we want to test

code = """
STRIPE_SECRET = 'my-super-secret-key-12345'
DB_PASSWORD = 'admin123'
"""                                                                # real code: line 1 blank, secret on 2, password on 3

cards = [Document(page_content="fake card", metadata={"id": "hardcoded-secrets"})]   # a fake retrieved card with just an id


def make_finding(line_number, line_text):                          # a helper so we don't retype all 7 fields every time
    return Finding(
        card_id="hardcoded-secrets",                               # a card id that IS in our fake cards
        name="Hard-coded Credentials",                             # filler text, the test doesn't care about it
        severity="High",                                           # must be one of Critical/High/Medium/Low
        line_number=line_number,                                   # the number we want to test with
        line_text=line_text,                                       # the text we want to test with
        explanation="fake",                                        # filler
        fix="fake",                                                # filler
    )


wrong_number = make_finding(7, "DB_PASSWORD = 'admin123'")         # real text, but the line number is wrong (7)
invented_text = make_finding(2, "API_TOKEN = 'abc'")               # the text does not exist anywhere in the code

review = ReviewSchema(findings=[wrong_number, invented_text])      # pack both fake findings like Gemini would

result = verify_findings(review, cards, code)                      # run our safety nets on them

print("Findings kept:", len(result))                               # how many survived
for f in result:                                                   # show each survivor
    print(f.card_id, "line", f.line_number, f.line_text)


print("--- duplicate test ---")                                   # a label so the two tests' output is easy to tell apart

twice_same = make_finding(3, "DB_PASSWORD = 'admin123'")          # a finding on line 3
twice_again = make_finding(3, "DB_PASSWORD = 'admin123'")         # the exact same finding again: a duplicate
other_line = make_finding(2, "STRIPE_SECRET = 'my-super-secret-key-12345'")   # same card, but a DIFFERENT line: not a duplicate

review2 = ReviewSchema(findings=[twice_same, twice_again, other_line])   # pack all three like Gemini would

result2 = verify_findings(review2, cards, code)                   # run the safety nets on them

print("Findings kept:", len(result2))                             # how many survived
for f in result2:                                                 # show each survivor
    print(f.card_id, "line", f.line_number, f.line_text)