"""
Учебная практика. Задание №3. Хеш-функция SHA-1.
Выполнил: Мазанов Иман Сиражутдинович, группа 16.
"""

from functools import reduce

try:
    import hashlib
except ImportError:
    hashlib = None  # В CodeSkulptor3 нет hashlib, поэтому тесты возьмут встроенные эталоны

MASK32 = 0xFFFFFFFF  # 32 единичных бита: обрезаем числа до 32 бит (mod 2^32)


def rotl32(value, shift):
    """Циклический сдвиг 32-битного числа влево на shift бит."""
    return ((value << shift) | (value >> (32 - shift))) & MASK32


def padding(message):
    """
    Генератор, который превращает ASCII-строку в поток 512-битных целых чисел:
      1) упаковать каждый символ по 8 бит: data = (data << 8) | ord(ch)
      2) всегда дописать один бит '1': data = (data << 1) | 1
      3) дописать нули так, чтобы до конца 512-битного блока осталось ровно 64 бита:
         zero_bits = (448 - total_bits) % 512
      4) доклеить 64-битную исходную длину сообщения в битах (len(message) * 8)
      5) нарезать data на 512-битные блоки слева направо (от старшего к младшему)
         и выдавать по одному через yield:
         mask512 = (1 << 512) - 1
         for block_idx in range(num_blocks - 1, -1, -1):
             yield (data >> (block_idx * 512)) & mask512
    """
    # по заданию поддерживаются только ASCII-строки
    if any(ord(ch) > 127 for ch in message):
        raise ValueError("Поддерживаются только ASCII-строки")

    # 1) символы сообщения по 8 бит
    data = 0
    for ch in message:
        data = (data << 8) | ord(ch)
    total_bits = len(message) * 8

    # 2) бит '1'
    data = (data << 1) | 1
    total_bits += 1

    # 3) нули, чтобы до конца блока осталось 64 бита
    zero_bits = (448 - total_bits) % 512
    data <<= zero_bits
    total_bits += zero_bits

    # 4) 64-битная длина исходного сообщения
    data = (data << 64) | (len(message) * 8)
    total_bits += 64

    # 5) выдача 512-битных блоков от старшего к младшему
    num_blocks = total_bits // 512
    mask512 = (1 << 512) - 1
    for block_idx in range(num_blocks - 1, -1, -1):
        yield (data >> (block_idx * 512)) & mask512


def genW(x):
    """
    Принимает один 512-битный блок x, готовит 80 раундовых слов W[0..79]
    и возвращает замыкание makeGenerator(j), которое «помнит» список W.
    """
    W = [0] * 80

    for i in range(80):
        if i < 16:
            # первые 16 слов берутся из блока слева направо
            W[i] = (x >> (32 * (15 - i))) & MASK32
        else:
            # остальные 64 слова получаются из предыдущих
            W[i] = rotl32(W[i - 3] ^ W[i - 8] ^ W[i - 14] ^ W[i - 16], 1)

    def makeGenerator(j):
        return W[j]

    return makeGenerator


def sha1(message):
    # Пять стартовых 32-битных чисел стандарта SHA-1 (H0)
    H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]

    # Берём по одному 512-битному блоку из генератора padding
    for x in padding(message):
        # Создаём замыкание, которое выдаёт раундовые слова W(0)..W(79)
        W = genW(x)

        # Копируем текущее состояние H в 5 рабочих регистров перед 80 раундами
        A, B, C, D, E = H

        for j in range(80):
            # функция f и константа K зависят от номера раунда
            if j < 20:
                f = (B & C) | ((~B & MASK32) & D)
                K = 0x5A827999
            elif j < 40:
                f = B ^ C ^ D
                K = 0x6ED9EBA1
            elif j < 60:
                f = (B & C) | (B & D) | (C & D)
                K = 0x8F1BBCDC
            else:
                f = B ^ C ^ D
                K = 0xCA62C1D6

            temp = (rotl32(A, 5) + f + E + K + W(j)) & MASK32
            E = D
            D = C
            C = rotl32(B, 30)
            B = A
            A = temp

        # прибавляем результат блока к состоянию по модулю 2^32
        H[0] = (H[0] + A) & MASK32
        H[1] = (H[1] + B) & MASK32
        H[2] = (H[2] + C) & MASK32
        H[3] = (H[3] + D) & MASK32
        H[4] = (H[4] + E) & MASK32

    # Склеиваем 5 чисел H[0..4] в 40-символьную hex-строку
    return makeHashStr(H)


def makeHashStr(H):
    # Склеиваем 5 слов по 32 бита в одно 160-битное число и переводим в hex
    # с сохранением ведущих нулей (ровно 40 символов)
    res = hex(reduce(lambda a, b: (a << 32) | b, H, 0))[2:]
    return res if len(res) == 40 else "0" * (40 - len(res)) + res


if __name__ == "__main__":
    # 8 контрольных тестов (включая границы 55/56/64 байта и ведущие нули "0098...")
    tests = [
        ("", "da39a3ee5e6b4b0d3255bfef95601890afd80709"),
        ("abc", "a9993e364706816aba3e25717850c26c9cd0d89d"),
        ("a" * 55, "c1c8bbdc22796e28c0e15163d20899b65621d65a"),  # 440 бит -> 1 блок
        ("a" * 56, "c2db330f6083854c99d4b5bfb6e8f29f201be699"),  # 448 бит -> 2 блока
        ("a" * 64, "0098ba824b5c16427bd7a1122a5a442a25ec644d"),  # 512 бит -> 2 блока + '00...'
        (
            "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
            "84983e441c3bd26ebaae4aa1f95129e5e54670f1",
        ),
        (
            "The quick brown fox jumps over the lazy dog",
            "2fd4e1c67a2d28fced849ee1bb76e7391b93eb12",
        ),
        (
            "The quick brown fox jumps over the lazy cog",
            "de9f2c7fd25e1b3afad3e85a0bd17d9b100db4b3",
        ),
    ]

    for msg, ref_hex in tests:
        expected = (
            hashlib.sha1(msg.encode("ascii")).hexdigest()
            if hashlib is not None
            else ref_hex
        )
        actual = sha1(msg)
        status = "OK" if actual == expected else "FAIL"
        label = msg if len(msg) <= 24 else msg[:21] + "... (len=" + str(len(msg)) + ")"
        print("[{}] {:32} -> {}".format(status, label, actual))
        assert actual == expected, "Не совпало для {!r}: {} != {}".format(
            msg, actual, expected
        )

    print("\nВсе 8 тестов пройдены! Ваша реализация SHA-1 работает точно по стандарту.")

    # Пример лавинного эффекта для отчёта (отличие в 1 букву: dog -> cog)
    h_dog = sha1("The quick brown fox jumps over the lazy dog")
    h_cog = sha1("The quick brown fox jumps over the lazy cog")
    diff_bits = bin(int(h_dog, 16) ^ int(h_cog, 16)).count("1")
    print("\nЛавинный эффект (dog vs cog, разница 1 символ):")
    print("  dog ->", h_dog)
    print("  cog ->", h_cog)
    print("  Изменилось бит: {} из 160 ({:.1f}%)".format(diff_bits, diff_bits / 160.0 * 100.0))
