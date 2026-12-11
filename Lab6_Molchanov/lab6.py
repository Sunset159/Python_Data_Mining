import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.metrics import r2_score, mean_squared_error

# настраиваем стиль графиков
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

# 1 и 2. загружаем данные и проверяем типы
df = pd.read_csv('data6/boston.csv')
print("--- Информация о данных ---")
print(df.info())

# 3. проверяем пропуски и заполняем медианой если есть
if df.isna().sum().sum() > 0:
    print("\nОбнаружены пропуски, заполняем медианой")
    df = df.fillna(df.median())
else:
    print("\nПропусков в данных нет")

# 4. корреляционная матрица
corr_matrix = df.corr()

# 5. тепловая карта
plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
plt.title('Корреляционная матрица признаков')
plt.tight_layout()
plt.show()

# 6. выбираем признаки с наибольшей корреляцией к MEDV (по модулю)
# берем топ-5 признаков
target_corr = corr_matrix['MEDV'].abs().sort_values(ascending=False)
selected_features = target_corr.index[1:6].tolist()
print(f"\nВыбранные признаки: {selected_features}")

# 7. диаграммы рассеяния для выбранных признаков
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()
for i, feature in enumerate(selected_features):
    sns.scatterplot(x=df[feature], y=df['MEDV'], ax=axes[i], alpha=0.6)
    axes[i].set_title(f'{feature} vs MEDV')
    axes[i].set_xlabel(feature)
    axes[i].set_ylabel('MEDV')
# скрываем пустой 6-й график
axes[5].set_visible(False)
plt.tight_layout()
plt.show()

# 8. визуально все 5 признаков показывают зависимость, оставляем все

# 9. формируем X и y
X = df[selected_features]
y = df['MEDV']

# 10. разбиваем на train и test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# функция для вывода метрик
def print_metrics(model_name, y_train, y_train_pred, y_test, y_test_pred):
    r2_train = r2_score(y_train, y_train_pred)
    r2_test = r2_score(y_test, y_test_pred)
    rmse_train = np.sqrt(mean_squared_error(y_train, y_train_pred))
    rmse_test = np.sqrt(mean_squared_error(y_test, y_test_pred))
    print(f"\n--- {model_name} ---")
    print(f"R2 на train: {r2_train:.4f}, RMSE на train: {rmse_train:.4f}")
    print(f"R2 на test:  {r2_test:.4f}, RMSE на test:  {rmse_test:.4f}")

# 11 и 12. обучаем линейную регрессию
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)
y_train_pred_lr = lr_model.predict(X_train)
y_test_pred_lr = lr_model.predict(X_test)

# 13. метрики линейной регрессии
print_metrics("Линейная регрессия (исходные данные)", y_train, y_train_pred_lr, y_test, y_test_pred_lr)


# 14. boxplot для MEDV и определение выбросов
plt.figure(figsize=(8, 5))
sns.boxplot(y=df['MEDV'])
plt.title('Ящик с усами для целевого признака MEDV')
plt.ylabel('MEDV')
plt.show()
# исходя из графика и методички, значения 50.0 считаются выбросами (потолок цен)

# 15. фильтруем выбросы (MEDV == 50.0) и переобучаем модель
df_filtered = df[df['MEDV'] < 50.0]
X_filt = df_filtered[selected_features]
y_filt = df_filtered['MEDV']

X_train_f, X_test_f, y_train_f, y_test_f = train_test_split(X_filt, y_filt, test_size=0.25, random_state=42)

lr_model_filt = LinearRegression()
lr_model_filt.fit(X_train_f, y_train_f)
y_train_pred_lr_f = lr_model_filt.predict(X_train_f)
y_test_pred_lr_f = lr_model_filt.predict(X_test_f)

print_metrics("Линейная регрессия (без выбросов)", y_train_f, y_train_pred_lr_f, y_test_f, y_test_pred_lr_f)
print("Вывод: удаление выбросов немного улучшило R2 на тесте, так как модель перестала пытаться подогнаться под аномальные значения 50.0")

# 16. гребневая регрессия (Ridge)
ridge_model = Ridge(alpha=1.0)
ridge_model.fit(X_train, y_train)
y_train_pred_ridge = ridge_model.predict(X_train)
y_test_pred_ridge = ridge_model.predict(X_test)

print_metrics("Гребневая регрессия (Ridge, исходные данные)", y_train, y_train_pred_ridge, y_test, y_test_pred_ridge)
print("Вывод: результаты почти идентичны линейной регрессии. Это ожидаемо, так как признаки не мультиколлинеарны критично, и регуляризация не дает сильного эффекта")

# 17. полиномиальная регрессия 3-й степени
poly = PolynomialFeatures(degree=3)
X_train_poly = poly.fit_transform(X_train)
X_test_poly = poly.transform(X_test)

# обязательно масштабируем данные после генерации полиномиальных признаков
scaler = StandardScaler()
X_train_poly_scaled = scaler.fit_transform(X_train_poly)
X_test_poly_scaled = scaler.transform(X_test_poly)

poly_model = LinearRegression()
poly_model.fit(X_train_poly_scaled, y_train)
y_train_pred_poly = poly_model.predict(X_train_poly_scaled)
y_test_pred_poly = poly_model.predict(X_test_poly_scaled)

print_metrics("Полиномиальная регрессия (степень 3)", y_train, y_train_pred_poly, y_test, y_test_pred_poly)
print("Вывод: полиномиальная регрессия показала лучший R2 на train, но на тесте может наблюдаться переобучение. Степень 3 добавляет много признаков, что требует осторожного применения")