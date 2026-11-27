import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from genetic_algorithm import run_genetic_algorithm, fitness, decode

st.set_page_config(
    page_title="Генетический алгоритм | Лабораторная №5",
    page_icon="",
    layout="wide"
)

st.title("Генетический алгоритм")
st.subheader("Лабораторная работа №5 — Вариант №8")

st.latex(r"f(x)=1-|2x-1|,\quad x\in[0,1]")

st.info(
    "Цель: найти максимум функции с помощью генетического алгоритма. "
    "Длина хромосомы L = 4 бита."
)

st.sidebar.header("Параметры алгоритма")

N = st.sidebar.slider("Размер популяции (N)", 2, 20, 4)
pc = st.sidebar.slider("Вероятность кроссовера (pc)", 0.0, 1.0, 0.8, 0.05)
pm = st.sidebar.slider("Вероятность мутации (pm)", 0.0, 1.0, 0.05, 0.01)
G = st.sidebar.slider("Количество поколений (G)", 30, 200, 30)
seed = st.sidebar.number_input(
    "Случайное зерно (seed)",
    min_value=0,
    value=42
)

if st.sidebar.button("Запустить алгоритм", type="primary"):
    st.session_state["result"] = run_genetic_algorithm(
        N=N, pc=pc, pm=pm, G=G, seed=int(seed)
    )

if "result" in st.session_state:
    result = st.session_state["result"]

    st.divider()
    st.header("Лучшее найденное решение")

    col1, col2, col3 = st.columns(3)
    col1.metric("Лучшая хромосома", result.best_chromosome)
    col2.metric("Значение x*", f"{result.best_x:.4f}")
    col3.metric("Максимальный fitness", f"{result.best_fitness:.4f}")

    tab1, tab2, tab3, tab4 = st.tabs([
        "График fitness",
        "Таблицы",
        "Подробные логи",
        "Эксперименты"
    ])

    with tab1:
        history = pd.DataFrame(result.history)

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(
            history["Поколение"],
            history["Максимальный fitness"],
            label="Максимальный fitness"
        )
        ax.plot(
            history["Поколение"],
            history["Средний fitness"],
            label="Средний fitness",
            linestyle="--"
        )
        ax.set_xlabel("Поколение")
        ax.set_ylabel("Fitness")
        ax.set_title("Изменение fitness по поколениям")
        ax.grid(alpha=0.3)
        ax.legend()

        st.pyplot(fig)
        plt.close(fig)

    with tab2:
        st.subheader("Статистика поколений")
        st.dataframe(
            pd.DataFrame(result.history),
            use_container_width=True
        )

        st.subheader("Таблица эволюции популяции")
        st.dataframe(
            pd.DataFrame(result.evolution),
            use_container_width=True
        )

    with tab3:
        st.subheader("Подробные логи генетического алгоритма")

        generation = st.selectbox(
            "Выберите поколение",
            range(1, len(result.logs) + 1)
        )

        st.code(result.logs[generation - 1], language="text")

        st.download_button(
            "Скачать все логи",
            data="\n\n".join(result.logs),
            file_name="genetic_algorithm_logs.txt",
            mime="text/plain"
        )

    with tab4:
        st.subheader("Сравнение трёх экспериментов")

        experiments = [
            ("Эксперимент 1", 4, 0.8, 0.05, 30),
            ("Эксперимент 2", 4, 0.4, 0.01, 30),
            ("Эксперимент 3", 4, 0.9, 0.15, 30),
        ]

        rows = []
        fig_exp, ax_exp = plt.subplots(figsize=(10, 4))

        for name, exp_N, exp_pc, exp_pm, exp_G in experiments:
            exp_result = run_genetic_algorithm(
                N=exp_N,
                pc=exp_pc,
                pm=exp_pm,
                G=exp_G,
                seed=int(seed)
            )

            rows.append({
                "Эксперимент": name,
                "N": exp_N,
                "pc": exp_pc,
                "pm": exp_pm,
                "G": exp_G,
                "Хромосома": exp_result.best_chromosome,
                "x*": exp_result.best_x,
                "f(x*)": exp_result.best_fitness,
            })

            exp_history = pd.DataFrame(exp_result.history)

            ax_exp.plot(
                exp_history["Поколение"],
                exp_history["Максимальный fitness"],
                label=name
            )

            with st.expander(f"Логи: {name}"):
                st.download_button(
                    f"Скачать логи — {name}",
                    data="\n\n".join(exp_result.logs),
                    file_name=f"{name.replace(' ', '_')}_logs.txt",
                    mime="text/plain",
                    key=f"logs_{name}"
                )
                exp_generation = st.selectbox(
                    f"Поколение — {name}",
                    range(1, len(exp_result.logs) + 1),
                    key=f"generation_{name}"
                )
                st.code(
                    exp_result.logs[exp_generation - 1],
                    language="text"
                )

            with st.expander(f"Таблица эволюции: {name}"):
                st.dataframe(
                    pd.DataFrame(exp_result.evolution),
                    use_container_width=True
                )

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True
        )

        ax_exp.set_title("Сравнение максимального fitness")
        ax_exp.set_xlabel("Поколение")
        ax_exp.set_ylabel("Максимальный fitness")
        ax_exp.grid(alpha=0.3)
        ax_exp.legend()
        st.pyplot(fig_exp)
        plt.close(fig_exp)

else:
    st.warning("Настройте параметры слева и нажмите «Запустить алгоритм».")
