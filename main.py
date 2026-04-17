# реализация алгоритма из кр прога

import re

THRESHOLD = 0.75  # порог похожести

def normalize(ip):
    ip = ip.lower()  # приведение к нижнему регистру
    ip = ip.replace(" ", "")  # удаление пробелов
    ip = re.sub(r"[^0-9.,]", "", ip)  # удаление лишних символов
    return ip

def normalize_strict(ip):
    ip = ip.replace(",", ".")  # замена запятых на точки
    ip = re.sub(r"[^0-9.]", "", ip)  # оставляем только цифры и точки
    return ip

def fix_common_errors(ip):
    ip = ip.replace("l", "1").replace("O", "0")  # исправление типичных ошибок
    return ip

def is_valid_ip(ip):
    parts = ip.split(".")  # разбиение IP на части
    if len(parts) != 4:
        return False
    for p in parts:
        if not p.isdigit():
            return False
        num = int(p)
        if num < 0 or num > 255:  # проверка диапазона
            return False
    return True

def levenshtein(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]  # матрица расстояний

    for i in range(len(a) + 1):
        dp[i][0] = i
    for j in range(len(b) + 1):
        dp[0][j] = j

    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1  # стоимость замены
            dp[i][j] = min(
                dp[i - 1][j] + 1,      # удаление
                dp[i][j - 1] + 1,      # вставка
                dp[i - 1][j - 1] + cost  # замена
            )

    return dp[-1][-1]

def similarity(a, b):
    dist = levenshtein(a, b)  # вычисление расстояния
    max_len = max(len(a), len(b))
    if max_len == 0:
        return 1
    return 1 - dist / max_len  # нормированная похожесть

def find_ips(user_input, big_list):
    exact_matches = []   # точные совпадения
    doubtful = []        # сомнительные
    final_results = {}   # выбранные пользователем

    normalized_inputs = [normalize(x) for x in user_input]  # нормализация входных данных

    # поиск точных совпадений
    for original, norm in zip(user_input, normalized_inputs):
        found = False
        for item in big_list:
            if norm == item["ip"]:
                exact_matches.append({
                    "input": original,
                    "ip": item["ip"],
                    "id": item["id"]
                })
                found = True
                break

        if not found:
            doubtful.append(original)

    # обработка сомнительных значений
    for ip in doubtful:
        print(f"\nОбработка: {ip}")

        ip_norm = normalize_strict(ip)  # дополнительная нормализация
        ip_norm = fix_common_errors(ip_norm)  # исправление ошибок

        if not is_valid_ip(ip_norm):
            print("Некорректный IP, пропуск")
            continue

        candidates = []

        # поиск похожих значений
        for item in big_list:
            score = similarity(ip_norm, item["ip"])
            if score >= THRESHOLD:
                candidates.append({
                    "ip": item["ip"],
                    "id": item["id"],
                    "score": score
                })

        if not candidates:
            print("Нет похожих вариантов")
            continue

        # сортировка по убыванию похожести
        candidates.sort(key=lambda x: x["score"], reverse=True)

        # вывод вариантов пользователю
        print("Возможные варианты:")
        for i, c in enumerate(candidates):
            print(f"{i}: {c['ip']} (ID={c['id']}, score={c['score']:.2f})")

        # ввод выбора
        try:
            choice = int(input("Выбор (-1 пропуск): "))
        except:
            print("Ошибка ввода, пропуск")
            continue

        if choice == -1:
            continue

        # сохранение выбранного варианта
        if 0 <= choice < len(candidates):
            selected = candidates[choice]
            final_results[ip] = selected

    return exact_matches, final_results

# тестовые данные
big_list = [
    {"id": 1, "ip": "192.168.1.1", "desc": "router"},
    {"id": 2, "ip": "192.168.1.10", "desc": "pc"},
    {"id": 3, "ip": "10.0.0.1", "desc": "server"},
    {"id": 4, "ip": "172.16.0.5", "desc": "printer"},
]

user_input = [
    "19216811",
    "192.168.1.10",
    "10.0.0.l",
    "172,16,0,5",
    "999.999.1.1"
]

# запуск алгоритма
exact, selected = find_ips(user_input, big_list)

# вывод результата
print("\n=== ИТОГ ===")

print("\nТочные совпадения:")
for e in exact:
    print(f"{e['input']} → {e['ip']} (ID={e['id']})")

print("\nВыбранные пользователем:")
for k, v in selected.items():
    print(f"{k} → {v['ip']} (ID={v['id']})")