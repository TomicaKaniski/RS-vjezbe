# RJEŠENJA

## POKRETANJE
```powershell
python -m venv .venv
.\.venv\Scripts\activate.ps1
python.exe -m pip install --upgrade pip
pip install -r .\requirements.txt
python klijent.py
```

## ZADATAK 0

### 0.1 Je li poslužitelj živ?
``` shell
curl -i https://fipubot.unipu.hr/rs3/health
# HTTP/1.1 200 OK
# Server: nginx/1.27.2
# Date: Fri, 11 Dec 2026 22:05:54 GMT
# Content-Type: application/json
# Content-Length: 34
# Connection: keep-alive
# 
# {"status":"ok, živ sam i zdrav!"}

export BASE_URL="https://fipubot.unipu.hr/rs3"
```

### 0.2 Swagger
https://fipubot.unipu.hr/rs3/docs

| Ruta                                                 | Metoda | Putanja                      |
| ---------------------------------------------------- | ------ | ---------------------------- |
| Registracija studenta i izdavanje privremene lozinke | POST   | /auth/register               |
| Prijava i izdavanje pristupnog JWT tokena            | POST   | /auth/login                  |
| Popis svih kamera                                    | GET    | /kamere                      |
| Očitanje za odabranu kameru (kamera_id)              | GET    | /kamere/{kamera_id}/ocitanje |
| Health check                                         | GET    | /health                      |

### 0.3 Registracija
``` shell
curl -s -X POST ${BASE_URL}/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"unipu_email\": \"tomica.kaniski@unipu.hr\"}"
# {"detail":"Ova adresa je već registrirana."}

export EMAIL="tomica.kaniski@unipu.hr"
export LOZINKA=""
```

Ponovna registracija vraća "409 Error: Conflict"; lozinka iz prve registracije spremljena je lokalno.

### 0.4 POST /auth/login
Riješeno u [klijent.py](./klijent.py).
Token provjeren u Swaggeru.

**Output**:   
--- Zadatak 0.4: prijava (token) ---   
LOZINKA:   
INFO: Prijava uspješna i token spremljen.   

### 0.5 Token i popis kamera
``` shell
curl -s -X POST ${BASE_URL}/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"unipu_email\": \"$EMAIL\", \"lozinka\": \"$LOZINKA\"}"
# {"access_token":"...","token_type":"bearer","expires_in":3600}

export JWT_TOKEN="..."

curl -s -X GET ${BASE_URL}/kamere -H "Authorization: Bearer ${JWT_TOKEN}"
# [{"kamera_id":"PU-01","grad":"Pula","ulaz":"sjever"},{"kamera_id":"PU-02","grad":"Pula","ulaz":"jug"},{"kamera_id":"RO-01","grad":"Rovinj","ulaz":"sjever"},{"kamera_id":"RO-02","grad":"Rovinj","ulaz":"jug"},{"kamera_id":"PO-01","grad":"Poreč","ulaz":"sjever"},{"kamera_id":"PO-02","grad":"Poreč","ulaz":"jug"}]
```

### 0.6 GET /kamere
Riješeno u [klijent.py](./klijent.py).

**Output**:   
--- Zadatak 0.6: popis kamera ---   
PU-01 | Pula   | sjever   
PU-02 | Pula   | jug   
RO-01 | Rovinj | sjever   
RO-02 | Rovinj | jug   
PO-01 | Poreč  | sjever   
PO-02 | Poreč  | jug   

## ZADATAK 1

Riješeno u [klijent.py](./klijent.py).

Interval: jutro (u svim mjerenjima)

### 1.1 Jedno po jedno (sekvencijalno)

**Output**:   
--- Zadatak 1.1: sekvencijalni dohvat ---   
200 {'kamera_id': 'PU-01', 'grad': 'Pula', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 26}   
200 {'kamera_id': 'PU-02', 'grad': 'Pula', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 31}   
200 {'kamera_id': 'RO-01', 'grad': 'Rovinj', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 60}   
200 {'kamera_id': 'RO-02', 'grad': 'Rovinj', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 99}   
200 {'kamera_id': 'PO-01', 'grad': 'Poreč', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 23}   
200 {'kamera_id': 'PO-02', 'grad': 'Poreč', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 7}   
   
Uspješno: 6   
Ukupno vrijeme: 1.92 s   

### 1.2 Konkurentno

**Output**:   
--- Zadatak 1.2: konkurentni dohvat ---   
200 {'kamera_id': 'PU-01', 'grad': 'Pula', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 27}   
200 {'kamera_id': 'PU-02', 'grad': 'Pula', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 34}   
200 {'kamera_id': 'RO-01', 'grad': 'Rovinj', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 72}   
200 {'kamera_id': 'RO-02', 'grad': 'Rovinj', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 40}   
200 {'kamera_id': 'PO-01', 'grad': 'Poreč', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 15}   
200 {'kamera_id': 'PO-02', 'grad': 'Poreč', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 92}   
   
Uspješno: 6   
Ukupno vrijeme: 0.33 s   

### 1.3 Semafor

**Output**:   
--- Zadatak 1.3: dohvat sa semaforom ---   
Najviše aktivnih zahtjeva: 2   
200 {'kamera_id': 'PU-01', 'grad': 'Pula', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 23}   
200 {'kamera_id': 'PU-02', 'grad': 'Pula', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 71}   
200 {'kamera_id': 'RO-01', 'grad': 'Rovinj', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 79}   
200 {'kamera_id': 'RO-02', 'grad': 'Rovinj', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 66}   
200 {'kamera_id': 'PO-01', 'grad': 'Poreč', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 19}   
200 {'kamera_id': 'PO-02', 'grad': 'Poreč', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 54}   
   
Uspješno: 6   
Ukupno vrijeme: 0.97 s   
   
Najviše aktivnih zahtjeva: 6   
200 {'kamera_id': 'PU-01', 'grad': 'Pula', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 57}   
200 {'kamera_id': 'PU-02', 'grad': 'Pula', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 60}   
200 {'kamera_id': 'RO-01', 'grad': 'Rovinj', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 33}   
200 {'kamera_id': 'RO-02', 'grad': 'Rovinj', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 38}   
200 {'kamera_id': 'PO-01', 'grad': 'Poreč', 'ulaz': 'sjever', 'interval': 'jutro', 'broj_vozila': 15}   
200 {'kamera_id': 'PO-02', 'grad': 'Poreč', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 41}   
   
Uspješno: 6   
Ukupno vrijeme: 0.33 s   

### 1.4 Razlika u izmjerenom trajanju

| Način dohvata                            | Izmjereno trajanje (s) | Broj uspješnih očitanja |
| ---------------------------------------- | ---------------------- | ----------------------- |
| Sekvencijalno                            |                   1.92 |                       6 |
| Konkurentno, najviše 2 aktivna zahtjeva  |                   0.97 |                       6 |
| Konkurentno, najviše 6 aktivnih zahtjeva |                   0.33 |                       6 |

Kod sekvencijalnog, svaki novi zahtjev se šalje tek nakon odgovora na prethodni - vremena se zbrajaju (~0,3 s * 6); kod konkurentnog se vremena čekanja preklapaju, a trajanje ovisi o valovima (u slučaju max. 2 ima 3 "vala" * ~0,3 s, dok u slučaju max. 6 imamo samo 1 "val" * ~0,3 s).

## ZADATAK 2

Riješeno u [klijent.py](./klijent.py).

### 2.1 Scenariji na kameri PU-02

**Output**:   
--- Zadatak 2.1: test na PU-02 ---   
scenarij: normalno | pokusaj 1 | status: 200   
scenarij: poteskoce | pokusaj 1 | status: 503   
scenarij: poteskoce | pokusaj 2 | status: 200   

### 2.2 Retry mehanizam

**Output**:   
--- Zadatak 2.2: retry mehanizam ---   
PU-02: pokušaj 1 - status 503   
PU-02: pokušaj 2 - 200 OK   
Rezultat: 200 {'kamera_id': 'PU-02', 'grad': 'Pula', 'ulaz': 'jug', 'interval': 'jutro', 'broj_vozila': 16}   

### 2.3 Eksponencijalni backoff

**Output**:   
--- Zadatak 2.3: eksponencijalni backoff ---   
RO-02: pokušaj 1 - istek vremena   
Čekam 0.5 s prije pokušaja 2   
RO-02: pokušaj 2 - istek vremena   
Čekam 1.0 s prije pokušaja 3   
RO-02: pokušaj 3 - istek vremena   
Rezultat: None None   
   
Ukupno vrijeme: 4.56 s   

### 2.4 160 konkurentnih zahtjeva

Od 160 prvih pokušaja 142 je vratilo 200, a 18 je odbijeno s 429; Retry-After: 30.

**Output**:   
--- Zadatak 2.4: 160 konkurentnih zahtjeva ---   
200: 142   
429: 18   
Retry-After: {'30'}   

### 2.5 Automatsko čekanje nakon 429

Svih 18 odbijenih zahtjeva naknadno je uspjelo nakon čekanja od 30 s.

**Output**:   
--- Zadatak 2.5: automatsko čekanje nakon 429 ---   
Odbijeni u prvom pokušaju (429): 18   
Od njih naknadno uspjeli: 18   
   
Ukupno vrijeme: 31.08 s   
