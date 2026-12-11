import pandas as pd
import numpy as np

# загружаем данные
df_churn = pd.read_csv('data4/telecom_churn.csv')

# 1. общая информация
print("--- 1. Общая информация ---")
print(df_churn.info())
# пропусков в данных нет, так как все столбцы имеют тип int64, float64 или object и количество non-null совпадает

# 2. сколько активных и потерянных клиентов
print("\n--- 2. Распределение клиентов ---")
churn_counts = df_churn['Churn'].value_counts()
churn_percents = df_churn['Churn'].value_counts(normalize=True) * 100
print(churn_counts)
print(f"Активных: {churn_percents[False]:.2f}%, Потерянных: {churn_percents[True]:.2f}%")

# 3. средняя продолжительность одного звонка
# суммируем все минуты и делим на сумму всех звонков
total_minutes = df_churn['Total day minutes'] + df_churn['Total eve minutes'] + df_churn['Total night minutes']
total_calls = df_churn['Total day calls'] + df_churn['Total eve calls'] + df_churn['Total night calls']
df_churn['Avg call duration'] = total_minutes / total_calls

print("\n--- 3. Топ 10 клиентов по средней длительности звонка ---")
print(df_churn[['State', 'Avg call duration']].sort_values('Avg call duration', ascending=False).head(10))

# 4. средняя продолжительность звонка по категориям Churn
print("\n--- 4. Средняя длительность звонка и отток ---")
print(df_churn.groupby('Churn')['Avg call duration'].mean())
# существенной разницы нет, значения очень близки

# 5. среднее количество звонков в поддержку по категориям Churn
print("\n--- 5. Звонки в поддержку и отток ---")
print(df_churn.groupby('Churn')['Customer service calls'].mean())
# разница существенная, у потерянных клиентов в среднем больше звонков в поддержку

# 6. связь Churn и Customer service calls
print("\n--- 6. Таблица сопряженности (Churn vs Customer service calls) ---")
# normalize='index' покажет проценты по строкам
crosstab_calls = pd.crosstab(df_churn['Customer service calls'], df_churn['Churn'], normalize='index') * 100
print(crosstab_calls)
# процент оттока становится существенно выше 40% начиная с 4 звонков в поддержку

# 7. связь Churn и International plan
print("\n--- 7. Таблица сопряженности (Churn vs International plan) ---")
crosstab_plan = pd.crosstab(df_churn['International plan'], df_churn['Churn'], normalize='index') * 100
print(crosstab_plan)
# да, можно утверждать, что среди клиентов с международным роумингом процент оттока существенно выше

# 8. прогнозируемый отток и ошибки
# правило: если звонков в поддержку >= 4 или подключен роуминг, то прогнозируем отток
df_churn['Predicted_Churn'] = (df_churn['Customer service calls'] >= 4) | (df_churn['International plan'] == 'Yes')

# считаем матрицу ошибок
confusion_matrix = pd.crosstab(df_churn['Churn'], df_churn['Predicted_Churn'])
print("\n--- 8. Матрица ошибок (Факт vs Прогноз) ---")
print(confusion_matrix)

# извлекаем значения
tn = confusion_matrix.loc[False, False] # истинно отрицательные
fp = confusion_matrix.loc[False, True]  # ложноположительные (ошибка 1 рода)
fn = confusion_matrix.loc[True, False]  # ложноотрицательные (ошибка 2 рода)
tp = confusion_matrix.loc[True, True]   # истинно положительные

print(f"\nЛожноположительные (FP): {fp} ({fp / (fp + tn) * 100:.2f}%)")
print(f"Ложноотрицательные (FN): {fn} ({fn / (fn + tp) * 100:.2f}%)")