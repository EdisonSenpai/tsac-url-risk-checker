# TSAC URL Risk Checker

Aplicatie web dezvoltata pentru proiectul la disciplina **Testare Software si Asigurarea Calitatii (TSAC)**.

Aplicatia permite:
- autentificare pe baza de JWT;
- inregistrare publica doar pentru utilizatori normali;
- cont administrator initializat automat;
- creare conturi user/admin din zona de administrator;
- verificarea URL-urilor suspecte;
- normalizarea URL-urilor fara schema;
- verificarea rezolvarii DNS;
- salvarea istoricului de verificari;
- acces diferentiat pe roluri.

## Tehnologii folosite

- Python
- FastAPI
- SQLite
- HTML, CSS, JavaScript
- pytest
- pytest-cov
- k6

## Structura proiectului

```text
tsac-url-auth-project/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── schemas.py
│   └── url_checker.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── tests/
│   ├── test_auth_unit.py
│   ├── test_url_checker_unit.py
│   └── test_api_functional.py
│
├── performance/
│   └── k6_url_check.js
│
├── docs/
│   ├── plan_testare.md
│   ├── cazuri_testare.md
│   ├── raport_defecte.md
│   └── rezultate_testare.md
│
├── pytest.ini
├── requirements.txt
├── app.db
└── README.md
```

## Pornirea aplicatiei

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Aplicatia este disponibila la:

```text
http://127.0.0.1:8000/
```

Swagger UI este disponibil la:

```text
http://127.0.0.1:8000/docs
```

## Cont administrator implicit

```text
Email: admin@tsac.local
Parola: Admin123!
```

In productie, aceste valori trebuie schimbate si furnizate prin variabile de mediu.

## Rularea testelor

```bash
pytest -v
```

## Rularea testelor cu acoperire

```bash
pytest --cov=app --cov-report=term-missing
```

## Testare de performanta

```bash
TOKEN="TOKENUL_TAU" k6 run performance/k6_url_check.js
```

## Exemple de URL-uri pentru testare manuala

| URL introdus | Rezultat asteptat | Observatie |
|---|---|---|
| `google.com` | SAFE | Se normalizeaza la `https://google.com` |
| `https://www.wikipedia.org` | SAFE | Domeniu valid, HTTPS |
| `http://example.com/login` | SUSPICIOUS | HTTP + keyword `login` |
| `https://secure-login-example.com` | SUSPICIOUS | Keyword-uri suspecte |
| `http://192.168.1.10/login/verify-password` | DANGEROUS | IP + HTTP + keyword-uri suspecte |
| `ghiseu-plata.com` | DANGEROUS | Domeniu probabil inexistent sau typo |
| `gisel.ro` | DANGEROUS | Domeniu inexistent sau gresit |
| `https://safe.com@evil.com/login` | SUSPICIOUS / DANGEROUS | Simbol `@` + keyword |
| `https://a.b.c.example.com` | SUSPICIOUS | Multe subdomenii |
| `not-a-valid-url` | DANGEROUS | Format invalid |
