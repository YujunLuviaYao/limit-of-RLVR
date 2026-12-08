# Code execution on labelled items

| label | n | no_code | correct | wrong | error | fabricated ```output |
|---|---|---|---|---|---|---|
| A | 25 | 15 | 7 | 3 | 0 | 0 |
| B | 34 | 1 | 23 | 5 | 5 | 0 |
| C | 102 | 79 | 2 | 14 | 7 | 18 |
| D | 26 | 24 | 0 | 2 | 0 | 1 |

B items by model:

| model | B | code correct | wrong | error | no code |
|---|---|---|---|---|---|
| Qwen2.5-7B | 34 | 23 | 5 | 5 | 1 |
| SimpleRL-Zoo-7B | 0 | 0 | 0 | 0 | 0 |

| item | label | code | output |
|---|---|---|---|
| b1_0002 | B | correct | `10080` |
| b1_0008 | C | error | `timeout` |
| b1_0009 | A | correct | `3` |
| b1_0010 | B | correct | `333` |
| b1_0015 | C | wrong | `(1.4142091763836386, 1.414203489889963, 0.9999945601234606, 15.999749384378035)` |
| b1_0017 | C | wrong | `3/2` |
| b1_0020 | B | correct | `17` |
| b1_0025 | B | error | `error: TypeError: 'int' object is not callable` |
| b1_0028 | B | correct | `10.0000000000000` |
| b1_0037 | B | correct | `200.0` |
| b1_0040 | C | wrong | `504` |
| b1_0042 | B | wrong | `576` |
| b1_0044 | C | error | `error: Can't calculate derivative wrt re(k) + I*im(k).` |
| b1_0047 | B | wrong | `2` |
| b1_0048 | B | correct | `8` |
| b1_0049 | A | wrong | `Union(Interval.open(2, 2 + E), Interval.open(2 + E, 2 + exp(2)))` |
| b1_0056 | A | wrong | `(1092, {2: 2, 3: 1, 7: 1, 13: 1}, 25)` |
| b1_0058 | B | correct | `2 - 3*(-1)**(3/4)*sqrt(2) - 3*I + (-1)**(1/4)*sqrt(2)` |
| b1_0060 | B | error | `timeout` |
| b1_0067 | A | correct | `256.0` |
| b1_0071 | C | correct | `7` |
| b1_0073 | D | wrong | `[-2.00000000000000, 1.00000000000000]` |
| b1_0074 | C | wrong | `321397` |
| b1_0077 | B | error | `error: NameError: name 'repeating' is not defined` |
| b1_0079 | C | wrong | `{p: 6, q: 31, r: -1}` |
| b1_0087 | C | error | `error: IndexError: list index out of range` |
| b1_0088 | B | correct | `0` |
| b1_0090 | C | wrong | `-1.43354074736488` |
| b1_0097 | C | wrong | `4096*cos(x)**6 - 5120*cos(x)**4 + 1536*cos(x)**2 - 64` |
| b1_0099 | C | wrong | `4.0*(a**2 - (b - c)**2)/(-a**2 + b**2 + c**2)` |
| b1_0100 | C | error | `error: SyntaxError: invalid syntax` |
| b1_0101 | A | wrong | `15.0` |
| b1_0102 | C | wrong | `2.42626700822564` |
| b1_0104 | A | correct | `[5]` |
| b1_0106 | C | error | `error: No algorithms are implemented to solve equation 5*theta/2 - 2*sin(theta) ` |
| b1_0107 | B | error | `error: NameError: name 'distance_from' is not defined` |
| b1_0109 | C | wrong | `0` |
| b1_0110 | C | wrong | `inf` |
| b1_0111 | B | correct | `(1+273.99999999999824j)` |
| b1_0112 | B | correct | `2 - 3*(-1)**(3/4)*sqrt(2) - 3*I + (-1)**(1/4)*sqrt(2)` |
| b1_0114 | C | wrong | `[((-b*sin(5*x) - c*sin(3*x) - d*sin(x) + sin(x)**7)/sin(7*x), b, c, d)]` |
| b1_0119 | B | correct | `3` |
| b1_0123 | B | correct | `121` |
| b1_0126 | C | wrong | `((16, 13), 3)` |
| b1_0128 | B | wrong | `(39.56723338485317, 38.610038610038615, 39.13669064748201)` |
| b1_0129 | D | wrong | `(1.222392421336448, 8.889898876769882, 0.7712437491614222, 1.222392421336448, 1.` |
| b1_0130 | B | correct | `3` |
| b1_0134 | B | correct | `3.9999999999999996` |
| b1_0135 | A | correct | `6.0 * sqrt(2)` |
| b1_0140 | A | correct | `1/tan(x)` |
| b1_0142 | A | correct | `6` |
| b1_0143 | B | correct | `0` |
| b1_0144 | B | correct | `5` |
| b1_0147 | B | correct | `-3` |
| b1_0151 | B | correct | `(1+273.99999999999824j)` |
| b1_0153 | B | correct | `3` |
| b1_0155 | C | correct | `(15, -29)` |
| b1_0160 | B | wrong | `(7.414213562373095-3.5857864376269055j)` |
| b1_0165 | B | correct | `333` |
| b1_0167 | B | wrong | `180*acos(-b_norm*(-sqrt(6)*sqrt(5 - sqrt(5)) + 1 + sqrt(5))*(-sqrt(6)*a_minus_b_` |
| b1_0169 | B | correct | `0` |
| b1_0171 | C | error | `error: ValueError: can only solve for one symbol at a time` |
| b1_0176 | A | correct | `13/15` |
| b1_0177 | C | error | `error: No algorithms are implemented to solve equation acos(x) + acos(2*x) + aco` |
| b1_0180 | B | correct | `540` |
| b1_0181 | C | wrong | `[]` |
| b1_0185 | B | error | `timeout` |
| b1_0187 | B | correct | `9` |
