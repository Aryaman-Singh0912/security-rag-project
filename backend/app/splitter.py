import ast

from app.config import MAX_CHUNK_LINES


# Cuts a file into pieces ("chunks") that can be reviewed one at a time.
#
# Why: the card search works best on a small, focused piece of code. On a
# whole 300-line file it sees a blurry mix and may pick the wrong cards.
#
# Each chunk remembers start_line (its first line in the ORIGINAL file), so
# service.py can convert line numbers back to whole-file numbers later.
# Every line of the file ends up in exactly one chunk: no gaps, no overlaps.
#
# Short files (MAX_CHUNK_LINES or fewer) are returned as one chunk with the
# original text untouched.
def split_code(code):
    lines = code.splitlines()
    total = len(lines)

    if total <= MAX_CHUNK_LINES:
        return [{"start_line": 1, "end_line": total, "text": code}]

    # Python code: ask `ast` where each function/class starts and ends.
    # Anything else (JavaScript, or Python with a syntax error) makes ast.parse
    # raise an error, and then we fall back to cutting at blank lines.
    try:
        units = python_units(code, total)
    except (SyntaxError, ValueError, RecursionError):
        units = blank_line_units(lines)

    chunks = []
    for start, end in pack_units(units, MAX_CHUNK_LINES):
        chunks.append({
            "start_line": start,
            "end_line": end,
            "text": "\n".join(lines[start - 1:end]),
        })
    return chunks


# Turns Python code into "units": (first_line, last_line) pairs that together
# cover the whole file.
#
# Each top-level function or class is one unit. Consecutive loose statements
# (imports, constants, setup code) are merged into one unit. A unit stretches
# back to just after the previous unit, so blank lines, comments and
# decorators (like @app.route) stay attached to the function that follows
# them. The last unit stretches to the end of the file.
def python_units(code, total):
    tree = ast.parse(code)

    blocks = []  # each entry: [last_line, is_function_or_class]
    for node in tree.body:
        is_definition = isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        )
        if blocks and not is_definition and not blocks[-1][1]:
            blocks[-1][0] = node.end_lineno
        else:
            blocks.append([node.end_lineno, is_definition])

    if not blocks:
        return [(1, total)]

    units = []
    previous_end = 0
    for end, _ in blocks:
        units.append((previous_end + 1, end))
        previous_end = end
    units[-1] = (units[-1][0], total)
    return units


# Fallback for code that ast can't read (mostly JavaScript): cut at blank
# lines, but ONLY where the curly braces are balanced.
#
# Why the brace check: JavaScript functions often contain blank lines inside
# them. Counting { and } lets us avoid cutting through the middle of a
# function. The count is naive (a brace inside a string would fool it), but
# it is good enough for a first version.
def blank_line_units(lines):
    units = []
    unit_start = 1
    depth = 0

    for number, line in enumerate(lines, start=1):
        depth += line.count("{") - line.count("}")
        is_last = number == len(lines)
        next_is_blank = (not is_last) and lines[number].strip() == ""

        if is_last or (depth <= 0 and line.strip() != "" and next_is_blank):
            units.append((unit_start, number))
            unit_start = number + 1

    return units


# Merges neighbouring units into bigger chunks as long as the result stays
# within max_lines. This saves Gemini calls on files with many tiny
# functions. A single unit that is already bigger than max_lines is kept
# whole, because cutting through the middle of a function would be worse
# than one oversized chunk.
def pack_units(units, max_lines):
    packed = []
    for start, end in units:
        if packed and end - packed[-1][0] + 1 <= max_lines:
            packed[-1] = (packed[-1][0], end)
        else:
            packed.append((start, end))
    return packed