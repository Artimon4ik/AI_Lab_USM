"""Mamdani fuzzy inference for a teaching weather example (not a meteorological forecast)."""
from dataclasses import dataclass
import numpy as np

DOMAINS = {
    'temperature': np.linspace(-20, 40, 601),
    'humidity': np.linspace(0, 100, 1001),
    'pressure': np.linspace(950, 1050, 1001),
    'rain': np.linspace(0, 100, 1001),
}
LABELS = {
    'temperature': {'low': 'Низкая', 'medium': 'Умеренная', 'high': 'Высокая'},
    'humidity': {'low': 'Низкая', 'medium': 'Средняя', 'high': 'Высокая'},
    'pressure': {'low': 'Низкое', 'medium': 'Среднее', 'high': 'Высокое'},
    'rain': {'low': 'Низкая', 'medium': 'Средняя', 'high': 'Высокая'},
}

def triangle(x, a, b, c):
    x = np.asarray(x, dtype=float)
    left = np.clip((x-a)/(b-a), 0, 1) if b != a else (x >= b).astype(float)
    right = np.clip((c-x)/(c-b), 0, 1) if c != b else (x <= b).astype(float)
    return np.minimum(left, right)

def trapezoid(x, a, b, c, d):
    x = np.asarray(x, dtype=float)
    left = np.clip((x-a)/(b-a), 0, 1) if b != a else (x >= b).astype(float)
    right = np.clip((d-x)/(d-c), 0, 1) if d != c else (x <= c).astype(float)
    return np.minimum(left, right)

FUNCTIONS = {
    'temperature': {
        'low': lambda x: trapezoid(x, -20, -20, 0, 15),
        'medium': lambda x: triangle(x, 5, 20, 30),
        'high': lambda x: trapezoid(x, 22, 32, 40, 40),
    },
    'humidity': {
        'low': lambda x: trapezoid(x, 0, 0, 25, 50),
        'medium': lambda x: triangle(x, 30, 55, 80),
        'high': lambda x: trapezoid(x, 60, 80, 100, 100),
    },
    'pressure': {
        'low': lambda x: trapezoid(x, 950, 950, 980, 1005),
        'medium': lambda x: triangle(x, 990, 1015, 1040),
        'high': lambda x: trapezoid(x, 1025, 1040, 1050, 1050),
    },
    'rain': {
        'low': lambda x: trapezoid(x, 0, 0, 15, 40),
        'medium': lambda x: triangle(x, 25, 50, 75),
        'high': lambda x: trapezoid(x, 60, 85, 100, 100),
    },
}

# (human-readable rule, expression tree, output term). AND=min, OR=max.
RULES = [
    ('Температура низкая И влажность высокая', ('and', ('temperature','low'), ('humidity','high')), 'high'),
    ('Температура умеренная И влажность высокая', ('and', ('temperature','medium'), ('humidity','high')), 'high'),
    ('Температура высокая И давление высокое', ('and', ('temperature','high'), ('pressure','high')), 'low'),
    ('Температура высокая И влажность низкая', ('and', ('temperature','high'), ('humidity','low')), 'low'),
    ('Давление низкое И влажность высокая', ('and', ('pressure','low'), ('humidity','high')), 'high'),
    ('Давление среднее И влажность средняя', ('and', ('pressure','medium'), ('humidity','medium')), 'medium'),
    ('Температура низкая И давление низкое', ('and', ('temperature','low'), ('pressure','low')), 'high'),
    ('Температура умеренная И давление высокое', ('and', ('temperature','medium'), ('pressure','high')), 'low'),
    ('Температура высокая И влажность средняя', ('and', ('temperature','high'), ('humidity','medium')), 'medium'),
    ('Влажность низкая ИЛИ давление высокое', ('or', ('humidity','low'), ('pressure','high')), 'low'),
    # Additional coverage rule for low humidity and low pressure, when other rules may be inactive.
    ('Влажность средняя И температура низкая', ('and', ('humidity','medium'), ('temperature','low')), 'medium'),
]

@dataclass
class Result:
    score: float
    category: str
    memberships: dict
    rule_strengths: list
    aggregated: np.ndarray
    clipped: dict

def _evaluate(node, memberships):
    if len(node) == 2:
        return memberships[node[0]][node[1]]
    operator, a, b = node
    va, vb = _evaluate(a, memberships), _evaluate(b, memberships)
    return min(va, vb) if operator == 'and' else max(va, vb)

def calculate(temperature: float, humidity: float, pressure: float) -> Result:
    values = {'temperature': float(temperature), 'humidity': float(humidity), 'pressure': float(pressure)}
    for key, (minimum, maximum) in {
        'temperature': (-20, 40), 'humidity': (0, 100), 'pressure': (950, 1050)
    }.items():
        if not np.isfinite(values[key]) or not minimum <= values[key] <= maximum:
            raise ValueError(f'{key}: значение должно быть от {minimum} до {maximum}')
    memberships = {
        variable: {term: float(fn(np.array([values[variable]]))[0]) for term, fn in FUNCTIONS[variable].items()}
        for variable in values
    }
    strengths = [(description, output, _evaluate(expression, memberships)) for description, expression, output in RULES]
    x = DOMAINS['rain']
    clipped = {term: np.zeros_like(x) for term in FUNCTIONS['rain']}
    for _, output, strength in strengths:
        clipped[output] = np.maximum(clipped[output], np.minimum(strength, FUNCTIONS['rain'][output](x)))
    aggregated = np.maximum.reduce(list(clipped.values()))
    area = np.trapezoid(aggregated, x) if hasattr(np, 'trapezoid') else np.trapz(aggregated, x)
    if area <= 1e-12:
        raise ValueError('Ни одно правило не сработало: невозможно выполнить дефаззификацию.')
    moment = np.trapezoid(x * aggregated, x) if hasattr(np, 'trapezoid') else np.trapz(x * aggregated, x)
    score = float(moment / area)
    category = 'Низкая' if score < 35 else 'Средняя' if score < 65 else 'Высокая'
    return Result(score, category, memberships, strengths, aggregated, clipped)
