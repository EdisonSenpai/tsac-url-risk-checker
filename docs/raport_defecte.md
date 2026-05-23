# Raport defecte identificate si corectate

## Defect 1: formularul public permitea selectarea rolului admin

### Descriere
Initial, formularul de inregistrare permitea alegerea rolului `user` sau `admin`. Acest lucru reprezenta o vulnerabilitate de securitate, deoarece un utilizator obisnuit putea obtine privilegii administrative.

### Severitate
Critica.

### Prioritate
Ridicata.

### Corectie
Inregistrarea publica a fost modificata astfel incat orice cont creat public primeste automat rolul `user`. Crearea conturilor admin se face doar din zona de administrator, de catre un admin autentificat.

### Status
Corectat.

---

## Defect 2: zona admin era vizibila pentru user normal

### Descriere
Zona de administrator aparea si pentru utilizatori cu rol `user`, deoarece in fisierul HTML elementul `adminPanel` era inchis inainte de continutul zonei admin.

### Severitate
Ridicata.

### Prioritate
Ridicata.

### Corectie
Continutul zonei admin a fost mutat in interiorul elementului cu id `adminPanel`. JavaScript-ul ascunde acum corect zona admin pentru utilizatorii fara rol admin.

### Status
Corectat.

---

## Defect 3: logout-ul nu revenea corect la pagina de login

### Descriere
Dupa apasarea butonului Logout, interfata ramanea uneori in dashboard din cauza unei erori JavaScript generate de accesarea unui element HTML inexistent.

### Severitate
Medie.

### Prioritate
Ridicata.

### Corectie
A fost reparata structura HTML si a fost imbunatatita functia de logout pentru a curata token-ul, istoricul, rezultatele si formularele.

### Status
Corectat.

---

## Defect 4: URL fara schema era respins automat

### Descriere
Aplicatia cerea initial ca URL-ul sa fie introdus complet cu `http://` sau `https://`. Acest lucru reducea usabilitatea aplicatiei.

### Severitate
Mica.

### Prioritate
Medie.

### Corectie
A fost introdusa functia de normalizare a URL-urilor. Daca utilizatorul introduce `google.com`, aplicatia transforma automat in `https://google.com`.

### Status
Corectat.

---

## Defect 5: domeniile inexistente puteau fi clasificate SAFE

### Descriere
Aplicatia analiza initial doar forma URL-ului. Un domeniu cu forma valida, dar inexistent, putea fi clasificat drept SAFE.

### Severitate
Ridicata.

### Prioritate
Ridicata.

### Corectie
A fost introdusa verificarea DNS. Daca domeniul nu se rezolva, scorul de risc creste semnificativ si URL-ul este clasificat DANGEROUS.

### Status
Corectat.

---

## Defect 6: testele presupuneau ca public register poate crea admin

### Descriere
Dupa modificarea logicii de securitate, unele teste automate inca presupuneau ca endpoint-ul public `/auth/register` poate crea un utilizator admin. Aplicatia returna corect rolul `user`, iar testele administrative primeau HTTP 403.

### Severitate
Medie.

### Prioritate
Medie.

### Corectie
Testele au fost actualizate pentru a folosi admin-ul implicit `admin@tsac.local`. A fost adaugat si un caz de test care verifica explicit faptul ca register public creeaza intotdeauna conturi cu rol `user`.

### Status
Corectat.
