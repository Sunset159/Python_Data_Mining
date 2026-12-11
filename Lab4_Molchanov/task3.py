import pandas as pd
import requests
import io
import re

url = 'https://en.wikipedia.org/wiki/List_of_Formula_One_World_Drivers%27_Champions'
headers = {'User-Agent': 'Mozilla/5.0'}
response = requests.get(url, headers=headers)
tables = pd.read_html(io.StringIO(response.text))

df_f1 = None
for table in tables:
    if isinstance(table.columns, pd.MultiIndex):
        table.columns = table.columns.get_level_values(-1)
    if any('driver' in str(c).lower() for c in table.columns):
        df_f1 = table.copy()
        break

if df_f1 is not None:
    # гибкое переименование
    rename_dict = {}
    for col in df_f1.columns:
        col_lower = str(col).lower()
        if 'driver' in col_lower: rename_dict[col] = 'Driver'
        elif 'season' in col_lower or 'year' in col_lower: rename_dict[col] = 'Year'
        elif 'age' in col_lower: rename_dict[col] = 'Age'
        elif any(x in col_lower for x in ['chassis', 'constructor', 'team', 'entrant']): rename_dict[col] = 'Team'
        elif 'win' in col_lower: rename_dict[col] = 'Wins'
        elif 'clinched' in col_lower: rename_dict[col] = 'Clinched_Round'
        elif 'rounds remaining' in col_lower: rename_dict[col] = 'Rounds_Remaining'
        
    df_f1 = df_f1.rename(columns=rename_dict)

    # чистим года
    if 'Year' in df_f1.columns:
        df_f1 = df_f1.dropna(subset=['Year'])
        df_f1['Year'] = pd.to_numeric(df_f1['Year'].astype(str).str.extract(r'(\d{4})')[0], errors='coerce')
        df_f1 = df_f1.dropna(subset=['Year'])

    # чистим текст
    for col in ['Driver', 'Team']:
        if col in df_f1.columns:
            df_f1[col] = df_f1[col].astype(str).str.replace(r'\[.*?\]', '', regex=True).str.strip()

    print("--- Ответы на вопросы ---")

    # 1. возраст
    if 'Age' in df_f1.columns:
        df_f1['Age'] = pd.to_numeric(df_f1['Age'].astype(str).str.extract(r'(\d+)')[0], errors='coerce')
        print(f"1) Возраст чемпионов: средний {df_f1['Age'].mean():.2f}, мин {df_f1['Age'].min():.0f}, макс {df_f1['Age'].max():.0f}")

    # 2. команда
    if 'Team' in df_f1.columns:
        all_teams = df_f1['Team'].str.split(',').explode().str.strip()
        print(f"2) Больше всего титулов у команды: {all_teams.value_counts().idxmax()} ({all_teams.value_counts().max()} раз)")

    # 3. гонщики
    top_drivers = df_f1['Driver'].value_counts()
    max_titles = top_drivers.max()
    print(f"3) Гонщики с наибольшим числом титулов ({max_titles}): {top_drivers[top_drivers == max_titles].index.tolist()}")

    # 4. менее 30% побед
    if 'Wins' in df_f1.columns and 'Clinched_Round' in df_f1.columns and 'Rounds_Remaining' in df_f1.columns:
        def get_ratio(row):
            try:
                # извлекаем числа из текста
                w = float(re.search(r'(\d+)', str(row['Wins'])).group(1))
                clinched = float(re.search(r'(\d+)', str(row['Clinched_Round'])).group(1))
                remaining = float(re.search(r'(\d+)', str(row['Rounds_Remaining'])).group(1))
                
                total_rounds = clinched + remaining
                return w / total_rounds if total_rounds > 0 else None
            except:
                return None
                
        df_f1['Ratio'] = df_f1.apply(get_ratio, axis=1)
        low_win = df_f1[df_f1['Ratio'] < 0.3][['Year', 'Driver', 'Wins', 'Ratio']]
        print("\n4) Чемпионы с менее 30% побед:")
        if not low_win.empty:
            print(low_win.to_string(index=False))
        else:
            print("Не найдено (или данные не позволяют вычислить)")
    else:
        print("\n4) Ошибка: не найдены нужные столбцы для расчета (Wins, Clinched, Rounds)")

    # 5. перерыв
    driver_years = df_f1.groupby('Driver')['Year'].apply(lambda x: sorted(x.unique())).reset_index()
    max_gap, max_driver = 0, ""
    for _, row in driver_years.iterrows():
        yrs = row['Year']
        if len(yrs) >= 2:
            gap = max([yrs[i+1] - yrs[i] for i in range(len(yrs)-1)])
            if gap > max_gap:
                max_gap, max_driver = gap, row['Driver']
                
    print(f"\n5) Максимальный перерыв: {max_gap:.0f} лет (гонщик: {max_driver})")