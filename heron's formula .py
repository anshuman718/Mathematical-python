import sympy as sp

def prove_heron(name, a, b, c):
    # 1. Heron's Formula
    s = (a + b + c) / 2
    heron_area = sp.sqrt(s * (s - a) * (s - b) * (s - c))
    
    # 2. Standard 1/2 * base * height (using Pythagoras to find height on base c)
    # Projection of side 'a' onto base 'c': x = (a^2 + c^2 - b^2) / (2c)
    x = (a**2 + c**2 - b**2) / (2 * c)
    height = sp.sqrt(a**2 - x**2)
    standard_area = sp.Rational(1, 2) * c * height
    
    # 3. Symbolic simplification & verification
    diff = sp.simplify(heron_area**2 - standard_area**2)
    print(f"--- {name} ---")
    print(f"Heron's Area:   {sp.simplify(heron_area)}")
    print(f"Standard Area:  {sp.simplify(standard_area)}")
    print(f"Identical?:     {diff == 0}\n")

# Define positive real symbols for general side lengths
a, b, c = sp.symbols('a b c', positive=True)

prove_heron("1. Equilateral Triangle (a, a, a)", a, a, a)
prove_heron("2. Isosceles Triangle (a, a, b)", a, a, b)
prove_heron("3. Scalene Triangle (a, b, c)", a, b, c)












a, b, c = sp.symbols('a b c', positive=True)
s = sp.Symbol('s', positive=True)

# 1. Start with Law of Cosines & Trigonometric Area: Area = (1/2)ab * sin(C)
cos_C = (a**2 + b**2 - c**2) / (2 * a * b)
sin_C_sq = 1 - cos_C**2
area_sq = (sp.Rational(1, 2) * a * b)**2 * sin_C_sq

# 2. Factor the expanded expression completely
factored = sp.factor(area_sq)

# 3. Substitute a + b + c = 2s to collapse into Heron's form
heron_sq = sp.simplify(factored.subs(c, 2*s - a - b))

# 4. Print step-by-step LaTeX equations
steps = [
    ("1. Trigonometric Area Squared", area_sq),
    ("2. Completely Factored Form", factored),
    ("3. Heron's Formula (substituting a+b+c = 2s)", sp.sqrt(heron_sq))
]

for title, expr in steps:
    print(f"{title}:\n$$ {sp.latex(expr)} $$\n")


