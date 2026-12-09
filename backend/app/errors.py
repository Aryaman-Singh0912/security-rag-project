# One custom error type for every problem we want to show the user in plain
# words. Anywhere in the code we can write `raise ReviewError("message", 413)`,
# and main.py turns it into a clean JSON response with that status code.
# Anything that is NOT a ReviewError is an unexpected bug, and we don't want
# to leak its details to visitors.
class ReviewError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code