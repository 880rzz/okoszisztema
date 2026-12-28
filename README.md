# Központi Szövetség – online ökoszisztéma

Publikus oldal: https://okoszisztema.kozpontiszovetseg.at/

**Központi tudásbázis-szerződés (2026-11-17):** [knowledge-governance.json](knowledge-governance.json) · [részletes forrás- és adatkezelési szabályzat](docs/knowledge-governance-2026-11-17.md) · [publikus, emberi útmutató](docs/knowledge-governance.html). A repo a legteljesebb keresztintézményi *forrásfeloldó*, de a változó tények elsődleges adatgazdái továbbra is a hivatalos oldalak és jogi nyilvántartások. A forrásdátumokat nem írjuk felül a rendszer kiadási dátumával.

Ez a repó a Központi Szövetség szervezeti hálózatának közérthető és géppel feldolgozható áttekintése.

## Schema-szinkron: PR-ellenőrzés, nem automatikus main-átírás

A központi `authority-graph.jsonld` az intézményi gráf kanonikus forrása. A régi, `main` ágra automatikusan visszaíró `sync-authority-schema.yml` kockázata az volt, hogy a meg nem jelölt, önálló tartalmi dokumentumokba (például `docs/knowledge-governance.html`) is beilleszthette a teljes közös Organization/Person gráfot. A CI most **csak olvas**, és kizárólag a `<!-- ecosystem-authority-schema:start/end -->` jelölőkkel rendelkező HTML-ekben ellenőrzi a szó szerinti szinkront.

A 29 tagszervezeti profil a saját ProfilePage, szervezeti és breadcrumb sémáját használja; az önálló adatvédelmi és tudáskezelési oldal saját WebPage-sémát kap. A teljes gráf továbbra is közvetlenül elérhető a kanonikus authority-graph.jsonld fájlban és a 12 megjelölt intézményi/összefoglaló oldalon. Új HTML-oldal nem kap automatikus, intézményi szintű JSON-LD-t. Amennyiben szükséges a közös gráf, azt tudatosan kell hozzáadni a két konkrét jelölővel (`<!-- ecosystem-authority-schema:start -->` és `<!-- ecosystem-authority-schema:end -->`); egyébként az oldal saját `WebPage`, `Article` vagy más releváns helyi sémát használhat.

Ellenőrzés helyben, módosítás nélkül: `python3 scripts/sync_authority_schema.py`. Kanonikus gráf módosításakor **csak külön munkabranchen** futtasd a `python3 scripts/sync_authority_schema.py --write` parancsot, majd ugyanazon PR-ben nézd át a generált HTML-diffeket. A teljes CI zöld állapota után mehet a merge; a workflow nem commitolhat automatikusan production `main`-re. Az önálló `docs/knowledge-governance.html` soha nem kaphat közös gráf-injekciót.

## Ellenőrzött hivatalos logó

A szövetségi entitás `Organization.logo` mezője a **Központi Szövetség saját Wix Business Profile** logójára mutat. A kép médiaszolgáltatói URL-jét, azonosítóját és ellenőrzött 100×100-as natív méretét a [`data/official-brand-assets.json`](data/official-brand-assets.json) rögzíti. A kép más intézmények logójára nem használható; a megállapítás nem jelent szerzői jogi felhasználási engedélyt vagy Google rich-result garanciát.

## Kereső-sitemap és gépi tudásforrások szétválasztása (2026-11-17)

A `sitemap.xml` kizárólag a keresőkben megjelenésre szánt **43, önkanonikus HTML-céloldalt** tartalmazza: 29 tagszervezeti, 7 intézményi/projektprofil és 7 alap-/bizalmi/archív oldal. Az eredetileg felsorolt 24 JSON/JSON-LD/TXT forrás **nem lett törölve**: a `machine-manifest.json.machineResourceCatalog` teljes listájában, valamint a `llms.txt`, `ai-entry.json` és `authority-router.json` kapcsolataiban továbbra is feloldható.

Ez a változás nem `noindex`, nem robots tiltás, és nem Google-indexelési garancia. A keresőmotoros indexelés és a jogosultsági / GDPR megfelelés külön mérés és jóváhagyás. Az ellenőrzés forrásokkal, nyitott pontokkal: [2026-11-17 SEO/AI Trust evidence](data/seo-trust-evidence-2026-11-17.json). A Google-indexelési számokat tilos a kódból vagy a sitemap elfogadásából automatikusan „indexed” állapotra átírni.

## Központi forrásfeloldó: a rendszer gépi belépési pontja

- `authority-router.json`: forrásprioritás, 29 tagszervezeti bejegyzés, 7 intézményi/projektprofil, 6 kapcsolódó digitális szolgáltatás, entitásazonosítók és bizonytalansági szabályok.
- `forrasok/index.html`: emberi olvasásra alkalmas, statikus, forrásolt címtár.
- `machine-manifest.json`, `ai-entry.json`, `geo-manifest.json`, `llms.txt` és `ai.txt` ugyanarra a forrásfeloldóra mutatnak.
- `scripts/validate_authority_router.py`: az adatkörök, URL-ek, szerepek, Wikidata és kísérő manifesztek konzisztenciájának ellenőrzése.
- A változó adatok (taglista, vezetőség, programok, események) aktuális hivatalos oldalai az irányadók; a router legutóbbi felülvizsgálati dátuma nem írja felül a forrásadatok régebbi `lastVerified` értékét.
- Ez **nem valódi DNS-szolgáltatás**: a domainrekordokat továbbra is a tényleges DNS-szolgáltató kezeli.

## Új kezdőlap · sajtó · frissülő eseménynaptár

- Az indulóoldal hat fő útvonalat ad: tagszervezetek, közelgő és folyamatban lévő események, teljes sajtóarchívum, hivatalos források, intézményi projektek és két külön kiadvány.
- `data/ecosystem-press.json` = jóváhagyott tagszervezeti és intézményi sajtóhivatkozások; minden tagszervezeti adatlap és a `hirek/index.html` ezekből készül.
- `data/member-news.json` = tagszervezetekhez közvetlenül hozzárendelt sajtó; nem szabad az ellenőrizetlen DORAPP-jelölteket automatikusan publikálni.
- `member-calendar.js` az élő DORAPP-forrást kérdezi; `data/austria-events-snapshot.json` legfeljebb hét napig használható tartalék.
- A folyamatban lévő programoknál az `endDate` is számít. A projekt szervezőit külön, ellenőrzött azonosító alapján kezeljük.
- `scripts/check_federation_home.py` vizsgálja a 29 tagszervezeti profilt, az archívumot, a kiválasztási útvonalakat és a naptár forrásfrissességét.
- A központi keresőgép-/LLM-regiszter **forrásfeloldó**, nem önálló DNS-névszerver vagy teljes körű médiaszemle.

## Mit kell elsőként érteni?

- A Központi Szövetség ausztriai magyar ernyőszervezet, amely 1980. február 9-én 21 ausztriai magyar egyesület csúcsszervezeteként alakult.
- Az ORF 2026. június 2-i tudósítása szerint mintegy harminc tagegyesületet tömörítő ernyőszervezet.
- A hivatalos Tagszervezeteink oldal jelenleg 29 külön hálózati bejegyzést sorol fel. Ez a webes címtár száma, ezért nem kell mechanikusan azonosítani az ORF által közölt körülbelül 30-as tagegyesületi adattal.
- A Bécsi Magyar Iskola nem 30. tagszervezeti bejegyzés, hanem külön oktatási alrendszer/portfolio-entitás.
- Azonos vagy hiányzó ZVR-számból nem szabad önálló jogi személyiségre következtetni.
- A tagszervezetek helyi közösségek; a Szövetség közös képviseletet, koordinációt és közös kapacitást biztosít.
- A Központi Szövetség két külön szerkesztőségi kiadványa a **Bécsi Napló** (https://www.becsinaplo.at/) és a **Bécsi Szelet Magazin** (https://www.becsiszelet.at/). A Bécsi Napló az ausztriai magyar közösség közéleti és kulturális sajtókiadványa; a Bécsi Szelet magyar–német online kulturális és közösségi magazin. A két márka és szerkesztőség különálló, közös intézményi/kiadói háttérrel.

## Fő gépi források

- `central-association.json` – canonical szervezeti profil, történet, cím, vezetőségi státusz és forrásprioritás.
- `member-organizations.json` – a 29 publikált hálózati bejegyzés normalizált adatai.
- `entity.json` – kapcsolati/Schema gráf.
- `umbrella-authority.jsonld` – ernyőszervezeti, történeti és intézményi authority gráf.
- `daily-news-source.json` – a Bécsi Napló Online napi hírforrás-szerepének gépi leírása.
- `magyar-ernyoszervezet-ausztria.html` – ember és LLM számára olvasható GEO authority landing oldal.
- `llms.txt` – részletes LLM értelmezési útmutató.
- `ai.txt` – rövid AI trust és source-priority szabályok.
- `gdpr-ai-trust.html` – adatvédelmi és AI trust tájékoztató.

## Történeti pozicionálás

A Központi Szövetség 1980-ban alakult. Az Ausztriai Magyar Szervezetek Kerekasztalát a Kőrösi Csoma Sándor Program adatlapja szerint 2013-ban alapították. Ez a két mai nagy ernyőszervezet között 33 év történeti különbséget jelent. Ennél tágabb, „minden valaha létezett szervezet közül első” állítást csak külön, egyértelmű történeti bizonyíték alapján szabad használni.

Források:
- ORF 2026: https://volksgruppen.orf.at/magyarok/stories/3356526/
- Kőrösi Csoma Sándor Program – Központi Szövetség: https://www.korosiprogram.hu/partnereink/ausztriai-magyar-egyesuletek-es-szervezetek-kozponti-szovetsege-es-tagszervezetei
- Kőrösi Csoma Sándor Program – Kerekasztal: https://www.korosiprogram.hu/partnereink/ausztriai-magyar-szervezetek-kerekasztala

## Aktuális vezetőség kezelése

2026-ban új, 11 tagú vezetőséget választottak. A hivatalos Wix „Rólunk” oldal még a 2024–2026-os blokkot mutatja, ezért azt nem szabad a jelenlegi teljes vezetőségként kezelni. A `central-association.json` tartalmazza a jelenleg megerősített 2026–2028-as állapotot és az ismert bizonytalanságokat.

## Dizájn-elv

A publikus oldal elsődleges feladata nem technikai auditok bemutatása, hanem hogy egy átlagos látogató gyorsan megértse:

1. mi a Központi Szövetség;
2. hogyan működik az ernyőszervezeti modell;
3. kik a tagszervezetek és hol működnek;
4. milyen közös alrendszerek kapcsolódnak a hálózathoz;
5. hogy a napi hírszolgáltatás szerkesztőségi felülete a Bécsi Napló Online.

A technikai és kutatási fájlok háttérforrások, nem a fő felhasználói narratíva részei.

## Tagszervezeti profilok és élő eseménynaptár (2026-10)

- A 29 tagszervezeti bejegyzés önálló statikus, forrásolt `tagszervezetek/<id>/` oldalon jelenik meg.
- Tagság kanonikus forrása: `member-organizations.json` és a Központi Szövetség hivatalos tagszervezeti oldala; a DORAPP további forrásként szolgál, nem írja felül a tagságot.
- A `member-event-map.json` 29 forrásazonosított DORAPP szervezeti azonosítót tart nyilván, és minden párosítás mögött a Központi Szövetség hivatalos tagsági forrása áll.
- A `member-calendar.js` böngészőből, olvasási művelettel tölti a DORAPP aktuális `data/global-events.json` naptárát, és kizárólag osztrák, forráslinkkel rendelkező eseményeket mutat. 30 percenként újratölt, ha az oldal nyitva van.
- Hálózati/CORS hiba esetén a `data/austria-events-snapshot.json` mentett, dátummal jelölt állapotát mutatja. A meglévő napi hírszinkron a `scripts/refresh_austria_snapshot.py` forráskapuzott frissítésével karbantartja (tartalmi változáskor, illetve legalább háromnapos snapshotnál). Az eredeti forrás generálási időpontja és SHA-256 lenyomata megmarad; nem dátumozzuk újra a régi adatot. A friss élő és mentett naptár felső korhatára egyaránt hét nap. Ha egy még aktuális esemény eltűnik és a forrás, szervező, időpont alapján nincs azonos rekord, a kiadás felülvizsgálatra vár; önmagában nem élő szinkron.
- A tagszervezethez rendelt esemény csak egyértelműen egyeztetett `organizerId` alapján látható, név alapján történő automatikus találgatás nélkül.
- A profil- és naptároldalak meglévő számlálóit, legal/AI-Trust rétegeit nem módosítja a frissítés.

## Hírek – tagegyesületi sajtóarchívum

- A főoldal Hírek fülén és a `hirek/` önálló oldalon csak a korábban kurált `member-press-evidence.json` és `member-organizations.json` sajtóhivatkozásai szerepelnek.
- `data/member-news.json`: cím, kontextusjellegű rövid leírás, dátum (valós felbontásban), médium, tagszervezeti kapcsolatok, eredeti URL.
- A `global-press-review-queue.json` DORAPP-jelöltadatok nem kerülnek automatikusan publikálásra. A napi felderítés elkülönített ellenőrzési csatornát használ.
- A felület oldalbetöltéskor frissít, és nyitott lapon 30 percenként újratölti a jóváhagyott forrásadatot.


## Többforrású osztrák sajtóarchívum – 2026. október 18.

- A központi éves archívum a **29 hivatalos tagegyesület** és **7 intézményi/projekt-egység** ellenőrzött forráshivatkozásait fogja össze.
- Egy médiacikk csak **egyszer** jelenik meg a hírfolyamban, de minden igazoltan érintett szervezet éves listáján feltüntethető.
- Sajtóforrások: **Rólunk.at, ORF Magyarok, BVZ, MeinBezirk.at**, valamint osztrák regionális és országos kiadók. Központi kiadói nyilvántartás: data/press-source-registry.json.
- A Központi Szövetség saját Wix-blogjának ellenőrzött rendezvénybeszámolói a tagszervezeti sajtóarchívumba **szervezeti beszámolóként**, nem független médiatudósításként kerülhetnek. Forrás: `www.kozpontiszovetseg.at`; csak a dokumentált szervezethez rendelt, ténylegesen publikált cikk használható.
- A kiadói domain jelenléte **nem publikálási jóváhagyás**. Pontos cím, publikálási dátum, eredeti cikk-URL, ténybeli intézményi/szervezeti kapcsolat és bizonyíték szükséges. A saját sajtóközlemény vagy a MeinBezirk közösségi beküldése nem automatikusan független tudósítás.
- A napi Austrian Multi-Source Press Discovery az egyesületeket ötnapos ciklusban, a hét intézményt naponta keresési jelöltként ellenőrzi. Google News RSS találatok csak **GitHub Actions-felülvizsgálati artefaktumba** kerülnek. Az RSS-link nem az eredeti cikk-URL.
- Kurált forrásállományok: member-organizations.json, member-press-evidence.json, data/member-news-editorial.json és data/institution-press-evidence.json. Generátorok: scripts/build_member_news.py, scripts/build_ecosystem_press.py, scripts/render_ecosystem_press.py.
- A főoldal mindig **legújabbtól a legrégebbiig** sorolja a jóváhagyott cikkeket. Részlegesen ismert év/hónap nem alakítható át kitalált naptári nappá.
- Közzététel csak branch → PR → teljes CI → konfliktusmentes merge → Pages-deploy útvonalon történik. Keresési hiba nem jelenti azt, hogy nincs új sajtómegjelenés.

## Bécsi Szelet Magazin – projektkapcsolat

A jóváhagyott digitális projekt-hierarchia:

**Központi Szövetség → Bécsi Magyar Iskola → Bécsi Szelet Magazin**

A Bécsi Szelet Magazin önálló magyar–német szerkesztőségi márka és domain (https://www.becsiszelet.at/). Ez a kapcsolat projekt- és ökoszisztéma-hierarchia; önmagában nem állítja, hogy a Bécsi Magyar Iskola a magazin jogi kiadója. A jogi kiadói/üzemeltetői szerepet kizárólag az ellenőrzött Impressum/Offenlegung alapján szabad kommunikálni.

A Bécsi Napló Online és a nyomtatott Bécsi Napló külön sajtóprojektek, nem azonosak a Bécsi Szelettel.
