import sympy as sp






# Example Problem: Find the exact area under the irregular curve \(f(x) = \frac{\ln(x)}{x^2 + 1}\) from \(x = 1\) to \(x = \infty\).


# 1. Define the variable and function
x = sp.Symbol('x', real=True, positive=True)
f = sp.log(x) / (x**2 + 1)

# 2. Compute the definite integral from 1 to infinity
area = sp.integrate(f, (x, 1, sp.oo))

print(f"Exact Symbolic Area: {area}")
print(f"Decimal Approximation: {area.evalf()}")

# Output: Gives you Catalan's constant (\(G \approx 0.915965594...\)).





# --------------------------------------------------------------------




