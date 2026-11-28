import cmath
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

# =============================================================================
# Types
# =============================================================================

type Operand = Constant | Fraction | int | None
type Tokens = list[str]
type Constant = Literal["pi", "i", "e"]
type Trig = Literal["sin", "cos", "tan", "sec", "csc", "cot"]
type TrigH = Literal["sinh", "cosh", "tanh", "sech", "csch", "coth"]
type InvTrig = Literal["asin", "acos", "atan", "asec", "acsc", "acot"]


# =============================================================================
# Key sets
# =============================================================================


@dataclass(frozen=True)
class Keys:
    exp: Callable[[Tokens], Tokens]
    ln: Callable[[Tokens], Tokens]
    minus: Callable[[Tokens, Tokens], Tokens]


FOUR = Keys(
    lambda a: [*a, "exp"],
    lambda a: [*a, "ln"],
    lambda a, b: [*a, *b, "-"],
)

EML = Keys(
    lambda a: [*a, "1", "eml"],
    lambda a: ["1", "1", *a, "eml", "1", "eml", "eml"],
    lambda a, b: ["1", "1", *a, "eml", "1", "eml", "eml", *b, "1", "eml", "eml"],
)

keys = FOUR
# =============================================================================
# Calculator
# =============================================================================


class _Calculator(ABC):
    # state
    def __init__(self):
        self._tokens: Tokens = []

    @property
    def expression(self):
        self._activate()
        return self._tokens or _zero()

    @property
    @abstractmethod
    def keys(self) -> Keys: ...
    # main operations
    def one(self):
        self._press("1")

    # derived operations: arithmetic

    def subtract(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_minus, x, y)

    def add(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_add, x, y)

    def times(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_multiply, x, y)

    def divide(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_divide, x, y)

    def pow(self, x: Operand = None, y: Operand = None):
        self._binary_operation(_power, x, y)

    def log_n(self, x: Operand, y: Operand):
        self._binary_operation(_log_n, x, y)

    def abs(self, x: Operand):
        self._unary_operation(_abs, x)

    def max(self, x: Operand, y: Operand):
        self._binary_operation(_max, x, y)

    def min(self, x: Operand, y: Operand):
        self._binary_operation(_min, x, y)

    # derived operations: trigonometric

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
                raise ValueError("not a valid trig function")

    # derived operations: hyperbolic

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
                raise ValueError("not a valid hyperbolic trig function")

    # derived operations: inverse trigonometric

    def a_trig(self, op: InvTrig, theta: Operand = None):
        match op:
            case "acos":
                self._unary_operation(_arc_cosine, theta)
            case "asin":
                self._unary_operation(_arc_sine, theta)
            case "atan":
                self._unary_operation(_arc_tan, theta)
            case "asec":
                self._unary_operation(lambda t: _arc_cosine(_divide(ONE, t)), theta)
            case "acsc":
                self._unary_operation(lambda t: _arc_sine(_divide(ONE, t)), theta)
            case "acot":
                self._unary_operation(lambda t: _arc_tan(_divide(ONE, t)), theta)
            case _:
                raise ValueError("not a valid trig function")

    # compute and display
    def compute(self):
        return _evaluate(self.expression)

    def clear(self):
        self._tokens = []

    def display(self):
        print(" ".join(self.expression))

    # helpers
    def _activate(self):
        global keys
        keys = self.keys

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
                return (
                    _fraction(value.numerator, value.denominator)
                    if value.denominator != 1
                    else _number(value.numerator)
                )
            case str():
                return _constant(value)
            case _:
                return _number(value)

    def _binary_operation(
        self, op: Callable[[Tokens, Tokens], Tokens], x: Operand, y: Operand
    ):
        self._activate()
        self._assign(op(self._operand(x), self._operand(y)))

    def _unary_operation(self, op: Callable[[Tokens], Tokens], x: Operand):
        self._activate()
        self._assign(op(self._operand(x)))


class FourKeyCalculator(_Calculator):
    @property
    def keys(self):
        return FOUR

    def minus(self):
        self._press("-")

    def exp(self):
        self._press("exp")

    def ln(self):
        self._press("ln")


class EMLCalculator(_Calculator):
    @property
    def keys(self):
        return EML

    def eml(self):
        self._press("eml")


# =============================================================================
# Primitives (go through the active key set)
# =============================================================================

ONE = ["1"]


def _minus(a: Tokens, b: Tokens):
    return keys.minus(a, b)


def _exp(a: Tokens):
    return keys.exp(a)


def _ln(a: Tokens):
    return keys.ln(a)


def _zero():
    return _minus(ONE, ONE)


# =============================================================================
# Evaluation
# =============================================================================


def _evaluate(tokens: Tokens):
    stack: list[complex] = []
    for token in tokens:
        if token == "1":
            stack.append(1.0)
        elif token == "exp":
            stack.append(_safe_exp(stack.pop()))
        elif token == "ln":
            stack.append(_safe_ln(stack.pop()))
        elif token == "-":
            right = stack.pop()
            left = stack.pop()
            stack.append(left - right)
        elif token == "eml":
            y = stack.pop()
            x = stack.pop()
            stack.append(_safe_exp(x) - _safe_ln(y))
        else:
            raise ValueError(f"unknown token: {token}")
    if len(stack) != 1:
        raise ValueError("incomplete expression")

    if cmath.isclose(stack[0].imag, 0, abs_tol=1e-9) or not cmath.isfinite(stack[0]):
        return stack[0].real
    else:
        raise ValueError("result is complex!!!!!")


def _safe_ln(z: complex) -> complex:
    if z == 0:
        return complex(-cmath.inf, cmath.phase(z))
    return cmath.log(z)


def _safe_exp(z: complex) -> complex:
    result = cmath.exp(z)
    if cmath.isclose(result.imag, 0, abs_tol=1e-12):
        result = complex(result.real, 0)
    return result


# =============================================================================
# Arithmetic Helpers
# =============================================================================


def _neg(a: Tokens):
    return _minus(_zero(), a)


def _add(a: Tokens, b: Tokens):
    return _minus(a, _neg(b))


def _plus_one(tokens: Tokens):
    return _add(tokens, ONE)


def _plus_n(n: int, tokens: Tokens):
    for _ in range(n):
        tokens = _plus_one(tokens)

    return tokens


# =============================================================================
# Arithmetic
# =============================================================================


def _multiply(a: Tokens, b: Tokens):
    return _exp(_add(_ln(a), _ln(b)))


def _divide(a: Tokens, b: Tokens):
    return _exp(_minus(_ln(a), _ln(b)))


def _power(a: Tokens, b: Tokens):
    return _exp(_multiply(b, _ln(a)))


def _log_n(a: Tokens, b: Tokens):
    return _divide(_ln(a), _ln(b))


def _abs(a: Tokens):
    return _power(_power(a, _number(2)), _fraction(1, 2))


# =============================================================================
# Arithmetic : Extra
# =============================================================================


def _avg(a: Tokens, b: Tokens):
    return _divide(_add(a, b), _number(2))


def _midpoint_pair(a: Tokens, b: Tokens):
    m = _avg(a, b)
    d = _abs(_minus(a, m))
    return m, d


def _max(a: Tokens, b: Tokens):
    return _add(*_midpoint_pair(a, b))


def _min(a: Tokens, b: Tokens):
    return _minus(*_midpoint_pair(a, b))


# =============================================================================
# Numbers and constants
# =============================================================================


def _number(n: int):
    return _plus_n(n, _zero()) if n >= 0 else _neg(_plus_n(abs(n), _zero()))


def _fraction(n: int, m: int):
    return _divide(_number(n), _number(m))


def _constant(constant: Constant) -> list[str]:
    match constant:
        case "e":
            return _exp(ONE)
        case "i":
            return _power(_neg(ONE), _fraction(1, 2))
        case "pi":
            return _divide(_ln(_neg(ONE)), _constant("i"))
        case _:
            raise ValueError("not a valid constant")


# =============================================================================
# Trigonometric
# =============================================================================


def _euler_pair(theta: Tokens):
    pos = _power(_constant("e"), _multiply(_constant("i"), theta))
    return pos, _power(pos, _neg(ONE))


def _cosine(theta: Tokens):
    return _divide(_add(*_euler_pair(theta)), _number(2))


def _sine(theta: Tokens):
    return _divide(_minus(*_euler_pair(theta)), _multiply(_number(2), _constant("i")))


# =============================================================================
# Inverse Trigonometric
# =============================================================================


# ln(i*x + sqrt(1 - x²)) / i
# ln(i*x + sqrt((1 - x)(1 + x))) / i
def _arc_sine(theta: Tokens):
    return _divide(
        _ln(
            _add(
                _multiply(_constant("i"), theta),
                _power(
                    _multiply(_minus(ONE, theta), _add(ONE, theta)), _fraction(1, 2)
                ),
            )
        ),
        _constant("i"),
    )


# ln(x + sqrt(x² - 1)) / i
# pi/2 - arc_sine(x)
def _arc_cosine(theta: Tokens):
    return _minus(_divide(_constant("pi"), _number(2)), _arc_sine(theta))


# ln((1 + i·x) / (1 - i·x)) / (2i)
def _arc_tan(theta: Tokens):
    return _divide(
        _ln(
            _divide(
                _add(ONE, _multiply(theta, _constant("i"))),
                _minus(ONE, _multiply(theta, _constant("i"))),
            )
        ),
        _multiply(_number(2), _constant("i")),
    )


# =============================================================================
# Hyperbolic
# =============================================================================


def _cosine_h(theta: Tokens):
    return _divide(
        _add(_power(_constant("e"), theta), _power(_constant("e"), _neg(theta))),
        _number(2),
    )


def _sine_h(theta: Tokens):
    return _divide(
        _minus(_power(_constant("e"), theta), _power(_constant("e"), _neg(theta))),
        _number(2),
    )
