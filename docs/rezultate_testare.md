# Rezultate testare

## 1. Teste automate

Au fost rulate testele automate cu pytest:

```bash
pytest -v
```

Rezultat obtinut:

```text
71 passed, 3 warnings
```

Cele 3 warning-uri nu afecteaza functionalitatea aplicatiei. Acestea provin din dependinte sau din utilizarea mecanismului `on_event` din FastAPI, care functioneaza in continuare in contextul proiectului.

## 2. Acoperirea codului

A fost rulata comanda:

```bash
pytest --cov=app --cov-report=term-missing
```

Rezultat obtinut:

```text
TOTAL: 96%
```

Acoperirea este considerata foarte buna pentru scopul proiectului, deoarece depaseste pragul de 90%.

## 3. Rezultate coverage pe module

| Modul | Acoperire |
|---|---:|
| `app/auth.py` | 95% |
| `app/database.py` | 96% |
| `app/main.py` | 95% |
| `app/schemas.py` | 100% |
| `app/url_checker.py` | 96% |
| TOTAL | 96% |

## 4. Testare de performanta

A fost folosit k6 pentru testarea endpoint-ului:

```text
POST /url/check
```

Scenariul a folosit:
- 10 utilizatori virtuali;
- durata de 30 secunde;
- prag p95 sub 500 ms;
- prag rata erori sub 1%.

Rezultat:
- 280 cereri;
- 0% cereri esuate;
- 100% verificari reusite;
- p95 aproximativ 417 ms.

## 5. Testare manuala prin interfata grafica

Au fost verificate manual urmatoarele scenarii:
- creare cont user;
- login user;
- verificare URL sigur;
- verificare URL suspect;
- verificare URL periculos;
- afisare istoric;
- login admin;
- creare cont din zona admin;
- listare useri;
- listare verificari globale;
- logout si revenire la pagina de login;
- ascunderea zonei admin pentru utilizator normal;
- afisarea zonei admin pentru administrator.

## 6. Exemple de rezultate manuale

| URL introdus | URL normalizat | Rezultat asteptat |
|---|---|---|
| `google.com` | `https://google.com` | SAFE |
| `http://example.com/login` | `http://example.com/login` | SUSPICIOUS |
| `http://192.168.1.10/login/verify-password` | `http://192.168.1.10/login/verify-password` | DANGEROUS |
| `ghiseu-plata.com` | `https://ghiseu-plata.com` | DANGEROUS |
| `not-a-valid-url` | `https://not-a-valid-url` | DANGEROUS |

## 7. Interpretare

Rezultatele obtinute indica faptul ca aplicatia respecta cerintele functionale si de securitate stabilite. Testele automate acopera fluxurile principale, cazurile negative si restrictiile pe roluri. Testarea de performanta confirma ca endpoint-ul de verificare URL ramane stabil in conditii de incarcare moderata.
