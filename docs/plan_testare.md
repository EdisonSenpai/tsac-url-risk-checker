# Plan de testare

## 1. Scopul testarii

Scopul testarii este verificarea functionalitatii, securitatii, stabilitatii si performantei aplicatiei **TSAC URL Risk Checker**. Aplicatia permite autentificarea utilizatorilor, controlul accesului pe baza de roluri si verificarea URL-urilor suspecte prin reguli euristice si verificare DNS.

## 2. Obiectivele testarii

Obiectivele principale sunt:
- validarea formularului de inregistrare;
- validarea autentificarii;
- verificarea autorizarii pe roluri;
- verificarea accesului la endpoint-uri protejate;
- verificarea clasificarii URL-urilor;
- verificarea normalizarii URL-urilor fara schema;
- verificarea rezolvarii DNS pentru domenii;
- verificarea istoricului de verificari;
- verificarea accesului administratorului la date globale;
- masurarea timpului de raspuns pentru endpoint-ul de verificare URL.

## 3. Functionalitati testate

Functionalitatile testate sunt:
- register public;
- login;
- profil utilizator;
- creare user/admin de catre administrator;
- listare useri de catre administrator;
- verificare URL;
- istoric URL pentru utilizator;
- istoric global pentru administrator;
- reguli de clasificare SAFE, SUSPICIOUS si DANGEROUS;
- normalizare URL, de exemplu `google.com` -> `https://google.com`;
- detectarea domeniilor inexistente prin verificare DNS.

## 4. Tipuri de testare aplicate

Au fost aplicate urmatoarele tipuri de testare:
- testare unitara;
- testare functionala;
- testare de sistem;
- testare de securitate;
- testare de regresie;
- testare de performanta.

## 5. Criterii de intrare

Testarea incepe dupa:
- implementarea endpoint-urilor principale;
- configurarea bazei de date SQLite;
- implementarea autentificarii JWT;
- implementarea modulului de analiza URL;
- instalarea dependintelor din `requirements.txt`;
- existenta fisierelor de test in directorul `tests/`.

## 6. Criterii de iesire

Testarea este considerata finalizata daca:
- toate testele automate trec;
- endpoint-urile principale raspund corect;
- utilizatorii neautentificati nu pot accesa resurse protejate;
- utilizatorii normali nu pot accesa resurse administrative;
- aplicatia clasifica URL-urile conform regulilor stabilite;
- testul de performanta are rata de esec 0%;
- acoperirea codului este peste 90%.

## 7. Mediu de testare

Mediul folosit:
- sistem de operare: Linux/WSL;
- Python 3.12;
- FastAPI;
- SQLite;
- pytest;
- pytest-cov;
- k6;
- browser web pentru testare manuala.

## 8. Riscuri identificate

Riscuri:
- dependenta verificarii DNS de conexiunea la internet;
- posibile diferente de comportament intre 401 si 403 in functie de mecanismul de autentificare;
- date locale persistente in `app.db`;
- folosirea unei parole implicite pentru admin in mediu demonstrativ;
- folosirea unei chei JWT statice in mediu de dezvoltare.

## 9. Strategia de testare

Strategia de testare combina testarea automata cu testarea manuala. Testele unitare verifica functiile independente, precum validarea emailului, validarea parolei si calculul riscului pentru URL-uri. Testele functionale/API verifica fluxurile complete prin endpoint-urile FastAPI. Testarea de securitate verifica restrictiile de acces pentru utilizatori neautentificati si pentru utilizatori fara rol de administrator. Testarea de performanta foloseste k6 pentru a evalua stabilitatea endpoint-ului `/url/check` sub incarcare moderata.
