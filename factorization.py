"""Factor algebraic expressions and show common symbolic factoring steps."""

import ast
import sys

import sympy as sp
from sympy.polys.polyerrors import PolynomialError


def parse_expression(text: str) -> sp.Expr:
    """Parse arithmetic and algebraic expressions without evaluating Python code."""
    source = text.strip().replace("^", "**")
    if not source:
        raise ValueError("Enter an algebraic expression.")

    try:
        syntax_tree = ast.parse(source, mode="eval")
    except SyntaxError as error:
        raise ValueError("The expression has invalid syntax.") from error

    operators = {
        ast.Add: lambda left, right: left + right,
        ast.Sub: lambda left, right: left - right,
        ast.Mult: lambda left, right: left * right,
        ast.Div: lambda left, right: left / right,
        ast.Pow: lambda left, right: left**right,
    }

    def convert(node: ast.AST) -> sp.Expr:
        if isinstance(node, ast.Expression):
            return convert(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            number = ast.get_source_segment(source, node)
            if isinstance(node.value, float):
                return sp.Rational(number)
            return sp.Integer(node.value)
        if isinstance(node, ast.Name):
            return sp.Symbol(node.id)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = convert(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in operators:
            return operators[type(node.op)](convert(node.left), convert(node.right))
        raise ValueError(
            "Use numbers, variables, parentheses, +, -, *, /, and powers only. "
            "Write multiplication explicitly, such as 2*x."
        )

    return convert(syntax_tree)


def _show(value: sp.Expr) -> str:
    return sp.pretty(value, use_unicode=False)


def _difference_of_squares(
    expression: sp.Expr, factored: sp.Expr
) -> tuple[sp.Expr, sp.Expr] | None:
    """Recognize a difference of squares when factoring gives conjugate binomials."""
    try:
        _, factors = sp.factor_list(expression)
    except PolynomialError:
        return None
    if len(factors) != 2 or any(power != 1 for _, power in factors):
        return None

    first, second = (factor for factor, _ in factors)
    if not isinstance(first, sp.Add) or not isinstance(second, sp.Add):
        return None
    left = sp.cancel((first + second) / 2)
    right = sp.cancel((second - first) / 2)
    if left.is_Add or right.is_Add or left == 0 or right == 0:
        return None
    if sp.expand(left**2 - right**2) != sp.expand(expression):
        return None
    if sp.expand(first * second) != sp.expand(factored):
        return None
    return left, right


def _perfect_square_base(expression: sp.Expr, factored: sp.Expr) -> sp.Expr | None:
    if not isinstance(factored, sp.Pow) or factored.exp != 2:
        return None
    base = factored.base
    if not isinstance(base, sp.Add) or len(base.args) != 2:
        return None
    if sp.expand(base**2) != sp.expand(expression):
        return None
    return base


def _cube_identity(
    expression: sp.Expr,
) -> tuple[str, sp.Expr, sp.Expr] | None:
    try:
        _, factors = sp.factor_list(expression)
    except PolynomialError:
        return None
    if len(factors) != 2 or any(power != 1 for _, power in factors):
        return None

    linear_factors = [
        factor
        for factor, _ in factors
        if isinstance(factor, sp.Add) and len(factor.args) == 2
    ]
    for linear_factor in linear_factors:
        first, signed_second = linear_factor.as_ordered_terms()
        if signed_second.could_extract_minus_sign():
            second = -signed_second
            if sp.expand(expression) == sp.expand(first**3 - second**3):
                return "difference", first, second
        if sp.expand(expression) == sp.expand(first**3 + signed_second**3):
            return "sum", first, signed_second
    return None


def factorize_expression(text: str) -> str:
    expression = parse_expression(text)
    factored = sp.factor(expression)
    lines = [
        "Expression:",
        _show(expression),
        "",
        "Steps:",
    ]
    step_number = 1

    common_factor_form = sp.factor_terms(expression)
    if common_factor_form != expression:
        lines.extend(
            [
                f"{step_number}. Extract the common numerical and/or variable factor:",
                f"   {_show(expression)} = {_show(common_factor_form)}",
            ]
        )
        step_number += 1

    identity = _difference_of_squares(expression, factored)
    if identity is not None:
        left, right = identity
        lines.extend(
            [
                f"{step_number}. Use the difference-of-squares identity "
                "a^2 - b^2 = (a - b)(a + b):",
                f"   a = {_show(left)}, b = {_show(right)}",
                f"   {_show(left**2 - right**2)} = "
                f"({_show(left - right)})({_show(left + right)})",
            ]
        )
        step_number += 1
    else:
        square_base = _perfect_square_base(expression, factored)
        if square_base is not None:
            left, right = square_base.as_ordered_terms()
            lines.extend(
                [
                    f"{step_number}. Use the perfect-square identity "
                    "a^2 + 2ab + b^2 = (a + b)^2:",
                    f"   a = {_show(left)}, b = {_show(right)}",
                    f"   {_show(left**2 + 2 * left * right + right**2)} "
                    f"= ({_show(left + right)})^2",
                ]
            )
            step_number += 1
            identity = (left, right)
        else:
            cube = _cube_identity(expression)
            if cube is not None:
                operation, left, right = cube
                if operation == "sum":
                    label = "a^3 + b^3 = (a + b)(a^2 - ab + b^2)"
                    quadratic = left**2 - left * right + right**2
                    linear = left + right
                else:
                    label = "a^3 - b^3 = (a - b)(a^2 + ab + b^2)"
                    quadratic = left**2 + left * right + right**2
                    linear = left - right
                lines.extend(
                    [
                        f"{step_number}. Use the cube identity {label}:",
                        f"   a = {_show(left)}, b = {_show(right)}",
                        f"   {_show(expression)} = "
                        f"({_show(linear)})({_show(quadratic)})",
                    ]
                )
                step_number += 1
                identity = (left, right)

    symbols = sorted(expression.free_symbols, key=str)
    if len(symbols) == 1 and identity is None and common_factor_form != factored:
        variable = symbols[0]
        try:
            polynomial = sp.Poly(expression, variable)
        except PolynomialError:
            polynomial = None

        if polynomial is not None and polynomial.degree() == 2:
            a, b, c = polynomial.all_coeffs()
            discriminant = sp.simplify(b**2 - 4 * a * c)
            root_one = sp.simplify((-b + sp.sqrt(discriminant)) / (2 * a))
            root_two = sp.simplify((-b - sp.sqrt(discriminant)) / (2 * a))
            lines.extend(
                [
                    f"{step_number}. For a quadratic, use the quadratic formula:",
                    f"   a = {_show(a)}, b = {_show(b)}, c = {_show(c)}",
                    f"   Discriminant: b^2 - 4ac = {_show(discriminant)}",
                    f"   Roots: {_show(root_one)} and {_show(root_two)}",
                    "   Therefore, the factors are "
                    f"({_show(a)})({_show(variable - root_one)})"
                    f"({_show(variable - root_two)}).",
                ]
            )
            step_number += 1

    if factored == expression:
        if not expression.free_symbols:
            lines.append("This is a constant, so it has no variable factors.")
        elif identity is not None:
            lines.append("The expression already matches the factorized identity above.")
        else:
            lines.append("SymPy found no additional non-trivial factors.")
            lines.append("Factoring may depend on the coefficient domain or assumptions.")
        lines.extend(["", "Final result:", _show(factored)])
    else:
        if step_number == 1:
            lines.append(
                f"{step_number}. Apply symbolic polynomial factorization to find "
                "factors whose product equals the original expression."
            )
        lines.extend(
            [
                "",
                "Final factorization:",
                _show(factored),
                "",
                f"Check by expanding: {_show(sp.expand(factored))}",
            ]
        )

    return "\n".join(lines)


def main() -> int:
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input(
        "Enter an expression to factor (for example, x^2 - 9): "
    )
    try:
        print(factorize_expression(text))
    except (ValueError, ZeroDivisionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
