
1.1
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -aes-256-cbc -out ca.key
Container pliki-dla-studentow-narzedzia-run-69aef745c924 Creating
Container pliki-dla-studentow-narzedzia-run-69aef745c924 Created
Enter PEM pass phrase:
Verifying - Enter PEM pass phrase:

1.2
docker compose run --rm narzedzia req -new -x509 -key ca.key -sha256 -days 30 -subj "/CN=Lab9 CA AdamWieleba" -addext "basicConstr
aints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt
Container pliki-dla-studentow-narzedzia-run-51b9283a2a05 Creating
Container pliki-dla-studentow-narzedzia-run-51b9283a2a05 Created
Enter pass phrase for ca.key:

1.3
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out serwer.key
Container pliki-dla-studentow-narzedzia-run-b6afe3e6e92a Creating
Container pliki-dla-studentow-narzedzia-run-b6afe3e6e92a Created

docker compose run --rm narzedzia req -new -key serwer.key -subj "/CN=localhost" -out serwer.csr
Container pliki-dla-studentow-narzedzia-run-ce78ffb852b7 Creating
Container pliki-dla-studentow-narzedzia-run-ce78ffb852b7 Created

1.4
 docker compose run --rm narzedzia x509 -req -in serwer.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -sha256 -extfile serwer.ext -out serwer.crt
Container pliki-dla-studentow-narzedzia-run-3ae718b00ff5 Creating
Container pliki-dla-studentow-narzedzia-run-3ae718b00ff5 Created
Certificate request self-signature ok
subject=CN=localhost
Enter pass phrase for ca.key:

docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslserver serwer.crt
Container pliki-dla-studentow-narzedzia-run-f78cac13602a Creating
Container pliki-dla-studentow-narzedzia-run-f78cac13602a Created
serwer.crt: OK

docker compose run --rm narzedzia x509 -in serwer.crt -noout -text
Container pliki-dla-studentow-narzedzia-run-946fa006b1be Creating
Container pliki-dla-studentow-narzedzia-run-946fa006b1be Created
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            6b:b1:3b:bc:17:8f:6e:7c:09:6d:4e:bf:8a:94:0b:f3:6b:a7:f2:22
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: CN=Lab9 CA AdamWieleba
        Validity
            Not Before: Dec  4 20:57:31 2026 GMT
            Not After : Jan  3 20:57:31 2027 GMT
        Subject: CN=localhost
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:92:7b:07:97:0b:a8:fd:d7:be:a1:9d:9c:54:b4:
                    33:b5:51:f6:71:53:ff:60:bf:d6:ba:d7:3f:eb:be:
                    97:a2:55:12:8d:3f:2b:dd:6f:ce:77:f7:2d:b9:47:
                    18:9e:e3:c1:e8:2c:ac:8a:ca:e8:5e:08:74:e8:7e:
                    5b:6f:6b:66:0e
                ASN1 OID: prime256v1
                NIST CURVE: P-256
        X509v3 extensions:
            X509v3 Subject Alternative Name:
                DNS:localhost
            X509v3 Extended Key Usage:
                TLS Web Server Authentication
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Subject Key Identifier:
                A8:C9:54:98:9E:A0:D1:74:75:4D:4D:A6:51:72:F5:4A:48:68:E3:21
            X509v3 Authority Key Identifier:
                3E:03:DF:99:24:05:5D:08:38:E9:70:24:31:0B:8F:99:12:4F:47:7A
    Signature Algorithm: ecdsa-with-SHA256
    Signature Value:
        30:46:02:21:00:ad:89:e8:49:35:80:ae:17:38:25:a1:ae:c4:
        9f:f6:f6:9f:16:4d:b6:8e:c5:33:e8:67:6f:26:45:3e:5e:9c:
        f8:02:21:00:fa:a3:50:f1:1b:99:f6:34:e2:70:fe:00:5f:5a:
        39:c0:07:7b:9f:3d:38:d0:36:6c:77:04:30:cf:a8:27:80:2b



2.2
docker compose exec web httpd -t
Syntax OK

docker compose restart web
[+] restart 0/1
 ⠴ Container pliki-dla-studentow-web-1 Restarting                                                                                                                                                            1.5s

docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:8443/
200

docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" https://localhost:8443/
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
More details here: https://curl.se/docs/sslcerts.html

curl failed to verify the legitimacy of the server and therefore could not
establish a secure connection to it. To learn more about this situation and
how to fix it, please visit the webpage mentioned above.
000

docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://127.0.0.1:8443/
curl: (60) SSL: no alternative certificate subject name matches target IPv4 address '127.0.0.1'
More details here: https://curl.se/docs/sslcerts.html

curl failed to verify the legitimacy of the server and therefore could not
establish a secure connection to it. To learn more about this situation and
how to fix it, please visit the webpage mentioned above.
000

2.3
docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"
Connecting to ::1
Can't use SSL_get_servername
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=localhost
Hash used: SHA256
Signature type: ecdsa_secp256r1_sha256
Verification: OK
Verified peername: localhost
Negotiated TLS1.3 group: X25519MLKEM768
DONE
