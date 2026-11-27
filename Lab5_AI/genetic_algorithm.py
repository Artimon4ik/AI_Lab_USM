import random
from dataclasses import dataclass, field

L = 4


def fitness(chromosome):
    b = int(chromosome, 2)
    x = b / (2 ** L - 1)
    return 1 - abs(2 * x - 1)


def decode(chromosome):
    return int(chromosome, 2) / (2 ** L - 1)


def random_chromosome(rng):
    return ''.join(str(rng.randint(0, 1)) for _ in range(L))


def select_parent(population, rng):
    # Турнирная селекция: выбираем лучшую из двух случайных особей.
    candidates = rng.sample(population, 2)
    return max(candidates, key=fitness)


def crossover(parent1, parent2, pc, rng):
    if rng.random() < pc:
        point = rng.randint(1, L - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2, point

    return parent1, parent2, None


def mutate(chromosome, pm, rng, individual_number):
    bits = list(chromosome)
    events = []

    for i in range(L):
        if rng.random() < pm:
            old = bits[i]
            bits[i] = '1' if old == '0' else '0'
            events.append(
                f"Мутация в особи №{individual_number}, "
                f"бит {i + 1} изменён с {old} на {bits[i]}"
            )

    return ''.join(bits), events


@dataclass
class GAResult:
    best_chromosome: str
    best_x: float
    best_fitness: float
    history: list = field(default_factory=list)
    evolution: list = field(default_factory=list)
    logs: list = field(default_factory=list)


def run_genetic_algorithm(N=4, pc=0.8, pm=0.05, G=30, seed=42):
    if not 2 <= N <= 20:
        raise ValueError("N должно быть от 2 до 20")
    if not 0 <= pc <= 1 or not 0 <= pm <= 1:
        raise ValueError("pc и pm должны быть от 0 до 1")
    if G < 30:
        raise ValueError("Количество поколений G должно быть не менее 30")

    rng = random.Random(seed)
    population = [random_chromosome(rng) for _ in range(N)]
    result = GAResult("", 0.0, float("-inf"))

    for generation in range(1, G + 1):
        scores = [fitness(ch) for ch in population]

        result.history.append({
            "Поколение": generation,
            "Минимальный fitness": min(scores),
            "Средний fitness": sum(scores) / N,
            "Максимальный fitness": max(scores),
        })

        log = [f"Поколение: {generation}", "", "Популяция:"]

        for i, (ch, score) in enumerate(zip(population, scores), 1):
            x = decode(ch)

            result.evolution.append({
                "Поколение": generation,
                "Номер особи": i,
                "Хромосома": ch,
                "Десятичное значение": int(ch, 2),
                "x": x,
                "f(x)": score,
            })

            log.append(
                f"{i}. Хромосома: {ch} | "
                f"Десятичное значение: {int(ch, 2)} | "
                f"x: {x:.4f} | fitness: {score:.4f}"
            )

            if score > result.best_fitness:
                result.best_fitness = score
                result.best_chromosome = ch
                result.best_x = x

        log.extend([
            "",
            "Статистика поколения:",
            f"- Максимальный fitness: {max(scores):.4f}",
            f"- Минимальный fitness: {min(scores):.4f}",
            f"- Средний fitness: {sum(scores) / N:.4f}",
        ])

        if generation == G:
            log.append("\nПоследнее поколение: новые потомки не создаются.")
            result.logs.append("\n".join(log))
            break

        log.append("\nСелекция, кроссовер и мутация:")

        new_population = []

        while len(new_population) < N:
            parent1 = select_parent(population, rng)
            parent2 = select_parent(population, rng)

            log.append(f"- Родитель 1: {parent1}")
            log.append(f"- Родитель 2: {parent2}")

            child1, child2, point = crossover(parent1, parent2, pc, rng)

            if point is not None:
                log.append(f"- Кроссовер выполнен: да, точка: {point}")
            else:
                log.append("- Кроссовер выполнен: нет")

            log.append(f"- Потомки до мутации: {child1}, {child2}")

            for child in (child1, child2):
                if len(new_population) >= N:
                    break

                number = len(new_population) + 1
                mutated, events = mutate(child, pm, rng, number)
                new_population.append(mutated)

                if events:
                    log.extend(f"- {event}" for event in events)
                else:
                    log.append(f"- Особь №{number}: мутации не было")

                log.append(f"- Итоговая особь №{number}: {mutated}")

        population = new_population
        result.logs.append("\n".join(log))

    return result
