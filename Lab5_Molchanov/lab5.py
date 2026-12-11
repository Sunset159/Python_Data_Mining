import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# настраиваем стиль графиков
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

# 1. загружаем только необходимые столбцы
cols = ['Местное время в Перми', 'T', 'P', 'U', 'Ff', 'N', 'H', 'VV']
df = pd.read_csv('data5/weather1.csv', sep=';', usecols=cols)

# переименуем для удобства работы
df = df.rename(columns={'Местное время в Перми': 'Time_str'})

# преобразуем время в datetime и сортируем
df['Time'] = pd.to_datetime(df['Time_str'], format='%d.%m.%Y %H:%M')
df = df.sort_values('Time').reset_index(drop=True)

# 2. точечная диаграмма (температура и влажность)
plt.figure(figsize=(10, 6))
plt.scatter(df['T'], df['U'], alpha=0.7)
plt.title('Зависимость влажности от температуры')
plt.xlabel('Температура (C)')
plt.ylabel('Относительная влажность (%)')
plt.show()

# 3. выделяем цветом облачность 100%
# чистим строку от лишних символов чтобы точно определить 100%
def is_100_percent(val):
    if pd.isna(val):
        return False
    # приводим к строке и убираем пробелы и точки
    val_str = str(val).strip().replace('.', '')
    return val_str == '100%'

colors = ['blue' if is_100_percent(x) else 'red' for x in df['N']]

plt.figure(figsize=(10, 6))
plt.scatter(df['T'], df['U'], c=colors, alpha=0.7)
plt.title('Влажность и температура (синий - облачность 100%, красный - остальные)')
plt.xlabel('Температура (C)')
plt.ylabel('Относительная влажность (%)')
plt.show()

# 4. линейная диаграмма изменения температуры
plt.figure(figsize=(14, 6))
plt.plot(df['Time'], df['T'], color='green')
plt.title('Изменение температуры во времени')
plt.xlabel('Местное время')
plt.ylabel('Температура (C)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 5. среднемесячная температура и столбчатая диаграмма
df['Month'] = df['Time'].dt.month
monthly_avg = df.groupby('Month')['T'].mean()

plt.figure(figsize=(8, 5))
plt.bar(monthly_avg.index, monthly_avg.values, color='orange', edgecolor='black')
plt.title('Среднемесячная температура')
plt.xlabel('Месяц')
plt.ylabel('Температура (C)')
plt.xticks(monthly_avg.index)
plt.show()

# 6. ленточная диаграмма (горизонтальная) для облачности
n_counts = df['N'].value_counts()

plt.figure(figsize=(10, 6))
plt.barh(n_counts.index, n_counts.values, color='skyblue', edgecolor='black')
plt.title('Количество наблюдений для каждого варианта облачности')
plt.xlabel('Количество наблюдений')
plt.ylabel('Облачность')
plt.tight_layout()
plt.show()

# 7. гистограмма частот для температуры
plt.figure(figsize=(10, 6))
plt.hist(df['T'].dropna(), bins=10, color='purple', edgecolor='black')
plt.title('Гистограмма распределения температуры')
plt.xlabel('Температура (C)')
plt.ylabel('Частота')
plt.show()

# 8. boxplot для атмосферного давления по группам видимости
# функция для категоризации видимости
def get_vv_group(vv):
    if pd.isna(vv) or str(vv).strip() == '':
        return np.nan
    try:
        # заменяем запятую на точку и приводим к float
        vv_float = float(str(vv).replace(',', '.'))
        if vv_float < 5:
            return '< 5 км'
        elif 5 <= vv_float <= 15:
            return '5 - 15 км'
        else:
            return '> 15 км'
    except ValueError:
        return np.nan

df['VV_group'] = df['VV'].apply(get_vv_group)
# очищаем давление от пустых значений
df['P_float'] = pd.to_numeric(df['P'], errors='coerce')

plt.figure(figsize=(10, 6))
sns.boxplot(x='VV_group', y='P_float', data=df, order=['< 5 км', '5 - 15 км', '> 15 км'])
plt.title('Атмосферное давление в зависимости от дальности видимости')
plt.xlabel('Группа видимости')
plt.ylabel('Давление (мм.рт.ст.)')
plt.show()

# 9. круговая диаграмма для высоты основания облаков
# оставляем только непустые значения и берем топ-10 для читаемости
h_counts = df['H'].dropna().astype(str).value_counts()
# группируем все мелкие категории в "другие" если их слишком много
if len(h_counts) > 7:
    top_h = h_counts.head(6)
    other_sum = h_counts.iloc[6:].sum()
    top_h['Другие'] = other_sum
    h_counts = top_h

plt.figure(figsize=(10, 8))
plt.pie(h_counts.values, labels=h_counts.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))
plt.title('Распределение высоты основания облаков')
plt.tight_layout()
plt.show()