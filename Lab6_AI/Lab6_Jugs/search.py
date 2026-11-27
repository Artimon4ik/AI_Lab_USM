
"""Лабораторная работа: поиск в пространстве состояний (две кружки)."""
import heapq
from collections import deque

BIG = 4
SMALL = 3
START = (0, 0)
GOAL_X = 2


def is_goal(state):
    return state[0] == GOAL_X


def is_valid(state):
    x, y = state
    return 0 <= x <= BIG and 0 <= y <= SMALL


def get_moves(state):
    x, y = state
    moves = []
    if x < BIG:
        moves.append(("Наполнить большую", (BIG, y)))
    if y < SMALL:
        moves.append(("Наполнить малую", (x, SMALL)))
    if x > 0:
        moves.append(("Опустошить большую", (0, y)))
    if y > 0:
        moves.append(("Опустошить малую", (x, 0)))
    if y > 0 and x < BIG:
        d = min(y, BIG - x)
        moves.append(("Перелить малую в большую", (x + d, y - d)))
    if x > 0 and y < SMALL:
        d = min(x, SMALL - y)
        moves.append(("Перелить большую в малую", (x - d, y + d)))
    return moves


def build_graph():
    graph = {}
    queue = [START]
    while queue:
        state = queue.pop()
        if state in graph:
            continue
        graph[state] = get_moves(state)
        for _, nxt in graph[state]:
            queue.append(nxt)
    return graph


def check_path(path):
    if not path or path[0] != START or not is_goal(path[-1]):
        return False
    if len(path) != len(set(path)) or not all(is_valid(s) for s in path):
        return False
    for current, nxt in zip(path, path[1:]):
        if nxt not in [s for _, s in get_moves(current)]:
            return False
    return True


def restore_path(parent, end):
    path = []
    while end is not None:
        path.append(end)
        end = parent[end]
    return path[::-1]


def bfs(start=START, goal_test=is_goal):
    queue = deque([start])
    parent = {start: None}
    visited = []
    max_queue = 1
    while queue:
        state = queue.popleft()
        visited.append(state)
        if goal_test(state):
            return restore_path(parent, state), visited, max_queue
        for _, nxt in get_moves(state):
            if nxt not in parent:
                parent[nxt] = state
                queue.append(nxt)
        max_queue = max(max_queue, len(queue))
    return [], visited, max_queue


def dfs(start=START, goal_test=is_goal):
    stack = [start]
    parent = {start: None}
    visited = []
    max_stack = 1
    while stack:
        state = stack.pop()
        visited.append(state)
        if goal_test(state):
            return restore_path(parent, state), visited, max_stack
        for _, nxt in get_moves(state):
            if nxt not in parent:
                parent[nxt] = state
                stack.append(nxt)
        max_stack = max(max_stack, len(stack))
    return [], visited, max_stack


def h(state):
    """Допустимая эвристика: до нецелевого состояния нужен минимум один шаг."""
    return 0 if is_goal(state) else 1


def a_star(start=START, goal_test=is_goal):
    queue = [(h(start), 0, start)]
    parent = {start: None}
    best_g = {start: 0}
    done = set()
    visited = []
    max_queue = 1
    while queue:
        _, g, state = heapq.heappop(queue)
        if state in done:
            continue
        done.add(state)
        visited.append(state)
        if goal_test(state):
            return restore_path(parent, state), visited, max_queue
        for _, nxt in get_moves(state):
            new_g = g + 1
            if nxt not in best_g or new_g < best_g[nxt]:
                best_g[nxt] = new_g
                parent[nxt] = state
                heapq.heappush(queue, (new_g + h(nxt), new_g, nxt))
        max_queue = max(max_queue, len(queue))
    return [], visited, max_queue


def backward_bfs(graph):
    """Поиск от всех целевых состояний по обратным рёбрам."""
    reverse = {state: [] for state in graph}
    for state, moves in graph.items():
        for _, nxt in moves:
            reverse[nxt].append(state)
    goals = [state for state in graph if is_goal(state)]
    queue = deque(goals)
    next_to_goal = {state: None for state in goals}
    visited = []
    max_queue = len(queue)
    while queue:
        state = queue.popleft()
        visited.append(state)
        if state == START:
            break
        for prev in reverse[state]:
            if prev not in next_to_goal:
                next_to_goal[prev] = state
                queue.append(prev)
        max_queue = max(max_queue, len(queue))
    if START not in next_to_goal:
        return [], visited, max_queue
    path = [START]
    while not is_goal(path[-1]):
        path.append(next_to_goal[path[-1]])
    return path, visited, max_queue


def mixed_search():
    """BFS + прямое правило: из (4,0) сначала переливаем в малую кружку.
    Остальные переходы проверяются обычным BFS. Кратчайший путь сохраняется.
    """
    queue = deque([START])
    parent = {START: None}
    visited = []
    max_queue = 1
    while queue:
        state = queue.popleft()
        visited.append(state)
        if is_goal(state):
            return restore_path(parent, state), visited, max_queue
        moves = get_moves(state)
        if state == (4, 0):
            moves.sort(key=lambda move: move[1] != (1, 3))
        for _, nxt in moves:
            if nxt not in parent:
                parent[nxt] = state
                queue.append(nxt)
        max_queue = max(max_queue, len(queue))
    return [], visited, max_queue


def get_actions(path):
    actions = []
    for current, nxt in zip(path, path[1:]):
        for name, state in get_moves(current):
            if state == nxt:
                actions.append(name)
                break
    return actions
