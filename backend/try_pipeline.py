from app.pipeline import retrieve_cards, format_cards    # "from <where> import <what>": the two functions we wrote

code = "user_id = request.args.get('id')\ncursor.execute('SELECT * FROM users WHERE id = ' + user_id)"   # a vulnerable snippet (SQL injection)

docs = retrieve_cards(code)                              # find the 3 closest cards
print(format_cards(docs))                                # show the exact text block Gemini will read later