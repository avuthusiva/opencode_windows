import math
import os
import random
import time
from datetime import datetime
from fractions import Fraction

import duckdb
import uvicorn
from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(title="Exam Paper API — 10k Multi-Topic, 3-Level Question Bank")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exam_data.duckdb")

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

TOTAL_QUESTIONS = 25
WRONG_PENALTY = 0.33
COMPLEXITY_MIX = {"Simple": 9, "Medium": 8, "Hard": 8}  # 9 + 8 + 8 = 25
QUESTIONS_PER_TOPIC = 400  # 25 topics × 400 = 10,000
COMPLEXITY_SEED_PLAN = [("Simple", 134), ("Medium", 133), ("Hard", 133)]

# 25 distinct Class 10 Mathematics topics
TOPICS = [
    "HCF and LCM",
    "Prime Factorisation",
    "Irrational Numbers",
    "Zeroes of a Polynomial",
    "Sum and Product of Zeroes",
    "Remainder Theorem",
    "Linear Equations: No Solution",
    "Linear Equations: Graphs",
    "Quadratic Equations: Nature of Roots",
    "Quadratic Equations: Irrational Roots",
    "Arithmetic Progressions: nth Term",
    "Arithmetic Progressions: Sum",
    "Triangles: Similarity",
    "Triangles: Pythagoras Theorem",
    "Coordinate Geometry: Distance",
    "Coordinate Geometry: Midpoint",
    "Coordinate Geometry: Area",
    "Trigonometry: Standard Angles",
    "Trigonometry: Identities",
    "Heights and Distances",
    "Circles: Tangents",
    "Areas of Circles and Sectors",
    "Surface Areas and Volumes",
    "Statistics: Mean",
    "Probability: Two Dice",
]


# ---------------------------------------------------------------------------
# Helper: guarantees 4 UNIQUE options and exactly 1 correct answer
# ---------------------------------------------------------------------------
def make_question(question_text, correct, distractors):
    correct_str = str(correct)
    seen = {correct_str}
    options = [correct_str]

    for d in distractors:
        value = str(d)
        if value not in seen:
            seen.add(value)
            options.append(value)
        if len(options) == 4:
            break

    step = 1
    while len(options) < 4:
        if correct_str.lstrip("-").isdigit():
            candidate = str(int(correct_str) + step)
        else:
            candidate = f"None of these {step}"
        if candidate not in seen:
            seen.add(candidate)
            options.append(candidate)
        step += 1

    random.shuffle(options)
    return question_text, options, correct_str


def coprime_pair(low=2, high=10):
    x = random.randint(low, high)
    y = random.randint(low, high)
    while math.gcd(x, y) != 1:
        y = random.randint(low, high)
    return x, y


# ---------------------------------------------------------------------------
# 25 topic generators × 3 complexity levels (Simple, Medium, Hard)
# ---------------------------------------------------------------------------
def gen_hcf_lcm(level):
    if level == "Simple":
        h = random.randint(2, 9)
        x, y = coprime_pair()
        a, b = h * x, h * y
        product, lcm = a * b, h * x * y
        q = f"If HCF({a}, {b}) = {h} and a × b = {product}, then LCM({a}, {b}) ="
        return make_question(q, lcm, [a, b, product, h * x + h * y])
    if level == "Medium":
        h = random.randint(2, 8)
        x, y = coprime_pair()
        a, lcm = h * x, h * x * y
        q = f"HCF of two numbers is {h} and their LCM is {lcm}. If one number is {a}, find the other."
        return make_question(q, h * y, [x, y, lcm // h, a * h])
    a, b, c = random.randint(1, 4), random.randint(1, 4), random.randint(1, 4)
    d, e, f = random.randint(1, 4), random.randint(1, 4), random.randint(1, 4)
    lcm = 2 ** max(a, d) * 3 ** max(b, e) * 5 ** max(c, f)
    hcf = 2 ** min(a, d) * 3 ** min(b, e) * 5 ** min(c, f)
    q = f"Find the LCM of 2^{a} × 3^{b} × 5^{c} and 2^{d} × 3^{e} × 5^{f}."
    return make_question(q, lcm, [hcf, lcm * 2, lcm // 2, 2 ** (a + d) * 3 ** (b + e) * 5 ** (c + f)])


def gen_prime_factorisation(level):
    if level == "Simple":
        a, c = random.sample(range(1, 5), 2)
        b, d = random.sample(range(1, 5), 2)
        q = f"Find the HCF of 2^{a} × 3^{b} and 2^{c} × 3^{d}."
        return make_question(
            q, 2 ** min(a, c) * 3 ** min(b, d),
            [2 ** max(a, c) * 3 ** max(b, d), 2 ** min(a, c) * 3 ** max(b, d),
             2 ** max(a, c) * 3 ** min(b, d), 2 ** (a + c) * 3 ** (b + d)],
        )
    if level == "Medium":
        a, b, c = random.randint(1, 4), random.randint(1, 3), random.randint(1, 3)
        q = f"How many positive divisors does the number 2^{a} × 3^{b} × 5^{c} have?"
        return make_question(q, (a + 1) * (b + 1) * (c + 1), [a * b * c, a + b + c, (a + 1) * (b + 1), (a + 2) * (b + 1) * (c + 1)])
    a, b, c = random.randint(1, 3), random.randint(1, 3), random.randint(1, 3)
    d, e, f = random.randint(1, 3), random.randint(1, 3), random.randint(1, 3)
    lcm = 2 ** max(a, d) * 3 ** max(b, e) * 5 ** max(c, f)
    hcf = 2 ** min(a, d) * 3 ** min(b, e) * 5 ** min(c, f)
    q = f"For 2^{a} × 3^{b} × 5^{c} and 2^{d} × 3^{e} × 5^{f}, find LCM ÷ HCF."
    return make_question(q, lcm // hcf, [lcm, hcf, lcm * hcf, 2 ** abs(a - d) + 3 ** abs(b - e) + 5 ** abs(c - f)])


def gen_irrational_numbers(level):
    if level == "Simple":
        irrational = random.choice(["√2", "√3", "√5", "√7", "√11", "√13"])
        rational = random.sample(["√4", "√9", "√16", "√25", "22/7", "0.25", "3/5", "1.5", "0"], 3)
        return make_question("Which of the following is an irrational number?", irrational, rational)
    if level == "Medium":
        a, b = random.choice([(2, 8), (3, 12), (2, 18), (5, 20), (3, 27), (2, 50)])
        correct = math.isqrt(a * b)
        q = f"Simplify √{a} × √{b}."
        return make_question(q, correct, [f"√{a * b}", correct + 1, correct - 1, a * b])
    a = random.choice([2, 3, 5, 6, 7, 10])
    b = random.choice([x for x in [2, 3, 5, 6, 7, 10] if x != a])
    q = f"Rationalise the denominator of 1 / (√{a} + √{b})."
    correct = f"(√{a} − √{b}) / {a - b}"
    return make_question(q, correct, [f"(√{a} + √{b}) / {a - b}", f"(√{a} − √{b}) / {a + b}", f"1 / ({a} − {b})", f"(√{a} − √{b}) / {abs(a - b)}"])


def gen_polynomial_zeroes(level):
    if level == "Simple":
        r1, r2 = random.randint(1, 9), random.randint(1, 9)
        s, p = r1 + r2, r1 * r2
        q = f"Find the zeroes of the polynomial x² − {s}x + {p}."
        return make_question(q, f"{r1} and {r2}", [f"-{r1} and -{r2}", f"{r1 + 1} and {r2 + 1}", f"0 and {s}", f"{r2} and {s}"])
    if level == "Medium":
        r1, r2 = random.randint(2, 9), random.randint(1, 9)
        p = r1 * r2
        q = f"If one zero of x² − {r1 + r2}x + {p} is {r1}, find the other zero."
        return make_question(q, r2, [r1, -r2, r1 + r2, p // r1 if p % r1 == 0 else p])
    r1, r2, r3 = random.sample(range(1, 8), 3)
    q = f"A cubic polynomial has zeroes {r1}, {r2} and {r3}. Find the sum of the zeroes."
    return make_question(q, r1 + r2 + r3, [r1 * r2 * r3, r1 * r2 + r2 * r3 + r3 * r1, r1 + r2, r1 + r3])


def gen_sum_product_zeroes(level):
    r1, r2 = random.randint(1, 8), random.randint(1, 8)
    s, p = r1 + r2, r1 * r2
    if level == "Simple":
        q = f"If α and β are the zeroes of x² − {s}x + {p}, find α² + β²."
        return make_question(q, s ** 2 - 2 * p, [s ** 2, s ** 2 + 2 * p, (s - 2) ** 2, p])
    if level == "Medium":
        q = f"If α and β are the zeroes of x² − {s}x + {p}, find (α − β)²."
        return make_question(q, s ** 2 - 4 * p, [s ** 2, s ** 2 + 4 * p, (s - 2) ** 2, abs(s ** 2 - 2 * p)])
    q = f"If α and β are the zeroes of x² − {s}x + {p}, find α³ + β³."
    return make_question(q, s ** 3 - 3 * p * s, [s ** 3, s ** 3 + 3 * p * s, s ** 2 - 2 * p, s ** 2 - 3 * p])


def gen_remainder_theorem(level):
    k = random.randint(1, 5)
    a, b, c = random.randint(1, 6), random.randint(1, 8), random.randint(1, 10)
    if level == "Simple":
        remainder = k ** 3 + a * k ** 2 + b * k + c
        q = f"Find the remainder when x³ + {a}x² + {b}x + {c} is divided by (x − {k})."
        return make_question(q, remainder, [remainder + 1, remainder - 1, remainder + k, c])
    if level == "Medium":
        r1, r2 = random.sample(range(1, 6), 2)
        # P(x) = (x - r1)(x - r2) + remainder
        rem = random.randint(1, 9)
        A, B = -(r1 + r2), r1 * r2 + rem
        q = f"When x² + ({A})x + {B} is divided by (x − {r1}), what is the remainder?"
        return make_question(q, rem, [rem + 1, rem - 1, r2, r1 + r2])
    # Hard: remainder ax + b when divided by (x-1)(x-2)
    r1, r2 = random.sample(range(1, 6), 2)
    v1, v2 = random.sample(range(1, 12), 2)
    # R(x) = A x + B with A r1 + B = v1, A r2 + B = v2
    A = Fraction(v1 - v2, r1 - r2)
    B = v1 - A * r1
    correct = f"{A}x + {B}"
    q = f"P(x) leaves remainders {v1} and {v2} when divided by (x − {r1}) and (x − {r2}). Find the remainder when divided by (x − {r1})(x − {r2})."
    return make_question(q, correct, [f"{B}x + {A}", f"{A}x − {B}", f"{v1 + v2}x", f"{A + 1}x + {B}"])


def gen_linear_no_solution(level):
    a, b = random.randint(1, 4), random.randint(1, 5)
    m = random.randint(2, 4)
    c1 = random.randint(1, 9)
    if level == "Simple":
        c2 = random.choice([v for v in range(1, 30) if v != m * c1])
        k = m * b
        q = f"For what value of k does {a}x + {b}y = {c1} and {m * a}x + ky = {c2} have no solution?"
        return make_question(q, k, [k + 1, k - 1, m * c1, k + a])
    if level == "Medium":
        c2 = m * c1
        k = m * b
        q = f"For what value of k does {a}x + {b}y = {c1} and {m * a}x + ky = {c2} have infinitely many solutions?"
        return make_question(q, k, [k + 1, k - 1, c2, k + a])
    c2 = m * c1
    k = random.choice([v for v in range(1, 20) if v != m * b])
    q = f"For which value of k does {a}x + {b}y = {c1} and {m * a}x + ky = {c2} have a unique solution?"
    return make_question(q, k, [m * b, k + 1, k - 1, c2])


def gen_linear_graphs(level):
    if level == "Simple":
        a, b = random.sample(range(1, 10), 2)
        q = f"The graphs of x = {a} and y = {b} intersect at the point:"
        return make_question(q, f"({a}, {b})", [f"({b}, {a})", f"({a}, -{b})", f"(-{a}, {b})", f"({a + b}, {a + b})"])
    if level == "Medium":
        x = random.randint(1, 9)
        y = random.randint(1, 9)
        s, d = x + y, x - y
        q = f"The lines x + y = {s} and x − y = {d} intersect at:"
        return make_question(q, f"({x}, {y})", [f"({y}, {x})", f"({s}, {d})", f"({x}, -{y})", f"({-x}, {y})"])
    a, b = random.randint(1, 6), random.randint(1, 6)
    c = a * b * random.randint(1, 4)
    q = f"Find the area of the triangle formed by x = 0, y = 0 and {a}x + {b}y = {c}."
    return make_question(q, f"{Fraction(c * c, 2 * a * b)} sq units",
                         [f"{Fraction(c, a)} sq units", f"{Fraction(c, b)} sq units",
                          f"{Fraction(c * c, a * b)} sq units", f"{c} sq units"])


def gen_quadratic_nature(level):
    a = random.randint(1, 4)
    b = random.randint(1, 12)
    c = random.randint(1, 10)
    if level == "Simple":
        D = b * b - 4 * a * c
        correct = "Two distinct real roots" if D > 0 else ("Two equal real roots" if D == 0 else "No real roots")
        pool = ["Two distinct real roots", "Two equal real roots", "No real roots", "Infinitely many roots"]
        return make_question(f"The equation {a}x² + {b}x + {c} = 0 has:", correct, [o for o in pool if o != correct])
    if level == "Medium":
        b = 2 * random.randint(2, 8)
        k = b * b // (4 * a)
        q = f"Find the value of k for which {a}x² + {b}x + k = 0 has equal roots."
        return make_question(q, k, [k + 1, k - 1, b * b, 4 * a * k])
    b = 2 * random.randint(2, 8)
    threshold = Fraction(b * b, 4 * a)
    q = f"For which condition on k does {a}x² + {b}x + k = 0 have no real roots?"
    correct = f"k > {threshold}"
    return make_question(q, correct, [f"k < {threshold}", f"k = {threshold}", f"k ≥ {threshold}", f"k > {b * b}"])


def gen_quadratic_irrational_roots(level):
    if level == "Simple":
        n = random.choice([2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15])
        q = f"The roots of the equation x² − {n} = 0 are:"
        return make_question(q, f"±√{n}", [f"±{n}", f"±√{2 * n}", "0 and 0", f"±{n ** 2}"])
    if level == "Medium":
        a = random.choice([2, 3, 5])
        r = random.randint(2, 7)
        n = a * r * r
        q = f"Solve {a}x² − {n} = 0."
        return make_question(q, f"±{r}", [f"±√{n}", f"±{n}", f"±{r * a}", "0 and 0"])
    p = random.randint(1, 6)
    n = random.choice([2, 3, 5, 7])
    q = f"Find the roots of (x − {p})² = {n}."
    return make_question(q, f"{p} ± √{n}", [f"{p} ± {n}", f"-{p} ± √{n}", f"{p} ± √{2 * n}", f"{p + n} and {p - n}"])


def gen_ap_nth_term(level):
    a, d = random.randint(1, 12), random.randint(2, 8)
    n = random.randint(6, 20)
    if level == "Simple":
        q = f"Find the {n}th term of the AP: {a}, {a + d}, {a + 2 * d}, ..."
        return make_question(q, a + (n - 1) * d, [a + n * d, a + (n - 2) * d, n * d, a + (n - 1) * d + 1])
    if level == "Medium":
        term = a + (n - 1) * d
        q = f"Which term of the AP {a}, {a + d}, {a + 2 * d}, ... is equal to {term}?"
        return make_question(q, f"{n}th term", [f"{n + 1}th term", f"{n - 1}th term", f"{n + 2}th term", f"{term // d}th term"])
    m = random.randint(2, 6)
    tm = a + (m - 1) * d
    tn = a + (n - 1) * d
    t_mn = a + (m + n - 1) * d
    q = f"In an AP, the {m}th term is {tm} and the {n}th term is {tn}. Find the {m + n}th term."
    return make_question(q, t_mn, [tm + tn, t_mn + d, t_mn - d, tn + d])


def gen_ap_sum(level):
    a, d = random.randint(1, 10), random.randint(2, 6)
    n = random.randint(5, 15)
    if level == "Simple":
        total = n * (2 * a + (n - 1) * d) // 2
        q = f"Find the sum of the first {n} terms of an AP whose first term is {a} and common difference is {d}."
        return make_question(q, total, [total + d, total - a, n * (a + d), total + n])
    if level == "Medium":
        n_odd = random.randint(4, 15)
        q = f"Find the sum of the first {n_odd} odd natural numbers."
        return make_question(q, n_odd ** 2, [n_odd * (n_odd + 1) // 2, n_odd * 2, (n_odd - 1) ** 2, n_odd ** 2 + 1])
    m = random.randint(2, 5)
    total = n * (2 * a + (n - 1) * d) // 2 - (m - 1) * (2 * a + (m - 2) * d) // 2
    q = f"Find the sum of terms from the {m}th to the {n}th term of an AP with a = {a} and d = {d}."
    return make_question(q, total, [total + a, total - d, n * (2 * a + (n - 1) * d) // 2, total + m * d])


def gen_triangles_similarity(level):
    p, q_num = random.sample(range(1, 8), 2)
    if level == "Simple":
        q = f"If ΔABC ~ ΔDEF and AB/DE = {p}/{q_num}, then ar(ABC)/ar(DEF) ="
        return make_question(q, f"{p * p}/{q_num * q_num}",
                             [f"{p}/{q_num}", f"{p ** 3}/{q_num ** 3}", f"{q_num * q_num}/{p * p}", "1/2"])
    if level == "Medium":
        ab = p * random.randint(2, 6)
        de = ab * q_num // p if (ab * q_num) % p == 0 else None
        if de is None:
            ab, de = p * q_num, q_num * q_num
        q = f"ΔABC ~ ΔDEF with AB/DE = {p}/{q_num}. If AB = {ab} cm, find DE."
        return make_question(q, f"{de} cm", [f"{ab * q_num // p + 1} cm", f"{ab + q_num} cm",
                                              f"{ab * p // q_num} cm", f"{de * 2} cm"])
    ar1, ar2 = p * p, q_num * q_num
    side = q_num * random.randint(2, 6)
    q = f"The areas of two similar triangles are {ar1} cm² and {ar2} cm². If a side of the first triangle is {side} cm, find the corresponding side of the second."
    correct = Fraction(side * q_num, p)
    return make_question(q, f"{correct} cm", [f"{Fraction(side * p, q_num)} cm", f"{Fraction(side * ar1, ar2)} cm",
                                               f"{side + p} cm", f"{side * 2} cm"])


def gen_pythagoras(level):
    triple = random.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (9, 12, 15), (20, 21, 29)])
    a, b, c = triple
    if level == "Simple":
        q = f"In a right-angled triangle, the two legs are {a} cm and {b} cm. Find the hypotenuse."
        return make_question(q, f"{c} cm", [f"{c + 1} cm", f"{c - 1} cm", f"{a + b} cm", f"{a * b // 2} cm"])
    if level == "Medium":
        q = f"In a right-angled triangle, the hypotenuse is {c} cm and one leg is {a} cm. Find the other leg."
        return make_question(q, f"{b} cm", [f"{a} cm", f"{c - a} cm", f"{b + 1} cm", f"{c + a} cm"])
    altitude = Fraction(a * b, c)
    q = f"In a right triangle with legs {a} cm and {b} cm and hypotenuse {c} cm, find the altitude to the hypotenuse."
    return make_question(q, f"{altitude} cm", [f"{Fraction(a + b, 2)} cm", f"{Fraction(a * b, 2)} cm",
                                                 f"{Fraction(c, 2)} cm", f"{altitude + 1} cm"])


def gen_distance_formula(level):
    dx, dy, dist = random.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15)])
    if level == "Simple":
        x1, y1 = random.randint(1, 10), random.randint(1, 10)
        x2, y2 = x1 + dx, y1 + dy
        q = f"Find the distance between the points ({x1}, {y1}) and ({x2}, {y2})."
        return make_question(q, f"{dist} units", [f"{dx + dy} units", f"{dist + 1} units", f"{abs(dx - dy)} units", f"{dist - 1} units"])
    if level == "Medium":
        q = f"Find the distance of the point ({dx}, {dy}) from the origin."
        return make_question(q, f"{dist} units", [f"{dx + dy} units", f"{dist + 1} units", f"{abs(dx - dy)} units", f"{dist - 1} units"])
    # Hard: midpoint between two points then distance from origin using a Pythagorean pair
    mx, my, md = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13)])
    x1, y1 = random.randint(1, 8), random.randint(1, 8)
    x2, y2 = 2 * mx - x1, 2 * my - y1
    q = f"Find the distance from the origin to the midpoint of ({x1}, {y1}) and ({x2}, {y2})."
    return make_question(q, f"{md} units", [f"{mx + my} units", f"{md + 1} units", f"{abs(mx - my)} units", f"{md * 2} units"])


def gen_midpoint(level):
    x1, y1 = random.randint(1, 10), random.randint(1, 10)
    x2 = x1 + 2 * random.randint(1, 6)
    y2 = y1 + 2 * random.randint(1, 6)
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    if level == "Simple":
        q = f"Find the midpoint of the line segment joining ({x1}, {y1}) and ({x2}, {y2})."
        return make_question(q, f"({mx}, {my})", [f"({x2}, {y2})", f"({mx}, {y1})", f"({x1}, {my})", f"({x1 + x2}, {y1 + y2})"])
    if level == "Medium":
        q = f"The midpoint of AB is ({mx}, {my}) and A is ({x1}, {y1}). Find the coordinates of B."
        return make_question(q, f"({x2}, {y2})", [f"({mx}, {my})", f"({x1}, {y2})", f"({x2}, {y1})", f"({2 * mx}, {2 * my})"])
    x3 = 3 * mx - x1 - x2
    y3 = 3 * my - y1 - y2
    q = f"Find the centroid of the triangle with vertices ({x1}, {y1}), ({x2}, {y2}) and ({x3}, {y3})."
    return make_question(q, f"({mx}, {my})", [f"({x2}, {y2})", f"({x1}, {y1})", f"({mx + 1}, {my + 1})", f"({2 * mx}, {2 * my})"])


def gen_coordinate_area(level):
    a, b = 2 * random.randint(1, 9), 2 * random.randint(1, 9)
    if level == "Simple":
        q = f"Find the area of the triangle with vertices (0, 0), ({a}, 0) and (0, {b})."
        return make_question(q, f"{a * b // 2} sq units", [f"{a * b} sq units", f"{a + b} sq units", f"{a * b // 4} sq units", f"{2 * a * b} sq units"])
    if level == "Medium":
        x1, y1 = random.randint(1, 6), random.randint(1, 6)
        q = f"Find the area of the triangle with vertices ({x1}, {y1}), ({x1 + a}, {y1}) and ({x1}, {y1 + b})."
        return make_question(q, f"{a * b // 2} sq units", [f"{a * b} sq units", f"{a + b} sq units", f"{a * b // 4} sq units", f"{2 * a * b} sq units"])
    x1, y1, x2, y2, x3, y3 = 1, 1, random.randint(4, 9), 1, 1, random.randint(4, 9)
    area = Fraction(abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)), 2)
    q = f"Find the area of the triangle with vertices ({x1}, {y1}), ({x2}, {y2}) and ({x3}, {y3})."
    return make_question(q, f"{area} sq units", [f"{area * 2} sq units", f"{area / 2} sq units",
                                                  f"{area + 1} sq units", f"{x2 * y3} sq units"])


def gen_trig_standard_angles(level):
    if level == "Simple":
        if random.random() < 0.5:
            angle, correct = random.choice([("0°", "0"), ("30°", "1/2"), ("45°", "1/√2"), ("60°", "√3/2"), ("90°", "1")])
            fn = random.choice(["sin", "cos"])
            pool = ["0", "1/2", "1/√2", "√3/2", "1"]
        else:
            angle, correct = random.choice([("0°", "0"), ("30°", "1/√3"), ("45°", "1"), ("60°", "√3")])
            fn = "tan"
            pool = ["0", "1/√3", "1", "√3", "undefined"]
        return make_question(f"The value of {fn} {angle} is:", correct, random.sample([v for v in pool if v != correct], 3))
    if level == "Medium":
        A, B = random.choice([("30°", "60°"), ("45°", "45°"), ("0°", "90°"), ("60°", "30°")])
        # sin(A+B) = sinA cosB + cosA sinB
        total = {"0°": "0", "30°": "1/2", "45°": "1/√2", "60°": "√3/2", "90°": "1"}
        s = int(A[:-1]) + int(B[:-1])
        correct = total[f"{s}°"]
        q = f"Evaluate sin {A} cos {B} + cos {A} sin {B}."
        return make_question(q, correct, [v for v in ["0", "1/2", "1/√2", "√3/2", "1", "√3"] if v != correct][:3])
    A = random.choice(["30°", "45°", "60°"])
    # sin²A + cos²A − tan²A = 1 − tan²A
    tan_sq = {"30°": Fraction(1, 3), "45°": 1, "60°": 3}[A]
    correct_val = str(1 - tan_sq)
    q = f"Evaluate sin²{A} + cos²{A} − tan²{A}."
    return make_question(q, correct_val, ["0", "1", "2", "-1", "1/2"])


def gen_trig_identities(level):
    if level == "Simple":
        variant = random.randint(0, 2)
        if variant == 0:
            return make_question("The value of sin²θ + cos²θ is:", "1", ["0", "2", "-1", "tan²θ"])
        if variant == 1:
            return make_question("The value of sec²θ − tan²θ is:", "1", ["0", "2", "-1", "cos²θ"])
        return make_question("Simplify (1 + sinθ)(1 − sinθ):", "cos²θ", ["sin²θ", "1 + sin²θ", "1 − cos²θ", "cosθ"])
    if level == "Medium":
        variant = random.randint(0, 1)
        if variant == 0:
            return make_question("Simplify secθ (1 + sinθ)(1 − sinθ):", "cosθ", ["sinθ", "secθ", "cos²θ", "1"])
        return make_question("Simplify (1 − cos²θ) / sin²θ:", "1", ["0", "sin²θ", "cos²θ", "tan²θ"])
    variant = random.randint(0, 1)
    if variant == 0:
        return make_question("Simplify tanθ + cotθ:", "1 / (sinθ cosθ)", ["1", "sinθ cosθ", "secθ + cosecθ", "tan²θ"])
    return make_question("Simplify sinθ / (1 + cosθ) + (1 + cosθ) / sinθ:", "2 cosecθ", ["2 secθ", "2 sinθ", "cosecθ", "2"])


def gen_heights_distances(level):
    if level == "Simple":
        distance, angle, correct, distractors = random.choice([
            (30, "30°", "10√3 m", ["30√3 m", "30 m", "10 m"]),
            (30, "60°", "30√3 m", ["10√3 m", "30 m", "60 m"]),
            (20, "45°", "20 m", ["10 m", "20√3 m", "40 m"]),
            (40, "45°", "40 m", ["20 m", "40√3 m", "80 m"]),
        ])
        q = f"From a point {distance} m away from the foot of a tower, the angle of elevation of its top is {angle}. Find the height of the tower."
        return make_question(q, correct, distractors)
    if level == "Medium":
        height, angle, shadow = random.choice([
            (10, "30°", "10√3 m"), (20, "45°", "20 m"), (10, "60°", "10/√3 m"), (30, "60°", "10√3 m")
        ])
        q = f"A pole {height} m tall casts a shadow on the ground when the sun's angle of elevation is {angle}. Find the shadow length."
        return make_question(q, shadow, [f"{height} m", f"{2 * height} m", f"{height}√3 m", f"{height // 2} m"])
    # Hard: two observation points on same line, height found from angles
    h = random.choice([10, 20, 30])
    d1 = h  # angle 45° at distance h
    d2 = h * 3  # angle 30° at distance 3h
    q = f"The angle of elevation of a tower's top from two points on the same straight line are 45° and 30°. If the nearer point is {d1} m from the foot, find the height of the tower."
    return make_question(q, f"{h} m", [f"{d2} m", f"{h * 2} m", f"{Fraction(h, 2)} m", f"{h}√3 m"])


def gen_circles_tangents(level):
    x = random.randint(3, 20)
    if level == "Simple":
        q = f"From an external point P, two tangents PA and PB are drawn to a circle. If PA = {x} cm, find the length of PB."
        return make_question(q, f"{x} cm", [f"{2 * x} cm", f"{x // 2} cm", f"{x * x} cm", f"{x + 1} cm"])
    if level == "Medium":
        angle = random.choice([60, 80, 100, 120, 140])
        q = f"Two tangents are drawn from an external point P to a circle with centre O. If ∠POA = {angle // 2}°, find the angle between the two tangents."
        return make_question(q, f"{180 - angle}°", [f"{angle}°", f"{angle // 2}°", f"{90 + angle // 2}°", f"{180 - angle // 2}°"])
    r, t, op = random.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
    q = f"From a point P at distance {op} cm from the centre O of a circle of radius {r} cm, a tangent PA is drawn. Find PA."
    return make_question(q, f"{t} cm", [f"{op} cm", f"{r} cm", f"{t + 1} cm", f"{op - r} cm"])


def gen_circle_areas(level):
    r = random.randint(2, 14)
    if level == "Simple":
        q = f"Find the area of a circle of radius {r} cm."
        return make_question(q, f"{r * r}π cm²", [f"{2 * r}π cm²", f"{r}π cm²", f"{4 * r * r}π cm²", f"{r * r} cm²"])
    if level == "Medium":
        angle = random.choice([30, 45, 60, 90, 120, 180])
        sector = Fraction(angle * r * r, 360)
        others = [a for a in [30, 45, 60, 90, 120, 180] if a != angle]
        q = f"Find the area of a sector of a circle with radius {r} cm and central angle {angle}°."
        return make_question(q, f"{sector}π cm²", [f"{Fraction(a * r * r, 360)}π cm²" for a in random.sample(others, 3)])
    R = r + random.randint(2, 6)
    q = f"Find the area of a ring (annulus) with outer radius {R} cm and inner radius {r} cm."
    return make_question(q, f"{R * R - r * r}π cm²", [f"{R * R + r * r}π cm²", f"{(R - r) ** 2}π cm²",
                                                       f"{2 * (R + r)}π cm²", f"{R * R - r * r} cm²"])


def gen_surface_volumes(level):
    r, h = random.randint(2, 9), random.randint(3, 12)
    if level == "Simple":
        q = f"Find the volume of a cylinder of radius {r} cm and height {h} cm."
        return make_question(q, f"{r * r * h}π cm³", [f"{2 * r * h}π cm³", f"{2 * r * (r + h)}π cm³", f"{r * h}π cm³", f"{r * r}π cm³"])
    if level == "Medium":
        q = f"Find the curved surface area of a cylinder of radius {r} cm and height {h} cm."
        return make_question(q, f"{2 * r * h}π cm²", [f"{r * r * h}π cm²", f"{2 * r * (r + h)}π cm²",
                                                        f"{r * h}π cm²", f"{2 * r * r}π cm²"])
    H = random.randint(3, 12)
    q = f"A solid is a cylinder of radius {r} cm and height {h} cm surmounted by a cone of the same radius and height {H} cm. Find the total volume."
    correct = f"{r * r * h + r * r * H // 3}π cm³" if (r * r * H) % 3 == 0 else f"{Fraction(3 * r * r * h + r * r * H, 3)}π cm³"
    return make_question(q, correct, [f"{r * r * (h + H)}π cm³", f"{2 * r * (h + H)}π cm³",
                                       f"{r * r * h}π cm³", f"{2 * r * r * (r + h + H)}π cm³"])


def gen_statistics_mean(level):
    if level == "Simple":
        values = random.sample(range(2, 20), 5)
        values[-1] += (5 - sum(values) % 5) % 5
        mean = sum(values) // 5
        q = f"Find the mean of the observations: {', '.join(str(v) for v in values)}."
        return make_question(q, mean, [mean + 1, mean - 1, sum(values), mean + 2])
    if level == "Medium":
        n = random.randint(4, 6)
        mean = random.randint(5, 15)
        values = [random.randint(2, 20) for _ in range(n - 1)]
        missing = n * mean - sum(values)
        if missing < 1:
            missing += n * 2
            mean += 2
        values.append(missing)
        q = f"The mean of {n} observations is {mean}. If {n - 1} of them are {', '.join(str(v) for v in values[:-1])}, find the missing observation."
        return make_question(q, missing, [mean, missing + 1, missing - 1, sum(values) - missing])
    n1, n2 = random.randint(3, 8), random.randint(3, 8)
    m1, m2 = random.randint(4, 12), random.randint(4, 12)
    combined = Fraction(n1 * m1 + n2 * m2, n1 + n2)
    q = f"Group A has {n1} students with mean {m1} marks and Group B has {n2} students with mean {m2} marks. Find the combined mean."
    return make_question(q, str(combined), [str(m1 + m2), str(Fraction(m1 + m2, 2)),
                                             str(combined + 1), str(Fraction(n1 * m1, n1 + n2))])


def gen_probability_dice(level):
    counts = {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 5, 9: 4, 10: 3, 11: 2, 12: 1}
    if level == "Simple":
        total = random.randint(2, 12)
        correct = f"{Fraction(counts[total], 36)}"
        others = random.sample([s for s in counts if counts[s] != counts[total]], 3)
        q = f"Two fair dice are thrown together. What is the probability of getting a sum of {total}?"
        return make_question(q, correct, [f"{Fraction(counts[s], 36)}" for s in others])
    if level == "Medium":
        total = random.randint(2, 12)
        correct = f"{Fraction(36 - counts[total], 36)}"
        others = random.sample([s for s in counts if counts[s] != counts[total]], 3)
        q = f"Two fair dice are thrown. What is the probability of NOT getting a sum of {total}?"
        return make_question(q, correct, [f"{Fraction(counts[s], 36)}" for s in others] + ["1/2", "0"])
    q = "Three fair coins are tossed together. What is the probability of getting at least one head?"
    return make_question(q, "7/8", ["1/8", "3/8", "1/2", "1"])


GENERATORS = [
    gen_hcf_lcm,
    gen_prime_factorisation,
    gen_irrational_numbers,
    gen_polynomial_zeroes,
    gen_sum_product_zeroes,
    gen_remainder_theorem,
    gen_linear_no_solution,
    gen_linear_graphs,
    gen_quadratic_nature,
    gen_quadratic_irrational_roots,
    gen_ap_nth_term,
    gen_ap_sum,
    gen_triangles_similarity,
    gen_pythagoras,
    gen_distance_formula,
    gen_midpoint,
    gen_coordinate_area,
    gen_trig_standard_angles,
    gen_trig_identities,
    gen_heights_distances,
    gen_circles_tangents,
    gen_circle_areas,
    gen_surface_volumes,
    gen_statistics_mean,
    gen_probability_dice,
]


# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------
def get_connection():
    for attempt in range(15):
        try:
            return duckdb.connect(DB_FILE)
        except Exception as error:
            if "lock" in str(error).lower() and attempt < 14:
                time.sleep(0.2)
                continue
            raise


def init_db():
    con = get_connection()

    existing_tables = {
        r[0] for r in con.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main'"
        ).fetchall()
    }
    if "questions_bank" in existing_tables:
        qb_cols = {r[0] for r in con.execute("DESCRIBE questions_bank").fetchall()}
        alloc_cols = (
            {r[0] for r in con.execute("DESCRIBE student_allocated_questions").fetchall()}
            if "student_allocated_questions" in existing_tables else set()
        )
        if "complexity" not in qb_cols or "complexity" not in alloc_cols:
            print("Old schema found — rebuilding question bank with complexity...")
            for table in ["student_answers", "student_allocated_questions", "questions_bank"]:
                if table in existing_tables:
                    con.execute(f"DROP TABLE {table}")

    con.execute("""
        CREATE TABLE IF NOT EXISTS students (
            hall_ticket VARCHAR PRIMARY KEY,
            name VARCHAR,
            email VARCHAR,
            password_hash VARCHAR NOT NULL
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS questions_bank (
            id INTEGER PRIMARY KEY,
            topic VARCHAR NOT NULL,
            complexity VARCHAR NOT NULL,
            question TEXT NOT NULL,
            option_a VARCHAR NOT NULL,
            option_b VARCHAR NOT NULL,
            option_c VARCHAR NOT NULL,
            option_d VARCHAR NOT NULL,
            correct_answer VARCHAR NOT NULL
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS student_allocated_questions (
            hall_ticket VARCHAR,
            question_id INTEGER,
            question_order INTEGER,
            topic VARCHAR,
            complexity VARCHAR
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS student_answers (
            hall_ticket VARCHAR,
            question_id INTEGER,
            selected_answer VARCHAR,
            is_correct BOOLEAN,
            submitted_at TIMESTAMP
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            hall_ticket VARCHAR,
            score DOUBLE,
            percent DOUBLE,
            grade VARCHAR,
            submitted_at TIMESTAMP
        )
    """)

    count = con.execute("SELECT COUNT(*) FROM questions_bank").fetchone()[0]
    if count < 10000:
        print("Seeding 10,000 questions (25 topics × Simple/Medium/Hard)...")
        seeded = []
        qid = 1
        for topic, generator in zip(TOPICS, GENERATORS):
            for level, qty in COMPLEXITY_SEED_PLAN:
                for _ in range(qty):
                    q_text, options, correct = generator(level)
                    assert len(set(options)) == 4, f"Duplicate options in question {qid}"
                    assert correct in options, f"Correct answer missing in question {qid}"
                    seeded.append((qid, topic, level, q_text, options[0], options[1], options[2], options[3], correct))
                    qid += 1

        con.executemany(
            "INSERT INTO questions_bank VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            seeded,
        )
        print(f"Successfully seeded {qid - 1} questions!")
    con.close()


init_db()


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------
class SignupRequest(BaseModel):
    name: str = Field(..., min_length=1)
    hall_ticket: str = Field(..., min_length=5)
    email: EmailStr
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    hall_ticket: str = Field(..., min_length=5)
    password: str


class SubmitExamRequest(BaseModel):
    hall_ticket: str
    answers: dict


# ---------------------------------------------------------------------------
# API endpoints
# ---------------------------------------------------------------------------
@app.post("/api/signup")
def signup(data: SignupRequest):
    con = get_connection()
    try:
        # Check if hall_ticket already exists
        existing = con.execute(
            "SELECT hall_ticket FROM students WHERE hall_ticket = ?",
            [data.hall_ticket]
        ).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="Hall ticket already registered")

        password_hash = pwd_context.hash(data.password)
        con.execute(
            "INSERT INTO students (hall_ticket, name, email, password_hash) VALUES (?, ?, ?, ?)",
            [data.hall_ticket, data.name, data.email, password_hash],
        )
        return {"status": "success", "message": "Account created successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {e}")
    finally:
        con.close()


@app.post("/api/login")
def login(data: LoginRequest):
    con = get_connection()
    try:
        # Verify user exists and password matches
        user = con.execute(
            "SELECT name, password_hash FROM students WHERE hall_ticket = ?",
            [data.hall_ticket]
        ).fetchone()

        if not user or not pwd_context.verify(data.password, user[1]):
            raise HTTPException(
                status_code=401,
                detail="Invalid hall ticket or password"
            )

        name = user[0]

        # 25 distinct topics, and a shuffled complexity mix of 9 Simple, 8 Medium, 8 Hard
        chosen_topics = [
            r[0] for r in con.execute(
                "SELECT DISTINCT topic FROM questions_bank ORDER BY RANDOM() LIMIT 25"
            ).fetchall()
        ]
        complexity_order = []
        for level, qty in COMPLEXITY_MIX.items():
            complexity_order.extend([level] * qty)
        random.shuffle(complexity_order)

        con.execute("DELETE FROM student_allocated_questions WHERE hall_ticket = ?", [data.hall_ticket])

        allocations = []
        for order, (topic, level) in enumerate(zip(chosen_topics, complexity_order), 1):
            q_id = con.execute(
                "SELECT id FROM questions_bank WHERE topic = ? AND complexity = ? ORDER BY RANDOM() LIMIT 1",
                [topic, level],
            ).fetchone()[0]
            allocations.append((data.hall_ticket, q_id, order, topic, level))

        con.executemany(
            "INSERT INTO student_allocated_questions VALUES (?, ?, ?, ?, ?)",
            allocations,
        )
        return {
            "status": "success",
            "message": f"Welcome, {name}! 25 questions (9 Simple, 8 Medium, 8 Hard) from 25 topics allocated.",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {e}")
    finally:
        con.close()


@app.get("/api/exam-questions/{hall_ticket}")
def get_exam_questions(hall_ticket: str):
    con = get_connection()
    try:
        rows = con.execute("""
            SELECT q.id, q.topic, q.complexity, q.question,
                   q.option_a, q.option_b, q.option_c, q.option_d,
                   a.question_order
            FROM student_allocated_questions a
            JOIN questions_bank q ON a.question_id = q.id
            WHERE a.hall_ticket = ?
            ORDER BY a.question_order
        """, [hall_ticket]).fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="No questions allocated. Please login first.")

        questions = [
            {
                "order": order,
                "id": q_id,
                "topic": topic,
                "complexity": complexity,
                "question": q_text,
                "options": [oa, ob, oc, od],
            }
            for q_id, topic, complexity, q_text, oa, ob, oc, od, order in rows
        ]
        return {"questions": questions}
    finally:
        con.close()


@app.post("/api/submit-exam")
def submit_exam(data: SubmitExamRequest):
    con = get_connection()
    try:
        allocated = con.execute("""
            SELECT a.question_order, q.id, q.correct_answer
            FROM student_allocated_questions a
            JOIN questions_bank q ON a.question_id = q.id
            WHERE a.hall_ticket = ?
            ORDER BY a.question_order
        """, [data.hall_ticket]).fetchall()

        if not allocated:
            raise HTTPException(status_code=404, detail="Session not found.")

        correct_count = 0
        wrong_count = 0
        now = datetime.now()

        con.execute("DELETE FROM student_answers WHERE hall_ticket = ?", [data.hall_ticket])

        answer_records = []
        for order, q_id, correct_ans in allocated:
            selected = data.answers.get(f"q{order}", None)
            is_correct = (selected == correct_ans)

            if selected:
                if is_correct:
                    correct_count += 1
                else:
                    wrong_count += 1

            answer_records.append((data.hall_ticket, q_id, selected or "", is_correct, now))

        con.executemany("INSERT INTO student_answers VALUES (?, ?, ?, ?, ?)", answer_records)

        score = max(0.0, round(correct_count - wrong_count * WRONG_PENALTY, 2))
        percent = round((score / TOTAL_QUESTIONS) * 100, 2)

        if percent >= 70:
            grade = "A"
        elif percent >= 60:
            grade = "B"
        elif percent >= 50:
            grade = "C"
        elif percent >= 35:
            grade = "D"
        else:
            grade = "Fail"

        con.execute(
            "INSERT INTO submissions VALUES (?, ?, ?, ?, ?)",
            [data.hall_ticket, score, percent, grade, now],
        )

        return {
            "status": "success",
            "score": score,
            "max_score": TOTAL_QUESTIONS,
            "percent": percent,
            "grade": grade,
            "correct": correct_count,
            "wrong": wrong_count,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        con.close()


@app.get("/api/all-results")
def get_all_results():
    con = get_connection()
    try:
        rows = con.execute("""
            SELECT s.name, s.hall_ticket, sub.score, sub.percent, sub.grade, sub.submitted_at
            FROM submissions sub
            JOIN students s ON sub.hall_ticket = s.hall_ticket
            ORDER BY sub.submitted_at DESC
        """).fetchall()
        return {
            "results": [
                {
                    "name": r[0], "hall_ticket": r[1], "score": r[2],
                    "percent": r[3], "grade": r[4], "submitted_at": str(r[5]),
                }
                for r in rows
            ]
        }
    finally:
        con.close()


app.mount("/", StaticFiles(directory=BASE_DIR, html=True), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
