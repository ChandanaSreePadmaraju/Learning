from math import isfinite

from flask import Flask, render_template, request

from main import add, divide, multiply, subtract


app = Flask(__name__)
OPERATIONS = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide,
}


def calculate(a_text: str, b_text: str, operation: str) -> float:
    if operation not in OPERATIONS:
        raise ValueError("Choose a valid operation.")
    try:
        a, b = float(a_text), float(b_text)
    except ValueError as exc:
        raise ValueError("Enter valid numbers in both fields.") from exc
    if not isfinite(a) or not isfinite(b):
        raise ValueError("Enter finite numbers in both fields.")
    result = OPERATIONS[operation](a, b)
    if not isfinite(result):
        raise ValueError("The result is too large. Try smaller numbers.")
    return result


@app.route("/", methods=["GET", "POST"])
def index():
    a = request.form.get("a", "")
    b = request.form.get("b", "")
    result = None
    error = None
    if request.method == "POST":
        try:
            result = calculate(a, b, request.form.get("operation", ""))
        except ValueError as exc:
            error = str(exc)
    return render_template(
        "index.html", a=a, b=b, result=result, error=error,
    ), 400 if error else 200
