import multiprocessing
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

ROZMIAR_PORCJI = 64*1024 
ROZMIAR_BLOKU = 16
WORKERS = 4
KEY = get_random_bytes(32) 

def encrypt_porcja(args):
    key, porcja = args
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(porcja)


if __name__ == "__main__":

    with open("dane.bin", "rb") as file:
        data = file.read()

    porcje = [
        data[i:i + ROZMIAR_PORCJI]
        for i in range(0, len(data), ROZMIAR_PORCJI)
    ]

    with multiprocessing.Pool(WORKERS) as pool:

        encrypted_porcje = pool.map(
            encrypt_porcja,
            [(KEY, porcja) for porcja in porcje]
        )

    encrypted_parallel = b"".join(encrypted_porcje)


    cipher = AES.new(KEY, AES.MODE_ECB)
    encrypted_sequential = cipher.encrypt(data)
    print("Czy kryptogramy są identyczne:", encrypted_parallel == encrypted_sequential)


    hash = SHA256.new(encrypted_parallel).hexdigest()
    print("Hash kryptogramu:", hash)

    blocks = [
        encrypted_parallel[i:i + ROZMIAR_BLOKU]
        for i in range(0, len(encrypted_parallel), ROZMIAR_BLOKU)
    ]

    unique_blocks = len(set(blocks))

    print("Liczba wszystkich bloków:", len(blocks))
    print("Liczba różnych bloków:", unique_blocks)