import sys
from datetime import datetime
from collections import defaultdict

def parse_line(line):
    line = line.strip()
    if not line:
        return None
    # определяем разделитель
    # сначала проверим, есть ли запятая
    if ',' in line:
        # разбиваем по запятой
        parts = line.split(',')
        # если частей больше 3, то особая обработка
        if len(parts) > 3:
            # последние две части соединяем как стоимость
            cost_str = parts[-2] + ',' + parts[-1]
            # остальные части (кроме первой) соединяем как название
            name = ','.join(parts[1:-2]).strip()
            date_str = parts[0].strip()
        else:
            # обычный случай: три части
            if len(parts) != 3:
                return None
            date_str, name, cost_str = [p.strip() for p in parts]
    elif ';' in line:
        parts = line.split(';')
        if len(parts) != 3:
            return None
        date_str, name, cost_str = [p.strip() for p in parts]
    else:
        # разделитель пробел
        parts = line.split()
        if len(parts) < 3:
            return None
        date_str = parts[0]
        cost_str = parts[-1]
        name = ' '.join(parts[1:-1]).strip()
    # проверяем дату
    # формат: день.месяц.год или день/месяц/год
    date_str = date_str.replace('/', '.')
    date_parts = date_str.split('.')
    if len(date_parts) != 3:
        return None
    try:
        day = int(date_parts[0])
        month = int(date_parts[1])
        year = int(date_parts[2])
        # проверяем корректность даты
        datetime(year, month, day)
    except:
        return None
    # проверяем стоимость
    # стоимость может быть с точкой или запятой
    cost_str = cost_str.replace(',', '.')
    try:
        cost = float(cost_str)
    except:
        return None
    # проверяем, что в стоимости не больше 2 знаков после запятой
    if '.' in cost_str:
        decimals = len(cost_str.split('.')[1])
        if decimals > 2:
            return None
    # убираем кавычки из названия
    name = name.strip('"\'')
    if not name:
        return None
    return (datetime(year, month, day), name, cost)

def solve():
    orders = []
    for line in sys.stdin:
        parsed = parse_line(line)
        if parsed:
            orders.append(parsed)
    # а) список пицц с количеством заказов
    pizza_count = defaultdict(int)
    for _, name, _ in orders:
        pizza_count[name] += 1
    # сортируем по убыванию количества
    sorted_pizzas = sorted(pizza_count.items(), key=lambda x: (-x[1], x[0]))
    print("а)")
    for name, count in sorted_pizzas:
        print(f"{name} {count}")
    # б) список дат с суммарной стоимостью
    date_sum = defaultdict(float)
    for date, _, cost in orders:
        date_sum[date] += cost
    sorted_dates = sorted(date_sum.items())
    print("б)")
    for date, total in sorted_dates:
        print(f"{date.strftime('%d.%m.%Y')} {total:.2f}")
    # в) самый дорогой заказ
    if orders:
        max_order = max(orders, key=lambda x: x[2])
        date, name, cost = max_order
        print("в)")
        print(f"{date.strftime('%d.%m.%Y')} {name} {cost:.2f}")
    # г) средняя стоимость заказа
    if orders:
        avg = sum(cost for _, _, cost in orders) / len(orders)
        print("г)")
        print(f"{avg:.2f}")

if __name__ == "__main__":
    solve()