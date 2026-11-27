import cmath
from collections.abc import Callable
from fractions import Fraction
from typing import Literal

type Operand = Constant | Fraction | int | None
type Tokens = list[str]
type Constant = Literal["pi", "i", "e"]
type Trig = Literal["sin", "cos", "tan", "sec", "csc", "cot"]
type TrigH = Literal["sinh", "cosh", "tanh", "sech", "csch", "coth"]


class FourKeyCalculator:
    def __init__(self):
        self._tokens: Tokens = []

    @property
    def expression(self):
        return self._tokens or list(ZERO)

    # main operations
    def one(self):
        self._press("1")

    def minus(self):
        self._press("-")

    def exp(self):
        self._press("exp")

    def ln(self):
        self._press("ln")

    # derived operations

    def subtract(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_sub, x, y)

    def add(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_add, x, y)

    def times(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_multiply, x, y)

    def divide(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_divide, x, y)

    def pow(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_power, x, y)

    def trig(self, op: Trig, theta: Operand = None):
        match op:
            case "cos":
                self._unary_operation(_cosine, theta)
            case "sin":
                self._unary_operation(_sine, theta)
            case "tan":
                self._unary_operation(lambda t: _divide(_sine(t), _cosine(t)), theta)
            case "sec":
                self._unary_operation(lambda t: _divide(ONE, _cosine(t)), theta)
            case "csc":
                self._unary_operation(lambda t: _divide(ONE, _sine(t)), theta)
            case "cot":
                self._unary_operation(lambda t: _divide(_cosine(t), _sine(t)), theta)
            case _:
                pass

    def log_n(self, x: Operand, y: Operand):
        self._binary_operation(_log_n, x, y)

    def abs(self, x: Operand):
        self._unary_operation(_abs, x)

    def trig_h(self, op: TrigH, theta: Operand = None):
        match op:
            case "cosh":
                self._unary_operation(_cosine_h, theta)
            case "sinh":
                self._unary_operation(_sine_h, theta)
            case "tanh":
                self._unary_operation(
                    lambda t: _divide(_sine_h(t), _cosine_h(t)), theta
                )
            case "sech":
                self._unary_operation(lambda t: _divide(ONE, _cosine_h(t)), theta)
            case "csch":
                self._unary_operation(lambda t: _divide(ONE, _sine_h(t)), theta)
            case "coth":
                self._unary_operation(
                    lambda t: _divide(_cosine_h(t), _sine_h(t)), theta
                )
            case _:
                pass

    # compute
    def compute(self):
        return _evaluate(self.expression)

    def clear(self):
        self._tokens = []

    def display(self):
        print(" ".join(self.expression))

    # helpers

    def _press(self, token: str):
        self._tokens.append(token)
        self.display()

    def _assign(self, expression: Tokens):
        self._tokens = expression
        self.display()

    def _operand(self, value: Operand) -> Tokens:
        match value:
            case None:
                return self.expression
            case Fraction():
                return _fraction(value.numerator, value.denominator)
            case str():
                return _constant(value)
            case _:
                return _number(value)

    def _binary_operation(
        self, op: Callable[[Tokens, Tokens], Tokens], x: Operand, y: Operand
    ):
        self._assign(op(self._operand(x), self._operand(y)))

    def _unary_operation(self, op: Callable[[Tokens], Tokens], x: Operand):
        self._assign(op(self._operand(x)))


ONE = ["1"]


def _sub(a: Tokens, b: Tokens):
    return [*a, *b, "-"]


ZERO = _sub(ONE, ONE)


def _neg(a: Tokens):
    return _sub(ZERO, a)


def _add(a: Tokens, b: Tokens):
    return _sub(a, _neg(b))


def _plus_one(tokens: Tokens):
    return _add(tokens, ONE)


def _plus_n(n: int, tokens: Tokens):
    for _ in range(n):
        tokens = _plus_one(tokens)

    return tokens


def _evaluate(tokens: Tokens):
    stack: list[complex] = []
    for token in tokens:
        if token == "1":
            stack.append(1.0)
        elif token == "exp":
            stack.append(cmath.exp(stack.pop()))
        elif token == "ln":
            stack.append(_ln(stack.pop()))
        elif token == "-":
            right = stack.pop()
            left = stack.pop()
            stack.append(left - right)
        else:
            raise ValueError(f"unknown token: {token}")
    if len(stack) != 1:
        raise ValueError("incomplete expression")

    if cmath.isclose(stack[0].imag, 0, abs_tol=1e-9) or not cmath.isfinite(stack[0]):
        return stack[0].real
    else:
        raise ValueError("result is complex!!!!!")


def _multiply(a: Tokens, b: Tokens):
    return [*_add([*a, "ln"], [*b, "ln"]), "exp"]


def _ln(z: complex) -> complex:
    if z == 0:
        return complex(-cmath.inf, 0)
    return cmath.log(z)


def _number(n: int):
    return _plus_n(n, ZERO) if n >= 0 else _neg(_plus_n(abs(n), ZERO))


def _fraction(n: int, m: int):
    return _divide(_number(n), _number(m))


def _constant(constant: Constant) -> list[str]:
    match constant:
        case "e":
            return ["1", "exp"]
        case "i":
            return _power(_neg(ONE), _fraction(1, 2))
        case "pi":
            return _divide([*_neg(ONE), "ln"], _constant("i"))
        case _:
            pass


def _divide(a: Tokens, b: Tokens):
    return [*_sub([*a, "ln"], [*b, "ln"]), "exp"]


def _power(a: Tokens, b: Tokens):
    return [*_multiply([*a, "ln"], b), "exp"]


def _euler_pair(theta: Tokens):
    pos = _power(_constant("e"), _multiply(_constant("i"), theta))
    return pos, _power(pos, _neg(ONE))


def _cosine(theta: Tokens):
    return _divide(_add(*_euler_pair(theta)), _number(2))


def _sine(theta: Tokens):
    return _divide(_sub(*_euler_pair(theta)), _multiply(_number(2), _constant("i")))


def _log_n(a: Tokens, b: Tokens):
    return _divide([*a, "ln"], [*b, "ln"])


def _abs(a: Tokens):
    return _power(_power(a, _number(2)), _fraction(1, 2))


def _cosine_h(theta: Tokens):
    return _divide(
        _add(_power(_constant("e"), theta), _power(_constant("e"), _neg(theta))),
        _number(2),
    )


def _sine_h(theta: Tokens):
    return _divide(
        _sub(_power(_constant("e"), theta), _power(_constant("e"), _neg(theta))),
        _number(2),
    )
