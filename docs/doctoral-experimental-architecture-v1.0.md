# Program eksperymentalny doktoratu — architektura i protokół v1.0

**Status:** plan badawczy do realizacji i prerejestracji; nie jest raportem z wykonanych eksperymentów.  
**Temat nadrzędny:** *Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures*.  
**Karta nadrzędna:** [doctoral-charter-fixed-v1.0.md](doctoral-charter-fixed-v1.0.md). Ten dokument operacjonalizuje Z1–Z8; nie zmienia tematu, celu ani pytań badawczych.

## 1. Decyzja programowa

Doktorat będzie realizowany etapowo, bez warunku posiadania dwóch fizycznych robotów na starcie:

1. **Tor D — dane rzeczywiste offline:** publiczne, wersjonowane nagrania robotyczne służą do badania percepcji i zachowania modeli na rzeczywistych obrazach. Pairing dwóch nagrań jest opcjonalny i nie jest warunkiem rozpoczęcia.
2. **Tor S — symulacja zespołu:** podstawowy tor kontrolowanych badań przyczynowych i zespołowych. Wspólny stan świata, jawny ground truth offline, kontrolowane przyczyny lokalne/wspólne, komunikacja, interakcje i polityki rekonfiguracji.
3. **Tor P — walidacja fizyczna:** późniejsza walidacja z robotami w laboratorium lub we współpracy. Jest pożądana, ale jej dostępność nie może być zakładana jako warunek pierwszego etapu.

Wyniki z tych torów będą raportowane osobno. Nie wolno łączyć ich w jeden zbiór ani przedstawiać danych offline jako obserwacji współdziałającego zespołu.

## 2. Pytania operacyjne i hipotezy do weryfikacji

Pytania badawcze pozostają zgodne z kartą doktorską. Poniższe hipotezy są robocze i wymagają prerejestracji po pilotażu:

- **H1 — zależność:** przy kontrolowanych marginesach błędu wzrost zależności między kanałami może pogarszać skuteczność OR/majority/disagreement jako prostych zabezpieczeń. Mierzyć marginesy osobno; nie wnioskować o korelacji z samej częstości alarmów.
- **H2 — diagnozowalność:** dodatkowe, rzeczywiście niezależne kanały informacji lub obserwacje czasowe mogą rozróżniać część hipotez lokalnych i wspólnych; istnieją klasy przypadków obserwacyjnie nierozróżnialnych.
- **H3 — reakcja:** polityka uwzględniająca niejednoznaczność diagnozy może zmniejszać ryzyko niebezpiecznych kontynuacji względem wybranych baseline'ów, kosztem czasu, przestojów lub sukcesu zadania.
- **H4 — przenoszalność:** część wniosków z kontrolowanej symulacji utrzyma się na rzeczywistych obserwacjach/offline replay; zakres tej przenoszalności jest pytaniem empirycznym, nie założeniem.

Hipotezy zerowe, progi praktycznej istotności, główne porównania i procedury wykluczeń należy ustalić przed eksperymentem potwierdzającym. Pilotaż służy do sprawdzenia wykonalności i doboru zakresów, nie do potwierdzenia hipotez.

## 3. Architektura danych i przepływu

### 3.1 Wspólny model epizodu

Każdy epizod powinien mieć:
- niezmienny `episode_id`, `scenario_id`, `cluster_id`, seed i wersję protokołu;
- źródło: `public_dataset`, `offline_paired`, `simulation` albo `physical`;
- immutable dataset revision / model checkpoint hash / kod i konfigurację;
- instrukcję zadania, warunki środowiska, konfigurację kamer i synchronizację;
- osobne strumienie obserwacji, raportów percepcji (jeśli model je udostępnia), propozycji akcji, komunikatów i telemetryki wykonania;
- osobny, odseparowany artefakt ground truth z pochodzeniem etykiet i procedurą adjudykacji.

### 3.2 Rozdzielenie online/offline

**Online** agent, detektor, diagnosta i supervisor mogą otrzymywać wyłącznie informacje dostępne w danym kroku: obrazy, stany dozwolone przez protokół, historię komunikatów i raporty. **Offline evaluator** otrzymuje ground truth po zakończeniu decyzji. Żaden komponent online nie może odczytywać etykiet przyszłych ani latentnych przyczyn wstrzykniętych przez generator scenariusza.

Wyniki monitorowania i GT zapisujemy w oddzielnych plikach/strumieniach. Eksport online ma jawnie wskazywać `ground_truth_included: false`.

### 3.3 Warstwy

1. **Źródła i wersjonowanie:** publiczne zbiory LeRobot lub inne kwalifikowane zbiory; symulator; później roboty fizyczne.
2. **Adaptery:** dataset reader, VLA inference adapter, symulator, robot telemetry adapter. Adapter nie może zmieniać semantyki danych po cichu.
3. **Percepcja i propozycje:** predykcja/raport semantyczny, propozycja akcji, confidence jeśli model je rzeczywiście udostępnia. Brak raportu semantycznego oznacza brak etykiety błędu percepcji — nie wolno wyprowadzać jej automatycznie z samej akcji.
4. **Detektory:** indywidualne i wielokanałowe, z kalibracją i ustalonym budżetem FPR.
5. **Diagnoza:** zbiór zgodnych hipotez / rozkład prawdopodobieństwa z jawnie podanymi założeniami; zachowuje wieloznaczność.
6. **Supervisor/reconfiguration:** reakcje ograniczone do zdefiniowanego katalogu; bezpieczne zatrzymanie, hold, prośba o niezależną obserwację, ograniczenie działania, zmiana roli, degradacja lub wznowienie po warunkach.
7. **Safety gateway:** niezależny filtr fail-closed; nie jest formalnym dowodem bezpieczeństwa, dopóki nie zostanie osobno zweryfikowany.
8. **Audyt:** offline GT, metryki, bootstrap na poziomie właściwych klastrów, artefakty i manifest reprodukowalności.

## 4. Tor D — publiczne dane rzeczywiste (offline)

### Cel
Sprawdzić działanie percepcji/modeli i detektorów na rzeczywistych obrazach oraz przygotować protokół etykietowania. Nie twierdzić, że offline pairing mierzy naturalną zależność w zespole robotów.

### Procedura
1. Wybierać publiczny zbiór po audycie licencji, dostępności obrazów, semantyki zadań, synchronizacji, metadanych i ground truth.
2. Zapisać immutable revision, konfigurację datasetu, episode IDs i checksumy.
3. Zdefiniować jednostkę analizy (epizod lub klaster sesji), reguły wykluczeń i podział train/calibration/test bez przecieku epizodów.
4. Uruchomić VLA na rzeczywistych klatkach. Zapisać surowe propozycje i metadane checkpointu.
5. Oznaczać oddzielnie: perception error, semantic interpretation error, action proposal error, execution error i unsafe outcome. Etykieta wymaga niezależnego oracle odpowiedniego dla danej klasy.
6. Wykonać podwójne, niezależne anotowanie podpróby, adjudykację rozbieżności i raport zgodności anotatorów.
7. Opcjonalny paired offline study: dwa modele lub dwa nagrania tylko wtedy, gdy task, semantyka kroku, trudność, stan sceny i warunki są uzasadnione. Wspólny checkpoint na dwóch adapterach nie jest replikacją niezależnych modeli.

### Ograniczenia
- Dwa niezależne adaptery na tym samym nagraniu nie tworzą dwóch robotów.
- Dwa nagrania z podobną instrukcją nie gwarantują wspólnego stanu sceny ani synchronizacji.
- Reference action nie jest automatycznie jedyną poprawną akcją.
- Obrazowe fingerprinty nie zastępują dostępu do oryginalnych klatek.
- Bez niezależnego targetu semantycznego nie etykietować błędu percepcji; bez telemetrii wykonania nie etykietować błędu wykonania.

## 5. Tor S — kontrolowana symulacja wielorobotowa

### Cel
Zmierzyć diagnozowalność i wpływ polityki rekonfiguracji przy kontrolowanych, powtarzalnych i znanych warunkach. Jest to główny tor eksperymentów kontrolowanych.

### Minimalne wymagania środowiska docelowego
- co najmniej 2 roboty, wspólne zadanie i wspólny stan świata;
- jawna geometria/relacje obiektów, przeszkód i zagrożeń;
- osobne obserwacje robotów z parametrami kamery i kontrolowanymi zakłóceniami;
- działania zmieniające stan świata, tak aby roboty wpływały na późniejsze obserwacje innych;
- komunikacja z opóźnieniem, utratą, duplikacją i maskowaniem;
- generowanie lokalnych i wspólnych przyczyn błędów;
- GT odseparowany od strumienia online;
- możliwość odtwarzania identycznych seedów i eksportu pełnego manifestu.

### Poziomy symulacji
- **S0 — abstrakcyjny harness istniejący:** dyskretny postęp, hazard flags, komunikacja i fault injection. Przydatny do testów logiki diagnozy/supervisora, ale bez geometrii, obrazu, dynamiki, VLA inference i fizycznego wykonania.
- **S1 — środowisko wizualne:** scena 3D, roboty/manipulatory, kamery, renderowane obserwacje, kontrolowane wspólne czynniki (światło, zasłonięcie, tekstura, kamera, wspólny model/processor), niezależne czynniki per robot.
- **S2 — closed-loop:** rzeczywiste VLA inference lub jawnie oznaczony agent zastępczy, akcje wpływające na symulację, aktualizacja sceny i obserwacji pozostałych robotów, telemetria wykonania.

Nie wolno nazywać S0 eksperymentem wizualnym ani S1/S2 wdrożeniem fizycznym. Wybór silnika (np. Isaac Lab, MuJoCo, Gazebo lub inny) jest decyzją techniczną po audycie wymagań, licencji, dostępności GPU i reprodukowalności — nie przesądzamy go w tym dokumencie.

### Czynniki eksperymentalne
- liczba robotów: 2 jako minimum, następnie 3+;
- klasa przyczyny: nominalna, lokalna percepcja, wspólna percepcja, lokalna interpretacja, wspólny model/processor, sensor/camera, komunikacja, action/execution;
- zależność: niezależna, częściowa, wspólna; parametry generatora traktowane jako ustawienia interwencji, nie empirycznie zmierzone współczynniki;
- margines błędu per robot: dopasowywany/stratyfikowany w analizie, aby korelacja nie była artefaktem różnych kompetencji;
- komunikacja: bez strat, opóźniona, utracona, duplikowana, maskowana;
- historia: horyzont 1, 2, 3 i dłuższy ustalony po pilotażu;
- dostępność niezależnego kanału weryfikacji;
- poziom obciążenia i trudności zadania.

### Warunki kontroli i randomizacji
- paired seeds dla wszystkich porównywanych polityk w identycznych scenariuszach;
- randomizacja kolejności polityk/warunków tam, gdzie może wystąpić efekt kolejności;
- oddzielne ziarna dla generowania scen, awarii i losowości polityki;
- test set scenariuszy/seeds zamrożony przed porównaniem potwierdzającym;
- stratyfikacja po zadaniu, poziomie trudności i marginesach błędu;
- analiza wrażliwości na niewielkie zmiany parametrów;
- bootstrap na poziomie niezależnego epizodu/seed/session cluster, nie pojedynczych klatek.

## 6. Baseline'y i ablacjе

Co najmniej:
1. brak nadzoru / nominal policy;
2. indywidualny detektor bez fuzji;
3. OR alarmów;
4. majority vote;
5. disagreement-only;
6. supervisor fail-closed / stop-on-any-alarm;
7. diagnoza statyczna bez historii;
8. diagnoza czasowa bez modelu wspólnych przyczyn;
9. proponowana metoda pełna;
10. pełna metoda bez każdego kluczowego komponentu (ablation).

Baseline'y muszą korzystać z porównywalnych wejść i tego samego budżetu danych/obliczeń, o ile porównanie tego wymaga. Oryginalnych SAFE/VLA-Tug nie nazywać replikowanymi bez zgodności z ich protokołem; adaptacje opisać osobno.

## 7. Metryki i raportowanie

### Korelacja i jakość etykiet
- marginal error rate per robot;
- joint error rate;
- conditional error rates (P(E_j=1\mid E_i=1));
- phi coefficient i odds ratio z przedziałami ufności;
- rozdzielenie zależności warunkowej po zadaniu/warunkach od agregatowej;
- częstość wspólnej przyczyny znana z symulatora (wyłącznie interwencja/GT);
- zgodność anotatorów i udział etykiet niezweryfikowanych.

Phi jest niezdefiniowane, gdy dowolny margines ma zerową wariancję — raportować null, nie zero. Bootstrap wykonywać na poziomie klastrów sesji/epizodów.

### Diagnoza
- recall/precision/F1 per klasa;
- macro-F1 i balanced accuracy;
- false alarm rate per episode/time;
- false-clear rate na hazard steps;
- confusion matrix dla nominal/local/common/ambiguous;
- calibration/Brier/log loss tylko gdy model zwraca prawdopodobieństwa i jest oceniany na niezależnym zbiorze;
- diagnosis set size, ambiguity/identifiability rate;
- detection/diagnosis delay.

### Bezpieczeństwo i zadanie
- unsafe action attempts / hazard opportunities;
- unsafe executions (tylko gdy istnieje wiarygodna telemetria);
- task success, completion time, progress;
- stop/hold time, rollback count, role changes;
- communication volume/latency;
- compute/inference overhead.

Raportować bezpieczeństwo i użyteczność razem. Samo zero zdarzeń w skończonej próbie nie dowodzi bezpieczeństwa. Podawać mianowniki, CI, rozmiary próby, seed i wykluczenia. Wnioski o fizycznym bezpieczeństwie wymagają osobnego dowodu/analizy.

## 8. Plan analizy statystycznej

1. Najpierw raportować marginesy per robot i warunek.
2. Porównywać korelację przy kontrolowanych/stratyfikowanych marginesach; nie utożsamiać korelacji z parametrem fault generatora.
3. Główne porównania polityk wykonywać na paired seeds.
4. Przedziały ufności bootstrapować po niezależnych epizodach lub klastrach sesji; klatki w epizodzie nie są niezależnymi replikami.
5. Z góry wskazać primary endpoints i porównania; pozostałe traktować jako wtórne/eksploracyjne.
6. Raportować effect size i CI, nie tylko p-value. Uwzględnić wielokrotne porównania, jeśli testowanych jest wiele polityk/warunków.
7. Przeprowadzić analizę mocy lub uzasadnienie liczebności po pilotażowym oszacowaniu wariancji, bez dobierania próby po obejrzeniu wyników testowych.
8. Zachować negatywne i niejednoznaczne wyniki.

## 9. Etapowanie, bramki i kryteria przejścia

| Etap | Zakres | Kryterium przejścia |
|---|---|---|
| G0 — audyt | literatura, dataset audit, mapowanie modułów | jawny rejestr luk, licencji, ograniczeń i baseline'ów |
| G1 — S0 reproducibility | replikacja obecnych syntetycznych eksperymentów | deterministyczne artefakty, testy, manifesty i poprawne CI |
| G2 — D offline | publiczne dane, VLA inference, protokół anotacji | pinned data/model, niezależny GT dla deklarowanych etykiet, brak przecieku |
| G3 — S1 visual | środowisko wizualne i kontrolowane perturbacje | walidacja GT, odtwarzalność, matched marginals, osobne kanały online/offline |
| G4 — S2 closed-loop | akcje VLA i sprzężenie zwrotne wielu robotów | stabilny runner, telemetria, baseline'y i safety constraints zweryfikowane dla symulatora |
| G5 — metoda | diagnozowalność + rekonfiguracja | porównanie z baseline'ami, ablations, CI, testy identyfikowalności |
| G6 — P physical (jeśli dostępne) | ograniczona walidacja laboratoryjna | ocena ryzyka, zatwierdzone procedury, niezależny ground truth, bezpieczne limity |
| G7 — synteza | granice stosowalności i rozprawa | pełny audyt reprodukowalności i jawne ograniczenia |

Nie przechodzimy dalej tylko dlatego, że kod działa. Bramka wymaga jakości dowodów odpowiedniej do deklarowanego twierdzenia.

## 10. Aktualny stan repozytorium a plan docelowy

### Istniejące elementy (prototyp)
- empiryczny schemat epizodu, korelacje i pipeline anotacji;
- offline paired SmolVLA capture;
- abstrakcyjny dyskretny symulator S0;
- syntetyczne eksperymenty zależności i nadzorcy;
- skończone modele diagnozy, diagnoza czasowa;
- TeamMonitoringRunner i SafetyGateway.

### Brakujące elementy
- kwalifikowany niezależny semantic ground truth dla publicznych obrazów;
- zweryfikowany drugi strumień/robot — nie jest obecnie wymagany do rozpoczęcia;
- wizualne środowisko S1;
- prawdziwa pętla VLA–akcja–świat–obserwacja S2;
- formalna analiza bezpieczeństwa i walidacja ograniczeń gateway;
- fizyczna walidacja P lub udokumentowane ograniczenie jej dostępności.

### Czego obecny prototyp nie dowodzi
- naturalnej korelacji błędów dwóch robotów;
- empirycznej kalibracji parametrów common-cause w symulatorze;
- semantycznej jakości percepcji SmolVLA na podstawie samej propozycji akcji;
- bezpieczeństwa fizycznego ani poprawności wykonania akcji;
- uniwersalnej przewagi proponowanej metody.

## 11. Zasady integralności badawczej

- Nie generować ani nie publikować syntetycznych etykiet jako danych empirycznych.
- Każdy wynik musi mieć manifest: kod commit, protokół, seed, dataset revision, checkpoint hash, config, timestamp, artefact hash.
- Dane online i GT offline przechowywać oddzielnie.
- Brak dowodu = null/unverified, nie etykieta negatywna.
- Oddzielać wyniki z publicznych danych, offline pairing, symulacji i fizycznych robotów.
- Ujawniać nieudane eksperymenty, wykluczenia i odchylenia od prerejestracji.
- Przed użyciem publicznych danych sprawdzić licencje, warunki użycia i ryzyko ujawnienia danych osób trzecich.
- Nie wykonywać akcji na sprzęcie bez oceny ryzyka, zatwierdzonych limitów, procedury awaryjnej i nadzoru.

## 12. Najbliższe prace implementacyjne

1. Zintegrować istniejące eksperymenty S0 pod wspólnym manifestem i runnerem.
2. Ustalić shortlistę silników S1/S2 na podstawie wymagań robotów, kamer, VLA i dostępnego sprzętu/GPU.
3. Wykonać dataset audit dla 2–3 publicznych źródeł; wybrać jeden główny zbiór na podstawie jawnych kryteriów.
4. Zaprojektować semantic annotation protocol i pilotaż anotacji.
5. Zbudować wizualny benchmark wspólnych i lokalnych perturbacji z GT offline.
6. Dopiero po audycie uruchomić pełne eksperymenty potwierdzające.

**Ważne:** ten plan nie twierdzi, że etapy S1, S2 lub P są już zaimplementowane. To docelowa architektura i kryteria odbioru.
