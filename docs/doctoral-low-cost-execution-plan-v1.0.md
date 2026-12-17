# Niskokosztowy plan realizacji doktoratu v1.0

**Status:** przyjęty plan operacyjny autora; nie zmienia automatycznie formalnego tematu zatwierdzonego przez jednostkę akademicką.  
**Data:** 2026-12-17  
**Repozytorium:** `SzymonZaw/TestD2`, `main`

## 1. Decyzja projektowa

Celem jest ograniczenie kosztu sprzętu bez porzucania problemu naukowego: diagnozowalności i bezpiecznej rekonfiguracji zespołów robotów VLA przy skorelowanych błędach percepcji.

**Podstawowa zmiana dotyczy strategii walidacji, nie rdzenia problemu.** Zespół wielorobotowy będzie przede wszystkim badany w kontrolowanej symulacji i jako wiele niezależnych instancji agentów VLA. Walidacja fizyczna będzie etapowa i minimalna: jeden rzeczywisty robot jako demonstrator ścieżki percepcja–diagnoza–nadzór–bezpieczne zatrzymanie. Drugi fizyczny robot jest rozszerzeniem wartościowym, ale nie jest warunkiem rozpoczęcia ani wykonania większości eksperymentów.

Nie wolno opisywać pojedynczego robota i kilku wirtualnych agentów jako fizycznego zespołu wielorobotowego. Wnioski o interakcjach rzeczywistych robotów wymagają osobnych danych z co najmniej dwóch fizycznych platform.

## 2. Zakres, który pozostaje niezmieniony

Pozostają centralne zagadnienia karty doktorskiej:
- lokalne, wspólne i częściowo skorelowane błędy percepcji/interpretacji;
- pomiar korelacji przy kontroli kompetencji marginalnej;
- wykrywanie zagrożenia odróżnione od identyfikacji jego przyczyny;
- rozróżnianie diagnozy identified, ambiguous i unknown;
- bezpieczna reakcja, rekonfiguracja ról, degradacja i fail-closed hold;
- porównanie z prostymi baseline'ami i jawne granice stosowalności.

Nie zmieniają się automatycznie tytuł, cel, Z1–Z8 ani GQ/RQ1–RQ5 z `doctoral-charter-fixed-v1.0.md`. Ten plan jest dokumentem wykonawczym podporządkowanym karcie. Jeżeli promotor lub formalna procedura wymaga, aby zasadniczy wynik rozprawy pochodził z fizycznego zespołu wielu robotów, zakres minimalnej walidacji trzeba uzgodnić przed zamrożeniem planu.

## 3. Trzy poziomy dowodów

| Poziom | Środowisko | Co można wykazać | Czego nie wolno wnioskować |
|---|---|---|---|
| A — główny | Powtarzalna symulacja 3–10 agentów/robotów | Własności algorytmów w modelu, zależność błędów, identyfikowalność, skuteczność rekonfiguracji, ablacjе i statystyka | Że zachowanie jest automatycznie przenoszalne na fizyczne roboty |
| B — VLA/offline | Wiele niezależnych inferencji VLA na wspólnych lub sparowanych danych | Zależność błędów propozycji/percepcji w jasno określonym protokole; wpływ wspólnego modelu, promptu, danych i warunków | Że offline pairing odtwarza interakcję closed-loop |
| C — minimalny fizyczny | Jeden robot, komputer zewnętrzny, kontrolowane zadanie | Poprawność przechwytywania RGB/czujników, timestampów, komunikacji, monitorowania i bezpiecznego zatrzymania na rzeczywistym sprzęcie | Diagnoza przyczynowa zespołu wielu fizycznych robotów ani skuteczność rekonfiguracji fizycznego zespołu |

**Opcjonalny poziom D:** dwa fizyczne roboty, jeśli uda się je pozyskać tanio, wypożyczyć lub wykorzystać w laboratorium. Dopiero on umożliwia bezpośrednią walidację zsynchronizowanych obserwacji i wybranych interakcji fizycznego zespołu. Trzeci robot nie jest wymagany do podstawowych eksperymentów.

## 4. Architektura oszczędzająca sprzęt

- Komputer PC/laptop jest hostem eksperymentu: symulacja, logowanie, analiza i — gdy sprzęt/zasoby pozwalają — inferencja VLA.
- Robot fizyczny jest urządzeniem wykonawczym i źródłem rzeczywistych pomiarów. Nie wymaga własnego Raspberry Pi 5, jeśli można bezpiecznie sterować nim przez USB/serial lub istniejący kontroler.
- Wirtualne roboty są odrębnymi instancjami z własnymi obserwacjami, stanami, kanałami komunikacji i historiami. Wspólny błąd musi być jawnie wstrzykiwany lub empirycznie zmierzony; nie wolno utożsamiać wspólnego promptu/modelu z udowodnioną korelacją.
- VLA może proponować akcje. Każda akcja fizyczna przechodzi przez niezależny, fail-closed nadzór i ograniczony interfejs wykonawczy. W pierwszej walidacji sprzętowej preferowane są niskie prędkości, ograniczony obszar i przycisk awaryjny.
- Brak komputera pokładowego klasy Pi 5 nie jest wadą metodologiczną, jeśli opóźnienie i architektura host–robot są jawnie mierzone i opisane.

## 5. Minimalny plan zakupów

### Wariant bazowy

1. **Jeden prosty robot mobilny** z dostępnym interfejsem sterowania (USB/serial/Bluetooth), napędem i możliwością odczytu przynajmniej podstawowych czujników.
2. **Kamera RGB USB** albo kamera już obsługiwana przez komputer. Jeżeli robot ma wbudowaną kamerę, należy sprawdzić dostęp do surowych klatek i timestampów.
3. **Niezależny kanał pomiarowy** dobrany do demonstratora, np. czujnik odległości/ToF lub ultradźwiękowy. Trzeba jawnie analizować jego własne błędy i możliwe wspólne przyczyny.
4. Zasilanie, przewody, elementy do prostego i powtarzalnego stanowiska oraz fizyczny wyłącznik awaryjny odpowiedni do platformy.

Orientacyjny limit planistyczny dla samej walidacji sprzętowej: **500–1000 PLN**, przy założeniu wykorzystania posiadanego komputera i zakupu niedrogiego robota. To nie jest oferta handlowa ani gwarantowany koszt; przed zakupem należy zweryfikować kompletność zestawu, baterie, czujniki, interfejs i dostępność dokumentacji.

### Czego nie kupować na początku

- trzech kompletnych robotów z Raspberry Pi 5;
- Jetsonów lub dedykowanych GPU do każdego robota;
- drogich kamer głębi/LiDAR, zanim zostanie wykazane, że są niezbędne;
- manipulatora i platformy mobilnej z ramieniem w pierwszym etapie;
- kilku różnych modeli robotów, które utrudnią kontrolę zmiennych eksperymentalnych.

### Zasada zakupu

Najpierw potwierdzić, że istniejący kod i protokół potrafią wykorzystać konkretny interfejs robota. Zakup dopiero po teście kompatybilności, sprawdzeniu dokumentacji i oszacowaniu całkowitego kosztu (robot, komputer, baterie, kamera, czujniki, wysyłka, podatki). PicoGo może być tanim demonstratorem sterowania i wstrzykiwania błędów, ale jego ograniczone zasoby i sensory nie czynią go samodzielną platformą VLA.

## 6. Etapy realizacji i bramki decyzyjne

### Etap 0 — audyt i zamrożenie protokołu (bez zakupów)
- Uporządkować istniejące symulatory i wspólny pipeline.
- Wybrać 3–10 agentów symulacyjnych i jawne klasy błędów.
- Ustalić baseline'y: no diagnosis, OR, majority vote, disagreement, independent verification, hold, diagnosis-only i diagnosis + reconfiguration.
- Zaprojektować paired seeds, wspólne epizody, episode-level splits, bootstrap i raportowanie niepewności.
- Zdefiniować mierniki: false attribution, candidate-set coverage, missed unsafe state, unsafe proposal/execution, task success, hold rate, recovery, latency i koszt komunikacji.
- **Bramka:** żaden zakup nie jest potrzebny, dopóki symulacja nie daje powtarzalnych wyników i testów regresyjnych.

### Etap 1 — główny eksperyment symulacyjny
- Użyć istniejącego MuJoCo jako punktu startowego, ale oddzielić model fizyczny, czujniki, błędy i diagnozę.
- Benchmark shared multi-step v0.2 ma kontrolowane czynniki: lokalny primary miss, wspólny primary miss, cross-channel common cause, niezależny dropout każdego skierowanego łącza oraz veto safety każdego robota. Każdy czynnik ma prawdopodobieństwo w [0,1], seed deterministyczny, a ślady komunikacji i safety są raportowane per krok. Etykiety wstrzykniętych awarii są oddzielone jako offline ground truth.
- Wykonać eksperymenty czynnikowe/ablacyjne: każdy czynnik osobno, następnie wybrane kombinacje; utrzymać identyczne seedy i strumienie dowodów dla dynamicznego i statycznego właściciela.
- Raportować sparowaną różnicę dynamiczny minus statyczny na poziomie epizodu (postęp, liczba advance/hold, unsafe attempts i task success), z bootstrapem po parach epizodów; nie porównywać wyłącznie niezależnych średnich i CI.
- Porównanie statycznego przydziału z dynamicznym allocator'em jest już wykonywane w osobnym modelu abstrakcyjnego zadania: `vla_team/reconfiguration_execution.py` mapuje decyzje na komendy `advance/hold` i porównuje postęp na identycznym strumieniu dowodów. Nie jest to jeszcze integracja z per-robotową dynamiką `team_simulator.py` ani MuJoCo; ten krok pozostaje kolejnym zadaniem.
- Wprowadzać lokalne, wspólne, częściowe i out-of-model błędy; kontrolować kompetencję marginalną.
- Zmienność komunikacji i decyzji safety musi być eksperymentalna, a nie zawsze ustawiona na pełną dostępność/zgodę.
- **Bramka:** raport paired, powtarzalny, z zamrożonymi konfiguracjami i uczciwymi baseline'ami.

### Etap 2 — VLA na wspólnych danych
- Najpierw uruchomić inference offline na rzeczywistym, zgodnym checkpointcie i jawnie zweryfikowanym processorze.
- Rozdzielić błędy percepcji, interpretacji, propozycji akcji i wykonania. Nie przypisywać błędu percepcji na podstawie samej anomalii akcji.
- Porównać wspólny model/prompt/obraz z kontrolowanymi wariantami, ale korelację mierzyć na zweryfikowanych etykietach, nie wnioskować jej z podobieństwa konfiguracji.
- Jeżeli brakuje drugiego niezależnego nagrania, raportować brak dowodu, a nie syntetycznie tworzyć „dane drugiego robota” z jednego śladu bez jawnego oznaczenia offline pairing.
- **Bramka:** potwierdzone wagi, reprodukowalne inference, metadane i niezależna anotacja.

### Etap 3 — jeden fizyczny demonstrator
- Wykonać capture zsynchronizowanych RGB i niezależnego czujnika.
- Skalibrować i opisać detektor na danych oddzielonych od testu.
- Przetestować komunikację, utratę ramek, opóźnienia, niepewność i reakcję HOLD.
- Zacząć od bezpiecznego zatrzymania; dopiero potem ograniczona zmiana trybu/roli w obrębie jednego robota lub między agentem fizycznym i wirtualnym, z jasnym oznaczeniem tej konfiguracji.
- Nie wykonywać swobodnych komend VLA bez zweryfikowanej bramki, limitów, nadzoru człowieka i procedury awaryjnej.
- **Bramka:** udokumentowany capture, testy awaryjne i ocena ryzyka dla konkretnego stanowiska.

### Etap 4 — opcjonalne rozszerzenie do dwóch robotów
Uruchomić wyłącznie wtedy, gdy poziomy A–C są stabilne, a dodatkowy robot wnosi potrzebny dowód naukowy. Preferować dwa identyczne egzemplarze i wspólne stanowisko. Wypożyczenie platformy lub dostęp do laboratorium jest pełnoprawną alternatywą zakupu.

### Etap 5 — opcjonalna manipulacja
Manipulacja obiektami (np. prosty chwyt i przeniesienie) może być demonstratorem aplikacyjnym, ale nie jest wymogiem podstawowego planu. Dodać manipulator dopiero, gdy wyniki pokażą, że problem diagnozy/re-konfiguracji wymaga interakcji kontaktowej, a nie tylko mobilnej. Nie rozszerzać równocześnie tematu na pełną manipulację VLA bez ponownego przeglądu zakresu i kosztu.

## 7. Jak plan mapuje się na zadania Z1–Z8

| Zadanie | Realizacja oszczędna |
|---|---|
| Z1 literatura | Bez zmian; pełny, reprodukowalny przegląd |
| Z2 model zespołu i błędów | Formalny model wieloagentowy; agenci symulowani i VLA |
| Z3 korelacja | Kontrolowane wstrzykiwanie w symulacji + pomiar na dostępnych sparowanych danych |
| Z4 detektory VLA | Offline inference; fizyczny robot nie jest wymagany do porównania detektorów |
| Z5 diagnozowalność | Głównie symulacja i analiza identyfikowalności; walidacja offline |
| Z6 reakcja/rekonfiguracja | Najpierw zamknięta pętla w symulatorze, potem bezpieczny demonstrator |
| Z7 walidacja | Etap A/B/C, jawnie rozdzielone poziomy dowodów; D opcjonalny |
| Z8 ocena | Wspólny benchmark, baseline'y, przedziały ufności i warunki stosowalności |

## 8. Ryzyka i zabezpieczenia metodologiczne

1. **Ryzyko rozminięcia tytułu z dowodami:** symulacja wielu agentów nie jest fizycznym zespołem robotów. W publikacjach i rozprawie rozdzielać twierdzenia symulacyjne, offline VLA i fizyczne.
2. **Ryzyko braku prawdziwego VLA:** aktualny kod ma adaptery i preflight, ale nie potwierdza jeszcze wag/inference/closed-loop. Nie nazywać syntetycznego agenta „VLA”.
3. **Ryzyko sztucznej korelacji:** wspólny seed lub wspólny prompt nie wystarcza. Rejestrować źródło zależności i mierzyć korelację na etykietach błędów.
4. **Ryzyko mylenia proxy z sensorem:** idealizowany kanał geometryczny MuJoCo nie jest niezależnym fizycznym pomiarem.
5. **Ryzyko pozornej korzyści rekonfiguracji:** nowy model abstrakcyjnego pojedynczego właściciela przekłada decyzję allocator'a na komendy i postęp zadania, ale nie modeluje jeszcze fizycznej dynamiki ani pełnego przydziału wielu zadań. Korzyść wolno raportować wyłącznie w zakresie tego modelu i po paired porównaniu; nie przenosić jej na MuJoCo ani sprzęt.
6. **Ryzyko niebezpiecznego wykonania:** najpierw HOLD i nadzór; nie wykonywać niezweryfikowanych propozycji VLA.
7. **Ryzyko formalne:** przed ostatecznym ograniczeniem walidacji fizycznej do jednego robota omówić plan z promotorem i sprawdzić wymagania szkoły doktorskiej.

## 9. Kryteria sukcesu planu

Plan jest wykonalny, jeżeli:
- główny benchmark symulacyjny jest powtarzalny i porównuje rekonfigurację z baseline'ami na identycznych epizodach;
- co najmniej jeden rzeczywisty VLA checkpoint przechodzi udokumentowany test inference albo ograniczenie to jest jawnie wykazane i odpowiednio zawężone wnioski;
- przynajmniej jeden fizyczny demonstrator dostarcza surowe, zsynchronizowane dane i potwierdza bezpieczną ścieżkę nadzorczą;
- wszystkie wnioski mają oznaczony poziom dowodu;
- luka naukowa i zgodność zakresu są potwierdzone w przeglądzie literatury oraz konsultacji z promotorem.

## 10. Decyzje nadal otwarte

- Dokładny budżet (500–1000 PLN jest roboczym limitem sprzętowym, nie potwierdzoną deklaracją autora).
- Konkretny model robota i jego interfejs.
- Czy komputer autora wystarczy do VLA inference, czy potrzebny będzie dostęp do GPU uczelni/chmury.
- Czy promotor akceptuje symulację jako główny poziom walidacji i jeden fizyczny demonstrator.
- Czy i kiedy uzasadniona będzie manipulacja obiektami.

**Reguła:** nie kupować sprzętu, zanim nie przejdzie przeglądu kompatybilności i nie zostanie wskazany konkretny eksperyment, którego nie można wiarygodnie wykonać na aktualnym wyposażeniu.

### Przykładowy przebieg kontrolowany v0.2

```bash
python -m vla_team.research_cli shared-multistep-pipeline \
  --seeds 100 101 102 103 104 105 106 107 108 109 \
  --steps 40 --robots 3 --hazard-period 5 --goal-progress 12 \
  --local-primary-miss-probability 0.25 \
  --primary-common-miss-probability 0.10 \
  --cross-channel-common-miss-probability 0.10 \
  --communication-dropout-probability 0.02 \
  --safety-veto-probability 0.01 \
  --output results/shared-multistep-pipeline-v0.2.json
```

Wartości powyżej są konfiguracją demonstracyjną, nie empirycznymi estymatami awaryjności. Dla publikacji należy wykonać paired multi-seed runs, raportować liczbę faktycznie wylosowanych zdarzeń i przedziały niepewności. Jeden utracony skierowany link lub veto dowolnego robota powoduje `team_hold` w obecnej konserwatywnej polityce allocator'a.
