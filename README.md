# impractical-calculator

Scientific calculator built from a minimal key set, after the Numberphile video
[A Two-Button Scientific Calculator](https://www.youtube.com/watch?v=LxVW3b8jVdE)
and the paper
[All elementary functions from a single binary operator](https://arxiv.org/abs/2603.21852)
(Odrzywołek, 2026). Both calculators are RPN:

- four-key: `1`, `exp`, `ln`, `-`
- two-key: `1`, `eml(x, y) = exp(x) - ln(y)`

## Usage

```python
from calculators import EMLCalculator, FourKeyCalculator

calc = FourKeyCalculator()
calc.one()        # prints: 1
calc.exp()        # prints: 1 exp
calc.compute()    # 2.718281828459045

calc.clear()
calc.add(2, 3)    # prints the expression, 41 tokens
calc.compute()    # 5.0

two = EMLCalculator()
two.add(2, 3)     # 201 tokens, only "1" and "eml"
two.compute()     # 5.0
```

`display()` prints the expression after every key press or operation.
Operands are an `int`, a `Fraction`, a constant (`"e"`, `"i"`, `"pi"`,
`"phi"`) or `None`, which means the current expression.

## Supported

| Kind | Methods |
|---|---|
| Keys (four-key) | `one`, `exp`, `ln`, `minus` |
| Keys (two-key) | `one`, `eml` |
| Arithmetic | `add`, `subtract`, `times`, `divide`, `pow`, `log_n` |
| Algebraic | `neg`, `half`, `inv`, `sqr`, `sqrt`, `abs`, `max`, `min`, `avg`, `hypot` |
| Trig | `trig("sin" \| "cos" \| "tan" \| "sec" \| "csc" \| "cot", x)` |
| Hyperbolic | `trig_h("sinh" \| "cosh" \| "tanh" \| "sech" \| "csch" \| "coth", x)` |
| Inverse trig | `a_trig("asin" \| "acos" \| "atan" \| "asec" \| "acsc" \| "acot", x)` |
| Other | `sigmoid`, `compute`, `clear`, `display` |

## How it works

- An expression is a list of RPN tokens, evaluated on a stack.
- Derivations are pure functions on token lists (`add`, `multiply`,
  `power`, ...) over three primitives: `exp`, `ln`, `minus`.
- A `Keys` set defines the primitives. `FOUR` emits its tokens directly.
  `EML` uses the following identities:

  ```
  exp(x)      = eml(x, 1)
  ln(x)       = eml(1, eml(eml(1, x), 1))
  minus(x, y) = eml(ln(x), exp(y))
  ```

- The rest follows from those: `x * y = exp(ln x + ln y)`,
  `x ^ y = exp(y * ln x)`, trig from Euler's formula, inverse trig by solving
  for `e^(i*theta)`.
- Both calculators share a base class and differ only in their `Keys`.
- Evaluation uses `cmath`. Intermediate values may be complex, a complex final
  result raises `ValueError`.
- The math was derived by me, then checked and verified against the paper's
  derivations.

## Limits

- Floating point: results carry rounding error, compare with a tolerance.
- Overflow: the two-key `minus(x, y) = eml(ln x, exp y)` evaluates `exp(y)`,
  so subtracting a number above ~709 (`ln` of the largest float) raises
  `OverflowError`. The four-key calculator only overflows when `exp` does.
- Length: an integer `n` costs O(n) tokens. The two-key version is about 5x
  longer than the four-key one (`add(2, 3)`: 41 vs 201 tokens, `sin(1)`:
  230 vs 1115).
- `ln(0) = -inf`. Zeros keep their sign, which selects the branch of `ln`.
  Non-finite results are returned as is: `1/0 = inf`, `0/0 = nan`,
  `0^0 = nan`, `inv(0) = inf`. `0^-1` raises `math domain error`.
- Principal branch throughout. `asin` and `acos` raise for `|x| > 1`, `tan`
  raises within rounding distance of pi/2. `acot(x) = atan(1/x)`.
- Derivations read a module-level active key set (`logic.keys`), set by each
  calculator through `set_keys` when it builds or reads an expression.
  Calling a `logic` function directly uses whichever calculator ran last.

## Structure

```
models.py        types, Keys, the FOUR and EML key sets
logic.py         active key set, derivations, evaluator
calculators.py   FourKeyCalculator, EMLCalculator
```
