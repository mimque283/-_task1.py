import random
from functools import reduce
from math import sqrt


# ---------- 1. Генератор (замыкание) ----------
def step(state):
    # один шаг "перемешивания" 16-битного числа (метод xorshift)
    state = state ^ ((state << 7) & 0xFFFF)   # сдвиг влево + XOR
    state = state ^ (state >> 9)              # сдвиг вправо + XOR
    state = state ^ ((state << 8) & 0xFFFF)   # сдвиг влево + XOR
    return state


def make_prng(seed=44257):
    # защита: берём младшие 16 бит, а ноль заменяем на 1 (из нуля генератор не выходит)
    state = (seed & 0xFFFF) or 1      # состояние спрятано внутри замыкания

    def next_digit():
        nonlocal state                # разрешаем менять state из внутренней функции
        state = step(state)
        # из числа 0..65535 делаем цифру 0..9
        return state * 10 // 65536

    return next_digit


# ---------- 2. Функция анализа (высшего порядка) ----------
def evaluate(gen, n):
    # map: n раз вызываем переданный генератор
    digits = map(lambda _: gen(), range(n))

    # reduce: считаем, сколько раз выпала каждая цифра
    def add(counts, d):
        counts[d] += 1
        return counts
    counts = reduce(add, digits, [0] * 10)

    # map: частота = количество / n
    freqs = list(map(lambda c: c / n, counts))

    # reduce: сумма квадратов отклонений от идеальной частоты 0.1
    total = reduce(lambda s, f: s + (f - 0.1) ** 2, freqs, 0)
    rmse = sqrt(total / 10)           # среднеквадратическая ошибка
    return freqs, rmse


# ---------- 3. Длина периода ----------
def period(seed=44257):
    start = (seed & 0xFFFF) or 1      # та же защита, что и в make_prng
    state, steps = step(start), 1
    # считаем шаги, пока состояние не вернётся к начальному
    while state != start:
        state = step(state)
        steps += 1
    return steps


# ---------- 4. Запуск и сравнение ----------
random.seed(1)        # фиксируем random, чтобы результаты были воспроизводимыми
N = 100000

freqs1, err1 = evaluate(make_prng(), N)
freqs2, err2 = evaluate(lambda: random.randint(0, 9), N)

print("цифра  свой      random")
for d in range(10):
    print(f"  {d}    {freqs1[d]:.5f}   {freqs2[d]:.5f}")
print(f"СКО (в долях)  {err1:.6f}  {err2:.6f}")
print("Период:", period())

# для сравнения: при N меньше периода (65535) ошибки сопоставимы
_, e1_small = evaluate(make_prng(), 10000)
_, e2_small = evaluate(lambda: random.randint(0, 9), 10000)
print(f"N = 10000: СКО свой {e1_small:.6f}, random {e2_small:.6f}")
 
