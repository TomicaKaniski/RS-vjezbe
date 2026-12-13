import asyncio
import aiohttp
from getpass import getpass
import time

BASE_URL = "https://fipubot.unipu.hr/rs3"
EMAIL = "tomica.kaniski@unipu.hr"

INTERVAL = "jutro"
MAX_POKUSAJA = 3

async def zadatak_0_1(sesija):
    odgovor = await sesija.get(f"{BASE_URL}/health")
    print ("STATUS:", odgovor.status)
    print ("JSON:", await odgovor.json())

async def zadatak_0_4(sesija):
    lozinka = getpass("LOZINKA: ")
    odgovor = await sesija.post(f"{BASE_URL}/auth/login", json={"unipu_email": EMAIL, "lozinka": lozinka})

    if odgovor.status != 200:
        print("GREŠKA: Prijava nije uspjela! Status:", odgovor.status)
        return None
    
    podaci = await odgovor.json()
    return {"Authorization": f"Bearer {podaci['access_token']}"}

async def zadatak_0_6(sesija, zaglavlja):
    odgovor = await sesija.get(f"{BASE_URL}/kamere", headers=zaglavlja)
    return await odgovor.json()

async def dohvati_ocitanje(sesija, zaglavlja, kamera_id, scenarij="normalno", pokusaj=1):
    odgovor = await sesija.get(f"{BASE_URL}/kamere/{kamera_id}/ocitanje", headers=zaglavlja, params={"interval": INTERVAL, "scenarij": scenarij, "pokusaj": pokusaj})
    return odgovor.status, await odgovor.json()

async def dohvati_ocitanje_semafor(sesija, zaglavlja, kamera_id, semafor):
    async with semafor:
        return await dohvati_ocitanje(sesija, zaglavlja, kamera_id)

async def dohvati_s_retry(sesija, zaglavlja, kamera_id, scenarij="normalno", timeout=5):
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        try:
            status, podaci = await asyncio.wait_for(
                dohvati_ocitanje(sesija, zaglavlja, kamera_id, scenarij=scenarij, pokusaj=pokusaj), timeout=timeout)
        except asyncio.TimeoutError:
            print(f"{kamera_id}: pokušaj {pokusaj} - istek vremena")
            continue
        
        if status == 200:
            print(f"{kamera_id}: pokušaj {pokusaj} - 200 OK")
            return status, podaci
        print(f"{kamera_id}: pokušaj {pokusaj} - status {status}")
        
    return None, None

async def dohvati_s_backoff(sesija, zaglavlja, kamera_id, scenarij="normalno", timeout=5):
    odgoda = 0.5
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        try:
            status, podaci = await asyncio.wait_for(
                dohvati_ocitanje(sesija, zaglavlja, kamera_id, scenarij=scenarij, pokusaj=pokusaj), timeout=timeout)
        except asyncio.TimeoutError:
            print(f"{kamera_id}: pokušaj {pokusaj} - istek vremena")
            status = None
        
        if status == 200:
            print(f"{kamera_id}: pokušaj {pokusaj} - 200 OK")
            return status, podaci
        
        if status is not None:
            print(f"{kamera_id}: pokušaj {pokusaj} - status {status}")
        
        if pokusaj < MAX_POKUSAJA:
            print(f"Čekam {odgoda} s prije pokušaja {pokusaj + 1}")
            await asyncio.sleep(odgoda)
            odgoda = odgoda * 2

    return None, None

async def dohvati_status_i_retry_after(sesija, zaglavlja, kamera_id):
    odgovor = await sesija.get(f"{BASE_URL}/kamere/{kamera_id}/ocitanje", headers=zaglavlja, params={"interval": INTERVAL})
    return odgovor.status, odgovor.headers.get("Retry-After")

async def dohvati_s_429(sesija, zaglavlja, kamera_id):
    prvi_status = None
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        status, ra = await dohvati_status_i_retry_after(sesija, zaglavlja, kamera_id)
        if pokusaj == 1:
            prvi_status = status

        if status != 429 or pokusaj == MAX_POKUSAJA:
            return prvi_status, status

        await asyncio.sleep(int(ra))
        
    return prvi_status, None

async def main():
    zaglavlja = None
    lista_kamera = None
    
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=160)) as sesija:
        while True:
            print("\n" + "=" * 30)
            print("IZBORNIK")
            print("=" * 30)
            print("1 - Zadatak 0.1: /health")
            print("2 - Zadatak 0.4: prijava (token)")
            print("3 - Zadatak 0.6: popis kamera")
            print("4 - Zadatak 1.1: sekvencijalni dohvat")
            print("5 - Zadatak 1.2: konkurentni dohvat")
            print("6 - Zadatak 1.3: dohvat sa semaforom")
            print("7 - Zadatak 2.1: test na PU-02")
            print("8 - Zadatak 2.2: retry mehanizam")
            print("9 - Zadatak 2.3: eksponencijalni backoff")
            print("10 - Zadatak 2.4: 160 konkurentnih zahtjeva")
            print("11 - Zadatak 2.5: automatsko čekanje nakon 429")
            print("0 - Izlaz")
            print("-" * 30)
            izbor = input("Odabir: ")
            print()

            if izbor == "1":
                print("--- Zadatak 0.1: /health ---")
                await zadatak_0_1(sesija)

            elif izbor == "2":
                print("--- Zadatak 0.4: prijava (token) ---")
                zaglavlja = await zadatak_0_4(sesija)
                if zaglavlja is not None:
                    print("INFO: Prijava uspješna i token spremljen.")

            elif izbor == "3":
                print("--- Zadatak 0.6: popis kamera ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                kamere_full = await zadatak_0_6(sesija, zaglavlja)
                
                lista_kamera = []
                for kamera in kamere_full:
                    print(f"{kamera['kamera_id']:5} | {kamera['grad']:6} | {kamera['ulaz']}")
                    lista_kamera.append(kamera['kamera_id'])

            elif izbor == "4":
                print("--- Zadatak 1.1: sekvencijalni dohvat ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                if lista_kamera is None:
                    kamere_full = await zadatak_0_6(sesija, zaglavlja)
                    
                    lista_kamera = []
                    for kamera in kamere_full:
                        lista_kamera.append(kamera["kamera_id"])
                
                start = time.perf_counter()
                uspjesno = 0
                
                for kamera in lista_kamera:
                    status, podaci = await dohvati_ocitanje(sesija, zaglavlja, kamera)
                    if status == 200:
                        uspjesno += 1
                    print(status, podaci)
                    
                vrijeme = time.perf_counter() - start
                print(f"\nUspješno: {uspjesno}\nUkupno vrijeme: {vrijeme:.2f} s\n")

            elif izbor == "5":
                print("--- Zadatak 1.2: konkurentni dohvat ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                if lista_kamera is None:
                    kamere_full = await zadatak_0_6(sesija, zaglavlja)
                    
                    lista_kamera = []
                    for kamera in kamere_full:
                        lista_kamera.append(kamera["kamera_id"])
                
                start = time.perf_counter()
                uspjesno = 0
                
                zadaci = [dohvati_ocitanje(sesija, zaglavlja, kamera) for kamera in lista_kamera]
                rezultati = await asyncio.gather(*zadaci)
        
                for status, podaci in rezultati:
                    if status == 200:
                        uspjesno += 1
                    print(status, podaci)
                
                vrijeme = time.perf_counter() - start
                print(f"\nUspješno: {uspjesno}\nUkupno vrijeme: {vrijeme:.2f} s\n")

            elif izbor == "6":
                print("--- Zadatak 1.3: dohvat sa semaforom ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                if lista_kamera is None:
                    kamere_full = await zadatak_0_6(sesija, zaglavlja)
                    
                    lista_kamera = []
                    for kamera in kamere_full:
                        lista_kamera.append(kamera["kamera_id"])
                
                limit = int(input("Najviše aktivnih zahtjeva: "))
                
                semafor = asyncio.Semaphore(limit)
                
                start = time.perf_counter()
                uspjesno = 0
                
                zadaci = [dohvati_ocitanje_semafor(sesija, zaglavlja, kamera, semafor) for kamera in lista_kamera]
                rezultati = await asyncio.gather(*zadaci)
        
                for status, podaci in rezultati:
                    if status == 200:
                        uspjesno += 1
                    print(status, podaci)
                
                vrijeme = time.perf_counter() - start
                print(f"\nUspješno: {uspjesno}\nUkupno vrijeme: {vrijeme:.2f} s\n")

            elif izbor == "7":
                print("--- Zadatak 2.1: test na PU-02 ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                scenarij="normalno"
                pokusaj=1
                status, podaci = await dohvati_ocitanje(sesija, zaglavlja, kamera_id="PU-02", scenarij=scenarij, pokusaj=pokusaj)
                print("scenarij:", scenarij, "| pokusaj", pokusaj, "| status:", status)
                
                scenarij="poteskoce"
                for pokusaj in [1,2]:
                    status, podaci = await dohvati_ocitanje(sesija, zaglavlja, kamera_id="PU-02", scenarij=scenarij, pokusaj=pokusaj)
                    print("scenarij:", scenarij, "| pokusaj", pokusaj, "| status:", status)

            elif izbor == "8":
                print("--- Zadatak 2.2: retry mehanizam ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                status, podaci = await dohvati_s_retry(sesija, zaglavlja, kamera_id="PU-02", scenarij="poteskoce")
                print("Rezultat:", status, podaci)
            
            elif izbor == "9":
                print("--- Zadatak 2.3: eksponencijalni backoff ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                start = time.perf_counter()
                
                status, podaci = await dohvati_s_backoff(sesija, zaglavlja, kamera_id="RO-02", scenarij="poteskoce", timeout=1)
                print("Rezultat:", status, podaci)
                
                vrijeme = time.perf_counter() - start
                print(f"\nUkupno vrijeme: {vrijeme:.2f} s\n")

            elif izbor == "10":
                print("--- Zadatak 2.4: 160 konkurentnih zahtjeva ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                zadaci = [dohvati_status_i_retry_after(sesija, zaglavlja, kamera_id="RO-02") for i in range(160)]
                rezultati = await asyncio.gather(*zadaci)
                
                broj_200 = 0
                broj_429 = 0
                retry_after = set()
                
                for status, ra in rezultati:
                    if status == 200:
                        broj_200 += 1
                    elif status == 429:
                        broj_429 += 1
                        retry_after.add(ra)
                
                print("200:", broj_200)
                print("429:", broj_429)
                print("Retry-After:", retry_after)
            
            elif izbor == "11":
                print("--- Zadatak 2.5: automatsko čekanje nakon 429 ---")
                if zaglavlja is None:
                    zaglavlja = await zadatak_0_4(sesija)
                
                start = time.perf_counter()

                zadaci = [dohvati_s_429(sesija, zaglavlja, kamera_id="RO-02") for i in range(160)]
                rezultati = await asyncio.gather(*zadaci)
                
                odbijeni = 0
                naknadno_uspjeli = 0
                
                for prvi, zavrsni in rezultati:
                    if prvi == 429:
                        odbijeni += 1
                        if zavrsni == 200:
                            naknadno_uspjeli += 1

                print("Odbijeni u prvom pokušaju (429):", odbijeni)
                print("Od njih naknadno uspjeli:", naknadno_uspjeli)
            
                vrijeme = time.perf_counter() - start
                print(f"\nUkupno vrijeme: {vrijeme:.2f} s\n")
            
            elif izbor == "0":
                print("Doviđenja!")
                break
            else:
                print("Nepoznat odabir")

asyncio.run(main())
