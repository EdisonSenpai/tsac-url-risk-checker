# Cazuri de testare

## 1. Cazuri de testare pentru autentificare si inregistrare

| ID | Functionalitate | Tip test | Date de intrare | Rezultat asteptat | Status |
|---|---|---|---|---|---|
| TC_AUTH_01 | Register public | Functional | email valid, parola puternica | Cont creat cu rol `user` | Pass |
| TC_AUTH_02 | Register public | Validare | email invalid | HTTP 400, `Invalid email format` | Pass |
| TC_AUTH_03 | Register public | Validare | parola slaba | HTTP 400, `Password is too weak` | Pass |
| TC_AUTH_04 | Register public | Securitate | role=`admin` trimis in request | Cont creat tot cu rol `user` | Pass |
| TC_AUTH_05 | Register public | Functional | email deja existent | HTTP 409, `User already exists` | Pass |
| TC_AUTH_06 | Login | Functional | email/parola corecte | Token JWT returnat | Pass |
| TC_AUTH_07 | Login | Functional negativ | parola gresita | HTTP 401 | Pass |
| TC_AUTH_08 | Login | Functional negativ | email necunoscut | HTTP 401 | Pass |
| TC_AUTH_09 | Profil user | Securitate | fara token | HTTP 401 | Pass |
| TC_AUTH_10 | Profil user | Functional | token valid | Datele userului curent | Pass |

## 2. Cazuri de testare pentru autorizare

| ID | Functionalitate | Tip test | Preconditii | Rezultat asteptat | Status |
|---|---|---|---|---|---|
| TC_AUTHZ_01 | Acces `/admin/users` | Securitate | token admin | HTTP 200, lista useri | Pass |
| TC_AUTHZ_02 | Acces `/admin/users` | Securitate | token user normal | HTTP 403 | Pass |
| TC_AUTHZ_03 | Creare user din admin | Functional/Securitate | token admin | Cont creat | Pass |
| TC_AUTHZ_04 | Creare admin din admin | Functional/Securitate | token admin | Cont admin creat | Pass |
| TC_AUTHZ_05 | Acces `/admin/url-checks` | Securitate | token user normal | HTTP 403 | Pass |

## 3. Cazuri de testare pentru URL Risk Checker

| ID | URL introdus | Tip test | Rezultat asteptat | Motiv principal | Status |
|---|---|---|---|---|---|
| TC_URL_01 | `google.com` | Functional | SAFE | Normalizare la `https://google.com` | Pass |
| TC_URL_02 | `https://www.wikipedia.org` | Functional | SAFE | Domeniu valid, HTTPS | Pass |
| TC_URL_03 | `http://example.com` | Valoare risc | SAFE / SUSPICIOUS | HTTP fara HTTPS | Pass |
| TC_URL_04 | `http://example.com/login` | Functional | SUSPICIOUS | HTTP + keyword `login` | Pass |
| TC_URL_05 | `https://secure-login-example.com` | Functional | SUSPICIOUS | Keyword-uri suspecte | Pass |
| TC_URL_06 | `http://192.168.1.10/login/verify-password` | Functional/Securitate | DANGEROUS | IP + HTTP + keyword-uri | Pass |
| TC_URL_07 | `ghiseu-plata.com` | Functional/Securitate | DANGEROUS | Domeniu inexistent / nu se rezolva DNS | Pass |
| TC_URL_08 | `gisel.ro` | Functional/Securitate | DANGEROUS | Domeniu inexistent / typo | Pass |
| TC_URL_09 | `https://safe.com@evil.com/login` | Securitate | SUSPICIOUS / DANGEROUS | Simbol `@` + keyword | Pass |
| TC_URL_10 | `https://a.b.c.example.com` | Functional | SUSPICIOUS | Multe subdomenii | Pass |
| TC_URL_11 | `not-a-valid-url` | Functional negativ | DANGEROUS | Format invalid | Pass |
| TC_URL_12 | `ftp://example.com` | Functional negativ | DANGEROUS | Schema neacceptata | Pass |

## 4. Clase de echivalenta

### Email

| Clasa | Exemple | Rezultat |
|---|---|---|
| Email valid | `user@test.com`, `user@mail.test.com` | Acceptat |
| Email fara `@` | `usertest.com` | Respins |
| Email fara domeniu | `user@` | Respins |
| Email fara extensie | `user@test` | Respins |
| Email gol | `""` | Respins |

### Parola

| Clasa | Exemple | Rezultat |
|---|---|---|
| Parola valida | `User123!` | Acceptata |
| Sub 8 caractere | `Us1!` | Respinsa |
| Fara litera mare | `user123!` | Respinsa |
| Fara litera mica | `USER123!` | Respinsa |
| Fara cifra | `UserTest!` | Respinsa |
| Fara caracter special | `User1234` | Respinsa |
| Peste 72 bytes | parola foarte lunga | Respinsa |

### URL

| Clasa | Exemple | Rezultat |
|---|---|---|
| Domeniu valid cu HTTPS | `https://google.com` | SAFE |
| Domeniu fara schema | `google.com` | Normalizat si acceptat |
| Domeniu cu HTTP | `http://example.com` | Scor crescut |
| Domeniu inexistent | `ghiseu-plata.com` | DANGEROUS |
| IP in loc de domeniu | `http://192.168.1.10/login` | DANGEROUS |
| URL cu multe subdomenii | `https://a.b.c.example.com` | SUSPICIOUS |
| URL invalid | `not-a-valid-url` | DANGEROUS |

## 5. Valori limita

| Element | Valoare testata | Rezultat asteptat |
|---|---|---|
| Lungime parola | 7 caractere | Respins |
| Lungime parola | 8 caractere | Acceptat daca respecta regulile |
| Lungime parola bcrypt | peste 72 bytes | Respins |
| Lungime URL | peste 100 caractere | Scor de risc crescut |
| Subdomenii | 0 subdomenii | Fara penalizare |
| Subdomenii | 3 sau mai multe | Scor de risc crescut |

## 6. Tabel de decizie pentru clasificarea URL

| HTTPS | Domeniu rezolva DNS | IP in loc de domeniu | Keyword-uri suspecte | Rezultat asteptat |
|---|---|---|---|---|
| Da | Da | Nu | Nu | SAFE |
| Nu | Da | Nu | Nu | SAFE / SUSPICIOUS |
| Nu | Da | Nu | Da | SUSPICIOUS |
| Da | Nu | Nu | Oricare | DANGEROUS |
| Nu | Nu | Nu | Oricare | DANGEROUS |
| Nu | Oricare | Da | Da | DANGEROUS |
| Da | Da | Nu | Multe | SUSPICIOUS |
