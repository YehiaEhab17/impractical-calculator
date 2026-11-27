import cmath

type Operand = int | None


class FourKeyCalculator:
    def __init__(self):
        self._tokens: list[str] = []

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

    def plus(self, x: Operand = None, y: Operand = None):
        self._assign(_add(self._operand(x), self._operand(y)))

    def times(self, x: Operand = None, y: Operand = None):
        self._assign(_multiply(self._operand(x), self._operand(y)))

    def divide(self, x: Operand = None, y: Operand = None):
        self._assign(_divide(self._operand(x), self._operand(y)))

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

    def _assign(self, expression: list[str]):
        self._tokens = expression
        self.display()

    def _operand(self, value: Operand) -> list[str]:
        return self.expression if value is None else _number(value)


ONE = ["1"]


def _sub(a: list[str], b: list[str]):
    return [*a, *b, "-"]


ZERO = _sub(ONE, ONE)


def _neg(a: list[str]):
    return _sub(ZERO, a)


def _add(a: list[str], b: list[str]):
    return _sub(a, _neg(b))


def _plus_one(tokens: list[str]):
    return _add(tokens, ONE)


def _plus_n(n: int, tokens: list[str]):
    for _ in range(n):
        tokens = _plus_one(tokens)

    return tokens


def _evaluate(tokens: list[str]):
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


def _multiply(a: list[str], b: list[str]):
    return [*_add([*a, "ln"], [*b, "ln"]), "exp"]


def _ln(z: complex) -> complex:
    if z == 0:
        return complex(-cmath.inf, 0)
    return cmath.log(z)


def _number(n: int):
    return _plus_n(n, ZERO) if n >= 0 else _neg(_plus_n(abs(n), ZERO))


def _divide(a: list[str], b: list[str]):
    return [*_sub([*a, "ln"], [*b, "ln"]), "exp"]
