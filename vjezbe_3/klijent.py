import asyncio
import aiohttp
from getpass import getpass

BASE_URL = "https://fipubot.unipu.hr/rs3"
EMAIL = "tomica.kaniski@unipu.hr"

async def zadatak_0_1(sesija):
    odgovor = await sesija.get(f"{BASE_URL}/health")
    print ("STATUS:", odgovor.status)
    print ("JSON:", await odgovor.json())

async def zadatak_0_4(sesija):
    lozinka = getpass("LOZINKA: ")
    odgovor = await sesija.post(f"{BASE_URL}/auth/login", json={"unipu_email": EMAIL, "lozinka": lozinka})
    podaci = await odgovor.json()

    return {"Authorization": f"Bearer {podaci['access_token']}"}

async def zadatak_0_6(sesija, zaglavlja):
    odgovor = await sesija.get(f"{BASE_URL}/kamere", headers=zaglavlja)

    kamere = await odgovor.json()
    for kamera in kamere:
        print(f"{kamera['kamera_id']:5} | {kamera['grad']:6} | {kamera['ulaz']}")

    return [kamera["kamera_id"] for kamera in kamere]

async def main():
    zaglavlja = None
    
    async with aiohttp.ClientSession() as sesija:
        while True:
            print("\n" + "=" * 30)
            print("IZBORNIK")
            print("=" * 30)
            print("1 - Zadatak 0.1: /health")
            print("2 - Zadatak 0.4: prijava (token)")
            print("3 - Zadatak 0.6: popis kamera")
            print("0 - Izlaz")
            print("-" * 30)
            izbor = input("Odabir: ")
            print()

            if izbor == "1":
                await zadatak_0_1(sesija)
            elif izbor == "2":
                zaglavlja = await zadatak_0_4(sesija)
                if zaglavlja is not None:
                    print("INFO: Prijava uspješna i token spremljen.")
            elif izbor == "3":
                if zaglavlja is None:
                    print("GREŠKA: Prvo se prijavi (opcija 2)!")
                else:
                    await zadatak_0_6(sesija, zaglavlja)
            elif izbor == "0":
                print("Doviđenja!")
                break
            else:
                print("Nepoznat odabir.")

asyncio.run(main())
