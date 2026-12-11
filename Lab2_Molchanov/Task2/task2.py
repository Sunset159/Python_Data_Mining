import sys
from collections import defaultdict

def solve():
    data = sys.stdin.read().strip().splitlines()
    if not data:
        return
    names = data[0].split()
    n = int(data[1])
    spent = defaultdict(int)
    for i in range(2, 2+n):
        parts = data[i].split()
        name = parts[0]
        amount = int(parts[1])
        spent[name] += amount
    total = sum(spent.values())
    num_people = len(names)
    # работаем в копейках
    total_cents = total * 100
    base = total_cents // num_people
    remainder = total_cents % num_people
    # распределяем остаток: первые remainder человек получают на 1 копейку больше
    share = {}
    for i, name in enumerate(names):
        share[name] = base + (1 if i < remainder else 0)
    # вычисляем балансы: положительный - должны вернуть, отрицательный - должен вернуть
    balance = {}
    for name in names:
        balance[name] = spent[name] * 100 - share[name]
    # списки должников и кредиторов
    debtors = []  # (имя, сумма долга)
    creditors = []  # (имя, сумма кредита)
    for name in names:
        if balance[name] < 0:
            debtors.append([name, -balance[name]])
        elif balance[name] > 0:
            creditors.append([name, balance[name]])
    transfers = []
    # жадно сводим
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        debtor_name, debt = debtors[i]
        creditor_name, credit = creditors[j]
        amount = min(debt, credit)
        transfers.append((debtor_name, creditor_name, amount))
        debtors[i][1] -= amount
        creditors[j][1] -= amount
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    print(len(transfers))
    for debtor, creditor, amount in transfers:
        print(f"{debtor} {creditor} {amount/100:.2f}")

if __name__ == "__main__":
    solve()