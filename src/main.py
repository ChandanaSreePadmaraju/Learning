# Add two values.
def add(a, b):
    return a + b


# Subtract b from a.
def subtract(a, b):
    return a - b


# Multiply two values.
def multiply(a, b):
    return a * b


# Divide a by b, rejecting a zero divisor.
def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
