import pandas as pd
import matplotlib.pyplot as plt

# 1. загружаем данные
df = pd.read_csv('data4/athlete_events.csv')

# выводим общую информацию
print("Информация о датафрейме:")
df.info()

print("\nКоличество пропусков по столбцам:")
print(df.isna().sum())
# больше всего пропусков в столбце Weight (вес)

# 2. описательные статистики по возрасту росту и весу
print("\nСтатистика по Age, Height, Weight:")
print(df[['Age', 'Height', 'Weight']].describe())

# 3. ответы на вопросы
print("\n--- Ответы на вопросы ---")

# 1) самый молодой участник 1992 года
youngest_1992 = df[df['Year'] == 1992].sort_values('Age').iloc[0]
print(
    f"1) Самый молодой участник 1992 года: {youngest_1992['Name']}, возраст: {youngest_1992['Age']}, дисциплина: {youngest_1992['Event']}")

# 2) список всех видов спорта
unique_sports = df['Sport'].unique()
print(f"2) Всего видов спорта: {len(unique_sports)}")

# 3) средний рост теннисисток в 2000 году
tennis_2000 = df[(df['Sex'] == 'F') & (
    df['Sport'] == 'Tennis') & (df['Year'] == 2000)]
avg_height_tennis = tennis_2000['Height'].mean()
print(f"3) Средний рост теннисисток в 2000 году: {avg_height_tennis:.2f} см")

# 4) золотые медали Китая в настольном теннисе в 2008
# используем nunique по Event чтобы не считать каждую медаль в командном зачете по несколько раз
china_gold_tt = df[(df['Team'] == 'China') & (df['Sport'] == 'Table Tennis') & (
    df['Year'] == 2008) & (df['Medal'] == 'Gold')]['Event'].nunique()
print(
    f"4) Китай выиграл золотых медалей в настольном теннисе в 2008: {china_gold_tt}")

# 5) разница в количестве видов спорта летних ои 2004 и 1988
sports_2004 = df[(df['Year'] == 2004) & (
    df['Season'] == 'Summer')]['Sport'].nunique()
sports_1988 = df[(df['Year'] == 1988) & (
    df['Season'] == 'Summer')]['Sport'].nunique()
print(
    f"5) В 2004 было {sports_2004} видов спорта, в 1988 было {sports_1988}. Разница: {sports_2004 - sports_1988}")

# 6) гистограмма возраста мужчин-керлингистов в 2014
male_curling_2014 = df[(df['Sex'] == 'M') & (
    df['Sport'] == 'Curling') & (df['Year'] == 2014)]
plt.figure(figsize=(8, 5))
male_curling_2014['Age'].hist(bins=10, edgecolor='black')
plt.title('Возраст мужчин-керлингистов (ОИ 2014)')
plt.xlabel('Возраст')
plt.ylabel('Количество')
plt.show()

# 7) зимняя олимпиада 2006, группировка по странам
df_2006 = df[(df['Year'] == 2006) & (df['Season'] == 'Winter')]
# считаем медали только там где они реально есть
medals_2006 = df_2006.dropna(subset=['Medal']).groupby('NOC').agg(
    total_medals=('Medal', 'count'),
    avg_age=('Age', 'mean')
)
print("\n7) Страны с медалями на зимней ОИ 2006 (первые 10):")
print(medals_2006.sort_values('total_medals', ascending=False).head(10))

# 8) сводная таблица медалей по странам и видам (pivot_table)
pivot_medals = pd.pivot_table(
    df_2006, values='ID', index='NOC', columns='Medal', aggfunc='count', fill_value=0)
# убираем страны где нет ни одной медали
pivot_medals = pivot_medals[pivot_medals.sum(axis=1) > 0]
print("\n8) Сводная таблица медалей (первые 10 строк):")
print(pivot_medals.head(10))
