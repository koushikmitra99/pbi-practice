import glob
import re

# Find every table file in the semantic model
TMDL_FILES = glob.glob("*.SemanticModel/definition/tables/*.tmdl")


def get_measures():
    """Return a list of measures: name, DAX expression, has a format?"""
    measures = []
    for path in TMDL_FILES:
        lines = open(path, encoding="utf-8").read().splitlines()
        for i, line in enumerate(lines):
            if not line.strip().startswith("measure "):
                continue
            indent = len(line) - len(line.lstrip())
            name, _, expression = line.strip()[len("measure "):].partition("=")
            has_format = False
            # Lines under the measure (more indented) belong to it
            for next_line in lines[i + 1:]:
                if next_line.strip() and len(next_line) - len(next_line.lstrip()) <= indent:
                    break
                text = next_line.strip()
                if text.startswith("formatString:"):
                    has_format = True
                elif text and not re.match(r"^\w+:", text):
                    expression += " " + text
            measures.append({"name": name.strip().strip("'"),
                             "expression": expression.strip(),
                             "has_format": has_format})
    return measures


MEASURES = get_measures()


def test_model_files_found():
    assert len(TMDL_FILES) > 0


def test_total_revenue_exists():
    names = [m["name"] for m in MEASURES]
    assert "Total Revenue" in names


def test_every_measure_has_format():
    missing = [m["name"] for m in MEASURES if not m["has_format"]]
    assert missing == []


def test_no_slash_division():
    bad = [m["name"] for m in MEASURES if "/" in m["expression"]]
    assert bad == []