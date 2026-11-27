"""Простой браузерный интерфейс для лабораторной работы."""
import time
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from search import (
    START, BIG, SMALL, is_goal, build_graph, check_path, get_actions,
    bfs, dfs, a_star, backward_bfs, mixed_search,
)

st.set_page_config(page_title="Две кружки — поиск состояний", layout="wide")
st.title("Лабораторная работа №6 - Две кружки")
st.write("Большая кружка - 4 л, малая - 3 л. Нужно получить 2 литра в большой кружке.")
st.write("Состояние (x, y): x - вода в большой кружке, y - в малой.")

graph = build_graph()
algorithms = {
    "BFS": lambda: bfs(),
    "DFS": lambda: dfs(),
    "A*": lambda: a_star(),
    "Обратный BFS": lambda: backward_bfs(graph),
    "Смешанный BFS + правило": mixed_search,
}

results = {}
for name, algorithm in algorithms.items():
    start_time = time.perf_counter()
    path, visited, max_queue = algorithm()
    elapsed = (time.perf_counter() - start_time) * 1000
    results[name] = (path, visited, max_queue, elapsed)

choice = st.selectbox("Выберите алгоритм", list(algorithms))
path, visited, max_queue, elapsed = results[choice]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Шагов", len(path) - 1 if path else "—")
c2.metric("Посещено состояний", len(visited))
c3.metric("Время (мс)", f"{elapsed:.4f}")
c4.metric("Макс. размер очереди/стека", max_queue)

st.success("Путь корректен" if check_path(path) else "Путь не найден или некорректен")
st.subheader("Последовательность действий")
actions = get_actions(path)
rows = [{"Шаг": 0, "Действие": "Начало", "Состояние": str(path[0])}] if path else []
for i, (action, state) in enumerate(zip(actions, path[1:]), start=1):
    rows.append({"Шаг": i, "Действие": action, "Состояние": str(state)})
st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

st.subheader("Граф пространства состояний")
st.caption("Жёлтый - старт, зелёный - цель, голубой - посещено алгоритмом, красные стрелки - найденный путь. Серые вершины - остальные состояния.")

fig, ax = plt.subplots(figsize=(9, 6))
path_edges = set(zip(path, path[1:]))
for state, moves in graph.items():
    for _, nxt in moves:
        if state == nxt:
            continue
        on_path = (state, nxt) in path_edges
        ax.annotate("", xy=nxt, xytext=state, arrowprops={
            "arrowstyle": "->", "color": "red" if on_path else "lightgray",
            "lw": 2.5 if on_path else 0.7,
            "connectionstyle": "arc3,rad=0.13", "shrinkA": 14, "shrinkB": 14,
        })
for state in graph:
    if state == START:
        color = "gold"
    elif is_goal(state):
        color = "lightgreen"
    elif state in visited:
        color = "lightskyblue"
    else:
        color = "white"
    ax.scatter(*state, s=900, c=color, edgecolors="black", zorder=3)
    ax.text(*state, f"{state[0]},{state[1]}", ha="center", va="center", zorder=4)
ax.set(xlabel="Вода в большой кружке (л)", ylabel="Вода в малой кружке (л)",
       xlim=(-0.5, BIG + 0.5), ylim=(-0.5, SMALL + 0.5))
ax.set_xticks(range(BIG + 1))
ax.set_yticks(range(SMALL + 1))
ax.grid(alpha=0.15)
st.pyplot(fig)
plt.close(fig)

st.subheader("Сравнение алгоритмов")
comparison = []
for name, (result_path, result_visited, result_queue, ms) in results.items():
    comparison.append({
        "Алгоритм": name,
        "Шагов": len(result_path) - 1 if result_path else "—",
        "Посещено": len(result_visited),
        "Время (мс)": round(ms, 4),
        "Макс. очередь/стек": result_queue,
        "Корректен": check_path(result_path),
    })
st.dataframe(pd.DataFrame(comparison), hide_index=True, use_container_width=True)
st.caption("Максимальный размер очереди/стека - приблизительный показатель памяти, а не расход памяти в байтах. Время зависит от компьютера и может меняться при каждом запуске.")

with st.expander("Как работают алгоритмы"):
    st.write("**BFS:** исследует состояния по уровням и находит кратчайший путь.")
    st.write("**DFS:** углубляется по одному направлению; путь не обязательно кратчайший.")
    st.write("**A*:** выбирает состояние по f = g + h, где h = 0 для цели и 1 для остальных состояний. Эвристика допустимая, но слабая.")
    st.write("**Обратный BFS:** начинает со всех состояний, где в большой кружке 2 л, и идёт по обратным переходам.")
    st.write("**Смешанный:** обычный BFS, но для (4, 0) применяет прямое правило: сначала перелить большую кружку в малую. Правило меняет порядок рассмотрения переходов, сохраняя поиск в ширину.")
