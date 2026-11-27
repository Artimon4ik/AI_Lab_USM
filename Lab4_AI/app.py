import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from fuzzy_model import DOMAINS, FUNCTIONS, LABELS, RULES, calculate

st.set_page_config(page_title='Лабораторная №4 — Мамдани', page_icon='🌦️', layout='wide')
st.title('🌦️ Прогноз вероятности осадков')
st.caption('Лабораторная работа №4 · Вариант №1 · Нечёткий вывод Мамдани')
st.info('Учебная модель нечёткой логики. Результат — оценка по заданным правилам, а не реальный метеорологический прогноз.')

with st.sidebar:
    st.header('Входные параметры')
    with st.form('parameters'):
        temp = st.slider('Температура, °C', -20.0, 40.0, 20.0, 1.0)
        humid = st.slider('Влажность, %', 0.0, 100.0, 80.0, 1.0)
        press = st.slider('Давление, гПа', 950.0, 1050.0, 1000.0, 1.0)
        submitted = st.form_submit_button('Рассчитать', use_container_width=True)
    st.caption('Измените значения и нажмите «Рассчитать» ещё раз.')

try:
    result = calculate(temp, humid, press)
except (ValueError, TypeError) as exc:
    st.error(f'Ошибка входных данных: {exc}')
    st.stop()

col1, col2 = st.columns([1, 2])
with col1:
    st.metric('Расчётная вероятность осадков', f'{result.score:.1f} %')
    st.subheader(f'Категория: {result.category.lower()}')
    explanation = {
        'Низкая': 'По правилам модели осадки маловероятны.',
        'Средняя': 'По правилам модели вероятность осадков умеренная.',
        'Высокая': 'По правилам модели вероятность осадков высокая.',
    }
    st.write(explanation[result.category])
    st.caption('Число получено методом центроида, а не из исторических погодных данных.')
with col2:
    fig, ax = plt.subplots(figsize=(8, 3.3))
    x = DOMAINS['rain']
    for term, fn in FUNCTIONS['rain'].items():
        ax.plot(x, fn(x), label=LABELS['rain'][term], alpha=0.6)
    ax.fill_between(x, result.aggregated, alpha=0.35, label='Агрегированный результат')
    ax.axvline(result.score, color='black', linestyle='--', label=f'Центроид: {result.score:.1f}%')
    ax.set(xlabel='Вероятность осадков, %', ylabel='Принадлежность', ylim=(0, 1.05), title='Выходная переменная и дефаззификация')
    ax.legend(fontsize=8)
    st.pyplot(fig)
    plt.close(fig)

st.subheader('Функции принадлежности входных переменных')
columns = st.columns(3)
values = {'temperature': temp, 'humidity': humid, 'pressure': press}
names = {'temperature': 'Температура, °C', 'humidity': 'Влажность, %', 'pressure': 'Давление, гПа'}
for col, variable in zip(columns, values):
    with col:
        fig, ax = plt.subplots(figsize=(5, 3))
        x = DOMAINS[variable]
        for term, fn in FUNCTIONS[variable].items():
            ax.plot(x, fn(x), label=LABELS[variable][term])
        ax.axvline(values[variable], linestyle='--', color='black', alpha=0.7)
        ax.set(xlabel=names[variable], ylabel='Принадлежность', ylim=(0, 1.05))
        ax.legend(fontsize=8)
        st.pyplot(fig)
        plt.close(fig)

with st.expander('Фаззификация: степени принадлежности', expanded=True):
    records = []
    for variable, terms in result.memberships.items():
        for term, degree in terms.items():
            records.append({'Переменная': names[variable], 'Терм': LABELS[variable][term], 'Степень': round(degree, 3)})
    st.dataframe(pd.DataFrame(records), hide_index=True, use_container_width=True)

with st.expander(f'Правила IF–THEN ({len(RULES)} правил) и их активация', expanded=True):
    records = [{'№': i, 'ЕСЛИ': description, 'ТО вероятность': LABELS['rain'][output], 'Сила правила': round(strength, 3)}
               for i, (description, output, strength) in enumerate(result.rule_strengths, 1)]
    st.dataframe(pd.DataFrame(records), hide_index=True, use_container_width=True)
    st.caption('AND = минимум; OR = максимум; импликация = отсечение минимума; агрегация = максимум; дефаззификация = центроид.')

st.subheader('Три тестовых сценария')
scenarios = [
    ('Влажно, низкое давление', 10, 90, 975),
    ('Сухо, высокое давление', 32, 20, 1045),
    ('Умеренные условия', 20, 55, 1015),
]
rows = []
for name, t, h, p in scenarios:
    try:
        r = calculate(t, h, p)
        rows.append({'Сценарий': name, 'Температура': t, 'Влажность': h, 'Давление': p,
                     'Результат, %': round(r.score, 1), 'Категория': r.category})
    except ValueError as exc:
        rows.append({'Сценарий': name, 'Ошибка': str(exc)})
st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

st.markdown('---')
st.caption('Реализация: Python, Streamlit, NumPy, Matplotlib, Pandas. Модель использует 11 правил, включая AND и OR.')
