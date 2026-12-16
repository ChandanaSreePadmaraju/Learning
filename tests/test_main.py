import pytest
from calculator_ui import app
from src.main import add, subtract, multiply, divide


def test_add():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0


def test_subtract():
    assert subtract(5, 3) == 2
    assert subtract(3, 5) == -2


def test_multiply():
    assert multiply(2, 3) == 6
    assert multiply(-1, 5) == -5
    assert multiply(0, 5) == 0


def test_divide():
    assert divide(3, 2) == 1.5
    assert divide(25, 5) == 5.0
    assert divide(-10, 2) == -5.0
    assert divide(0, 5) == 0.0


def test_divide_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(5, 0)


def test_calculator_page():
    response = app.test_client().get("/")
    assert response.status_code == 200
    for operation in ("add", "subtract", "multiply", "divide"):
        assert f'value="{operation}"'.encode() in response.data


@pytest.mark.parametrize(
    "operation,a,b,expected",
    [
        ("add", "2", "3", "5.0"),
        ("subtract", "3", "5", "-2.0"),
        ("multiply", "0", "5", "0.0"),
        ("divide", "3", "2", "1.5"),
    ],
)
def test_calculator_operations(operation, a, b, expected):
    response = app.test_client().post(
        "/", data={"a": a, "b": b, "operation": operation},
    )
    assert response.status_code == 200
    assert f"Result: <strong>{expected}</strong>".encode() in response.data
    assert f'value="{a}"'.encode() in response.data
    assert f'value="{b}"'.encode() in response.data


@pytest.mark.parametrize(
    "a,b,operation,message",
    [
        ("5", "0", "divide", "Cannot divide by zero"),
        ("", "2", "add", "Enter valid numbers in both fields."),
        ("hello", "2", "add", "Enter valid numbers in both fields."),
        ("nan", "2", "add", "Enter finite numbers in both fields."),
        ("2", "inf", "add", "Enter finite numbers in both fields."),
        ("1e308", "1e308", "multiply", "The result is too large."),
        ("2", "3", "unknown", "Choose a valid operation."),
    ],
)
def test_calculator_errors(a, b, operation, message):
    response = app.test_client().post(
        "/", data={"a": a, "b": b, "operation": operation},
    )
    assert response.status_code == 400
    assert message.encode() in response.data
    assert b'role="alert"' in response.data
    assert b"Result:" not in response.data
