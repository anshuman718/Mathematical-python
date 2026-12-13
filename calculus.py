import re
import sympy as sp
from sympy.parsing.latex import parse_latex

# --- SELF-FORMATTER (Leave this at the top of your file) ---
def format_my_comments():
    with open(__file__, "r", encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []
    changed = False
    for line in lines:
        match = re.match(r"^(\s*)#\s*MATH:\s*(.+)$", line)
        if match:
            changed = True
            indent, raw_tex = match.groups()
            clean_tex = raw_tex.replace(r"\(", "").replace(r"\)", "").strip("$ ")
            if "=" in clean_tex:
                lhs, rhs = clean_tex.split("=", 1)
                pretty = f"{lhs.strip()} =\n{sp.pretty(parse_latex(rhs), use_unicode=True)}"
            else:
                pretty = sp.pretty(parse_latex(clean_tex), use_unicode=True)
            for p_line in pretty.splitlines():
                new_lines.append(f"{indent}# {p_line}\n")
        else:
            new_lines.append(line)

    if changed:
        with open(__file__, "w", encoding="utf-8") as f:
            f.writelines(new_lines)

format_my_comments()
# -----------------------------------------------------------

# YOUR ACTUAL WORK STARTS BELOW:
# Paste any messy equation using '# MATH:' like this:

# MATH: \(f(x) = \frac{\ln(x)}{x^2 + 1}\)

x = sp.Symbol('x', positive=True)
f = sp.log(x) / (x**2 + 1)
area = sp.integrate(f, (x, 1, sp.oo))
print("Area:", area)
