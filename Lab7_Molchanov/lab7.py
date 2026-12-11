import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import precision_score, recall_score, f1_score

# настраиваем стиль графиков
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

# 1. загрузка данных
df = pd.read_csv('data7/data.csv', sep=';', encoding='cp1251')

# 2. предварительная фильтрация
df = df[df['ВидПомещения'] == 'жилые помещения'].copy()
df = df[df['СледующийСтатус'].isin(['Продана', 'Свободна'])].copy()
df['СледующийСтатус'] = df['СледующийСтатус'].map({'Продана': 1, 'Свободна': 0})

# удаляем ненужные id и даты
df = df.drop(columns=['УИД_Брони', 'ВидПомещения', 'ДатаБрони', 'ВремяБрони'])

# 3. преобразование типов данных
# функция для очистки чисел от запятых и пробелов
def clean_float(val):
    if pd.isna(val):
        return np.nan
    val_str = str(val).replace(',', '.').replace(' ', '')
    try:
        return float(val_str)
    except ValueError:
        return np.nan

num_cols = ['ПродаваемаяПлощадь', 'СтоимостьНаДатуБрони', 'СкидкаНаКвартиру', 'ФактическаяСтоимостьПомещения']
for col in num_cols:
    df[col] = df[col].apply(clean_float)

# очистка поля Тип от буквы к и запятых
def clean_type(val):
    if pd.isna(val):
        return np.nan
    val_str = str(val).lower().replace(',', '.').replace('к', '')
    if val_str == 'с':
        return np.nan
    try:
        return float(val_str)
    except ValueError:
        return np.nan

df['Тип'] = df['Тип'].apply(clean_type)

# 4. обработка пропусков
# скидка - нули
df['СкидкаНаКвартиру'] = df['СкидкаНаКвартиру'].fillna(0)
# тип и площадь - медианы
df['Тип'] = df['Тип'].fillna(df['Тип'].median())
df['ПродаваемаяПлощадь'] = df['ПродаваемаяПлощадь'].fillna(df['ПродаваемаяПлощадь'].median())
# вариант оплаты доп решено удалить, так как он сильно разряжен и создает много категорий
df = df.drop(columns=['ВариантОплатыДоп'])
# остальные строки с пропусками удаляем (их очень мало)
df = df.dropna()

# 5. добавление новых признаков
df['Цена за кв метр'] = df['ФактическаяСтоимостьПомещения'] / df['ПродаваемаяПлощадь']
# защита от деления на ноль если вдруг стоимость равна нулю
df['Скидка в процентах'] = df['СкидкаНаКвартиру'] / df['ФактическаяСтоимостьПомещения'].replace(0, np.nan)
df['Скидка в процентах'] = df['Скидка в процентах'].fillna(0)

# 6. кодирование категориальных признаков (one-hot)
cat_cols = ['ИсточникБрони', 'ВременнаяБронь', 'Город', 'ТипСтоимости', 'ВариантОплаты', 'СделкаАН', 'ИнвестиционныйПродукт', 'Привилегия', 'Статус лида (из CRM)']
df = pd.get_dummies(df, columns=cat_cols, drop_first=True)

# 7. нормализация
# отделяем целевую переменную
X = df.drop(columns=['СледующийСтатус'])
y = df['СледующийСтатус']

# нормализуем скидку отдельно в диапазон [-0.5, 0.5]
scaler_discount = MinMaxScaler(feature_range=(-0.5, 0.5))
X['СкидкаНаКвартиру'] = scaler_discount.fit_transform(X[['СкидкаНаКвартиру']])

# остальные признаки в диапазон [0, 1]
scaler = MinMaxScaler(feature_range=(0, 1))
other_cols = [c for c in X.columns if c != 'СкидкаНаКвартиру']
X[other_cols] = scaler.fit_transform(X[other_cols])

# 8. проверка на сбалансированность
print("--- Проверка сбалансированности ---")
print(y.value_counts(normalize=True) * 100)
# датасет несбалансирован, класс 1 (продана) преобладает

# 9. разбиение на train и test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# 10. и 11. обучение моделей KNN и Decision Tree
knn = KNeighborsClassifier()
knn.fit(X_train, y_train)

dt = DecisionTreeClassifier(random_state=42)
dt.fit(X_train, y_train)

# 12. получение прогнозов
y_train_pred_knn = knn.predict(X_train)
y_test_pred_knn = knn.predict(X_test)

y_train_pred_dt = dt.predict(X_train)
y_test_pred_dt = dt.predict(X_test)

# 13. расчет метрик
def print_metrics(model_name, y_true_train, y_pred_train, y_true_test, y_pred_test):
    print(f"\n--- {model_name} ---")
    print(f"Train Precision: {precision_score(y_true_train, y_pred_train):.4f}, Recall: {recall_score(y_true_train, y_pred_train):.4f}, F1: {f1_score(y_true_train, y_pred_train):.4f}")
    print(f"Test  Precision: {precision_score(y_true_test, y_pred_test):.4f}, Recall: {recall_score(y_true_test, y_pred_test):.4f}, F1: {f1_score(y_true_test, y_pred_test):.4f}")

print_metrics("KNN", y_train, y_train_pred_knn, y_test, y_test_pred_knn)
print_metrics("Decision Tree", y_train, y_train_pred_dt, y_test, y_test_pred_dt)

# 14. выводы по качеству моделей
print("\n--- Выводы ---")
print("1. Дерево решений показало гораздо более высокие результаты на train, но на test его качество сильно упало. Это говорит о сильном переобучении.")
print("2. KNN показывает более стабильные результаты, но его точность оставляет желать лучшего.")
print("3. Precision показывает, что среди предсказанных 'продаж' доля реальных продаж. Recall показывает, какую долю реальных продаж мы смогли найти.")
print("4. Для бизнеса важнее Recall, чтобы не упустить клиентов.")

# 15. Дополнительное задание: подбор параметров
k_values = range(1, 41)
f1_train_knn = []
f1_test_knn = []

for k in k_values:
    knn_tune = KNeighborsClassifier(n_neighbors=k)
    knn_tune.fit(X_train, y_train)
    f1_train_knn.append(f1_score(y_train, knn_tune.predict(X_train)))
    f1_test_knn.append(f1_score(y_test, knn_tune.predict(X_test)))

plt.figure(figsize=(10, 5))
plt.plot(k_values, f1_train_knn, label='Train F1')
plt.plot(k_values, f1_test_knn, label='Test F1')
plt.title('Зависимость F1-меры от количества соседей (KNN)')
plt.xlabel('k (количество соседей)')
plt.ylabel('F1-мера')
plt.legend()
plt.show()

depth_values = range(2, 41)
f1_train_dt = []
f1_test_dt = []

for depth in depth_values:
    dt_tune = DecisionTreeClassifier(max_depth=depth, random_state=42)
    dt_tune.fit(X_train, y_train)
    f1_train_dt.append(f1_score(y_train, dt_tune.predict(X_train)))
    f1_test_dt.append(f1_score(y_test, dt_tune.predict(X_test)))

plt.figure(figsize=(10, 5))
plt.plot(depth_values, f1_train_dt, label='Train F1')
plt.plot(depth_values, f1_test_dt, label='Test F1')
plt.title('Зависимость F1-меры от глубины дерева')
plt.xlabel('Глубина дерева')
plt.ylabel('F1-мера')
plt.legend()
plt.show()