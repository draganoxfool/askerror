"""Handler for SyntaxError — detailed hints for common syntax mistakes."""

import re

from .base import BaseHandler
from easydotdict import dotdict


class SyntaxErrorHandler(BaseHandler):
    exc_types = (SyntaxError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        value = info["value"]

        lineno = getattr(value, "lineno", None)
        offset = getattr(value, "offset", None)
        text = getattr(value, "text", None)
        err_filename = getattr(value, "filename", None)

        info["lineno"] = lineno
        info["offset"] = offset
        info["source_line"] = text
        if err_filename:
            info["_error_filename"] = err_filename
            info["_error_lineno"] = lineno
            info["_error_source_line"] = text

        suggestions = []
        line_info = f"Line {lineno}" if lineno else ""

        if "unterminated string literal" in msg or "EOL while scanning" in msg:
            suggestions.append("A string is missing its closing quote")
            suggestions.append("Add a matching quote at the end of the string")

        elif "unexpected indent" in msg or "unindent" in msg:
            suggestions.append("Indentation mismatch — check that indentation is consistent")
            suggestions.append("Use spaces only (4 spaces per level), never mix tabs and spaces")

        elif "unexpected EOF while parsing" in msg:
            suggestions.append("Missing closing parenthesis, bracket, or brace")
            suggestions.append("Check that every ( [ { has a matching ) ] }")

        elif "invalid character" in msg:
            m = re.search(r"invalid character '(.)'", msg)
            if m:
                char = m.group(1)
                if ord(char) in (0x201C, 0x201D, 0x2018, 0x2019):
                    suggestions.append(f"Found curly/smart quote '{char}' — use straight quotes '\"' or \"'\" instead")
                else:
                    suggestions.append(f"Character '{char}' (U+{ord(char):04X}) is not valid Python")
                suggestions.append("Remove or replace it with a standard ASCII character")

        elif "positional argument follows keyword argument" in msg:
            suggestions.append("Place positional arguments before keyword arguments")
            suggestions.append("Correct: func(1, 2, x=3)")
            suggestions.append("Wrong:  func(1, x=3, 2)")

        elif "leading zeros in decimal integer literals are not permitted" in msg:
            suggestions.append("Remove leading zeros from the number")
            suggestions.append("Use 0o prefix for octal: 0o777")

        elif "invalid decimal literal" in msg or "invalid binary literal" in msg:
            suggestions.append("Check that number formats are correct")

        elif "f-string:" in msg or "f-string" in msg:
            suggestions.append("Check the f-string syntax — braces and expressions must be valid")

        elif "expected" in msg and (":" in msg or "'" in msg):
            if "expected ':'" in msg or "expected :" in msg:
                suggestions.append("Missing ':' at the end of this line")
                if line_info:
                    suggestions.append(f"Add a colon ':' at the end of {line_info}")

        elif "Perhaps you forgot a comma" in msg:
            suggestions.append("Missing comma between items — add one")

        elif "invalid syntax" in msg:
            if text and offset:
                char = text[offset - 1] if 1 <= offset <= len(text) else ""
                next_char = text[offset] if 0 <= offset < len(text) else ""
                if char == "=" and next_char == "=":
                    suggestions.append("Missing ':' at the end of this line")
                    base = re.sub(r"\s+", " ", text.strip())
                    keywords = ["if", "elif", "else", "for", "while", "def", "class", "with", "try", "except", "finally"]
                    for kw in keywords:
                        if base.startswith(kw) or f" {kw} " in base:
                            suggestions.append(f"Add a colon after the '{kw}' condition")
                            break
                elif char == "=" and next_char != "=":
                    suggestions.append("Looks like you used '=' instead of '==' for comparison")
                    suggestions.append("Use == to compare values, = for assignment")
                elif char == ":":
                    suggestions.append("This colon may be misplaced — double-check the statement structure")
                elif char == ")":
                    suggestions.append("Extra closing parenthesis — check that parentheses are balanced")
                elif char == "}":
                    suggestions.append("Extra closing brace — check that braces are balanced")
                elif char == "]":
                    suggestions.append("Extra closing bracket — check that brackets are balanced")
                elif char == ",":
                    suggestions.append("Unexpected comma — check if it's misplaced or extra")
                else:
                    _keywords = {"False", "None", "True", "and", "as", "assert", "async", "await",
                        "break", "class", "continue", "def", "del", "elif", "else", "except",
                        "finally", "for", "from", "global", "if", "import", "in", "is",
                        "lambda", "nonlocal", "not", "or", "pass", "raise", "return",
                        "try", "while", "with", "yield"}
                    tokens = re.findall(r"[A-Za-z_]\w*", text)
                    for t in tokens:
                        if t in _keywords:
                            suggestions.append(f"'{t}' is a Python keyword and cannot be used as a variable name")
                            break
                    if not suggestions:
                        suggestions.append("Review the syntax at the marked position")
            else:
                suggestions.append("Check for missing ':' — did you forget a colon?")
                suggestions.append("Review the syntax around the indicated position")

        elif "cannot assign to" in msg and "here" in msg:
            suggestions.append("You cannot assign a value to this expression")
            suggestions.append("Did you mean to use '==' instead of '='?")
            suggestions.append("Assignments can only be made to variable names")

        else:
            suggestions.append("Syntax error — the parser could not understand this line")
            suggestions.append("Check for missing operators, commas, or structural keywords")

        if lineno:
            suggestions.append(line_info)

        info["suggestions"] = suggestions
