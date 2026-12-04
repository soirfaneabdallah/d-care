# Fichier : backend/integrate_rate_limit.py

import ast
from pathlib import Path

path = Path(__file__).resolve().parent / "app" / "main.py"
source = path.read_text(encoding="utf-8-sig")

if "RateLimitMiddleware" in source:
    print("RateLimitMiddleware est dÃ©jÃ  intÃ©grÃ© dans main.py.")
    raise SystemExit(0)

tree = ast.parse(source)

app_assignment = None

for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        if any(
            isinstance(target, ast.Name) and target.id == "app"
            for target in node.targets
        ):
            if isinstance(node.value, ast.Call):
                function = node.value.func
                if (
                    isinstance(function, ast.Name)
                    and function.id == "FastAPI"
                ):
                    app_assignment = node
                    break

if app_assignment is None:
    raise RuntimeError(
        "Impossible de dÃ©tecter automatiquement app = FastAPI(...) "
        "dans app/main.py. Aucun changement effectuÃ©."
    )

lines = source.splitlines(keepends=True)

import_line = "from app.middleware.rate_limit import RateLimitMiddleware\n"

# InsÃ©rer l'import aprÃ¨s les imports existants.
last_import_line = 0

for node in ast.walk(tree):
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        last_import_line = max(last_import_line, node.end_lineno)

if last_import_line == 0:
    raise RuntimeError("Aucun bloc d'import dÃ©tectÃ© dans main.py.")

lines.insert(last_import_line, import_line)

# Recalculer la position de l'initialisation aprÃ¨s insertion.
new_source = "".join(lines)
new_tree = ast.parse(new_source)

assignment = None

for node in ast.walk(new_tree):
    if isinstance(node, ast.Assign):
        if any(
            isinstance(target, ast.Name) and target.id == "app"
            for target in node.targets
        ):
            if isinstance(node.value, ast.Call):
                function = node.value.func
                if (
                    isinstance(function, ast.Name)
                    and function.id == "FastAPI"
                ):
                    assignment = node
                    break

if assignment is None:
    raise RuntimeError("Initialisation FastAPI introuvable aprÃ¨s insertion.")

lines = new_source.splitlines(keepends=True)

lines.insert(
    assignment.end_lineno,
    "\napp.add_middleware(RateLimitMiddleware)\n",
)

updated_source = "".join(lines)

# VÃ©rifier la syntaxe avant de modifier le fichier.
ast.parse(updated_source)

path.write_text(updated_source, encoding="utf-8")

print("RateLimitMiddleware intÃ©grÃ© automatiquement dans app/main.py.")
