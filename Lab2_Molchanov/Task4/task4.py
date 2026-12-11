import requests
from collections import Counter

def solve():
    # загружаем файл
    try:
        mbox = requests.get('https://www.py4e.com/code3/mbox.txt').text
    except:
        # если нет интернета, можно прочитать локальный файл
        with open('mbox.txt', 'r') as f:
            mbox = f.read()
    lines = mbox.split('\n')
    authors = []
    for line in lines:
        if line.startswith('From '):
            # строка вида: From stephen.marquard@uct.ac.za Sat Jan  5 09:14:16 2008
            parts = line.split()
            if len(parts) >= 2:
                authors.append(parts[1])
    counter = Counter(authors)
    if counter:
        most_common = counter.most_common(1)[0]
        print(most_common[0], most_common[1])

if __name__ == "__main__":
    solve()