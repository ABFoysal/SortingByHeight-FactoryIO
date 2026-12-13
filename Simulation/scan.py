"""Execute the assignment and IF subset used in this project's ST file."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = next((ROOT / "PLC").glob("*.st"))
TEXT = SOURCE.read_text(encoding="utf8")
NAMES = dict(re.findall(r"^    (\w+) : (\w+);", TEXT, re.M))
INPUTS = set(re.findall(r"    (\w+) :", TEXT.split("END_VAR")[0]))
BODY = TEXT.rsplit("END_VAR", 1)[1].split("END_FUNCTION_BLOCK")[0].strip()


def expression(source):
    translated = re.sub(r"(?<![<>])=", "==", source)
    translated = re.sub(r"\b(AND|OR|NOT)\b", lambda m: m[0].lower(), translated)
    tree = ast.parse(translated, mode="eval")
    allowed = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.Not, ast.UnaryOp,
               ast.BinOp, ast.Add, ast.Compare, ast.Eq, ast.Lt, ast.Gt, ast.LtE,
               ast.GtE, ast.Name, ast.Load, ast.Constant)
    for part in ast.walk(tree):
        if not isinstance(part, allowed) or (isinstance(part, ast.Name) and part.id not in NAMES):
            raise ValueError(source)
    return compile(tree, SOURCE.name, "eval")


def parse():
    depth = 0
    for raw in BODY.splitlines():
        line = raw.strip()
        if line.startswith(("IF ", "ELSIF ")):
            key, condition = line.split(" ", 1)
            assert condition.endswith(" THEN")
            depth += int(key == "IF")
            yield key, expression(condition[:-5])
        elif line in ("ELSE", "END_IF;"):
            depth -= int(line == "END_IF;")
            yield line, None
        else:
            name, value = line.removesuffix(";").split(" := ")
            assert name in NAMES and name not in INPUTS and line.endswith(";")
            yield name, expression(value)
    assert depth == 0


PROGRAM = list(parse())


class PLC:
    def __init__(self):
        self.data = {k: False if v == "BOOL" else 0 for k, v in NAMES.items()}

    def scan(self, **signals):
        # Each scan receives a complete input image. Missing signals default low.
        if signals.keys() - INPUTS:
            raise KeyError(signals.keys() - INPUTS)
        d = self.data
        for key in INPUTS:
            d[key] = signals.get(key, 0)
        stack = []
        active = True
        for key, expr in PROGRAM:
            if key == "IF":
                stack.append([active, False])
            if key in ("IF", "ELSIF", "ELSE"):
                parent, taken = stack[-1]
                active = parent and not taken and (expr is None or bool(eval(expr, {"__builtins__": {}}, d)))
                stack[-1][1] |= active
            elif key == "END_IF;":
                active = stack.pop()[0]
            elif active:
                d[key] = eval(expr, {"__builtins__": {}}, d)
        return d.copy()
