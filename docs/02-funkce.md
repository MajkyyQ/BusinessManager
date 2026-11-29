# Funkce aplikace

Tato část popisuje hlavní funkce aplikace z pohledu uživatele i z pohledu toho, co se při jejich použití děje uvnitř systému. U každé funkce je uvedeno, k čemu slouží, jak ji uživatel používá, co probíhá na pozadí, které části systému se na ní podílejí a se kterými tabulkami a soubory pracuje. Přehled funkcí shrnuje následující tabulka.

| **Funkce**                 | **Kde v aplikaci**                               | **Hlavní tabulky a soubory**                                                            |
|:---------------------------|:-------------------------------------------------|:----------------------------------------------------------------------------------------|
| Přijetí zakázky            | Zakázky → Nová zakázka               | Zakazka, Zakaznik, Zarizeni, ZakazkaKontakt, Fotografie, ProvedenyUkon, PouzityMaterial |
| Řízení stavu zakázky       | detail zakázky                                   | Zakazka, StavZakazky, HistorieZmen, KalendarUdalost                                     |
| Evidence zákazníků         | Zákazníci                                        | Zakaznik, KontaktniOsoba, ZakaznikKontakt                                               |
| Evidence zařízení          | Zařízení                                         | Zarizeni, Zakazka                                                                       |
| Fotografie a přílohy       | detail zakázky                                   | Fotografie, Priloha, složka `media`                                                     |
| Práce a materiál           | detail zakázky, Nastavení → Katalogy | ProvedenyUkon, TypUkonu, PouzityMaterial, Material                                      |
| Cenová nabídka             | detail zakázky, Dokumenty                        | Nabidka, PolozkaNabidky                                                                 |
| Faktura a platby           | detail zakázky, Dokumenty                        | Faktura, PolozkaFaktury, Platba                                                         |
| Přijaté objednávky         | detail zakázky, Dokumenty                        | Objednavka, Priloha                                                                     |
| Číslování dokladů          | Nastavení → Dokumenty → Číslování dokladů        | CiselnaRada                                                                             |
| Export faktury do ISDOC    | náhled a detail faktury                          | Faktura, PolozkaFaktury, NastaveniFirmy                                                 |
| Přijaté faktury            | Dokumenty → Přijatá faktura z ISDOC  | PrijataFaktura, Dodavatel, KalendarUdalost                                              |
| Zakázkový list a dokumenty | detail zakázky, náhled dokumentu                 | SablonaDokumentu, šablony, PDF                                                          |
| Šablony dokumentů          | Dokumenty → Šablony dokumentů                | SablonaDokumentu, `media/sablony/`                                                      |
| Pracovní plocha            | Pracovní plocha, detail zakázky                  | všechny tabulky zakázky, soubory                                                        |
| Kalendář                   | Kalendář                                         | KalendarUdalost                                                                         |
| Vyhledávání                | všechny formuláře a seznamy                      | podle typu záznamu                                                                      |
| Správa záznamů a nastavení | Nastavení, administrace                          | číselníky, NastaveniFirmy, SazbaDPH, Zamestnanec, Role                                  |
| Průvodce prvním spuštěním  | první otevření aplikace                          | auth_user, NastaveniFirmy, Zamestnanec                                                  |
| První nastavení aplikace   | Nastavení → První nastavení aplikace, pracovní plocha | NastaveniFirmy, Role, Zamestnanec, TypUkonu                                        |
| Role a oprávnění           | Nastavení → Uživatelé a oprávnění                | Role, Opravneni, Zamestnanec                                                            |
| Historie změn              | záložka Historie změn, Nastavení                      | HistorieZmen                                                                            |
| Tmavý režim                | tlačítko v horní liště                           | žádné (volba se ukládá v prohlížeči)                                                    |

*Přehled hlavních funkcí aplikace*

## Přijetí a vytvoření zakázky

**K čemu slouží.** Funkce zaznamená přijetí zařízení do opravy. Odpovídá vyplnění papírového zakázkového listu, který se ve firmě používal dříve, a proto jsou všechny údaje na jedné obrazovce v pořadí, v jakém je pracovník od zákazníka zjišťuje.

**Jak ji uživatel používá.** Ve formuláři „Nová zakázka“ pracovník vyhledá zákazníka zadáním části jména, firmy, telefonu nebo IČO. Pokud zákazník neexistuje, založí ho tlačítkem „+ Nový“ v dialogovém okně bez opuštění formuláře. Poté vybere jedno nebo více zařízení zákazníka (aplikace nabízí jen zařízení vybraného zákazníka) nebo založí nové, vybere kontaktní osobu a její roli (např. „Přinesl zařízení“), upraví datum přijetí, zapíše popis závady, nahraje fotografie, případně rovnou zadá první práce a materiál, vybere, kdo zařízení převzal, a zakázku uloží.

**Co se děje na pozadí.** Pohled `zakazka_nova` zkontroluje, že je vybrán zákazník, a v jedné databázové transakci vytvoří záznam zakázky se stavem „Nová“. Metoda `save()` modelu přidělí číslo zakázky podle číselné řady zakázek (další volné pořadové číslo v daném období, s kontrolou, že číslo ještě neexistuje; viz [Číslování dokladů](#číslování-dokladů)). K zakázce se připojí vybraná zařízení (jen ta, která patří vybranému zákazníkovi), zaměstnanec, který zařízení převzal, a kontaktní osoba s rolí; pokud kontaktní osoba dosud nebyla u zákazníka evidována, vytvoří se i vazba zákazník–kontakt. Nahrané soubory se uloží jako fotografie (pouze soubory s typem obrázku). Zadané práce a materiál se uloží s cenou a sazbou DPH. Signál `post_save` vytvoří v kalendáři událost „Přijetí zakázky“ a do historie změn se zapíše vytvoření zakázky. Uživatel je poté přesměrován na pracovní plochu nové zakázky.

**Části systému a data.** Pohled `zakazka_nova`, šablona `zakazka_nova.html`, vyhledávací pole (`LookupWidget` a pohledy `lookup`, `lookup_new`), modely a signály. Tabulky Zakazka, Zakaznik, Zarizeni, KontaktniOsoba, ZakazkaKontakt, ZakaznikKontakt, Fotografie, ProvedenyUkon, PouzityMaterial, KalendarUdalost, HistorieZmen; soubory ve složce `media/fotky/`.

## Řízení stavu zakázky

**K čemu slouží.** Stav zakázky ukazuje, v jaké fázi se oprava nachází, a umožňuje rychle zjistit, která zařízení jsou ve firmě, na co se čeká a co je připraveno k vyzvednutí.

**Jak ji uživatel používá.** V detailu zakázky se pod nadpisem zobrazuje aktuální stav a tlačítka akcí, které jsou v tomto stavu dovoleny, například u nové zakázky „Zahájit práci“, „Čeká na schválení“, „Čeká na díl“ a „Zrušit zakázku“. Popisky tlačítek se přizpůsobují situaci (u zakázky čekající na díl se tlačítko jmenuje „Díl dorazil – zahájit práci“). Uživatel s oprávněním může stav změnit i ručně výběrem ze seznamu. Štítek stavu má v celé aplikaci (seznam a kanban zakázek, přehled zařízení, pracovní plocha, detail zákazníka) barvu, kterou si firma u každého stavu zvolí v Nastavení → Katalogy → Stavy zakázek; vedle barvy je vždy i název stavu. Nový stav se zařadí na konec řady, a když uživatel zvolí pořadí, které už má jiný stav, ostatní stavy se posunou.

**Co se děje na pozadí.** Povolené přechody mezi stavy jsou v kódu popsány slovníkem `FLOW` (stav → seznam povolených akcí) a slovníkem `ACTIONS` (akce → cílový stav). Pohled `stav_akce` ověří, že požadovaná akce je v aktuálním stavu povolena, a funkce `set_stav` změní stav a zapíše změnu do historie. Při akci „Vydat zákazníkovi“ se navíc uloží datum vydání, do historie se zapíše, kdo zařízení vydal, a vytvoří se událost kalendáře „Vydání zařízení“ přiřazená tomuto zaměstnanci. Při znovuotevření vydané zakázky se datum vydání smaže. Ruční změnu stavu povolí funkce `can_set_stav` jen správci nebo zaměstnanci s rolí administrátora či s oprávněním `zakazky.zmenit_stav`. Stav zakázky je záměrně nezávislý na stavu nabídek, faktur a plateb. Automaticky se mění jen ve dvou případech, oba jen u zakázky ve stavu „Nová“: přidání první práce (tlačítkem „Přidat práci“ nebo už ve formuláři nové zakázky) ji přepne do stavu „Rozpracováno“ (funkce `prace_pridana`) a vytvoření nabídky do stavu „Čeká na schválení“. Obě změny se zapíší do historie stejně jako ruční změna stavu. Barvu stavu ukládá sloupec `barva` tabulky StavZakazky a styly štítků vypisuje značka šablony `{% barvy_stavu %}`, která barvu textu volí podle kontrastu.

**Platba na místě bez faktury.** Tlačítko „Vydat zákazníkovi“ otevře okno, ve kterém uživatel zvolí, zda zákazník zaplatil na místě bez faktury, nebo se platba řeší jinak (faktura, záruka, zdarma). Při platbě na místě vyplní částku (předvyplní se součet práce a materiálu s DPH), způsob „Hotově“, „QR kód“ nebo „Kartou“ a nepovinnou poznámku, např. „poplatek za diagnostiku“. Pohled `stav_akce` pak v jedné transakci založí platbu (`Platba` se stavem „Zaplaceno“, vazbou na zakázku a bez faktury) a změní stav na „Vydáno“; při chybné částce se zakázka nevydá. Platba se zapíše do historie zakázky a signál vytvoří událost kalendáře „Zaplaceno“. Na pracovní ploše je pak u stavu štítek „Zaplaceno na místě“ a v přehledu řádek Platba. Má-li zakázka fakturu, je výchozí volbou „bez platby na místě“, protože platbu faktury označuje tlačítko Zaplaceno u faktury. U vydané zakázky bez faktury a bez platby se zobrazí „Platba není zapsaná“ s tlačítkem pro dodatečný zápis. Platbu na místě smí při vydání zapsat každý, kdo smí zakázku vydat, tedy i technik bez oprávnění k fakturám. Volitelný modul **QR platba** ([Volitelné moduly](11-moduly.md)) při způsobu „QR kód“ ukáže v tomto okně QR kód podle standardu QR Platba s účtem firmy, částkou z okna a variabilním symbolem z čísla zakázky, který zákazník naskenuje v bankovní aplikaci; na zakázce přidá tlačítko „QR platba“ s velkým QR kódem pro zákazníka.

```mermaid
stateDiagram-v2
    direction LR
    state "Nová" as Nova
    state "Rozpracováno" as Roz
    state "Čeká na schválení" as Schv
    state "Čeká na díl" as Dil
    state "Opraveno" as Opr
    state "Připraveno k vyzvednutí" as Prip
    state "Vydáno" as Vyd
    state "Zrušeno" as Zrus
    [*] --> Nova: přijetí zakázky
    Nova --> Roz: zahájit práci / přidání práce
    Nova --> Schv: čeká na schválení
    Nova --> Dil: čeká na díl
    Roz --> Schv: čeká na schválení
    Roz --> Dil: čeká na díl
    Schv --> Roz: schváleno
    Dil --> Roz: díl dorazil
    Roz --> Opr: dokončit opravu
    Opr --> Prip: připravit k vyzvednutí
    Opr --> Roz: zahájit práci
    Prip --> Vyd: vydat zákazníkovi
    Prip --> Roz: zahájit práci
    Vyd --> Roz: znovu otevřít
    Nova --> Zrus: zrušit
    Roz --> Zrus: zrušit
    Schv --> Zrus: zrušit
    Dil --> Zrus: zrušit
    Zrus --> Nova: obnovit
```

*Přechody mezi stavy zakázky (podle slovníků `FLOW` a `ACTIONS` v `core/views.py`)*

**Části systému a data.** Pohledy `stav_akce`, `set_stav`, `can_set_stav` a `stav_ctx` v `core/views.py`; tabulky Zakazka, StavZakazky, Zamestnanec, Role, Opravneni, HistorieZmen a KalendarUdalost. Přechody znázorňuje diagram výše.

## Evidence zákazníků

**K čemu slouží.** Udržuje jednotný seznam zákazníků s kontaktními a fakturačními údaji, ze kterého čerpají všechny zakázky a doklady.

**Jak ji uživatel používá.** Sekce Zákazníci zobrazuje seznam zákazníků (jako tabulku nebo jako kartičky v zobrazení kanban) s typem (F = firma, SO = soukromá osoba), kontaktními údaji a datem poslední změny, s vyhledáváním a stránkováním po 50 záznamech. Detail zákazníka je rozdělen do záložek Informace, Kontaktní osoby, Zařízení, Zakázky, Dokumenty a Historie změn, takže na jednom místě je vidět celá historie spolupráce se zákazníkem. Tlačítko „Upravit“ přepne kartu Informace přímo na políčka a tlačítka se změní na „Uložit“ a „Zrušit“ (Esc také zruší). U soukromé osoby se firma, IČO a DIČ skryjí. Přepínač „Aktivní“ pod kartou mění jen uživatel s oprávněním Mazání a deaktivace.

**Co se děje na pozadí.** Při ukládání formuláře se kontroluje formát IČO (osm číslic a kontrolní součet podle algoritmu modulo 11), DIČ, e-mailu a telefonu. Telefon bez předvolby nebo s předvolbou +420 musí mít přesně 9 číslic, zahraniční číslo s předvolbou 8 až 15 číslic (00 na začátku se bere jako +). Formuláře kontroluje server, ne anglické bubliny prohlížeče: chyba se zobrazí česky přímo pod políčkem (např. „Zadejte platný e-mail, např. jan.novak@firma.cz.“), políčko se zvýrazní a dostane kurzor. Stejná kontrola platí ve všech formulářích s e-mailem a telefonem (zákazník, kontaktní osoba, zaměstnanec, dodavatel, firma, průvodce). Při zakládání zákazníka z dialogového okna aplikace ověří, že je vyplněno jméno nebo firma, a pokud již existuje zákazník se stejným IČO, nový záznam nevytvoří a upozorní na existující. Datum poslední změny v seznamu se zjišťuje poddotazem do historie změn. Smazání zákazníka znamená jeho deaktivaci; zákazník s navázanými zakázkami nebo doklady nemůže být z databáze odstraněn.

**Části systému a data.** Obecný pohled seznamu `lst`, pohled `zakaznik_detail`, šablona `zakaznik_detail.html`; tabulky Zakaznik, KontaktniOsoba, ZakaznikKontakt a pro záložky také Zarizeni, Zakazka, Nabidka, Objednavka, Faktura a HistorieZmen.

## Evidence zařízení

**K čemu slouží.** Poskytuje přehled všech zařízení zákazníků a odpovídá na otázky, která zařízení jsou právě ve firmě, která čekají na díl a jaká je historie oprav konkrétního stroje.

**Jak ji uživatel používá.** Přehled zařízení lze filtrovat v okně „Filtrovat“: podle stavu poslední zakázky (u každého stavu je počet zařízení, „Bez zakázky“ pro zařízení bez zakázky), podle stavu zařízení (v opravě, čeká na díl, u zákazníka, bez zakázky, neaktivní) a podle umístění (na firmě, mimo firmu). Lze vyhledávat podle výrobce, typu, sériového čísla, zákazníka, telefonu i čísla zakázky a řadit podle sloupců. Detail zařízení zobrazuje aktuální otevřenou zakázku a chronologický seznam všech zakázek zařízení včetně provedených prací, materiálu a jejich cen. Tlačítko „Upravit“ přepne výrobce, typ, sériové číslo a popis přímo v tabulce na políčka; zákazníka lze vybrat našeptávačem nebo založit („+ Nový“) a jeho telefon, e-mail a adresa se doplní samy. Tlačítko „Zobrazit fotku / dokument“ nabídne fotografie a přílohy ze všech zakázek zařízení a vybraný soubor ukáže vpravo místo karty Zákazník (přibližování kolečkem, zavření křížkem), takže lze údaje přepisovat třeba ze štítku zařízení.

**Co se děje na pozadí.** Stav zařízení se v databázi neukládá. Pohled `zarizeni_prehled` načte zařízení i s jejich zakázkami seřazenými od nejnovější (`prefetch_related`, aby počet dotazů nerostl s počtem zařízení) a stav určí podle poslední zakázky: zařízení je „na firmě“, pokud jeho poslední zakázka není ve stavu Vydáno nebo Zrušeno. Datum poslední akce se počítá z data založení zařízení, poslední změny jeho zakázek a historie změn. Detail zařízení dopočítává cenu práce a materiálu jednotlivých zakázek. Úprava na místě se odesílá na obecný formulář `edit`, takže platí stejné kontroly, oprávnění a zápis do historie změn jako na stránce Upravit; neprojdou-li údaje kontrolou, zobrazí se tato stránka s vyznačenými chybami.

**Části systému a data.** Pohledy `zarizeni_prehled` a `zarizeni_detail`; tabulky Zarizeni, Zakazka, StavZakazky, ProvedenyUkon, PouzityMaterial, HistorieZmen.

## Fotografie a přílohy

**K čemu slouží.** Umožňují ke zakázce uložit fotodokumentaci stavu zařízení a libovolné další soubory (dokumenty zákazníka, technické listy, objednávky).

**Jak ji uživatel používá.** Fotografie lze nahrát již při přijetí zakázky (i více najednou) nebo kdykoli později tlačítky „Přidat fotografie“ a „Přidat přílohu“ na záložkách Fotografie a Přílohy pracovní plochy zakázky. Pole pro výběr souboru jsou ve všech formulářích česká („Vybrat soubor(y)…“, „Nevybrán žádný soubor“, po výběru názvy souborů) a fungují i přetažením souborů myší; u už nahraného souboru je vidět „Současný soubor“ a volba „Odstranit“. Soubory se pak zobrazují na záložkách Fotografie a Přílohy a otevírají se v okně prohlížeče dokumentů. Kdo soubor nahrál, nebo kdo má oprávnění Mazání a deaktivace, ho může smazat tlačítkem s košem.

**Co se děje na pozadí.** Django uloží nahraný soubor do složky `media/fotky/RRRR/MM/`, resp. `media/prilohy/RRRR/MM/`, a do databáze zapíše cestu, popis, autora a čas nahrání. U přílohy se z přípony souboru automaticky určí typ souboru. Podle přípony aplikace rozhodne, jak soubor zobrazit: obrázky přímo v prohlížeči s možností přiblížení, PDF ve vloženém rámu, ostatní soubory jen ke stažení. Soubory jsou dostupné pouze přihlášeným uživatelům.

**Části systému a data.** Obecný formulář `edit` s nahráním souboru, pracovní plocha; tabulky Fotografie a Priloha, složka `media`.

## Práce s materiálem a časem

**K čemu slouží.** Evidence provedených prací a použitého materiálu je podkladem pro ocenění zakázky a pro položky nabídky a faktury.

**Jak ji uživatel používá.** Na záložce Práce pracovní plochy zakázky uživatel tlačítkem „Přidat práci“ vybere typ úkonu z katalogu, zadá cenu bez DPH, sazbu DPH, pracovníky, kteří práci provedli, a případně interní poznámku. Na záložce Materiál tlačítkem „Přidat materiál“ vyhledá materiál v katalogu (nebo ho rovnou založí), zadá množství a aplikace sama doplní poslední známou cenu. Tlačítkem „+ Přidat“ vedle Uložit a Zrušit lze pod formulář přidat další práci nebo další materiál a uložit tak víc položek najednou; kopii lze odebrat křížkem. Přidání práce k zakázce ve stavu „Nová“ ji přepne do stavu „Rozpracováno“. Záložky Práce a Materiál zobrazují souhrny bez DPH. Časová náročnost práce se v aplikaci vyjadřuje cenou úkonu a u položek s jednotkou hodina množstvím hodin; samostatná evidence odpracovaného času (docházka) není předmětem aplikace.

**Co se děje na pozadí.** Při výběru materiálu vrátí vyhledávací pohled `lookup` ve formátu JSON i poslední cenu materiálu a skript ji vloží do pole ceny. Při uložení použitého materiálu bez ceny metoda `save()` zkopíruje cenu z katalogu. Materiál s cenou je tak k zakázce „zamrazen“ a změna ceníku neovlivní starší zakázky. Při zakládání materiálu se kontroluje, zda materiál se stejným názvem již neexistuje. Pokud práce nebo materiál nemají sazbu DPH, použije se při tvorbě dokladu výchozí sazba z nastavení firmy. Při ukládání více položek najednou (pohled `edit`, kopie formuláře s prefixem `d<číslo>`) se zakázka vezme z prvního formuláře, nevyplněná kopie se přeskočí a chyba v kterékoli kopii neuloží nic. Poznámka k práci je interní: do zakázkového listu ani do položek nabídky a faktury se nepropisuje (v šabloně je dostupná jen jako samostatné pole `prace.poznamka`).

**Části systému a data.** Obecné formuláře, vyhledávací pole, modely `ProvedenyUkon` a `PouzityMaterial`; tabulky ProvedenyUkon, TypUkonu, PouzityMaterial, Material, Zamestnanec, NastaveniFirmy.

## Tvorba cenových nabídek

**K čemu slouží.** Vytváří cenovou nabídku pro zákazníka z prací a materiálu evidovaných u zakázky, bez ručního přepisování položek.

**Jak ji uživatel používá.** Na pracovní ploše zakázky uživatel klikne na „Vytvořit nabídku“. Otevře se formulář s předvybranou zakázkou, datem vystavení a poznámkou; pod ním se zobrazí náhled položek, které budou do nabídky převzaty, včetně součtů. Při změně zakázky se náhled načte znovu (htmx). Po potvrzení se uživateli rovnou zobrazí hotová nabídka ve výchozí šabloně, kterou může vytisknout nebo stáhnout jako PDF. Nad ní jsou tlačítka „Pokračovat do zakázky“ a „Pokračovat na fakturu“ (viz [Zakázkový list a výsledné dokumenty](#zakázkový-list-a-výsledné-dokumenty)). Položky nabídky i faktury vznikají jen ze zakázky; ručně se do vystaveného dokladu nepřidávají (v detailu dokladu tlačítko pro novou položku není a adresa nového formuláře vrátí uživatele na doklad).

**Co se děje na pozadí.** Funkce `nabidka_polozky` sestaví položky: každá provedená práce se stane položkou s množstvím 1 ks a názvem typu úkonu (interní poznámka k práci se do položky nepřidává), každý použitý materiál položkou s množstvím, jednotkou a cenou za jednotku. Chybějící sazba DPH se nahradí výchozí sazbou firmy. Pohled `nabidka_nova` pak v transakci vytvoří záznam nabídky s číslem odvozeným z čísla zakázky (metoda `cislo_ze_zakazky`; další nabídka ke stejné zakázce dostane příponu, např. `2026-048-2` nebo `DMN260002-2`, a do šablony i do názvu PDF se předá celé číslo i s příponou), zkopíruje do něj údaje zákazníka a identifikační čísla zakázky, propojí nabídku se zakázkou a uloží položky. Každá položka si při uložení spočítá cenu bez DPH a s DPH a přepočítá součty nabídky. Zakázka ve stavu „Nová“ se přepne do stavu „Čeká na schválení“.

**Části systému a data.** Pohledy `nabidka_nova` a `nabidka_nahled`, htmx, model `Nabidka` a `PolozkaNabidky`, systém šablon pro zobrazení; tabulky Nabidka, PolozkaNabidky, Zakazka, ProvedenyUkon, PouzityMaterial, Zakaznik, NastaveniFirmy, HistorieZmen.

## Tvorba faktur a evidence plateb

**K čemu slouží.** Vystavuje fakturu za provedenou opravu a eviduje její úhradu.

**Jak ji uživatel používá.** Tlačítkem „Vytvořit fakturu“ na pracovní ploše zakázky se otevře formulář s datem vystavení (dnešní datum), datem uskutečnění zdanitelného plnění (nepovinné, výchozí je datum vystavení), datem splatnosti (výchozí 14 dní) a poznámkou a s náhledem položek. Po uložení se zobrazí hotová faktura s tlačítkem „Pokračovat do zakázky“. Spolu s fakturou se automaticky založí platba ve stavu „Čeká na zaplacení“. Po úhradě uživatel v detailu faktury stiskne **✓ Zaplaceno**. Platbu, ke které faktura neexistuje (např. platbu v hotovosti), lze zapsat přímo k zakázce.

**Co se děje na pozadí.** Formulář ověří, že splatnost není dřívější než datum vystavení. Pohled `faktura_nova` v transakci vytvoří fakturu a položky stejným způsobem jako u nabídky. Číslo faktury přidělí metoda `save()` modelu podle číselné řady faktur. Ve výchozím nastavení má tvar `NNN-DD-MM/RRRR`: pořadové číslo NNN je o jedna vyšší než nejvyšší pořadové číslo faktur vystavených ve stejném roce, za ním následuje den, měsíc a rok vystavení. Spolu s fakturou se v téže transakci vytvoří platba „Čeká na zaplacení“ s částkou faktury. Variabilní symbol pro platební údaje se v dokumentu odvodí z čísla faktury vynecháním oddělovačů. Signál vytvoří v kalendáři událost „Fakturováno“. Tlačítko „Zaplaceno“ (pohled `faktura_zaplaceno`) přepne platbu na „Zaplaceno“ a doplní datum úhrady; při uložení platby se stavem „Zaplaceno“ vznikne událost „Zaplaceno“.

**Části systému a data.** Pohledy `faktura_nova` a `faktura_zaplaceno`, formulář `FakturaForm`, modely `Faktura`, `PolozkaFaktury`, `Platba`, signály; tabulky Faktura, PolozkaFaktury, Platba, KalendarUdalost, HistorieZmen.

## Zakázkový list a výsledné dokumenty

**K čemu slouží.** Umožňuje zobrazit, vytisknout a stáhnout jako PDF zakázkový list, nabídku nebo fakturu ve firemním vzhledu.

**Jak ji uživatel používá.** Tlačítko „Zakázkový list“ na pracovní ploše nebo vytvoření dokladu otevře náhled dokumentu. Nad náhledem jsou tlačítka „Stáhnout PDF“, „Vytisknout“, „Změnit šablonu“ a „Zpět“. Hned po vytvoření nabídky nebo faktury je místo „Zpět“ tlačítko „Pokračovat do zakázky“ (popisek podle stránky, odkud uživatel přišel), protože doklad už existuje a není kam se vracet. U nabídky je vedle něj tlačítko „Pokračovat na fakturu“, které otevře formulář faktury ze stejné zakázky; pokud už faktura k zakázce existuje, tlačítko ji místo toho otevře. Volba „Změnit šablonu“ zobrazí miniatury všech aktivních šablon daného typu vedle sebe; kliknutím na miniaturu se dokument zobrazí v jiné šabloně, aniž by se změnila výchozí šablona. Stažené PDF má název podle firemních zvyklostí, například `ZL_048.pdf` pro zakázkový list, `DMN_048.pdf` pro nabídku a `Fa001.pdf` pro fakturu.

**Co se děje na pozadí.** Náhled je stránka s vloženým rámem, který načítá obsah dokumentu. Pohled `dokument_obsah` vybere šablonu (zvolenou v adrese, jinak výchozí), načte objekt a zavolá metodu `data()` příslušného typu dokumentu, která sestaví všechna data dokumentu z databáze. Renderer pak z šablony a dat vytvoří PDF (Excelové šablony) nebo HTML (HTML šablony). Hotová PDF se ukládají do vyrovnávací paměti, a pokud se nezmění šablona ani data, další zobrazení je okamžité. Podrobnosti popisuje část [Šablony dokumentů](08-sablony-dokumentu.md).

**Části systému a data.** Pohledy `dokument`, `dokument_obsah`, `dokument_pdf` a `dokument_sablony`, balíček `core/sablony`, LibreOffice; tabulka SablonaDokumentu a data dokumentu, soubory šablon, `media/cache/dokumenty/`.

## Práce s Excelovými šablonami

**K čemu slouží.** Umožňuje firmě používat pro dokumenty vlastní Excelové formuláře a upravovat je bez programování.

**Jak ji uživatel používá.** V části Dokumenty → Šablony dokumentů (odkaz je i v Nastavení → Dokumenty) jsou šablony seskupeny podle typu dokumentu, každá s miniaturou. Uživatel může nahrát novou šablonu (`.xlsx`, `.xlsm`, `.xls` nebo `.html`), nastavit šablonu jako výchozí, vytvořit kopii, deaktivovat ji, zkontrolovat rozpoznaná pole, zobrazit ji s ukázkovými daty, stáhnout soubor, vrátit vestavěnou šablonu do původní podoby nebo ji upravit ve webovém editoru přetahováním polí. Stránka „Značky pro vlastní šablony“ obsahuje seznam všech polí, která lze do šablony vložit, a vzorové šablony ke stažení.

**Co se děje na pozadí.** Po nahrání souboru se šablona analyzuje, nalezené značky a rozpoznaná pole se uloží do sloupce `mapovani` a zvýší se verze šablony. Starý formát `.xls` se nejprve převede na `.xlsx`. Tato funkce je jádrem celé práce s dokumenty, a proto je jí věnována samostatná kapitola [Šablony dokumentů](08-sablony-dokumentu.md).

**Části systému a data.** Pohledy v `core/views_sablony.py`, moduly balíčku `core/sablony`, šablona `sablony/editor.html`; tabulka SablonaDokumentu, složky `media/sablony/` a `core/sablony/vzory/`.

## Generování PDF

**K čemu slouží.** PDF je formát, ve kterém se dokumenty předávají zákazníkům, archivují a tisknou.

**Jak ji uživatel používá.** PDF se vytvoří tlačítkem „Stáhnout PDF“ v náhledu dokumentu nebo tlačítkem „Stáhnout“ v prohlížeči dokumentů na pracovní ploše. U Excelových šablon se PDF zobrazuje přímo i v náhledu.

**Co se děje na pozadí.** Renderer vyplní šablonu daty, uloží výsledek do dočasné složky a funkce `na_pdf` spustí LibreOffice v režimu bez okna s parametrem `--convert-to pdf`. Výsledné PDF se uloží do vyrovnávací paměti pod klíčem vypočteným hašovací funkcí SHA-1 z identifikace a verze šablony, času změny souboru šablony, mapování a všech dat dokumentu. Jakákoli změna dat nebo šablony tak vede k novému PDF, zatímco opakované zobrazení stejného dokumentu převod nespouští. Převod jednoho dokumentu trvá přibližně jednu až tři sekundy. Pokud LibreOffice v počítači chybí, aplikace zobrazí srozumitelnou zprávu s odkazem na jeho stažení.

**Části systému a data.** `renderery.py`, `prevod.py`, LibreOffice; složka `media/cache/dokumenty/`.

## Export do formátu ISDOC

**K čemu slouží.** ISDOC je český standard elektronické faktury ve formátu XML. Zákazník, který fakturu obdrží v tomto formátu, ji může načíst přímo do svého účetního programu bez ručního přepisování údajů.

**Jak ji uživatel používá.** V náhledu faktury je vedle tlačítka „Stáhnout PDF“ tlačítko „Stáhnout ISDOC“, v detailu faktury tlačítko „ISDOC“. Kliknutím se stáhne soubor pojmenovaný stejně jako PDF, jen s příponou `.isdoc` (např. `Fa001.isdoc`), který lze poslat zákazníkovi spolu s PDF. Na zvolené šabloně export nezávisí.

**Co se děje na pozadí.** Pohled `dokument_isdoc` načte fakturu a předá ji modulu `isdoc.py`. Ten z dat typu dokumentu Faktura sestaví dokument XML podle formátu ISDOC 6.0.2: rozdělí adresy a číslo účtu na části, které formát vyžaduje, vytvoří řádky faktury, rekapitulaci DPH podle sazeb, součty a platební údaje. Dokument se ověří proti oficiálnímu schématu XSD a teprve potom se odešle ke stažení. Podrobný popis převodu je v části [Export do formátu ISDOC](08-sablony-dokumentu.md#export-do-formátu-isdoc).

**Části systému a data.** `core/sablony/isdoc.py`, `core/sablony/schemata/isdoc-invoice-6.0.2.xsd`, pohled `dokument_isdoc`, adresa `/dokument/faktura/<id>/isdoc/`; tabulky faktur, položek faktur a nastavení firmy.

## Evidence přijatých faktur

**K čemu slouží.** Eviduje faktury, které firmě posílají dodavatelé (například za náhradní díly nebo nářadí), a hlídá, zda a kdy byly zaplaceny. Firma tak na jednom místě vidí své závazky a v kalendáři má přehled o tom, kdy která faktura přišla, kdy je splatná a kdy byla uhrazena.

**Jak ji uživatel používá.** V části Dokumenty uživatel klikne na tlačítko „⬆ Přijatá faktura z ISDOC“ a nahraje soubor, který mu dodavatel poslal (`.isdoc` nebo archiv `.isdocx`). Volitelně může fakturu přiřadit k zakázce, například když jde o díl pro konkrétní opravu. Aplikace fakturu uloží a zobrazí její detail ke kontrole. Fakturu, která přišla jen jako PDF nebo na papíře, lze zadat tlačítkem „+ Přijatá faktura ručně“. Po úhradě uživatel v detailu faktury stiskne tlačítko „Zaplaceno“. V seznamu dokumentů jsou nezaplacené faktury a faktury po splatnosti označeny barevným štítkem.

**Co se děje na pozadí.** Funkce `nacti` v modulu `isdoc.py` přečte ze souboru údaje faktury a dodavatele (podrobně v části [Import přijatých faktur](08-sablony-dokumentu.md#import-přijatých-faktur-ve-formátu-isdoc)). Pohled `prijata_faktura_import` vyhledá dodavatele podle IČO, případně podle názvu; pokud dodavatel v evidenci není, založí ho, a pokud je, doplní mu jen chybějící údaje. Před uložením zkontroluje, zda stejná faktura od stejného dodavatele již v evidenci není, a upozorní uživatele, pokud faktura není vystavena na IČO jeho firmy. Původní soubor se uloží ke faktuře do složky `media/prijate_faktury/`. Uložení faktury vyvolá signál, který v kalendáři vytvoří nebo aktualizuje události doručení, splatnosti a zaplacení. Událost splatnosti nese v názvu stav úhrady a v kalendáři je červená, dokud faktura není zaplacena, potom zelená.

**Části systému a data.** Pohledy `prijata_faktura_import`, `prijata_faktura_rucne` a `prijata_faktura_zaplaceno`, modul `core/sablony/isdoc.py`, signál v `models.py`; tabulky PrijataFaktura, Dodavatel, KalendarUdalost, HistorieZmen; složka `media/prijate_faktury/`.

## Kalendář

**K čemu slouží.** Poskytuje časový přehled o přijatých a vydaných zakázkách, vystavených fakturách, platbách, přijatých fakturách od dodavatelů a jejich splatnosti a o ručně zadaných termínech.

**Jak ji uživatel používá.** Kalendář lze zobrazit po měsících, týdnech nebo dnech, přecházet šipkami, tlačítkem „Dnes“ nebo výběrem měsíce, roku a konkrétního data. Události lze filtrovat podle typu a podle zaměstnance a jsou barevně odlišeny podle typu. V měsíčním zobrazení se u každého dne ukážou nejvýše tři události (dlouhé názvy se zkrátí na jeden řádek) a pod nimi odkaz „+N další“ (resp. „dalších“). Kliknutím na den nebo na tento odkaz se otevře okno se všemi událostmi dne a s tlačítky „+ Událost“ a „Denní pohled“. Vlastní událost (např. termín vyzvednutí nebo servisní výjezd) lze přidat tlačítkem „+ Událost“, nebo rychleji tlačítkem „+“ přímo u dne: otevře se okno se základními poli (název, předvyplněné datum „Od“, nepovinné „Do“, barva, popis) a ostatní údaje (typ, zakázka, zaměstnanci) jsou schované v rozšířených možnostech. Ručně zadaná událost má typ „Vlastní událost“. Vyplněné „Do“ udělá z události vícedenní, např. dovolenou zaměstnance (12. 12. – 18. 12.) nebo naplánovanou práci na zakázce; v kalendáři se ukáže jako barevný pruh přes všechny dny rozsahu a zakázka, ke které patří, ji má v Přehledu na řádku „V kalendáři“. Zakázka ani zaměstnanci nejsou povinní a kdo událost zapsal, se uloží sám. Vlastní události mají jednu z osmi barev (výběr koleček ve formuláři), nebo volbu „Náhodně“, kdy se barva vybere jednou při uložení a pak se nemění.

**Co se děje na pozadí.** Většina událostí vzniká automaticky signály modelů (přijetí zakázky, vystavení faktury, zaplacení, doručení, splatnost a zaplacení přijaté faktury) nebo při vydání zařízení. Pohled `kalendar` vypočítá rozsah zobrazených dní (u měsíce včetně dní sousedních měsíců do celých týdnů pomocí modulu `calendar`), načte události, které do tohoto rozsahu aspoň zčásti zasahují (funkce `udalosti_v_obdobi`, i vícedenní, které začaly dřív), a seskupí je podle dne v místním čase; vícedenní událost se přidá do každého dne rozsahu a v buňce dne je nahoře, aby pruh navazoval. Databáze hlídá, že konec není dřív než začátek (omezení `kalendar_do_po_od`) a že barva je jedna z povolených (`kalendar_barva_platna`). Náhodnou barvu přidělí metoda `save()` modelu.

**Části systému a data.** Pohled `kalendar`, šablona `kalendar.html`, signály v `models.py`; tabulky KalendarUdalost, Zamestnanec, Zakazka, Faktura, Platba, PrijataFaktura.

## Pracovní plocha a práce se soubory

**K čemu slouží.** Pracovní plocha je místo, kde administrativní pracovník tráví většinu času. Úvodní obrazovka slouží k rychlému nalezení zakázky, detail zakázky ke zpracování všeho, co se zakázky týká, na jedné obrazovce.

**Jak ji uživatel používá.** Úvodní pracovní plocha nabízí vyhledávání zakázek (podle čísla, zákazníka, popisu závady, sériového čísla nebo typu zařízení), seznam naposledy otevřených zakázek, seznam otevřených zakázek a dnešní události z kalendáře. Detail zakázky má v jedné řadě záložky Přehled, Práce, Materiál, Fotografie, Přílohy, Dokumenty, Kontakty, Zařízení, Zaměstnanci a Historie změn. Vpravo nahoře zůstávají jen dokumentové akce (Zakázkový list, Vytvořit nabídku, Vytvořit fakturu, Přijatá objednávka), ostatní tlačítka jsou v záložkách, kterých se týkají: „Upravit zakázku“ v Přehledu, „Přidat práci“, „Přidat materiál“, „Přidat fotografie“ a „Přidat přílohu“ v příslušných záložkách. Plnou barvou je zvýrazněn doporučený další krok podle stavu zakázky; je-li jím přidání práce, otevře se rovnou záložka Práce. Záložka Zaměstnanci ukazuje všechny, kdo se zakázkou něco dělali, a u každého co: kdo zakázku převzal, kdo zapsal práci, kdo je u události v kalendáři, kdo nahrál fotografii nebo přílohu a kdo vypracoval nabídku nebo vystavil fakturu. Fotografie, přílohy i vytvořené dokumenty se otevírají tlačítkem „Zobrazit“ (u fotek kliknutím na náhled) v okně prohlížeče přes téměř celou obrazovku. V hlavičce okna je jen název souboru, „Stáhnout“, „Tisk“ a „Zavřít“. Obrázek se přibližuje kolečkem myši, posouvá tažením a dvojklikem se vrátí na celou velikost; mezi soubory lze přecházet šipkami na klávesnici. Volba „Porovnat s…“ v okně, nebo zaškrtnutí dvou souborů v seznamu a tlačítko „Porovnat vybrané“, ukáže dva soubory velké vedle sebe (např. fotografii a zakázkový list).

**Co se děje na pozadí.** Pohled `plocha` sestaví seznam všech zobrazitelných položek zakázky: fotografie, přílohy, zakázkový list, nabídky, faktury a objednávky. U každé položky určí druh zobrazení (obrázek, PDF, HTML dokument, ostatní soubor) a adresu pro zobrazení a stažení; u dokumentů je adresou zobrazení obsah ve výchozí šabloně a adresou stažení PDF. Seznam se předá do stránky jako JSON a prohlížeč dokumentů (`_prohlizec.html`, objekt `BMV`) s ním pracuje v JavaScriptu. Pohled zároveň uloží zakázku do seznamu naposledy otevřených zakázek v relaci uživatele (nejvýše osm), spočítá souhrny prací a materiálu a funkcí `zapojeni_zamestnanci` sestaví seznam zaměstnanců zapojených do zakázky.

**Části systému a data.** Pohledy `plocha_home` a `plocha`, šablony `plocha_home.html` a `plocha.html`, relace Django; všechny tabulky navázané na zakázku a soubory ve složce `media`.

## Vyhledávání a výběr záznamů

**K čemu slouží.** Zrychluje zadávání údajů a zabraňuje vzniku duplicitních záznamů.

**Jak ji uživatel používá.** Místo rozbalovacích seznamů obsahují formuláře u zákazníka, zařízení, kontaktní osoby a materiálu vyhledávací pole. Uživatel začne psát a po krátké prodlevě se zobrazí až 12 odpovídajících záznamů s doplňujícími údaji (u zařízení sériové číslo, zákazník a počet zakázek, u materiálu jednotka a cena). Poslední položkou je vždy „+ Vytvořit nového“.

**Co se děje na pozadí.** Vyhledávací pohled `lookup` rozdělí zadaný text na slova a pro každé slovo hledá shodu v několika sloupcích (např. jméno, firma, telefon, e-mail, IČO), vrací pouze aktivní záznamy a u závislých polí filtruje podle vybraného zákazníka. Formulář nového záznamu v dialogu kontroluje duplicity (stejné IČO, stejné sériové číslo u zákazníka, stejný název materiálu). Kromě toho mají všechny seznamy fulltextové vyhledávání ve všech textových sloupcích tabulky.

**Části systému a data.** Třída `LookupWidget`, pohledy `lookup` a `lookup_new`, skript v `base.html`; tabulky Zakaznik, Zarizeni, KontaktniOsoba, Material.

## Správa záznamů, nastavení a databáze

**K čemu slouží.** Umožňuje spravovat číselníky a nastavení, které ovlivňují chování aplikace, a v případě potřeby přímo upravit libovolný záznam databáze.

**Jak ji uživatel používá.** Sekce Nastavení je rozdělena do skupin: Firma (údaje o firmě a logo), DPH (sazby), Uživatelé a oprávnění (zaměstnanci, role, oprávnění; přihlašovací účet zaměstnance se zakládá přímo v jeho kartě a chybějící roli lze založit tlačítkem „+ Nová role“ v okně bez opuštění formuláře; založit roli smí jen uživatel s oprávněním Nastavení a role se stejným názvem se nezaloží), Dokumenty (číslování dokladů a šablony), Katalogy (stavy zakázek, typy úkonů, materiály, dodavatelé) a Systém (historie změn, zálohování a administrace Django). Nastavení vidí jen uživatel s oprávněním Nastavení (přes roli, nebo účet s příznakem *Staff* či *Superuser*); ostatním se položka v menu nezobrazí a přímý odkaz je vrátí na plochu. Co smí ostatní uživatelé, určují role přiřazené v kartě zaměstnance (Nastavení → Role a Oprávnění). Každá tabulka má seznam s vyhledáváním, detail se všemi údaji a souvisejícími záznamy, formulář pro úpravu a mazání. Nevratné nebo důležité akce (smazání, deaktivace, označení zaplacení apod.) se potvrzují v okně ve vzhledu aplikace (světlém i tmavém) se srozumitelnou otázkou a pojmenovaným tlačítkem, ne systémovým dialogem prohlížeče.

**Co se děje na pozadí.** Obecné pohledy pracují s libovolným modelem podle jeho názvu v adrese. Detail automaticky zobrazí všechna pole modelu i související záznamy z ostatních tabulek (pomocí metadat modelu `_meta`). Formulář se vytvoří z definice modelu a u polí s datem použije nativní výběr data prohlížeče. Při uložení se do historie zapíše každé změněné pole s původní a novou hodnotou. Mazání záznamu se sloupcem `aktivni` provede deaktivaci, u ostatních záznamů skutečné smazání, které databáze odmítne, pokud na záznam odkazují jiné záznamy. Uživatelé s příznakem `is_staff` mají navíc přístup do administračního rozhraní Django. Potvrzovací okno zajišťují funkce `bmPotvrdit` a `bmZprava` v `base.html` (prvek `<dialog>`); tlačítka, formuláře a odkazy se k němu připojí atributem `data-potvrdit`.

**Části systému a data.** Pohledy `lst`, `detail`, `edit`, `delete`, `nastaveni`, šablony `list.html`, `detail.html`, `form_sekce.html`, `delete.html`; všechny tabulky.

## Role a oprávnění

**K čemu slouží.** Určují, co smí který zaměstnanec v aplikaci dělat, například aby technik zapisoval práci, ale nevystavoval faktury.

**Jak je uživatel používá.** Administrátor v kartě zaměstnance zaškrtne jeho role (Nastavení → Uživatelé a oprávnění → Zaměstnanci). Role je svazek oprávnění, která se zaškrtávají v Nastavení → Role. Aplikace má osm oprávnění (základní přístup, ruční změna stavu zakázky, úprava zákazníků a zařízení, úprava kalendáře, nabídky a objednávky, faktury a platby, mazání a deaktivace, nastavení) a čtyři výchozí role: Zaměstnanec (jen základní přístup, dostane ji každý nový zaměstnanec), Technik, Administrativa a Administrátor (smí všechno). Tlačítka a položky menu, na které uživatel nemá oprávnění, se mu nezobrazí. Účet bez role nebo bez karty zaměstnance uvidí jen hlášku, že nemá přístup. Přehled oprávnění je v [README](../README.md#oprávnění).

**Co se děje na pozadí.** Modul `core/prava.py` na jednom místě (funkce `potrebna_prava`) určuje, které oprávnění potřebuje která stránka. Používá ho middleware `PravaMiddleware`, který oprávnění kontroluje na serveru u každého požadavku (i při ručním zadání adresy), a filtr šablon `smi`, který skryje tlačítka. Všechno smí účet s příznakem *Staff* nebo *Superuser* a zaměstnanec s rolí označenou jako administrátorská. Oprávnění a výchozí role vytvoří migrace `0018_opravneni_a_vychozi_role`.

**Části systému a data.** `core/prava.py`, šablona `bez_pristupu.html`; tabulky Role, Opravneni, Zamestnanec a vazební tabulky `core_role_opravneni` a `core_zamestnanec_role`.

**Odchod zaměstnance z firmy.** Zaměstnanec se z databáze nemaže, ale vyřadí tlačítkem „Deaktivovat“ v jeho kartě (nebo odškrtnutím „Aktivní“ ve formuláři). Tím se mu zároveň zruší přihlašovací účet: účet se vypne (`is_active`), heslo se zneplatní (`set_unusable_password`) a zápis „účet … zrušen“ se uloží do historie změn. Pokud je zaměstnanec zrovna přihlášený, při dalším kliknutí ho aplikace odhlásí. Účet se nemaže, protože na něj odkazují sloupce „vytvořil“, „vystavil“ nebo „nahrál“ u zakázek a dokladů (s ochranou `PROTECT`); zaměstnanec proto zůstane uveden u všech zakázek, prací, událostí a v historii, jen se už nenabízí u nových záznamů. Sám sebe vyřadit nelze a hlavního administrátora smí vyřadit jen hlavní administrátor. Kdyby se zaměstnanec vrátil, účet se v jeho kartě znovu zapne, ale jen s novým heslem. Metoda `Zamestnanec.zrus_ucet()` v `core/models.py`, pohled `delete` a formulář `ZamestnanecForm` v `core/views.py`.

## Seznamy, filtry a zobrazení kanban

**K čemu slouží.** Seznamy zakázek, zákazníků a dokumentů mají stejné rozložení, takže se v nich uživatel orientuje stejně.

**Jak je uživatel používá.** Seznam zakázek, seznam zařízení a kalendář mají tlačítko „Filtrovat“, které otevře okno se zaškrtávacími volbami (u zakázek a zařízení stavy s počty, u zakázek také řazení podle data přijetí nebo vydání Vzestupně / Sestupně). Tlačítko ukazuje počet zvolených filtrů a vedle něj jsou štítky aktivních filtrů, které lze jedním kliknutím odebrat. Přehled dokumentů má nad tabulkou řádek typů dokumentů s počty, mezi kterými se přepíná jako mezi záložkami; „Zrušit filtr“ se tam ukáže jen u vyhledávání. Zakázky a zákazníky lze přepnout mezi tabulkou a zobrazením *kanban* (inspirace systémem Odoo): u zakázek tvoří sloupce stavy a zakázky jsou kartičky, uzavřené stavy (Vydáno, Zrušeno) jsou sbalené jen na počet. Aplikace si zvolené zobrazení pamatuje zvlášť pro každý seznam. Přehled dokumentů ukazuje součty a barevné štítky (nezaplaceno, po splatnosti).

**Co se děje na pozadí.** Volba zobrazení se ukládá do relace uživatele. Kanban zakázek se nestránkuje (nejvýše 300 karet), při větším počtu stačí seznam zúžit vyhledáním nebo stavem. Řadit lze jen podle povolených sloupců, aby parametr v adrese nešlo zneužít.

**Části systému a data.** Pohled `lst` a funkce `_pohled`, `_chips` v `core/views.py`, šablony `list.html`, `_pohled.html`, `_stavy.html`.

## Přijaté objednávky

**K čemu slouží.** Zaznamená objednávku, kterou firmě poslal zákazník (aplikace objednávky sama nevystavuje). Číslo objednávky se pak tiskne na fakturu.

**Jak ji uživatel používá.** Tlačítkem „+ Přijatá objednávka“ v Dokumentech nebo na pracovní ploše zakázky se otevře formulář: zákazník, zakázka, číslo objednávky, datum vystavení, středisko, předmět a text objednávky a nepovinně soubor (PDF nebo sken).

**Co se děje na pozadí.** Formulář nabízí jen zakázky vybraného zákazníka a ověří, že zakázka patří stejnému zákazníkovi. Nahraný soubor se uloží jako příloha zakázky a objednávka na něj odkazuje.

**Části systému a data.** Pohled `objednavka_nova`, šablona `objednavka_nova.html`; tabulky Objednavka, Priloha, Zakazka.

## Číslování dokladů

**K čemu slouží.** Firma si sama určí, jak vypadají čísla zakázkových listů, nabídek a faktur, například `ZL260001`, `NAB260001` nebo `Fa0001`.

**Jak ho uživatel používá.** V Nastavení → Dokumenty → Číslování dokladů napíše administrátor ukázkové číslo tak, jak ho chce mít. Aplikace v něm pozná rok, měsíc, den a pořadové číslo a ukáže náhled dalších čísel. U každé řady lze zvolit, zda se pořadí nuluje každý rok, každý měsíc, nebo nikdy, a od jakého čísla se má pokračovat (např. při přechodu z jiného programu). Nabídka nemá vlastní pořadí, přebírá pořadové číslo zakázky, ze které vznikla; další nabídka ke stejné zakázce dostane příponu `-2`, `-3` atd. Vystavené doklady si svá čísla ponechají.

**Co se děje na pozadí.** Vzor se uloží do tabulky CiselnaRada jako formát se značkami `{YYYY}`, `{YY}`, `{MM}`, `{DD}` a `{N4}` (pořadové číslo na čtyři číslice), např. vzor `DMN260001` = formát `DMN{YY}{N4}`. Modul `core/cislovani.py` z formátu vyrobí číslo pro dané datum a pořadí, zjistí nejvyšší použité pořadí v období (regulárním výrazem sestaveným z formátu) a přeskočí čísla, která už existují. Funkce `rozloz` naopak z hotového čísla podle formátu zjistí rok a pořadové číslo; zakázkový list tak do políček „rok“ a „poř. číslo“ dostane správné části i u čísla jako `ZL260001` (rok 2026, pořadí 0001). Dokud administrátor řadu nezmění, platí výchozí tvary `2026-001` (zakázka, nabídka) a `001-04-11/2026` (faktura).

**Části systému a data.** Pohled `nastaveni_cislovani`, modul `core/cislovani.py`, metody `save()` modelů Zakazka, Nabidka a Faktura; tabulka CiselnaRada.

## Průvodce prvním spuštěním

**K čemu slouží.** Po instalaci je databáze prázdná. Průvodce zajistí, že první uživatel založí účet administrátora a firmu dřív, než začne s aplikací pracovat.

**Jak ho uživatel používá.** Při prvním otevření aplikace se zobrazí krok 1 (uživatelské jméno a heslo administrátora) a po něm krok 2 (údaje o firmě, povinný je jen název). Potom se otevře pracovní plocha. Průvodce administrátorovi založí i kartu zaměstnance s rolí Administrátor, aby se objevoval v zakázkách.

**Co se děje na pozadí.** Middleware `PrvniSpusteniMiddleware` přesměrovává všechny stránky na průvodce, dokud v databázi chybí účet nebo firma. U firmy se uloží, kdo a kdy ji založil. Po dokončení si middleware výsledek zapamatuje a do databáze už nesahá.

**Části systému a data.** Modul `core/pruvodce.py`, šablona `pruvodce.html`; tabulky auth_user, NastaveniFirmy, Zamestnanec, Role.

## První nastavení aplikace

**K čemu slouží.** Průvodce založí jen účet a název firmy. Seznam „První nastavení aplikace“ ukazuje administrátorovi, co ještě musí nastavit, aby aplikace ve firmě fungovala.

**Jak ho uživatel používá.** V Nastavení → První nastavení aplikace jsou povinné kroky (údaje o firmě, role, zaměstnanci, typy úkonů) a volitelné kroky (číslování dokladů, šablony, stavy zakázek, materiály, zálohování), každý s odkazem. Dokud povinné kroky nejsou hotové, ukazuje se administrátorovi na pracovní ploše upozornění, které lze skrýt. Podrobně: [První nastavení po instalaci](10-prvni-nastaveni.md).

**Co se děje na pozadí.** Modul `core/prvni_nastaveni.py` u každého kroku pozná podle dat, zda je hotový. Skrytí upozornění se ukládá do sloupce `prvni_nastaveni_skryto` tabulky NastaveniFirmy.

## Navigace Zpět a Zrušit

**K čemu slouží.** Tlačítka Zpět a Zrušit vracejí uživatele na stránku, ze které opravdu přišel, a ne pevně na jednu stránku.

**Co se děje na pozadí.** Middleware `StopaMiddleware` (`core/navigace.py`) si v relaci pamatuje posledních 20 zobrazených stránek (formuláře a pomocné odpovědi se nezapisují). Podle hlavičky Referer pozná i návrat tlačítkem Zpět v prohlížeči.

## Tmavý režim

**K čemu slouží.** Aplikaci lze zobrazit ve světlých nebo tmavých barvách. Tmavý režim šetří oči při práci večer nebo v tmavší dílně.

**Jak ho uživatel používá.** Kulaté tlačítko vlevo od jména uživatele v horní liště přepíná mezi třemi volbami: podle systému (výchozí, ikona půlkruhu), světlý (slunce) a tmavý (měsíc). Při volbě podle systému se aplikace řídí nastavením Windows nebo telefonu a přepne se sama, když se změní. Najetím myší na tlačítko se zobrazí, která volba platí a na jakou se kliknutím přepne.

**Co se děje na pozadí.** Volba se ukládá v prohlížeči (`localStorage`, klíč `bm-motiv`), takže každý počítač a prohlížeč si pamatuje svou. Do databáze se nic neukládá. Krátký skript v hlavičce stránky nastaví atribut `data-bs-theme` dřív, než se stránka vykreslí, aby neblikla světlou barvou. Barvy přebírá Bootstrap, vlastní prvky aplikace používají jeho barevné proměnné. Náhledy dokumentů a list v editoru šablon zůstávají bílé, protože ukazují, jak bude dokument vypadat na papíře.

**Části systému a data.** Šablona `core/templates/core/_motiv.html` (skript a barvy), kterou vkládají `base.html`, přihlašovací stránka a průvodce prvním spuštěním.

## Zálohování

Administrátor najde postup v Nastavení → Systém → Zálohování. Ve Windows stačí dvojklik na `zaloha.bat`, který uloží databázi, nahrané soubory a nastavení (`.env`) do složky `zalohy\RRRR-MM-DD_HHMM`. Na serverovém PC nechá posledních 7 záloh. Když je v `.env` vyplněná cesta `ZALOHA_KOPIE` (jiný disk nebo sdílená složka jiného PC), zkopíruje tam poslední zálohu a drží tam vždy poslední dvě, aby se data dala obnovit i po poruše disku serverového PC. Ruční zálohu a obnovu popisuje [návod k instalaci](../INSTALACE.md).

## Historie změn

**K čemu slouží.** Umožňuje zpětně zjistit, kdo, kdy a jak změnil údaje, což je důležité při řešení reklamací a nejasností.

**Jak ji uživatel používá.** Historie se zobrazuje na záložce Historie změn v detailu zakázky, zákazníka a zařízení, v detailu ostatních záznamů a jako samostatný seznam v nastavení.

Hodnoty jsou čitelné: pole se ukazuje českým názvem jako ve formuláři, vybraný záznam (např. zaměstnanec u zakázky) jménem, datum česky a logická hodnota jako ano/ne, například „Zaměstnanci: — → Petr Svoboda“.

**Co se děje na pozadí.** Funkce `log` v `core/views.py` se volá při každém vytvoření, úpravě, změně stavu, vydání, deaktivaci a smazání záznamu a ukládá uživatele, čas, typ a id objektu, akci, změněné pole a hodnoty před a po změně. Převod hodnot na čitelný text zajišťuje modul `core/historie.py` (při zápisu i při zobrazení, takže stejně se zobrazí i starší záznamy). Tabulka historie je jen pro čtení, obecné pohledy pro ni nenabízejí úpravu ani mazání.

**Části systému a data.** Funkce `log`, modul `core/historie.py`, filtry šablon `zmena` a `pole_nazev`; tabulka HistorieZmen.
