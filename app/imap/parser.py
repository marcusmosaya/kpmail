from lark import Lark, Transformer, tree
from typing import Optional, Any


IMAP_GRAMMAR = r"""
    start: command
    command: tag verb [arguments] [literal]?
    tag: /[A-Z0-9]+/
    verb: /[A-Z]+/
    arguments: argument+
    argument: atom | quoted_string | list
    atom: /[^"\s]+/
    quoted_string: /"([^"]|\\")*"/
    list: "(" arguments ")"
    literal: "{" NUMBER "}"
    NUMBER: /[0-9]+/

    %ignore " "
    %ignore "\t"
"""


class IMAPTransformer(Transformer):
    def tag(self, items):
        return str(items[0])

    def verb(self, items):
        return str(items[0]).upper()

    def atom(self, items):
        return str(items[0])

    def quoted_string(self, items):
        value = items[0][1:-1]
        return value.replace('\\"', '"')

    def list(self, items):
        return list(items)

    def argument(self, items):
        return items[0]

    def arguments(self, items):
        return items

    def literal(self, items):
        return {"literal_size": int(str(items[0]))}

    def command(self, items):
        tag = items[0]
        verb = items[1]
        args = []
        literal = None
        for item in items[2:]:
            if isinstance(item, dict) and "literal_size" in item:
                literal = item
            elif isinstance(item, list):
                args.extend(item)
            else:
                args.append(item)
        return {"tag": tag, "command": verb, "args": args, "literal": literal}

    def start(self, items):
        return items[0]


_parser = Lark(IMAP_GRAMMAR, start="start", parser="lalr")


def parse_line(line: str) -> Optional[dict]:
    line = line.strip()
    if not line:
        return None
    try:
        tree = _parser.parse(line)
        return IMAPTransformer().transform(tree)
    except Exception:
        return None


def parse_uid_set(uid_set: str) -> list[int]:
    result = []
    for part in uid_set.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            result.extend(range(int(start), int(end) + 1))
        else:
            result.append(int(part))
    return result
