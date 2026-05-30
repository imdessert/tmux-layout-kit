import sys

QUOTES = ("'", '"')


def clean(line):
    out = []
    quote = None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
        elif ch in QUOTES:
            quote = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
    return "".join(out).rstrip()


def scalar(raw):
    text = raw.strip()
    if not text:
        return None
    if len(text) >= 2 and text[0] == text[-1] and text[0] in QUOTES:
        return text[1:-1]
    if text in ("true", "false"):
        return text == "true"
    if text == "null":
        return None
    try:
        return int(text)
    except ValueError:
        return text


def rows_of(text):
    rows = []
    for line in text.splitlines():
        cleaned = clean(line)
        if not cleaned.strip():
            continue
        stripped = cleaned.lstrip()
        rows.append((len(cleaned) - len(stripped), stripped))
    return rows


def parse_map(rows, idx, indent):
    result = {}
    while idx < len(rows) and rows[idx][0] == indent and not rows[idx][1].startswith("- "):
        key, _, raw = rows[idx][1].partition(":")
        idx += 1
        if raw.strip():
            result[key.strip()] = scalar(raw)
        elif idx < len(rows) and rows[idx][0] > indent:
            result[key.strip()], idx = parse_block(rows, idx, rows[idx][0])
        else:
            result[key.strip()] = None
    return result, idx


def parse_list(rows, idx, indent):
    result = []
    while idx < len(rows) and rows[idx][0] == indent and rows[idx][1].startswith("- "):
        body = rows[idx][1][2:]
        idx += 1
        if ":" not in body:
            result.append(scalar(body))
            continue
        key, _, raw = body.partition(":")
        item = {}
        if raw.strip():
            item[key.strip()] = scalar(raw)
        elif idx < len(rows) and rows[idx][0] > indent:
            item[key.strip()], idx = parse_block(rows, idx, rows[idx][0])
        else:
            item[key.strip()] = None
        while idx < len(rows) and rows[idx][0] > indent:
            key, _, raw = rows[idx][1].partition(":")
            idx += 1
            if raw.strip():
                item[key.strip()] = scalar(raw)
            elif idx < len(rows) and rows[idx][0] > indent:
                item[key.strip()], idx = parse_block(rows, idx, rows[idx][0])
            else:
                item[key.strip()] = None
        result.append(item)
    return result, idx


def parse_block(rows, idx, indent):
    if rows[idx][1].startswith("- "):
        return parse_list(rows, idx, indent)
    return parse_map(rows, idx, indent)


def load(path):
    with open(path, encoding="utf-8") as handle:
        rows = rows_of(handle.read())
    if not rows:
        return {}
    doc, idx = parse_block(rows, 0, rows[0][0])
    if idx != len(rows):
        raise ValueError("unexpected indentation near row %d" % (idx + 1))
    return doc


def emit(doc):
    session = doc.get("session")
    if not isinstance(session, str) or not session:
        raise ValueError("layout needs a session name")
    windows = doc.get("windows")
    if not isinstance(windows, list) or not windows:
        raise ValueError("layout needs at least one window")
    print("session\t%s" % session)
    for window in windows:
        if not isinstance(window, dict):
            raise ValueError("window entries must be mappings")
        name = window.get("name") or "window"
        panes = window.get("panes") or 1
        command = window.get("command") or ""
        print("window\t%s\t%s\t%s" % (name, panes, command))


def main(argv):
    if len(argv) != 2:
        print("usage: yaml_lite.py <layout.yaml>", file=sys.stderr)
        return 2
    try:
        emit(load(argv[1]))
    except (OSError, ValueError) as exc:
        print("yaml_lite: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
