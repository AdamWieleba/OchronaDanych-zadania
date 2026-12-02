# Certyfikaty SSL/TLS

## 1. Omówienie tematu

### Czym jest SSL/TLS?

SSL (Secure Sockets Layer) i jego następca TLS (Transport Layer Security) to protokoły zapewniające bezpieczną komunikację pomiędzy klientem a serwerem.

Ich główne zadania to:
- **Szyfrowanie danych** – zabezpieczenie przesyłanych informacji przed odczytaniem przez osoby nieuprawnione.
- **Uwierzytelnianie** – potwierdzenie tożsamości serwera za pomocą certyfikatu.
- **Integralność danych** – zapewnienie, że przesyłane informacje nie zostały zmodyfikowane.

HTTPS to protokół HTTP wykorzystujący szyfrowanie TLS.

### Certyfikaty SSL/TLS

Certyfikat cyfrowy potwierdza tożsamość serwera i zawiera między innymi jego klucz publiczny oraz informacje o właścicielu.

Wyróżniamy dwa podstawowe rodzaje certyfikatów:

**1. Certyfikat samopodpisany (Self-Signed)**

- Jest podpisywany własnym kluczem prywatnym.
- Nie wymaga udziału zewnętrznego urzędu certyfikującego.
- Jest przydatny do testów i nauki.
- Przeglądarki standardowo wyświetlają ostrzeżenie o niezaufanym certyfikacie.

**2. Certyfikat podpisany przez urząd certyfikujący (CA)**

- Jest podpisywany przez zaufany urząd certyfikujący.
- Umożliwia przeglądarce zweryfikowanie tożsamości serwera.
- Wymaga wygenerowania żądania certyfikacyjnego CSR.
- Jeśli urząd CA jest zaufany, certyfikat może być akceptowany bez ostrzeżeń.

### Najważniejsze pojęcia

| Pojęcie | Znaczenie |
|---|---|
| SSL/TLS | Protokoły zabezpieczające komunikację |
| HTTPS | HTTP wykorzystujący TLS |
| OpenSSL | Narzędzie do generowania kluczy i certyfikatów |
| CA | Urząd certyfikujący |
| CSR | Żądanie podpisania certyfikatu |
| `.key` | Plik klucza prywatnego |
| `.crt` | Plik certyfikatu |
| `.csr` | Plik żądania certyfikacyjnego |
| Apache | Serwer WWW |
| mod_ssl | Moduł Apache obsługujący TLS |

### OpenSSL – najważniejsze polecenia

Generowanie klucza RSA:

```bash
openssl genrsa -aes256 -out testowy.key 2048
```

Podgląd klucza:

```bash
openssl rsa -noout -text -in testowy.key
```

Tworzenie certyfikatu samopodpisanego:

```bash
openssl req -new -x509 -days 365 -key testowy.key -out testowy.crt
```

Podgląd certyfikatu:

```bash
openssl x509 -noout -text -in testowy.crt
```

Tworzenie żądania certyfikacyjnego:

```bash
openssl req -new -key test.key -out test.csr
```

Podgląd żądania:

```bash
openssl req -noout -text -in test.csr
```

Podpisanie żądania przez CA:

```bash
./sign.sh test.csr
```

---

## 2. Rozwiązanie zadań

### Zadanie 1. Uruchomienie serwera z obsługą HTTPS z certyfikatem samopodpisanym

**Cel:** Skonfigurowanie serwera Apache tak, aby obsługiwał bezpieczne połączenia HTTPS.

**Krok 1. Instalacja Apache i modułu SSL**

```bash
sudo apt update
sudo apt install apache2 openssl
sudo a2enmod ssl
```

**Krok 2. Wygenerowanie klucza prywatnego**

```bash
sudo mkdir -p /etc/apache2/ssl
cd /etc/apache2/ssl

sudo openssl genrsa -aes256 -out server.key 2048
```

**Krok 3. Utworzenie certyfikatu samopodpisanego**

```bash
sudo openssl req -new -x509 -days 365 \
-key server.key \
-out server.crt \
-subj "/C=PL/ST=Mazowieckie/L=Warszawa/O=Test/CN=localhost"
```

**Krok 4. Konfiguracja Apache**

Tworzymy plik:

```bash
sudo nano /etc/apache2/sites-available/default-ssl.conf
```

Przykładowa konfiguracja:

```apache
<VirtualHost *:443>
    ServerName localhost
    DocumentRoot /var/www/html

    SSLEngine on

    SSLCertificateFile /etc/apache2/ssl/server.crt
    SSLCertificateKeyFile /etc/apache2/ssl/server.key

    <Directory /var/www/html>
        Require all granted
    </Directory>
</VirtualHost>
```

**Krok 5. Włączenie konfiguracji i uruchomienie HTTPS**

```bash
sudo a2ensite default-ssl
sudo apache2ctl configtest
sudo systemctl restart apache2
```

Sprawdzenie działania:

```bash
sudo systemctl status apache2
```

W przeglądarce otwieramy:

```text
https://localhost
```

**Wynik:** Serwer Apache obsługuje połączenia HTTPS. Przeglądarka może wyświetlić ostrzeżenie, ponieważ certyfikat jest samopodpisany i nie pochodzi od zaufanego urzędu CA.

---

### Zadanie 2. Uruchomienie serwera korzystającego z certyfikatu podpisanego przez inny serwer

**Cel:** Utworzenie własnego urzędu certyfikującego CA, wygenerowanie żądania CSR i podpisanie go certyfikatem CA.

**Krok 1. Utworzenie klucza prywatnego CA**

```bash
mkdir ~/certyfikaty
cd ~/certyfikaty

openssl genrsa -aes256 -out ca.key 2048
```

**Krok 2. Utworzenie certyfikatu CA**

```bash
openssl req -new -x509 -days 3650 \
-key ca.key \
-out ca.crt \
-subj "/C=PL/O=MojeCA/CN=Moje Lokalnie CA"
```

**Krok 3. Wygenerowanie klucza serwera**

```bash
openssl genrsa -out server.key 2048
```

**Krok 4. Utworzenie żądania certyfikacyjnego CSR**

```bash
openssl req -new \
-key server.key \
-out server.csr \
-subj "/C=PL/O=Test/CN=localhost"
```

**Krok 5. Przygotowanie struktury CA**

```bash
mkdir ca.db.certs
touch ca.db.index
echo "01" > ca.db.serial
```

**Krok 6. Podpisanie certyfikatu przez CA**

Zgodnie z materiałem wykorzystujemy skrypt `sign.sh`.

Umieszczamy go w katalogu zawierającym `ca.key`, `ca.crt` i plik CSR, a następnie nadajemy uprawnienia:

```bash
chmod +x sign.sh
```

Uruchamiamy:

```bash
./sign.sh server.csr
```

Powstanie plik:

```text
server.crt
```

Certyfikat zostanie podpisany przez nasz urząd CA.

**Krok 7. Konfiguracja Apache**

W konfiguracji wirtualnego hosta ustawiamy:

```apache
<VirtualHost *:443>
    ServerName localhost
    DocumentRoot /var/www/html

    SSLEngine on

    SSLCertificateFile /etc/apache2/ssl/server.crt
    SSLCertificateKeyFile /etc/apache2/ssl/server.key
</VirtualHost>
```

Następnie sprawdzamy konfigurację i restartujemy Apache:

```bash
sudo apache2ctl configtest
sudo systemctl restart apache2
```

**Wynik:** Serwer korzysta z certyfikatu podpisanego przez utworzony urząd certyfikujący CA.

---

### Zadanie 3. Doprowadzenie do sytuacji, w której przeglądarka będzie bez ostrzeżeń akceptowała wygenerowany certyfikat

**Cel:** Sprawienie, aby przeglądarka ufała certyfikatowi serwera.

Aby przeglądarka zaakceptowała certyfikat bez ostrzeżeń, musi ufać urzędowi certyfikującemu, który go podpisał.

**Krok 1. Dodanie certyfikatu CA do zaufanych urzędów**

W systemie Ubuntu można wykonać:

```bash
sudo cp ca.crt /usr/local/share/ca-certificates/moje-ca.crt
sudo update-ca-certificates
```

**Krok 2. Sprawdzenie certyfikatu**

```bash
openssl verify -CAfile ca.crt server.crt
```

Oczekiwany wynik:

```text
server.crt: OK
```

**Krok 3. Sprawdzenie konfiguracji Apache**

Upewniamy się, że serwer korzysta z certyfikatu podpisanego przez nasze CA:

```apache
SSLEngine on
SSLCertificateFile /etc/apache2/ssl/server.crt
SSLCertificateKeyFile /etc/apache2/ssl/server.key
```

Restartujemy serwer:

```bash
sudo systemctl restart apache2
```

**Krok 4. Sprawdzenie w przeglądarce**

Otwieramy:

```text
https://localhost
```

Jeżeli certyfikat CA jest zaufany, certyfikat serwera jest poprawnie podpisany i spełnia wymagania przeglądarki, ostrzeżenie nie powinno się pojawić.

**Ważne:** Certyfikat musi zawierać odpowiednią nazwę hosta w polu SAN (Subject Alternative Name). Samo ustawienie `CN=localhost` nie wystarcza we współczesnych przeglądarkach. Przy generowaniu CSR warto uwzględnić SAN, np. `DNS:localhost`.

---

## 3. Podsumowanie

Podczas wykonywania ćwiczenia poznajemy sposób zabezpieczania komunikacji internetowej przy użyciu protokołu SSL/TLS.

Najważniejsze czynności to:

1. Instalacja Apache i modułu `mod_ssl` (w Ubuntu moduł nazywa się `ssl`).
2. Generowanie kluczy prywatnych za pomocą OpenSSL.
3. Tworzenie certyfikatów samopodpisanych.
4. Generowanie żądań certyfikacyjnych CSR.
5. Podpisywanie certyfikatów przez urząd CA.
6. Konfiguracja serwera Apache do obsługi HTTPS.
7. Dodawanie certyfikatu CA do zaufanych urzędów.

**Najważniejsza różnica:** Certyfikat samopodpisany jest podpisywany przez samego siebie, natomiast certyfikat CA jest podpisywany przez zaufany urząd certyfikujący. Dzięki temu przeglądarka może zweryfikować jego pochodzenie i zaakceptować go bez ostrzeżeń.

---

## 4. Przydatne polecenia do zapamiętania

| Polecenie | Zastosowanie |
|---|---|
| `openssl genrsa` | Generowanie klucza RSA |
| `openssl req -new` | Tworzenie CSR |
| `openssl req -new -x509` | Tworzenie certyfikatu samopodpisanego |
| `openssl x509 -text` | Wyświetlanie informacji o certyfikacie |
| `openssl verify` | Weryfikacja certyfikatu |
| `a2enmod ssl` | Włączenie modułu SSL w Apache |
| `a2ensite default-ssl` | Włączenie konfiguracji HTTPS |
| `apache2ctl configtest` | Sprawdzenie poprawności konfiguracji |
| `systemctl restart apache2` | Restart serwera Apache |

**Uwaga techniczna:** Przedstawione polecenia stanowią przykładową konfigurację laboratoryjną. W rzeczywistym środowisku należy dodatkowo zadbać o bezpieczeństwo kluczy prywatnych, odpowiednie rozszerzenia certyfikatu (SAN, Key Usage, Extended Key Usage) oraz nowoczesne ustawienia TLS. Klucza CA nie należy przechowywać w katalogu dostępnym dla serwera WWW.