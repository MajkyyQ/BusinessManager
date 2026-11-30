# Čistá instalace na firemní PC (Windows)

Návod nasadí BusinessManager na jeden firemní počítač s Windows 10/11. Ten počítač bude „server“:
aplikace na něm běží v Dockeru a ostatní počítače ve firmě se k ní připojí přes prohlížeč.
Instalace je čistá: databáze je prázdná, bez testovacích dat. Účet administrátora a údaje o firmě
založíte v průvodci při prvním otevření.

Celé to zabere asi 30–60 minut, nejdéle trvá první sestavení aplikace (stahuje se LibreOffice).

## 0. Co je potřeba

- Windows 10 (22H2) nebo 11, 64bitové, alespoň 8 GB RAM a 10 GB volného místa.
- Účet s **administrátorskými právy** na tomto PC (kvůli instalaci Dockeru a otevření portu ve firewallu).
- Internet během instalace. Za provozu už internet potřeba není.
- Počítač by měl být zapnutý vždy, když s aplikací někdo pracuje.

Docker Desktop je zdarma pro firmy do 250 zaměstnanců a do 10 mil. USD obratu.

## 1. Nainstalujte Docker Desktop

1. Stáhněte **Docker Desktop for Windows** z https://www.docker.com/products/docker-desktop/ a nainstalujte
   (nechte zaškrtnuté *Use WSL 2*).

   **Počítejte s tím, že Docker bude chtít zapnout dvě věci ve Windows:** WSL (součást Windows, ve které běží)
   a virtualizaci procesoru. Sám napíše, co chybí a jak to zapnout. WSL se doinstaluje příkazem a restartem,
   virtualizace se zapíná v BIOSu (na firemním PC to může vyžadovat správce IT). Je to potřeba udělat jen jednou.
2. Restartujte počítač, pokud o to instalátor požádá.
3. Spusťte Docker Desktop, odsouhlaste podmínky (přihlášení k účtu Docker můžete přeskočit).
4. V Docker Desktop → **Settings → General** zaškrtněte **Start Docker Desktop when you sign in to your computer**.
   Díky tomu se aplikace po restartu PC spustí sama, jakmile se někdo přihlásí do Windows.
5. Ověření: otevřete **Příkazový řádek** (Start → napište `cmd`) a zadejte
   ```
   docker --version
   docker compose version
   ```
   Obojí musí vypsat číslo verze.

Když Docker hlásí chybu virtualizace nebo WSL i po zapnutí: ve Správci úloh → Výkon → CPU musí být
*Virtualizace: Povoleno*; pak jako správce spusťte `wsl --update` a restartujte PC.

## 2. Stáhněte aplikaci

**Varianta A, bez Gitu (nejjednodušší):**
1. Otevřete https://github.com/MajkyyQ/BusinessManager → zelené tlačítko **Code → Download ZIP**.
2. Rozbalte ZIP do `C:\` a složku **přejmenujte** z `BusinessManager-main` na `BusinessManager`,
   aby výsledek byl `C:\BusinessManager` (uvnitř je přímo `docker-compose.yml`).

**Varianta B, s Gitem** (pohodlnější pozdější aktualizace; Git pro Windows z https://git-scm.com/download/win):
```
cd C:\
git clone https://github.com/MajkyyQ/BusinessManager.git
```

Nekopírujte do firmy soubor `db.sqlite3` ani složku `media` ze svého vývojového počítače. Jsou v nich testovací data.

## Rychlá cesta: skript `instalace.bat`

Kroky 3 až 5 udělá skript za vás. Po instalaci Dockeru (krok 1) a rozbalení aplikace (krok 2):

1. Spusťte Docker Desktop a počkejte, až se načte.
2. Ve složce `C:\BusinessManager` dvakrát klikněte na **`instalace.bat`**.
3. Skript vytvoří soubor `.env` s náhodnými hesly, spustí aplikaci (poprvé 5–15 minut) a otevře prohlížeč.
   Pak pokračujte krokem 6 (průvodce prvním spuštěním).

**Jaká hesla skript vytváří a jestli je potřebujete znát:** dvě, `SECRET_KEY` a `DB_PASSWORD`. Používá je jen aplikace
sama mezi svými částmi, **nikam se nezadávají** a pro přihlášení ani zálohy nejsou potřeba. Jsou uložená v souboru
`C:\BusinessManager\.env` (otevřete ho Poznámkovým blokem). Neměňte je, databáze by se pak neotevřela.
Heslo, které si zapamatovat **musíte**, je heslo účtu administrátora, které si sami zvolíte v průvodci.

Skript na konci vypíše i adresy, na kterých aplikaci otevřete z ostatních počítačů (po povolení firewallu v kroku 7).
Když `.env` už existuje, skript ho nepřepíše, takže ho lze bezpečně spustit znovu.

## 3. Zjistěte adresu počítače (ruční postup)

Tento krok je potřeba jen tehdy, když se k aplikaci budou připojovat i jiné počítače. Pokud se bude pracovat
jen na tomto PC, přeskočte ho i krok 7 a používejte adresu http://127.0.0.1:8080.

V příkazovém řádku zadejte:
```
ipconfig
hostname
```
Poznamenejte si **IPv4 adresu** (např. `192.168.1.50`) a **název počítače** (např. `KANCELAR-PC`).

Doporučení: požádejte správce sítě, ať tomuto PC v routeru **zarezervuje pevnou IP adresu**.
Jinak se adresa může po čase změnit a ostatní se nepřipojí.

## 4. Vytvořte soubor s nastavením `.env`

```
cd C:\BusinessManager
copy .env.example .env
notepad .env
```

V Poznámkovém bloku upravte řádky takto (příklad pro IP `192.168.1.50` a název `KANCELAR-PC`):

```
SECRET_KEY=sem-vlozte-dlouhy-nahodny-retezec
DEBUG=0
ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.50,KANCELAR-PC
CSRF_TRUSTED_ORIGINS=http://localhost:8080,http://127.0.0.1:8080,http://192.168.1.50:8080,http://KANCELAR-PC:8080
DB_NAME=businessmanager
DB_USER=businessmanager
DB_PASSWORD=sem-vlastni-silne-heslo
```

- **SECRET_KEY**: náhodný řetězec aspoň 50 znaků. Vygenerujete ho v PowerShellu:
  `-join ((48..57)+(65..90)+(97..122) | Get-Random -Count 50 | % {[char]$_})`
- **DB_PASSWORD**: heslo k databázi, nikam ho nemusíte zadávat, jen ho nesdílejte.
  Používejte jen písmena a číslice (bez `$`, `#`, mezer a uvozovek).
- **DEBUG=0** nechte, jinak by aplikace při chybě ukazovala technické detaily.
- `DB_NAME` a `DB_USER` neměňte, příkazy pro zálohy níže s nimi počítají.

Soubor uložte. Musí se jmenovat přesně `.env` (ne `.env.txt`). Ověříte to příkazem `dir /a` ve složce.

Soubor `.env` obsahuje hesla. Nedávejte ho na GitHub ani nikam neposílejte.

## 5. Spusťte aplikaci

```
cd C:\BusinessManager
docker compose up -d --build
```

Poprvé to trvá 5–15 minut. Na konci musí být u obou kontejnerů `Started`. Kontrola:
```
docker compose ps
```
Oba řádky (`db` a `web`) musí mít stav `Up` (u `db` navíc `healthy`).

Databázové tabulky (migrace) se vytvoří samy při každém spuštění, nic dalšího se spouštět nemusí.
Příkaz `seed_data` (testovací data) **nespouštějte**.

## 6. První spuštění: účet administrátora a firma

1. Na tomto PC otevřete v prohlížeči **http://127.0.0.1:8080**.
2. Otevře se průvodce **První spuštění**:
   - **Krok 1, Účet administrátora:** přihlašovací jméno, jméno, příjmení, e-mail a heslo. Heslo musí mít aspoň 8 znaků, z toho jedno velké písmeno, jednu číslici a jeden speciální znak (např. `-` `.` `!`).
     Tento účet má plná práva (Nastavení, zaměstnanci, Django admin). Heslo si bezpečně uložte.
   - **Krok 2, Údaje o firmě:** povinný je jen název. IČ, DIČ, adresu, číslo účtu, logo a DPH lze doplnit
     později v **Nastavení → Firma**.
3. Potom administrátor dokončí **první nastavení** (běžní zaměstnanci Nastavení nevidí). Seznam kroků s odkazy je
   v aplikaci v **⚙ Nastavení → První nastavení aplikace** a podrobně v [docs/10-prvni-nastaveni.md](docs/10-prvni-nastaveni.md):
   - **Povinné:** údaje o firmě (IČ, adresa, číslo účtu, logo, DPH), **Role**, **Zaměstnanci** (karta, role a přihlašovací účet
     pro každého, kdo bude aplikaci používat) a **Typy úkonů** (bez nich nejde zapsat práci na zakázku).
   - **Volitelné:** číslování dokladů, šablony dokumentů, stavy zakázek, materiály a dodavatelé, zálohování.

## 7. Přístup z ostatních počítačů ve firmě

1. Na serverovém PC povolte port 8080 ve firewallu. Otevřete **PowerShell jako správce**
   (Start → PowerShell → pravým tlačítkem → Spustit jako správce) a zadejte:
   ```
   New-NetFirewallRule -DisplayName "BusinessManager 8080" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private,Domain
   ```
   Síť musí být ve Windows nastavená jako **soukromá** nebo doménová, ne veřejná
   (Nastavení → Síť a internet → vlastnosti připojení).
2. Na jiném PC ve stejné síti otevřete **http://192.168.1.50:8080** (vaše IP) nebo **http://KANCELAR-PC:8080**.
3. Když se zobrazí chyba **400 Bad Request**, adresa chybí v `ALLOWED_HOSTS` v `.env`.
   Doplňte ji (i do `CSRF_TRUSTED_ORIGINS`) a spusťte znovu `docker compose up -d`.

Aplikace běží přes obyčejné `http` jen v místní síti. Nezveřejňujte port 8080 do internetu (nepřesměrovávejte ho v routeru).

## 8. Zálohování

Data jsou ve dvou částech: **databáze** (zákazníci, zakázky, faktury…) a **soubory** (fotky, přílohy, logo).
Obojí zálohuje skript `zaloha.bat` ve složce aplikace. Do zálohy uloží i soubor `.env` (jako `nastaveni.env`),
bez kterého by po obnově na novém PC nešlo přečíst uložené heslo k e-mailu.

**Ruční záloha:** dvakrát klikněte na `C:\BusinessManager\zaloha.bat`.
Vytvoří složku `C:\BusinessManager\zalohy\RRRR-MM-DD_HHMM` se souborem `databaze.sql`, složkou `media` a souborem `nastaveni.env`.
Na tomto PC nechá posledních 7 záloh, starší smaže (počet změníte v `.env`: `ZALOHA_PONECHAT=7`).

**Automatická záloha každý den:**
1. Start → **Plánovač úloh** → *Vytvořit základní úlohu*.
2. Název `Záloha BusinessManager`, spouštění **Denně** (např. 12:30, kdy je PC zapnuté).
3. Akce *Spustit program*: `C:\BusinessManager\zaloha.bat`, *Přidat argumenty*: `auto`
   (skript pak nečeká na stisk klávesy), *Spustit v*: `C:\BusinessManager`.

**Kopie na jiný disk nebo PC.** Když se disk PC porouchá, záloha na stejném disku nepomůže. Do `.env` doplňte řádek
s cestou ke druhému disku nebo ke sdílené složce na jiném PC, třeba:

```
ZALOHA_KOPIE=E:\Zalohy\BusinessManager
```
nebo `ZALOHA_KOPIE=\\JINE-PC\Zalohy`. Skript pak po každé záloze zkopíruje novou zálohu do složky `posledni` a předchozí
přesune do `predposledni`. Na druhém místě tak jsou vždy jen 2 zálohy a nezabírají místo. Starší kopie se smaže až ve chvíli,
kdy je nová celá zkopírovaná, takže nepovedená kopie (vypnuté PC, odpojený disk) o nic nepřipraví. Sdílenou složku
na druhém PC nastavíte v Průzkumníku: pravým tlačítkem na složku → *Vlastnosti* → *Sdílení*; účet, pod kterým běží záloha,
do ní musí mít právo zápisu.

Zálohu databáze dělejte v **Příkazovém řádku (cmd)** nebo skriptem, ne v PowerShellu:
PowerShell při přesměrování `>` změní kódování a záloha by nešla obnovit.

### Obnova ze zálohy (např. na nový PC)

Obnova **přepíše** všechna současná data. Na novém PC nejdřív zkopírujte ze zálohy soubor `nastaveni.env`
do složky aplikace jako `.env` (bez něj by se muselo znovu zadat heslo k e-mailu v modulu E-mail). Postup v příkazovém řádku ve složce aplikace
(`2026-11-05_1230` nahraďte názvem složky se zálohou):

```
cd C:\BusinessManager
docker compose down
docker volume rm businessmanager_pgdata
docker compose up -d db
timeout /t 15
docker compose exec -T db psql -q -v ON_ERROR_STOP=1 -U businessmanager businessmanager < zalohy\2026-11-05_1230\databaze.sql
docker compose up -d
docker compose cp zalohy\2026-11-05_1230\media\. web:/app/media
```

Název `businessmanager_pgdata` platí pro složku `BusinessManager`. Přesný název zjistíte příkazem `docker volume ls`.
Obnova do databáze, ve které už data jsou, skončí chybami. Proto se databáze nejdřív smaže (`docker volume rm`).

## 9. Běžný provoz

| Co | Příkaz (v `C:\BusinessManager`) |
|---|---|
| Stav aplikace | `docker compose ps` |
| Zastavit | `docker compose stop` |
| Spustit | `docker compose up -d` |
| Výpis chyb | `docker compose logs --tail 100 web` |
| Aktualizace na novou verzi | dvojklik na `aktualizace.bat` (záloha, stažení nové verze z GitHubu, sestavení a spuštění; `.env` i data zůstanou). Ručně: záloha, nové soubory (`git pull`, nebo nový ZIP rozbalený přes starý, složku nemazat), `docker compose up -d --build` |

**Nikdy nespouštějte `docker compose down -v`.** Přepínač `-v` smaže databázi i nahrané soubory.
`docker compose down` bez `-v` je bezpečné.

## Volitelné moduly

Další funkce, například odesílání e-mailů, nejsou součástí aplikace a přidávají se zvlášť z repozitáře https://github.com/MajkyyQ/BusinessManager-moduly: složka modulu se zkopíruje do `C:\BusinessManager\moduly` a aplikace se znovu spustí (`aktualizace.bat`). Podrobný postup je v [docs/11-moduly.md](docs/11-moduly.md).

## 10. Když něco nefunguje

- **Instalace skončila chybou:** skript uloží výpis do souboru `instalace-log.txt` ve složce aplikace
  a otevře ho v Poznámkovém bloku. Ten soubor pošlete správci. Ručně se stejný výpis získá příkazem
  `docker compose logs web > web-log.txt` spuštěným ve složce aplikace.
- **Na `http://localhost:8080` se stránka jen načítá, ale `http://127.0.0.1:8080` funguje:** Windows překládá
  `localhost` nejdřív na IPv6 adresu a Docker na některých PC spojení přes IPv6 nepředá. Používejte adresu
  `http://127.0.0.1:8080` (instalační skript ji otevírá sám).
- **Stránka se nenačte ani na serverovém PC:** běží Docker Desktop? `docker compose ps` ukazuje oba kontejnery `Up`?
  Chybu najdete v `docker compose logs web`.
- **V logu je `password authentication failed`:** databáze zůstala z předchozí instalace, ale soubor `.env`
  s jejím heslem je nový (např. po smazání a novém rozbalení složky). Vraťte původní `.env`, nebo, pokud stará
  data nepotřebujete, spusťte `docker compose down -v` (smaže databázi i nahrané soubory) a instalaci znovu.
  Nový instalační skript tuto situaci pozná a sám nabídne obě možnosti.
- **`web` stále restartuje:** nejčastěji překlep v `.env`. Po opravě `docker compose up -d`.
- **Na jiném PC se nenačte:** firewall (krok 7), stejná síť, správná IP (`ipconfig`), síť nastavená jako soukromá.
- **400 Bad Request:** adresa chybí v `ALLOWED_HOSTS` (krok 7).
- **403 CSRF při přihlášení:** adresa chybí v `CSRF_TRUSTED_ORIGINS`.
- **Zapomenuté heslo administrátora:**
  `docker compose exec web python manage.py changepassword JMENO`
- **Port 8080 je obsazený:** v `docker-compose.yml` změňte `"8080:8080"` na např. `"8090:8080"`
  a adresy v `.env` upravte na `:8090`.
