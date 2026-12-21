import random
import string

import matplotlib.pyplot as plt

N = 31   # число ячеек (по условию от 10 до 100)
M = 8    # длина случайной строки
P = 131  # основание полиномиального хеша


def my_hash(key, n=N):
    """Полиномиальный хеш: строка -> число от 0 до n-1."""
    h = 0
    for ch in key:
        h = (h * P + ord(ch)) % 1_000_000_007
    return h % n


class HashTable:
    """Хеш-таблица для строк, коллизии решаются методом цепочек."""

    def __init__(self, n=N):
        self.n = n
        self.cells = [[] for _ in range(n)]

    def insert(self, key):
        chain = self.cells[my_hash(key, self.n)]
        if key not in chain:          # повторы не храним, как в set
            chain.append(key)

    def __contains__(self, key):
        return key in self.cells[my_hash(key, self.n)]

    def __iter__(self):
        """Итератор по длинам цепочек всех N ячеек."""
        for chain in self.cells:
            yield len(chain)


def random_str(m):
    """Случайная строка длины m из латинских букв и цифр."""
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(m))


def main():
    random.seed(12)  # чтобы результат повторялся при каждом запуске

    words = set()    # set нужен только для того, чтобы строки были разными
    while len(words) < N * N:
        words.add(random_str(M))

    table = HashTable(N)
    for word in sorted(words):
        table.insert(word)

    lengths = list(table)
    mean = sum(lengths) / N
    std = (sum((x - mean) ** 2 for x in lengths) / N) ** 0.5
    empty = lengths.count(0)

    print("Распределение коллизий (ячейка: длина цепочки)")
    for i, length in enumerate(lengths):
        print(f"{i:3}: {length:3} {'#' * length}")

    print(f"\nВсего строк: {sum(lengths)}")
    print(f"Коллизий: {sum(lengths) - (N - empty)}")
    print(f"Пустых ячеек: {empty}")
    print(f"Мин: {min(lengths)}, макс: {max(lengths)}, среднее: {mean:.2f}")
    print(f"СКО: {std:.2f}")

    plt.figure(figsize=(10, 4.5))
    plt.bar(range(N), lengths, label="длина цепочки")
    plt.axhline(mean, color="red", linestyle="--", label=f"идеал = {N}")
    plt.xlabel("Номер ячейки")
    plt.ylabel("Число строк")
    plt.title("Распределение строк по ячейкам")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig("collisions.png", dpi=160)


if __name__ == "__main__":
    main()
