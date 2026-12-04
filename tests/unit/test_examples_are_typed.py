"""The Data guide examples use typed objects, not string-based REST shapes.

Every example block (``# --8<-- [start:name]`` … ``[end:name]``) in
``tests/snippets/data`` is scanned. Blocks whose name ends in ``_rest_json`` show
NOMAD's raw REST shapes on purpose and are exempt.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "tests" / "snippets" / "data"
PATH_FORMS = {"files_path_chain",   # project["relax"]["POSCAR"]: a file path, folder by folder
              "anywhere_untyped"}   # data whose model is not installed: key access is the point
BLOCK = re.compile(r"# --8<-- \[start:(?P<name>\w+)\]\n(?P<body>.*?)# --8<-- \[end:(?P=name)\]", re.S)
STRINGY = {
    r"query=\{": "a query dict; use F conditions",
    r"required=\{": "a required dict; use A paths or a list of F fields",
    r"metadata=\{": "a metadata edit dict; use the object methods (rename, add_member, metadata.x = …)",
    r"of_type\([\"']": "a definition name; pass the class from its native NOMAD schema package",
    r"entry_type=[\"']": "an entry type string; use of_type(Class)",
    r"\]\[[\"']": "chained string subscripts; use attributes",
    r"(?:archive|metadata|data|hit|record|result|package|values)\[[\"']": "a string subscript; use attributes",
    r"\.to\([\"']": "a unit string; use a unit object, e.g. .to(u.eV), or .eV",
}


def violations():
    found = []
    for path in sorted(ROOT.glob("test_*.py")):
        for block in BLOCK.finditer(path.read_text(encoding="utf-8")):
            if block["name"].endswith("_rest_json") or block["name"] in PATH_FORMS:
                continue
            for number, line in enumerate(block["body"].splitlines(), start=1):
                code = line.split("#", 1)[0]
                for pattern, why in STRINGY.items():
                    if re.search(pattern, code):
                        found.append(f"{path.name}:{block['name']}:{number}: {why}: {line.strip()}")
    return found


def test_examples_are_typed():
    problems = violations()
    assert not problems, "String-based examples:\n" + "\n".join(problems)
