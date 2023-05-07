n = int(input())  # считываем количество строк

# Создаем словарь, в котором будем хранить курсы валют
currency_rates = {}
for i in range(n):
    line = input().split()
    currency1, currency2, rate = line[0], line[1], float(line[2])
    currency_rates[(currency1, currency2)] = rate

# Создаем список для хранения всех возможных циклов валют
cycles = []

# Ищем все циклы валют в графе
for currency in set([c for c, _ in currency_rates.keys()] + [c for _, c in currency_rates.keys()]):
    cycle = [currency]
    while True:
        next_currency = None
        for c in set([c2 for c1, c2 in currency_rates.keys() if c1 == cycle[-1]] + [c1 for c1, c2 in currency_rates.keys() if c2 == cycle[-1]]):
            if c == currency:
                cycles.append(cycle + [c])
            elif c not in cycle:
                next_currency = c
                break
        if next_currency is None:
            break
        cycle.append(next_currency)

# Сортируем циклы валют по прибыли
cycles.sort(key=lambda cycle: 1 / prod(currency_rates[(cycle[i], cycle[i+1])] for i in range(len(cycle)-1)))

# Выводим первые 3 цикла (если их есть)
for cycle in cycles[:3]:
    profit = prod(currency_rates[(cycle[i], cycle[i+1])] for i in range(len(cycle)-1))
    print('-'.join(cycle) + ' {:.2f}'.format(profit))
