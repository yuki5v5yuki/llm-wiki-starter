"""Read the Wiki's common YAML forms when PyYAML is unavailable.

Only return a value after consuming the whole block. An unrecognized
construct can affect later keys, so callers must treat it as unverified.
"""

import json
import re
from datetime import date, datetime, timedelta, timezone


class UnverifiedYAML(ValueError):
    """The fallback could not establish the contents of the block."""


QUOTED = re.compile(r'''"(?:[^"\\]|\\[^\n])*"|'(?:[^']|'')*\x27''')
KEY = re.compile(rf"({QUOTED.pattern}|[\w.-]+):(?=[ \t]|$)")
ITEM = re.compile(r"-(?:[ \t]+|$)")
PLAIN_COMMENT = re.compile(r"(?:^|[ \t]+)#")
BOOL = {form: value for word, value in (
    ("yes", True), ("true", True), ("on", True),
    ("no", False), ("false", False), ("off", False),
) for form in (word, word.title(), word.upper())}
FLOAT = re.compile(r"(?:[-+]?[0-9][0-9_]*\.[0-9_]*|\.[0-9][0-9_]*)(?:[eE][-+][0-9]+)?")
INTEGER = re.compile(r"[-+]?(?:0b[01_]+|0[0-7_]+|0|[1-9][0-9_]*|0x[0-9a-fA-F_]+)")
SEXAGESIMAL = re.compile(r"[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+(?:\.[0-9_]*)?")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})(?:[Tt]|[ \t]+)"
    r"([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]*))?"
    r"(?:[ \t]*(Z|([-+])([0-9]{1,2})(?::([0-9]{2}))?))?"
)


def plain_scalar(value):
    if value in ("", "~", "null", "Null", "NULL"):
        return None
    if value in BOOL:
        return BOOL[value]
    if FLOAT.fullmatch(value):
        return float(value.replace("_", ""))
    if INTEGER.fullmatch(value):
        unsigned = value.lstrip("+-")
        base = 2 if unsigned.startswith("0b") else 16 if unsigned.startswith("0x") else 10
        if base == 10 and unsigned.startswith("0"):
            base = 8
        return int(value.replace("_", ""), base)
    if SEXAGESIMAL.fullmatch(value) and ("." in value or value.lstrip("+-")[0] != "0"):
        parts = value.lstrip("+-").replace("_", "").split(":")
        total = 0
        for part in parts:
            total = total * 60 + (float(part) if "." in part else int(part))
        return -total if value.startswith("-") else total
    if value.lstrip("+-") in (".inf", ".Inf", ".INF"):
        return float("-inf" if value.startswith("-") else "inf")
    if value in (".nan", ".NaN", ".NAN"):
        return float("nan")
    if DATE.fullmatch(value):
        return date.fromisoformat(value)
    stamp = TIMESTAMP.fullmatch(value)
    if stamp:
        zone = None
        if stamp[8] == "Z":
            zone = timezone.utc
        elif stamp[9]:
            offset = timedelta(hours=int(stamp[10]), minutes=int(stamp[11] or 0))
            zone = timezone(-offset if stamp[9] == "-" else offset)
        micros = int((stamp[7] or "")[:6].ljust(6, "0"))
        return datetime(*map(int, stamp.groups()[:6]), micros, zone)
    return value


def unquote(token):
    # YAML folds physical line breaks before interpreting escape sequences.
    token = re.sub(r" *\n(?: *\n)* *", lambda m: "\n" * (m[0].count("\n") - 1) or " ", token)
    if token.startswith("'"):
        return token[1:-1].replace("''", "'")
    # The literal newlines here came from folded blank lines.
    value = json.loads(token.replace("\n", r"\n"))
    if re.search(r"[\ud800-\udfff]", value) or re.search(r"\\u[dD][89a-fA-F]", token):
        raise UnverifiedYAML("引用内のサロゲートエスケープを読み取れない")
    return value


def strip_comment(value):
    return PLAIN_COMMENT.split(value, maxsplit=1)[0].rstrip()


def check_plain(value):
    if value and (value[0] in ",[]{}#&*!|>'\"%@`" or re.search(r":(?:[ \t]|$)", value)
                  or re.match(r"(?:[-?:]|---|\.\.\.)(?:[ \t]|$)", value)):
        raise UnverifiedYAML("プレーン値に未対応の記号または区切り")


class FlowCollection:
    """Read bracketed lists and simple inline mappings, including line breaks."""

    def __init__(self, text):
        self.text = text
        self.pos = 0

    def skip_space(self):
        match = re.match(r"(?:[ \t\n]+|\#[^\n]*)*", self.text[self.pos:])
        self.pos += match.end()

    def peek(self):
        return self.text[self.pos:self.pos + 1]

    def read_quoted(self):
        match = QUOTED.match(self.text, self.pos)
        if match is None:
            raise UnverifiedYAML("引用符付きの値を読み取れない")
        self.pos = match.end()
        return unquote(match[0])

    def read_item(self):
        if self.peek() in ("[", "{"):
            return self.read()
        if self.peek() in ("'", '"'):
            return self.read_quoted()
        match = re.match(r"[^,\[\]{}\n]+", self.text[self.pos:])
        value = strip_comment(match[0]) if match else ""
        if not value or value.endswith(":"):
            raise UnverifiedYAML("配列や辞書の要素または閉じ括弧を読み取れない")
        check_plain(value)
        self.pos += len(value)
        return plain_scalar(value)

    def read_key(self):
        if self.peek() in ("'", '"'):
            key = self.read_quoted()
        else:
            match = re.match(r"[\w.-]+(?= *:(?:[ \n,}]|$))", self.text[self.pos:])
            if match is None:
                raise UnverifiedYAML("辞書のキーを読み取れない")
            key = plain_scalar(match[0])
            self.pos += match.end()
        self.skip_space()
        if self.peek() != ":":
            raise UnverifiedYAML("辞書のキーの後にコロンがない")
        self.pos += 1
        self.skip_space()
        return key

    def read(self):
        mapping = self.peek() == "{"
        close = "}" if mapping else "]"
        data = {} if mapping else []
        self.pos += 1
        self.skip_space()
        while self.peek() != close:
            if mapping:
                key = self.read_key()
                data[key] = None if self.peek() in (",", close) else self.read_item()
            else:
                data.append(self.read_item())
            self.skip_space()
            if self.peek() == close:
                break
            if self.peek() != ",":
                raise UnverifiedYAML("配列や辞書の区切りまたは閉じ括弧を読み取れない")
            self.pos += 1
            self.skip_space()
        self.pos += 1
        return data


def indent(line):
    return len(line) - len(line.lstrip(" "))


def ignorable(line):
    return not line.strip() or line.lstrip().startswith("#")


def read_block(lines, start, end):
    width = indent(lines[start])
    sequence = ITEM.match(lines[start][width:]) is not None
    data = [] if sequence else {}
    while start < end:
        line = lines[start]
        if ignorable(line):
            start += 1
            continue
        if indent(line) != width:
            raise UnverifiedYAML("項目の字下げを読み取れない")
        content = line[width:]
        field = ITEM.match(content) if sequence else KEY.match(content)
        if field is None or (not sequence and len(field[1]) > 1024):
            raise UnverifiedYAML("キーまたはリスト項目を読み取れない")
        raw = content[field.end():].lstrip(" \t")
        value_start = start + 1
        if raw.startswith(("'", '"')) and QUOTED.match(raw) is None:
            # A quoted scalar may continue on a line at the parent's indentation.
            continued = "\n".join([raw] + lines[value_start:end])
            quote = QUOTED.match(continued)
            if quote is None:
                raise UnverifiedYAML("複数行の引用符付きの値を読み取れない")
            value_start += quote[0].count("\n")
            line_end = continued.find("\n", quote.end())
            raw = continued if line_end == -1 else continued[:line_end]
        stop = value_start
        while stop < end:
            following = lines[stop]
            if not ignorable(following) and indent(following) <= width:
                if raw.startswith(("[", "{")) and following.lstrip().startswith(("]", "}")):
                    stop += 1
                    break
                if sequence or indent(following) != width or not ITEM.match(following[width:]):
                    break
                if strip_comment(raw):
                    break
            stop += 1
        if sequence and KEY.match(raw):
            # Compact mapping inside a list: `- url: ...` then indented keys.
            offset = len(line) - len(raw)
            item_lines = [" " * offset + raw] + lines[start + 1:stop]
            if stop < len(lines):
                item_lines.append("")
            data.append(read_block(item_lines, 0, len(item_lines)))
        else:
            value = read_value(raw, lines, value_start, stop, width)
            if sequence:
                data.append(value)
            else:
                key = field[1]
                if key.startswith(("'", '"')):
                    key = unquote(key)
                else:
                    key = plain_scalar(key)
                data[key] = value
        start = stop
    return data


def read_block_string(style, lines, start, stop, width):
    # Ignore outdented comments, but preserve indented comments as scalar text.
    for i in range(start, stop):
        line = lines[i]
        if line.strip() and indent(line) <= width:
            if any(not ignorable(rest) for rest in lines[i:stop]):
                raise UnverifiedYAML("ブロック文字列の字下げを読み取れない")
            stop = i
            break
    content = lines[start:stop]
    first = next((i for i, line in enumerate(content) if line.strip()), None)
    if first is None:
        return "" if not style.endswith("+") else "\n" * (stop - start - (stop == len(lines)))
    margin = indent(content[first])
    if any(line.strip() and indent(line) < margin for line in content):
        raise UnverifiedYAML("ブロック文字列の字下げが途中で変わる")
    if any(len(line) > margin for line in content[:first]):
        raise UnverifiedYAML("ブロック文字列の先頭空行の字下げを読み取れない")
    parts = [line[margin:] for line in content]
    if style.startswith(">"):
        last = max(i for i, part in enumerate(parts) if part)
        middle = parts[first:last + 1]
        if any(not line or line.startswith(" ") for line in middle):
            raise UnverifiedYAML("折りたたみ文字列の内部空行または追加の字下げ")
        value = "\n" * first + " ".join(middle) + "\n" * (len(parts) - last - 1)
    else:
        value = "\n".join(parts)
    if stop < len(lines):
        value += "\n"
    if style.endswith("-"):
        return value.rstrip("\n")
    if not style.endswith("+") and value.endswith("\n"):
        return value.rstrip("\n") + "\n"
    return value


def read_value(raw, lines, start, stop, width):
    next_line = next((i for i in range(start, stop) if not ignorable(lines[i])), stop)
    if not raw or raw.startswith("#"):
        return read_block(lines, next_line, stop) if next_line < stop else None
    if raw.startswith(("[", "{")):
        flow = FlowCollection("\n".join([raw] + lines[start:stop]))
        value = flow.read()
        flow.skip_space()
        if flow.peek():
            raise UnverifiedYAML("配列や辞書の後に余分な値がある")
        return value
    style = strip_comment(raw)
    if re.fullmatch(r"[|>][+-]?", style):
        return read_block_string(style, lines, start, stop, width)
    if next_line < stop:
        raise UnverifiedYAML("複数行の値を読み取れない")
    if raw.startswith(("'", '"')):
        match = QUOTED.match(raw)
        if match and re.fullmatch(r"[ \t]*(?:#.*)?", raw[match.end():]):
            return unquote(match[0])
        raise UnverifiedYAML("引用符付きの値を読み取れない")
    value = strip_comment(raw)
    check_plain(value)
    return plain_scalar(value)


def read_document(block):
    if re.search(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u2028\u2029\ufeff]", block):
        raise UnverifiedYAML("タブ、制御文字、または特殊な改行がある")
    lines = block.split("\n")
    start = next((i for i, line in enumerate(lines) if not ignorable(line)), len(lines))
    if start == len(lines):
        return None
    head = lines[start].lstrip(" ")
    try:
        if KEY.match(head) or ITEM.match(head):
            return read_block(lines, start, len(lines))
        return read_value(head, lines, start + 1, len(lines), indent(lines[start]) - 1)
    except UnverifiedYAML:
        raise
    except (ValueError, RecursionError) as exc:
        raise UnverifiedYAML("値または入れ子を読み取れない") from exc
