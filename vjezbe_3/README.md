# RJEŠENJA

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

### 0.4 POST /auth/login
Riješeno u [klijent.py](./klijent.py).

### 0.5 Token i popis kamera
``` shell
curl -s -X POST ${BASE_URL}/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"unipu_email\": \"$EMAIL\", \"lozinka\": \"$LOZINKA\"}"
# {"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0b21pY2Eua2FuaXNraUB1bmlwdS5ociIsImlzcyI6InJzLWthbWVyZSIsImF1ZCI6ImthbWVyZS1hcGkiLCJpYXQiOjE3OTcwNzI3NzEsImV4cCI6MTc5NzA3NjM3MX0.PXyi2FoLk3U-2VJHDIG7dXaIR5ZoWJwtaVlldO3DG-I","token_type":"bearer","expires_in":3600}

export JWT_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0b21pY2Eua2FuaXNraUB1bmlwdS5ociIsImlzcyI6InJzLWthbWVyZSIsImF1ZCI6ImthbWVyZS1hcGkiLCJpYXQiOjE3OTcwNzI3NzEsImV4cCI6MTc5NzA3NjM3MX0.PXyi2FoLk3U-2VJHDIG7dXaIR5ZoWJwtaVlldO3DG-I"

curl -s -X GET ${BASE_URL}/kamere -H "Authorization: Bearer ${JWT_TOKEN}"
# [{"kamera_id":"PU-01","grad":"Pula","ulaz":"sjever"},{"kamera_id":"PU-02","grad":"Pula","ulaz":"jug"},{"kamera_id":"RO-01","grad":"Rovinj","ulaz":"sjever"},{"kamera_id":"RO-02","grad":"Rovinj","ulaz":"jug"},{"kamera_id":"PO-01","grad":"Poreč","ulaz":"sjever"},{"kamera_id":"PO-02","grad":"Poreč","ulaz":"jug"}]
```

### 0.6 GET /kamere
Riješeno u [klijent.py](./klijent.py).

## ZADATAK 1

### 1.1, 1.2, 1.3 Jedno po jedno, konkurentno, semafor
Riješeno u [klijent.py](./klijent.py).

Interval: jutro (u svim mjerenjima)

| Način dohvata                            | Izmjereno trajanje (s) | Broj uspješnih očitanja |
| ---------------------------------------- | ---------------------- | ----------------------- |
| Sekvencijalno                            |                   1.92 |                       6 |
| Konkurentno, najviše 2 aktivna zahtjeva  |                   0.97 |                       6 |
| Konkurentno, najviše 6 aktivnih zahtjeva |                   0.33 |                       6 |

### 1.4 Razlika u izmjerenom trajanju
Kod sekvencijalnog, svaki novi zahtjev se šalje tek nakon odgovora na prethodni - vremena se zbrajaju (~0,3 s * 6); kod konkurentnog se vremena čekanja preklapaju, a trajanje ovisi o valovima (u slučaju max. 2 ima 3 "vala" * ~0,3 s, dok u slučaju max. 6 imamo samo 1 "val" * ~0,3 s).

## ZADATAK 2

### 2.1 Scenariji na kameri PU-02

**Output**:   
scenarij: normalno | pokusaj 1 | status: 200   
scenarij: poteskoce | pokusaj 1 | status: 503   
scenarij: poteskoce | pokusaj 2 | status: 200   

### 2.2 Retry mehanizam

**Output**:   

