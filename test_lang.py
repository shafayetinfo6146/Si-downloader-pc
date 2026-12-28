"""Every language must have every text, with the same placeholders."""
import re
import lang, translations

layout = [line.count("|") for line in translations.KEYS.split("\n")]
assert set(lang.NAMES) == {"en", *translations.TABLES}, set(lang.NAMES) ^ set(translations.TABLES)
for code, text in translations.TABLES.items():
    got = [line.count("|") for line in text.split("\n")]
    assert got == layout, (code, [(n, a, b) for n, (a, b) in enumerate(zip(got, layout)) if a != b], len(got))
    for key, value in lang.TABLES[code].items():
        assert value.strip(), (code, key)
        assert sorted(re.findall(r"\{\w+\}", key)) == sorted(re.findall(r"\{\w+\}", value)), (code, key, value)
print("languages ok", len(lang.NAMES))
