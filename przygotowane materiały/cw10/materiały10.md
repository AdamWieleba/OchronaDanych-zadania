# Równoległa implementacja algorytmów szyfrowania blokowego i funkcji skrótu

## 1. Cel zajęć

Celem zajęć jest poznanie możliwości i ograniczeń równoległej implementacji algorytmów kryptograficznych, w szczególności:

- szyfrowania blokowego AES w różnych trybach pracy;
- równoległego szyfrowania i deszyfrowania;
- wykorzystania biblioteki `multiprocessing` do wykonywania obliczeń na wielu rdzeniach procesora;
- wykorzystania licznika w trybie CTR;
- obliczania kryptograficznych funkcji skrótu;
- weryfikacji integralności szyfrogramów;
- porównywania wydajności implementacji sekwencyjnej i równoległej.

Wszystkie przykłady przedstawiono w języku Python z wykorzystaniem biblioteki PyCryptodome.

---

# 2. Przygotowanie środowiska

## 2.1. Instalacja biblioteki

Do realizacji zadań wykorzystamy bibliotekę PyCryptodome, która udostępnia implementacje algorytmów AES, DES, SHA-256, AES-GCM oraz wiele innych mechanizmów kryptograficznych.

Instalacja:

```bash
pip install pycryptodome
```

Sprawdzenie poprawności instalacji:

```python
from Crypto.Cipher import AES
from Crypto.Hash import SHA256

print("PyCryptodome działa poprawnie")
```

Jeżeli program nie zgłasza błędu importowania modułów, biblioteka została zainstalowana prawidłowo.

## 2.2. Sprawdzenie liczby rdzeni procesora

Do sprawdzenia liczby dostępnych procesorów logicznych wykorzystujemy moduł `multiprocessing`.

```python
import multiprocessing

print("Liczba dostępnych procesorów logicznych:",
      multiprocessing.cpu_count())
```

Liczba procesorów logicznych określa maksymalną liczbę procesów, które mogą potencjalnie wykonywać obliczenia jednocześnie.

Nie oznacza to jednak, że uruchomienie tylu procesów zawsze zapewni najlepszą wydajność.

## 2.3. Przykład działania puli czterech pracowników

Do równoległego wykonywania zadań wykorzystamy `multiprocessing.Pool`.

Przykład:

```python
import multiprocessing


def square(x):
    return x * x


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        results = pool.map(square, [3, 1, 2])

    print(results)
```

Wynik:

```text
[9, 1, 4]
```

Funkcja `pool.map()` przekazuje kolejne elementy listy do pracowników.

Ważną właściwością `map()` jest zachowanie kolejności wyników zgodnej z kolejnością danych wejściowych. Nie ma znaczenia, w jakiej kolejności zakończyły się poszczególne zadania.

Instrukcja:

```python
if __name__ == "__main__":
```

jest szczególnie ważna w systemach Windows i macOS, ponieważ chroni przed niekontrolowanym ponownym uruchamianiem kodu tworzącego procesy.

---

# 3. Podstawowe informacje o AES

AES (Advanced Encryption Standard) jest symetrycznym algorytmem szyfrowania blokowego.

Oznacza to, że do szyfrowania i deszyfrowania wykorzystywany jest ten sam tajny klucz.

AES zawsze przetwarza bloki o długości:

```text
16 bajtów = 128 bitów
```

Dopuszczalne długości klucza:

| Wariant AES | Długość klucza |
|---|---:|
| AES-128 | 16 bajtów |
| AES-192 | 24 bajty |
| AES-256 | 32 bajty |

W dalszych przykładach wykorzystujemy AES-128.

Oznaczenia matematyczne:

- `K` – klucz szyfrujący;
- `E_K` – szyfrowanie pojedynczego bloku;
- `D_K` – deszyfrowanie pojedynczego bloku;
- `P_i` – blok tekstu jawnego;
- `C_i` – blok szyfrogramu;
- `IV` – wektor inicjalizujący;
- `XOR` – operacja alternatywy rozłącznej.

Operacja XOR na bajtach w Pythonie:

```python
result = a ^ b
```

Operacja XOR ma następujące właściwości:

```text
A XOR 0 = A
A XOR A = 0
(A XOR B) XOR B = A
```

Ostatnia właściwość jest szczególnie istotna dla trybów CBC i CTR.

---

# 4. Tryby pracy algorytmu AES

## 4.1. Tryb ECB (Electronic Codebook)

ECB jest najprostszym trybem pracy szyfru blokowego.

Każdy blok tekstu jawnego szyfrowany jest niezależnie.

Wzory:

```text
C_i = E_K(P_i)

P_i = D_K(C_i)
```

Oznacza to, że do zaszyfrowania dowolnego bloku potrzebne są tylko:

- klucz szyfrujący;
- dany blok tekstu jawnego.

Nie jest potrzebna informacja o pozostałych blokach.

### Możliwość równoleglenia

ECB można zrównoleglić zarówno podczas szyfrowania, jak i deszyfrowania.

Każdy pracownik może otrzymać inny blok lub grupę bloków.

Schemat:

```text
P1 ──> Pracownik 1 ──> C1
P2 ──> Pracownik 2 ──> C2
P3 ──> Pracownik 3 ──> C3
P4 ──> Pracownik 4 ──> C4
```

Nie występują tutaj zależności pomiędzy blokami.

### Wada ECB

Jeżeli dwa bloki tekstu jawnego są identyczne, otrzymamy identyczne bloki szyfrogramu.

```text
P1 = P2

C1 = C2
```

Może to ujawnić wzorce występujące w szyfrowanych danych.

Dlatego ECB nie powinien być stosowany do szyfrowania rzeczywistych danych wymagających poufności.

### Przykład – policzenie różnych bloków

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

key = b"1234567890123456"

data = b"ABCDEFGHIJKLMNOP" * 4

cipher = AES.new(key, AES.MODE_ECB)

encrypted = cipher.encrypt(pad(data, AES.block_size))

blocks = [
    encrypted[i:i + 16]
    for i in range(0, len(encrypted), 16)
]

print("Liczba wszystkich bloków:", len(blocks))
print("Liczba różnych bloków:", len(set(blocks)))
```

Wykorzystanie `set()` pozwala usunąć powtarzające się bloki.

---

## 4.2. Tryb CBC (Cipher Block Chaining)

W trybie CBC każdy blok przed zaszyfrowaniem jest łączony operacją XOR z poprzednim blokiem szyfrogramu.

Dla pierwszego bloku zamiast poprzedniego szyfrogramu wykorzystujemy IV.

Wzory szyfrowania:

```text
C_i = E_K(P_i XOR C_(i-1))

C_(-1) = IV
```

Wzory deszyfrowania:

```text
P_i = D_K(C_i) XOR C_(i-1)
```

Dla pierwszego bloku:

```text
P_0 = D_K(C_0) XOR IV
```

### Możliwość równoleglenia

**Szyfrowania CBC nie można bezpośrednio zrównoleglić**, ponieważ zaszyfrowanie kolejnego bloku wymaga wyniku szyfrowania poprzedniego bloku.

Schemat:

```text
P1 + IV
    |
    v
 Szyfrowanie
    |
    v
   C1
    |
    v
P2 XOR C1
    |
    v
 Szyfrowanie
    |
    v
   C2
    |
    v
P3 XOR C2
    |
    v
 Szyfrowanie
    |
    v
   C3
```

Każdy kolejny blok zależy od poprzedniego.

**Deszyfrowanie CBC można natomiast zrównoleglić.**

Do odszyfrowania bloku potrzebujemy:

- klucza `K`;
- aktualnego bloku szyfrogramu `C_i`;
- poprzedniego bloku szyfrogramu `C_(i-1)`.

Wszystkie bloki szyfrogramu są dostępne przed rozpoczęciem deszyfrowania.

Dlatego różni pracownicy mogą odszyfrowywać różne fragmenty danych.

Ważne: jeżeli dzielimy szyfrogram na porcje, każda porcja musi otrzymać dodatkowo blok szyfrogramu bezpośrednio poprzedzający jej początek.

Pierwsza porcja wykorzystuje IV.

### Wpływ uszkodzenia bloku

Uszkodzenie bloku `C_i` powoduje:

- całkowite uszkodzenie odpowiadającego mu bloku tekstu jawnego;
- zmianę bitów w odpowiadających im pozycjach następnego bloku tekstu jawnego.

Jest to kolejny powód, dla którego CBC powinien być łączony z mechanizmem uwierzytelniania.

---

## 4.3. Tryb CTR (Counter)

CTR wykorzystuje szyfrowanie kolejnych wartości licznika zamiast bezpośredniego szyfrowania bloków tekstu jawnego.

Wzory:

```text
C_i = P_i XOR E_K(counter_i)

P_i = C_i XOR E_K(counter_i)
```

Wynik szyfrowania licznika jest wykorzystywany jako strumień klucza.

Ponieważ:

```text
A XOR B XOR B = A
```

do szyfrowania i deszyfrowania wykorzystujemy tę samą operację XOR.

### Możliwość równoleglenia

CTR można zrównoleglić zarówno podczas szyfrowania, jak i deszyfrowania.

Każdy blok może być przetwarzany niezależnie, jeżeli znamy jego wartość licznika.

Schemat:

```text
P1 + licznik N     ──> Pracownik 1 ──> C1
P2 + licznik N+1   ──> Pracownik 2 ──> C2
P3 + licznik N+2   ──> Pracownik 3 ──> C3
P4 + licznik N+3   ──> Pracownik 4 ──> C4
```

### Licznik w PyCryptodome

W bibliotece PyCryptodome tryb CTR można skonfigurować za pomocą:

```python
cipher = AES.new(
    key,
    AES.MODE_CTR,
    nonce=nonce,
    initial_value=initial_value
)
```

`nonce` określa stałą część licznika, a `initial_value` początkową wartość jego zmiennej części.

Dla AES:

```text
nonce + pole licznika = 16 bajtów
```

Przykład:

```python
from Crypto.Cipher import AES

key = b"1234567890123456"
nonce = b"12345678"

cipher = AES.new(
    key,
    AES.MODE_CTR,
    nonce=nonce,
    initial_value=0
)

encrypted = cipher.encrypt(b"Przykladowa wiadomosc")
print(encrypted.hex())
```

### Przesuwanie licznika podczas podziału danych

Załóżmy, że dzielimy dane na porcje:

- pierwsza porcja: bajty 0–63;
- druga porcja: bajty 64–127.

Jeden blok AES ma 16 bajtów.

W pierwszej porcji znajdują się cztery bloki:

```text
64 / 16 = 4
```

Jeżeli pierwsza porcja zaczyna się od licznika `N`, druga musi rozpocząć się od:

```text
N + 4
```

Ogólny wzór:

```text
nowy_licznik = początkowy_licznik + offset_bajtowy / 16
```

Offset musi być wielokrotnością 16, jeżeli rozpoczynamy przetwarzanie od granicy bloku.

Przykład:

```text
offset = 131072 bajty

131072 / 16 = 8192
```

Nowa porcja rozpoczyna się od licznika zwiększonego o 8192.

### Bardzo ważna zasada bezpieczeństwa CTR

Przy tym samym kluczu nie wolno ponownie wykorzystywać tej samej wartości licznika.

Jeżeli użyjemy ponownie tego samego strumienia klucza, otrzymamy:

```text
C XOR C' = P XOR P'
```

Może to umożliwić odzyskanie informacji o wiadomościach.

Wartości licznika muszą być unikalne dla wszystkich wiadomości szyfrowanych tym samym kluczem.

### Niepełny blok

CTR obsługuje również dane, których długość nie jest wielokrotnością 16 bajtów.

Nie wymaga dopełnienia PKCS#7.

---

# 5. Dopełnienie PKCS#7

Tryby ECB i CBC wymagają danych o długości będącej wielokrotnością rozmiaru bloku.

Dla AES rozmiar bloku wynosi 16 bajtów.

Jeżeli wiadomość nie ma odpowiedniej długości, stosujemy dopełnienie PKCS#7.

Zasada:

Do danych dodajemy tyle bajtów, ile wynosi brakująca długość bloku. Każdy dodany bajt otrzymuje wartość równą liczbie dodanych bajtów.

Przykłady:

| Długość wiadomości | Dodawane bajty |
|---|---|
| 15 B | `01` |
| 14 B | `02 02` |
| 30 B | `02 02` |
| 32 B | 16 bajtów `10` |

W przypadku wiadomości o długości 32 bajtów dodajemy cały nowy blok, ponieważ nie ma wolnego miejsca w ostatnim bloku.

### Implementacja w PyCryptodome

```python
from Crypto.Util.Padding import pad, unpad

data = b"Przykladowa wiadomosc"

padded = pad(data, 16)

print("Przed dopełnieniem:", len(data))
print("Po dopełnieniu:", len(padded))

original = unpad(padded, 16)

print(original)
```

Dopełnienie należy dodać do całej wiadomości przed podziałem na porcje.

Po odszyfrowaniu należy:

1. połączyć wszystkie odszyfrowane porcje;
2. wykonać `unpad()` jeden raz;
3. otrzymać oryginalną wiadomość.

Nie należy usuwać dopełnienia osobno z każdej porcji.

---

# 6. Porównanie możliwości równoleglenia

| Tryb | Równoległe szyfrowanie | Równoległe deszyfrowanie |
|---|---|---|
| ECB | TAK | TAK |
| CBC | NIE | TAK |
| CTR | TAK | TAK |

Uzasadnienie:

- ECB – każdy blok jest niezależny.
- CBC – szyfrowanie wymaga poprzedniego szyfrogramu, natomiast deszyfrowanie wykorzystuje już dostępne bloki szyfrogramu.
- CTR – każdy blok korzysta z osobnej wartości licznika.

---

# 7. Implementacja równoległego szyfrowania AES w ECB

Poniższy program dzieli wiadomość na porcje, a następnie przekazuje je do czterech pracowników.

Każdy pracownik szyfruje swoją porcję niezależnie.

```python
import multiprocessing

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


def encrypt_worker(args):
    key, data = args

    cipher = AES.new(key, AES.MODE_ECB)

    return cipher.encrypt(data)


def decrypt_worker(args):
    key, data = args

    cipher = AES.new(key, AES.MODE_ECB)

    return cipher.decrypt(data)


def split_blocks(data, block_size=16):
    return [
        data[i:i + block_size]
        for i in range(0, len(data), block_size)
    ]


def parallel_encrypt(data, key, workers=4):
    data = pad(data, AES.block_size)

    blocks = split_blocks(data)

    with multiprocessing.Pool(workers) as pool:
        encrypted_blocks = pool.map(
            encrypt_worker,
            [(key, block) for block in blocks]
        )

    return b"".join(encrypted_blocks)


def parallel_decrypt(data, key, workers=4):
    blocks = split_blocks(data)

    with multiprocessing.Pool(workers) as pool:
        decrypted_blocks = pool.map(
            decrypt_worker,
            [(key, block) for block in blocks]
        )

    decrypted = b"".join(decrypted_blocks)

    return unpad(decrypted, AES.block_size)


if __name__ == "__main__":

    key = b"1234567890123456"

    message = (
        b"To jest przykladowa wiadomosc "
        b"do testowania rownoleglego AES ECB. "
        b"Sprawdzamy poprawnosc szyfrowania."
    )

    encrypted = parallel_encrypt(message, key)

    decrypted = parallel_decrypt(encrypted, key)

    print("Oryginal:", message)
    print("Szyfrogram:", encrypted.hex())
    print("Odszyfrowane:", decrypted)

    print("Czy dane sa identyczne:", message == decrypted)
```

Oczekiwany wynik końcowy:

```text
Czy dane sa identyczne: True
```

### Dlaczego program działa równolegle?

Każdy blok jest szyfrowany osobno.

Nie ma znaczenia, czy pracownik zakończy obliczenia wcześniej, czy później, ponieważ `pool.map()` zwraca wyniki w kolejności odpowiadającej wejściowej liście bloków.

---

# 8. Implementacja równoległego deszyfrowania CBC

W CBC nie można bezpośrednio zrównoleglić szyfrowania, ale deszyfrowanie jest możliwe.

Wykorzystamy AES w trybie ECB do odszyfrowania pojedynczego bloku, a następnie wykonamy operację XOR z poprzednim blokiem szyfrogramu.

Jest to bezpośrednia implementacja wzoru:

```text
P_i = D_K(C_i) XOR C_(i-1)
```

Kod:

```python
import multiprocessing

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


def xor_bytes(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def cbc_encrypt(data, key, iv):
    data = pad(data, AES.block_size)

    cipher = AES.new(
        key,
        AES.MODE_CBC,
        iv=iv
    )

    return cipher.encrypt(data)


def cbc_decrypt_worker(args):
    key, ciphertext_chunk, previous_block = args

    cipher = AES.new(key, AES.MODE_ECB)

    result = []

    for i in range(0, len(ciphertext_chunk), AES.block_size):

        current_block = ciphertext_chunk[
            i:i + AES.block_size
        ]

        decrypted = cipher.decrypt(current_block)

        plaintext = xor_bytes(
            decrypted,
            previous_block
        )

        result.append(plaintext)

        previous_block = current_block

    return b"".join(result)


def parallel_cbc_decrypt(
    ciphertext,
    key,
    iv,
    workers=4
):

    block_size = AES.block_size

    if len(ciphertext) == 0:
        raise ValueError("Szyfrogram jest pusty")

    if len(ciphertext) % block_size != 0:
        raise ValueError("Niepoprawna dlugosc szyfrogramu")

    blocks = [
        ciphertext[i:i + block_size]
        for i in range(0, len(ciphertext), block_size)
    ]

    blocks_per_worker = (
        len(blocks) + workers - 1
    ) // workers

    tasks = []

    for start in range(0, len(blocks), blocks_per_worker):

        end = min(
            start + blocks_per_worker,
            len(blocks)
        )

        chunk = b"".join(blocks[start:end])

        if start == 0:
            previous_block = iv
        else:
            previous_block = blocks[start - 1]

        tasks.append((
            key,
            chunk,
            previous_block
        ))

    with multiprocessing.Pool(workers) as pool:

        results = pool.map(
            cbc_decrypt_worker,
            tasks
        )

    decrypted = b"".join(results)

    return unpad(decrypted, block_size)


if __name__ == "__main__":

    key = b"1234567890123456"
    iv = b"abcdefghijklmnop"

    message = (
        b"Przykladowa wiadomosc do testowania "
        b"rownoleglego deszyfrowania AES CBC. "
        b"Pracownicy otrzymuja rozne fragmenty."
    )

    encrypted = cbc_encrypt(
        message,
        key,
        iv
    )

    decrypted = parallel_cbc_decrypt(
        encrypted,
        key,
        iv,
        workers=4
    )

    print("Oryginal:", message)
    print("Odszyfrowane:", decrypted)

    print("Poprawnosc:", message == decrypted)
```

Oczekiwany wynik:

```text
Poprawnosc: True
```

### Wyjaśnienie podziału na porcje

Załóżmy, że mamy 12 bloków szyfrogramu i czterech pracowników.

Każdy pracownik otrzyma trzy bloki.

| Pracownik | Bloki szyfrogramu | Dodatkowe dane |
|---|---|---|
| 1 | C0, C1, C2 | IV |
| 2 | C3, C4, C5 | C2 |
| 3 | C6, C7, C8 | C5 |
| 4 | C9, C10, C11 | C8 |

Dzięki przekazaniu poprzedniego bloku szyfrogramu każda porcja może być odszyfrowana niezależnie.

---

# 9. Implementacja równoległego szyfrowania i deszyfrowania AES CTR

CTR pozwala na równoległe szyfrowanie i deszyfrowanie.

Najważniejszą kwestią jest odpowiednie ustawienie licznika dla każdej porcji.

W przykładzie wykorzystujemy:

- AES-128;
- nonce o długości 8 bajtów;
- licznik o długości 8 bajtów;
- porcje o rozmiarze będącym wielokrotnością 16 bajtów.

Kod:

```python
import multiprocessing

from Crypto.Cipher import AES


BLOCK_SIZE = AES.block_size


def ctr_worker(args):

    key, nonce, initial_value, data = args

    cipher = AES.new(
        key,
        AES.MODE_CTR,
        nonce=nonce,
        initial_value=initial_value
    )

    return cipher.encrypt(data)


def parallel_ctr(data, key, nonce, initial_value=0, workers=4):

    if len(nonce) >= BLOCK_SIZE:
        raise ValueError("Nonce musi byc krotsze niz 16 bajtow")

    counter_bits = 8 * (BLOCK_SIZE - len(nonce))

    max_counter = 1 << counter_bits

    # Rozmiar porcji musi być wielokrotnością bloku AES.
    chunk_size = max(
        BLOCK_SIZE,
        (
            (len(data) + workers * BLOCK_SIZE - 1)
            // (workers * BLOCK_SIZE)
        ) * BLOCK_SIZE
    )

    tasks = []

    for offset in range(0, len(data), chunk_size):

        chunk = data[offset:offset + chunk_size]

        # Numer bloku, od którego rozpoczyna się porcja.
        block_offset = offset // BLOCK_SIZE

        chunk_counter = initial_value + block_offset

        blocks_needed = (
            len(chunk) + BLOCK_SIZE - 1
        ) // BLOCK_SIZE

        if chunk_counter + blocks_needed > max_counter:
            raise OverflowError("Przekroczono zakres licznika CTR")

        tasks.append((
            key,
            nonce,
            chunk_counter,
            chunk
        ))

    with multiprocessing.Pool(workers) as pool:

        results = pool.map(
            ctr_worker,
            tasks
        )

    return b"".join(results)


if __name__ == "__main__":

    key = b"1234567890123456"

    nonce = b"12345678"

    message = (
        b"Przykladowa wiadomosc szyfrowana w trybie CTR. "
        b"Ten tryb pozwala na rownolegle przetwarzanie danych."
    ) * 100

    encrypted = parallel_ctr(
        message,
        key,
        nonce,
        initial_value=0,
        workers=4
    )

    decrypted = parallel_ctr(
        encrypted,
        key,
        nonce,
        initial_value=0,
        workers=4
    )

    print("Oryginal:", message[:60])
    print("Odszyfrowane:", decrypted[:60])

    print("Poprawnosc:", message == decrypted)
```

Oczekiwany wynik:

```text
Poprawnosc: True
```

### Dlaczego ta sama funkcja służy do szyfrowania i deszyfrowania?

CTR wykorzystuje operację XOR:

```text
C = P XOR strumien_klucza

P = C XOR strumien_klucza
```

Dlatego funkcja `parallel_ctr()` może być wykorzystana do obu operacji.

### Ważna uwaga dotycząca licznika

Każdy pracownik otrzymuje inny początkowy licznik.

Przykładowo:

```text
Porcja 1: licznik 0
Porcja 2: licznik 4
Porcja 3: licznik 8
Porcja 4: licznik 12
```

Dokładne wartości zależą od rozmiaru porcji.

Nie można dopuścić do sytuacji, w której dwie porcje wykorzystują te same bloki strumienia klucza.

W przypadku danych niepodzielonych na pełne bloki należy dodatkowo uwzględnić przesunięcie wewnątrz bloku. Przedstawiona implementacja celowo dzieli porcje wyłącznie na granicach bloków, a niepełny blok występuje najwyżej na końcu całej wiadomości.

---

# 10. Przykładowe zadanie – szyfrowanie CTR przy użyciu DES

W materiałach znajduje się również zadanie polegające na szyfrowaniu w trybie CTR z wykorzystaniem DES.

DES jest starszym algorytmem szyfrowania blokowego.

Najważniejsze parametry:

| Parametr | Wartość |
|---|---:|
| Rozmiar bloku | 8 bajtów |
| Długość klucza | 8 bajtów |
| Efektywna długość klucza | 56 bitów |

DES nie jest obecnie bezpieczny do ochrony rzeczywistych danych. Wykorzystujemy go wyłącznie w celach edukacyjnych.

Podobnie jak AES CTR, DES CTR pozwala na równoległe szyfrowanie i deszyfrowanie.

Kod:

```python
import multiprocessing

from Crypto.Cipher import DES


BLOCK_SIZE = DES.block_size


def des_ctr_worker(args):

    key, nonce, initial_value, data = args

    cipher = DES.new(
        key,
        DES.MODE_CTR,
        nonce=nonce,
        initial_value=initial_value
    )

    return cipher.encrypt(data)


def parallel_des_ctr(
    data,
    key,
    nonce,
    initial_value=0,
    workers=4
):

    if len(nonce) >= BLOCK_SIZE:
        raise ValueError("Nonce musi byc krotsze niz 8 bajtow")

    counter_bits = 8 * (BLOCK_SIZE - len(nonce))

    max_counter = 1 << counter_bits

    chunk_size = max(
        BLOCK_SIZE,
        (
            (len(data) + workers * BLOCK_SIZE - 1)
            // (workers * BLOCK_SIZE)
        ) * BLOCK_SIZE
    )

    tasks = []

    for offset in range(0, len(data), chunk_size):

        chunk = data[offset:offset + chunk_size]

        block_offset = offset // BLOCK_SIZE

        chunk_counter = initial_value + block_offset

        blocks_needed = (
            len(chunk) + BLOCK_SIZE - 1
        ) // BLOCK_SIZE

        if chunk_counter + blocks_needed > max_counter:
            raise OverflowError("Przekroczono zakres licznika DES CTR")

        tasks.append((
            key,
            nonce,
            chunk_counter,
            chunk
        ))

    with multiprocessing.Pool(workers) as pool:

        results = pool.map(
            des_ctr_worker,
            tasks
        )

    return b"".join(results)


if __name__ == "__main__":

    key = b"12345678"

    nonce = b"ABCD"

    message = (
        b"Przykladowa wiadomosc DES CTR. "
        b"Testujemy rownolegle szyfrowanie."
    ) * 100

    encrypted = parallel_des_ctr(
        message,
        key,
        nonce,
        workers=4
    )

    decrypted = parallel_des_ctr(
        encrypted,
        key,
        nonce,
        workers=4
    )

    print("Poprawnosc:", message == decrypted)
```

Wynik:

```text
Poprawnosc: True
```

Warto zauważyć, że dla DES przesunięcie licznika obliczamy, dzieląc offset bajtowy przez 8, a nie przez 16.

Wynika to z różnicy rozmiaru bloku obu algorytmów.

---

# 11. Kryptograficzne funkcje skrótu

Funkcje skrótu służą do obliczania skrótu danych o dowolnej długości.

Wynikiem jest ciąg bajtów o ustalonej długości.

Przykłady:

| Algorytm | Długość skrótu |
|---|---:|
| MD5 | 128 bitów |
| SHA-1 | 160 bitów |
| SHA-256 | 256 bitów |
| SHA-512 | 512 bitów |

W Pythonie możemy wykorzystać bibliotekę PyCryptodome.

Przykład SHA-256:

```python
from Crypto.Hash import SHA256

data = b"Przykladowa wiadomosc"

hash_object = SHA256.new(data=data)

print("Skrót:", hash_object.hexdigest())
```

### Czy funkcje skrótu można zrównoleglić?

Zwykłe funkcje skrótu, takie jak SHA-256, przetwarzają wiadomość w kolejnych blokach, a stan obliczeń z jednego bloku jest wykorzystywany podczas przetwarzania następnego.

Nie można więc po prostu obliczyć SHA-256 osobno dla każdej części wiadomości, a następnie połączyć wyników i otrzymać SHA-256 całej wiadomości.

Przykładowo:

```text
SHA256(A + B) != SHA256(A) + SHA256(B)
```

Nie oznacza to jednak, że nie istnieją metody równoległego przetwarzania danych z wykorzystaniem funkcji skrótu.

Można na przykład zastosować konstrukcję drzewa Merkle'a:

1. Dzielimy wiadomość na fragmenty.
2. Obliczamy osobny skrót każdego fragmentu.
3. Łączymy otrzymane skróty w pary.
4. Obliczamy skróty kolejnych poziomów.
5. Powtarzamy operację aż do uzyskania jednego skrótu głównego.

Jest to jednak inna konstrukcja niż standardowy SHA-256 całej wiadomości.

### Przykład równoległego obliczania skrótów fragmentów

```python
import multiprocessing

from Crypto.Hash import SHA256


def hash_worker(data):

    return SHA256.new(data=data).hexdigest()


if __name__ == "__main__":

    message = b"Przykladowe dane " * 10000

    chunk_size = 4096

    chunks = [
        message[i:i + chunk_size]
        for i in range(0, len(message), chunk_size)
    ]

    with multiprocessing.Pool(4) as pool:

        hashes = pool.map(
            hash_worker,
            chunks
        )

    print("Liczba fragmentow:", len(hashes))

    for i, value in enumerate(hashes):
        print(f"Fragment {i}: {value}")
```

Program oblicza osobne skróty fragmentów równolegle.

Nie jest to jednak standardowy skrót SHA-256 całej wiadomości. W praktyce taka konstrukcja może służyć do weryfikacji fragmentów lub budowania drzewa Merkle'a.

---

# 12. Szyfrowanie uwierzytelnione AES-GCM

ECB, CBC i CTR zapewniają szyfrowanie, ale same nie zapewniają integralności danych.

Oznacza to, że atakujący może zmodyfikować szyfrogram, a odbiorca nie musi otrzymać informacji, że dane zostały zmienione.

Rozwiązaniem jest zastosowanie szyfrowania uwierzytelnionego, na przykład AES-GCM.

GCM (Galois/Counter Mode) zapewnia:

- poufność danych;
- kontrolę integralności;
- uwierzytelnienie szyfrogramu;
- możliwość uwierzytelnienia dodatkowych danych, które nie są szyfrowane (AAD).

Wynikiem szyfrowania są:

1. szyfrogram;
2. tag uwierzytelniający.

Przykład:

```python
from Crypto.Cipher import AES


key = b"1234567890123456"

nonce = b"unique_nonce_123"

message = b"Tajna wiadomosc"

cipher = AES.new(
    key,
    AES.MODE_GCM,
    nonce=nonce
)

ciphertext, tag = cipher.encrypt_and_digest(message)

print("Szyfrogram:", ciphertext.hex())
print("Tag:", tag.hex())


# Deszyfrowanie i weryfikacja

decipher = AES.new(
    key,
    AES.MODE_GCM,
    nonce=nonce
)

plaintext = decipher.decrypt_and_verify(
    ciphertext,
    tag
)

print("Odszyfrowane:", plaintext)
```

Jeżeli szyfrogram lub tag zostaną zmodyfikowane, funkcja `decrypt_and_verify()` zgłosi wyjątek.

### Przykład wykrywania modyfikacji danych

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


key = b"1234567890123456"
nonce = b"unique_nonce_123"

message = b"Wazna wiadomosc"

cipher = AES.new(
    key,
    AES.MODE_GCM,
    nonce=nonce
)

ciphertext, tag = cipher.encrypt_and_digest(message)

# Modyfikujemy szyfrogram.
modified = bytearray(ciphertext)
modified[0] ^= 1

decipher = AES.new(
    key,
    AES.MODE_GCM,
    nonce=nonce
)

try:

    decipher.decrypt_and_verify(
        bytes(modified),
        tag
    )

    print("Dane poprawne")

except ValueError:

    print("Wykryto modyfikacje danych!")
```

Oczekiwany wynik:

```text
Wykryto modyfikacje danych!
```

### Czy AES-GCM można równoleglić?

GCM wykorzystuje wewnętrznie CTR do szyfrowania, dlatego generowanie strumienia szyfrującego może być równoległe.

Dodatkowo GCM wykorzystuje funkcję GHASH do uwierzytelniania danych.

GHASH posiada strukturę matematyczną pozwalającą na odpowiednie łączenie wyników częściowych, dlatego istnieją równoległe implementacje tego mechanizmu.

Nie oznacza to jednak, że można niezależnie wygenerować tag dla każdej porcji i potraktować go jako tag całej wiadomości.

**Tag powinien uwierzytelniać całą wiadomość.**

W praktyce najbezpieczniej jest korzystać z gotowej implementacji AES-GCM, przekazując jej całą wiadomość i weryfikując jeden tag.

---

# 13. Porównywanie wydajności

Aby sprawdzić, czy równoległe przetwarzanie faktycznie przyspiesza obliczenia, należy wykonać pomiary.

Do mierzenia czasu wykorzystujemy:

```python
import time

start = time.perf_counter()

# Operacja

end = time.perf_counter()

elapsed = end - start
```

`time.perf_counter()` jest zegarem monotonicznym, odpowiednim do pomiarów czasu wykonywania operacji.

## 13.1. Przepustowość

Przepustowość określa ilość danych przetwarzanych w jednostce czasu.

Wzór:

```text
Przepustowość = Rozmiar danych / Czas
```

Przy wykorzystaniu MiB:

```text
1 MiB = 1024 * 1024 bajtów
```

Przykład:

```text
Rozmiar danych = 8 MiB
Czas = 0,5 s

Przepustowość = 8 / 0,5

Przepustowość = 16 MiB/s
```

## 13.2. Pomiar mediany

Pojedynczy pomiar może być niedokładny ze względu na obciążenie systemu.

Dlatego wykonujemy kilka pomiarów i obliczamy medianę.

Przykładowy kod:

```python
import time
import statistics

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


def encrypt_sequential(data, key):

    cipher = AES.new(
        key,
        AES.MODE_ECB
    )

    return cipher.encrypt(
        pad(data, AES.block_size)
    )


def measure(function, data, key, repetitions=5):

    times = []

    for _ in range(repetitions):

        start = time.perf_counter()

        result = function(data, key)

        end = time.perf_counter()

        times.append(end - start)

    median_time = statistics.median(times)

    size_mib = len(data) / (1024 * 1024)

    throughput = size_mib / median_time

    return result, median_time, throughput


if __name__ == "__main__":

    key = b"1234567890123456"

    data = b"A" * (8 * 1024 * 1024)

    result, elapsed, speed = measure(
        encrypt_sequential,
        data,
        key
    )

    print("Mediana czasu:", elapsed, "s")

    print("Przepustowosc:", speed, "MiB/s")
```

Aby porównać wersję równoległą z sekwencyjną, należy wykonać analogiczny pomiar dla obu implementacji.

Ważne jest, aby porównywać wyniki dla tych samych danych, tego samego klucza i tych samych parametrów algorytmu.

## 13.3. Porównanie poprawności

Przed porównywaniem wydajności należy sprawdzić, czy obie implementacje generują identyczny wynik.

Przykład:

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


key = b"1234567890123456"

data = b"Przykladowe dane do testow"


# Wersja sekwencyjna

cipher = AES.new(
    key,
    AES.MODE_ECB
)

sequential = cipher.encrypt(
    pad(data, AES.block_size)
)


# Wersja rownolegla

parallel = parallel_encrypt(
    data,
    key,
    workers=4
)


print("Wyniki identyczne:", sequential == parallel)
```

Oczekiwany wynik:

```text
Wyniki identyczne: True
```

Przedstawiony fragment zakłada, że funkcja `parallel_encrypt()` została wcześniej zdefiniowana w programie.

---

# 14. Prawo Amdahla

Prawo Amdahla określa teoretyczne ograniczenie przyspieszenia programu przez zastosowanie wielu pracowników.

Nie każda część programu może być wykonywana równolegle.

Oznaczenia:

- `s` – część programu wykonywana sekwencyjnie;
- `1 - s` – część programu możliwa do zrównoleglenia;
- `p` – liczba pracowników.

Wzór:

```text
Przyspieszenie = 1 / (s + (1-s)/p)
```

### Przykład

Załóżmy:

```text
s = 0,2
p = 4
```

Obliczenie:

```text
Przyspieszenie = 1 / (0,2 + (1-0,2)/4)

Przyspieszenie = 1 / (0,2 + 0,2)

Przyspieszenie = 1 / 0,4

Przyspieszenie = 2,5
```

Teoretyczne maksymalne przyspieszenie wynosi 2,5 raza.

W praktyce wynik może być gorszy ze względu na:

- uruchamianie procesów;
- kopiowanie danych między procesami;
- synchronizację;
- łączenie wyników;
- ograniczenia pamięci;
- obciążenie procesora;
- koszt komunikacji między procesami.

Dlatego czterech pracowników nie musi oznaczać czterokrotnie większej wydajności.

### Dlaczego multiprocessing zamiast threading?

Python posiada mechanizm GIL (Global Interpreter Lock), który w typowym interpreterze CPython ogranicza jednoczesne wykonywanie kodu bajtowego Pythona przez wiele wątków.

`multiprocessing` tworzy osobne procesy, które mogą wykonywać kod na różnych rdzeniach procesora.

Nie oznacza to, że wątki nigdy nie są przydatne. Niektóre operacje bibliotek natywnych mogą zwalniać GIL.

---

# 15. Kompleksowy przykład porównania ECB, CBC i CTR

Poniższy program pozwala porównać poprawność i czas szyfrowania w różnych trybach AES.

Wykorzystuje funkcje dostępne w PyCryptodome.

```python
import time
import statistics

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


KEY = b"1234567890123456"

IV = b"abcdefghijklmnop"

NONCE = b"12345678"


def ecb_encrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_ECB
    )

    return cipher.encrypt(
        pad(data, AES.block_size)
    )


def ecb_decrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_ECB
    )

    return unpad(
        cipher.decrypt(data),
        AES.block_size
    )


def cbc_encrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_CBC,
        iv=IV
    )

    return cipher.encrypt(
        pad(data, AES.block_size)
    )


def cbc_decrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_CBC,
        iv=IV
    )

    return unpad(
        cipher.decrypt(data),
        AES.block_size
    )


def ctr_encrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_CTR,
        nonce=NONCE,
        initial_value=0
    )

    return cipher.encrypt(data)


def ctr_decrypt(data):

    cipher = AES.new(
        KEY,
        AES.MODE_CTR,
        nonce=NONCE,
        initial_value=0
    )

    return cipher.decrypt(data)


def measure(function, data, repetitions=5):

    times = []

    result = None

    for _ in range(repetitions):

        start = time.perf_counter()

        result = function(data)

        end = time.perf_counter()

        times.append(end - start)

    median = statistics.median(times)

    return result, median


if __name__ == "__main__":

    data = b"A" * (8 * 1024 * 1024)

    modes = [
        ("ECB", ecb_encrypt, ecb_decrypt),
        ("CBC", cbc_encrypt, cbc_decrypt),
        ("CTR", ctr_encrypt, ctr_decrypt)
    ]

    for name, encrypt, decrypt in modes:

        encrypted, encryption_time = measure(
            encrypt,
            data
        )

        decrypted, decryption_time = measure(
            decrypt,
            encrypted
        )

        print("\nTryb:", name)

        print(
            "Szyfrowanie:",
            round(encryption_time, 6),
            "s"
        )

        print(
            "Deszyfrowanie:",
            round(decryption_time, 6),
            "s"
        )

        print(
            "Poprawnosc:",
            decrypted == data
        )

        throughput = (
            len(data) / (1024 * 1024)
        ) / encryption_time

        print(
            "Przepustowosc:",
            round(throughput, 2),
            "MiB/s"
        )
```

Uwaga: program wykorzystuje stałe IV i nonce wyłącznie dla demonstracji oraz porównania. W rzeczywistym zastosowaniu należy generować nowe, odpowiednie wartości inicjalizujące dla każdej wiadomości i nie powtarzać nonce przy tym samym kluczu CTR lub GCM.

---

# 16. Odpowiedzi na pytania z samokontroli

## Pytanie 1

**Jakie dane są potrzebne do odszyfrowania bloku CBC o indeksie 5?**

Potrzebne są:

- klucz szyfrujący `K`;
- blok szyfrogramu `C_5`;
- poprzedni blok szyfrogramu `C_4`.

Wynika to ze wzoru:

```text
P_5 = D_K(C_5) XOR C_4
```

Nie potrzebujemy pozostałych bloków wiadomości.

## Pytanie 2

**Od którego indeksu bloku zaczyna się porcja CTR rozpoczynająca się od bajtu 131072?**

Rozmiar bloku AES wynosi 16 bajtów.

Obliczenie:

```text
131072 / 16 = 8192
```

Porcja rozpoczyna się od bloku o indeksie 8192.

Jeżeli początkowa wartość licznika wynosi `N`, nowa porcja powinna otrzymać:

```text
N + 8192
```

## Pytanie 3

**Dlaczego czterech pracowników może działać wolniej niż jeden?**

Ponieważ równoległe wykonywanie operacji wiąże się z dodatkowymi kosztami.

Przykłady:

- uruchomienie procesów;
- przekazywanie danych pracownikom;
- kopiowanie danych do pamięci procesów;
- synchronizacja;
- odbieranie i łączenie wyników.

Jeżeli operacja jest bardzo krótka, koszty te mogą być większe niż korzyści wynikające z równoległego przetwarzania.

---

# 17. Rozwiązanie przykładowych zadań

## Zadanie 1. Równoległe szyfrowanie AES w trybie ECB

Wykorzystujemy program z rozdziału 7.

Zasada działania:

1. Przygotowujemy dane.
2. Dodajemy dopełnienie PKCS#7.
3. Dzielimy dane na bloki 16-bajtowe.
4. Przekazujemy bloki do puli procesów.
5. Każdy proces szyfruje swój blok za pomocą AES ECB.
6. Łączymy wyniki w odpowiedniej kolejności.

Najważniejszą zaletą tego rozwiązania jest niezależność poszczególnych bloków.

Oczekiwany wynik testu:

```text
Poprawnosc: True
```

## Zadanie 2. Równoległe deszyfrowanie AES w trybie CBC

Wykorzystujemy program z rozdziału 8.

Zasada działania:

1. Szyfrujemy wiadomość w trybie CBC.
2. Dzielimy szyfrogram na bloki 16-bajtowe.
3. Dzielimy bloki na porcje.
4. Każdy pracownik otrzymuje swoją porcję.
5. Przekazujemy również poprzedni blok szyfrogramu.
6. Pracownik odszyfrowuje bloki za pomocą AES ECB.
7. Wykonuje XOR z poprzednim blokiem szyfrogramu.
8. Łączymy wyniki.
9. Usuwamy dopełnienie PKCS#7.

Oczekiwany wynik:

```text
Poprawnosc: True
```

## Zadanie 3. Równoległe szyfrowanie DES w trybie CTR

Wykorzystujemy program z rozdziału 10.

Zasada działania:

1. Przygotowujemy klucz DES o długości 8 bajtów.
2. Przygotowujemy nonce.
3. Dzielimy dane na porcje wyrównane do bloków 8-bajtowych.
4. Obliczamy początkowy licznik dla każdej porcji.
5. Każdy pracownik szyfruje swoją porcję w trybie CTR.
6. Łączymy wyniki.

Dla DES:

```text
Rozmiar bloku = 8 bajtów
```

Dlatego licznik kolejnej porcji obliczamy następująco:

```text
nowy_licznik = początkowy_licznik + offset / 8
```

Oczekiwany wynik:

```text
Poprawnosc: True
```

---

# 18. Najważniejsze informacje do zapamiętania

| Zagadnienie | Najważniejsza informacja |
|---|---|
| AES | Rozmiar bloku wynosi 16 bajtów |
| AES-128 | Klucz ma 16 bajtów |
| DES | Rozmiar bloku wynosi 8 bajtów |
| ECB | Można równoleglić szyfrowanie i deszyfrowanie |
| CBC | Szyfrowanie sekwencyjne, deszyfrowanie równoległe |
| CTR | Można równoleglić obie operacje |
| CBC | Każda porcja potrzebuje poprzedniego bloku szyfrogramu |
| CTR | Każda porcja musi otrzymać odpowiednio przesunięty licznik |
| PKCS#7 | Dopełnienie dodajemy przed podziałem wiadomości |
| CTR | Nie wymaga dopełnienia |
| multiprocessing | Umożliwia wykonywanie obliczeń na wielu procesach |
| pool.map() | Zachowuje kolejność wyników |
| GIL | Może ograniczać równoległe wykonywanie kodu Python przez wątki |
| perf_counter() | Służy do pomiaru czasu |
| Mediana | Ogranicza wpływ pojedynczych nietypowych pomiarów |
| Prawo Amdahla | Określa teoretyczne ograniczenie przyspieszenia |
| SHA-256 | Nie można uzyskać standardowego skrótu całej wiadomości przez proste połączenie skrótów fragmentów |
| AES-GCM | Zapewnia szyfrowanie i uwierzytelnianie |

---

# 19. Wnioski

Przeprowadzone zagadnienia pokazują, że możliwość równoległego wykonywania operacji kryptograficznych zależy przede wszystkim od zależności pomiędzy kolejnymi blokami danych.

Najłatwiejszym trybem do równoległej implementacji jest ECB, ponieważ każdy blok szyfrowany jest niezależnie. Jego wadą jest jednak ujawnianie powtarzających się wzorców, dlatego nie powinien być wykorzystywany do ochrony rzeczywistych wiadomości.

CBC umożliwia równoległe deszyfrowanie, ponieważ każdy blok można odszyfrować niezależnie, jeśli dostępny jest poprzedni blok szyfrogramu. Szyfrowanie pozostaje operacją sekwencyjną.

CTR jest trybem szczególnie dobrze nadającym się do równoległego przetwarzania. Każda porcja danych może zostać przetworzona niezależnie, pod warunkiem prawidłowego wyznaczenia początkowej wartości licznika.

Wykorzystanie biblioteki `multiprocessing` pozwala na wykonywanie zadań przez wiele procesów, a tym samym na wykorzystanie wielu rdzeni procesora. Nie zawsze jednak zwiększa to wydajność. Przy małych danych koszty uruchomienia procesów i przekazywania danych mogą przewyższać korzyści wynikające z równoległości.

Istotne jest również sprawdzanie poprawności wyników przed wykonywaniem pomiarów wydajności.

Ostatnim ważnym zagadnieniem jest integralność danych. Same tryby ECB, CBC i CTR nie zapewniają ochrony przed modyfikacją szyfrogramu. Do tego celu należy wykorzystywać uwierzytelnione tryby szyfrowania, takie jak AES-GCM.

**Najważniejszy wniosek:** efektywna implementacja równoległa wymaga nie tylko podziału danych na części, ale również uwzględnienia zależności kryptograficznych między blokami, poprawnego zarządzania licznikiem oraz kosztów komunikacji między procesami.