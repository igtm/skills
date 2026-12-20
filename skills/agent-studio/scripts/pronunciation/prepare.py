"""Prepare spoken lines without changing display text."""
import json
import re
from pathlib import Path
import sys


def prepare(source, rules, dictionary):
    if any(len(k) < 2 or not v or re.search(r"[|\r\n]", v) for k, v in dictionary.items()):
        raise ValueError("辞書には二文字以上の語と読みを指定")
    pattern = re.compile(r"(?<![a-zA-Z0-9_])(?:" +
                         "|".join(map(re.escape, sorted(dictionary, key=len, reverse=True))) +
                         r")(?![a-zA-Z0-9_])")
    lines = source.splitlines()
    rows = {}
    for n, line in enumerate(lines[2:], 2):
        _, key, claim, figure, sub, spoken, end = line.split("|")
        i = int(key)
        if i in rows or end or not spoken:
            raise ValueError(line)
        rows[i] = n, spoken
    edits = {i: [] for i in rows}
    for i, phrase, reading in rules:
        if i not in rows or len(phrase) < 2 or not reading:
            raise ValueError((i, phrase))
        text = rows[i][1]
        pos = text.find(phrase)
        if pos < 0 or text.find(phrase, pos+1) >= 0:
            raise ValueError((i, phrase))
        if pos and phrase.startswith("人") and text[pos-1].isnumeric():
            raise ValueError((i, "人数を含む文脈を指定してください"))
        edits[i].append((pos, pos+len(phrase), reading))
    changes = []
    for i, (n, text) in rows.items():
        cursor = 0
        result = ""
        for a, b, reading in sorted(edits[i]) + [(len(text), len(text), "")]:
            if a < cursor or re.search(r"[|\r\n]", reading):
                raise ValueError(i)
            part = text[cursor:a]
            result += (pattern.sub(lambda m: dictionary[m[0]], part) if dictionary else part) + reading
            cursor = b
        if result != text:
            changes.append([i, text, result])
            lines[n] = lines[n].rsplit("|", 2)[0] + "|" + result + "|"
    return "\n".join(lines)+"\n", changes


if __name__ == "__main__":
    source, rules, destination = map(Path, sys.argv[1:])
    if destination.resolve() == source.resolve() or destination.suffix != ".md":
        raise ValueError(destination)
    output, changes = prepare(source.read_text(), json.loads(rules.read_text()),
                              json.loads(Path(__file__).with_name("dictionary.json").read_text()))
    destination.write_text(output)
    print(json.dumps(changes, ensure_ascii=False, indent=2))
