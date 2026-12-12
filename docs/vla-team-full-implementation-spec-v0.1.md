# Audyt i specyfikacja techniczna pełnej implementacji doktoratu VLA

**Status:** audyt wstępny kodu i specyfikacja docelowa v0.1  
**Data:** 12 grudnia 2026 r.  
**Gałąź:** `main`  
**Zakres nadrzędny:** `docs/doctoral-charter-fixed-v1.0.md` — temat, cel i zadania Z1–Z8 pozostają niezmienne.

Ten dokument opisuje stan potwierdzony w repozytorium oraz kontrakt dla dalszej implementacji. Nie jest deklaracją, że luka literaturowa została potwierdzona ani że system zapewnia bezpieczeństwo fizyczne.

## 1. Zakres i wynik audytu

Sprawdzone pliki:
- `README.md`
- `docs/doctoral-charter-fixed-v1.0.md`
- `docs/vla-team-code-alignment-v0.1.md`
- `docs/correlated-vla-failures-doctoral-direction-2026-12.md`
- `vla_team/__init__.py`
- `vla_team/correlation.py`
- `vla_team/diagnosis.py`
- `vla_team/baselines.py`
- `vla_team/reconfiguration.py`
- `vla_team/experiment.py`
- `vla_team/cli.py`
- `tests/test_vla_team_research.py`
- `requirements.txt`
- `.github/workflows/python-tests.yml`

Repozytorium ma jedną gałąź `main`; nie utworzono żadnej nowej gałęzi. Ostatni sprawdzony commit przed tym dokumentem: `452dc7be1ea2e79d9fe047c2bd9c87382256df9e`. Dla tego commita workflow `Python tests` i `Python checks` zakończyły się powodzeniem.

### 1.1 Co rzeczywiście działa

- Generator mieszaninowy Bernoulliego zachowuje marginalne prawdopodobieństwo błędu i parametr korelacji parowej dla nie-degenerujących parametrów.
- Alarmy detektorów są generowane warunkowo od błędu z zadanymi sensitivity/FPR.
- Dostępna jest klasyfikacja wzorców alarmów nominal/local/common/ambiguous.
- Dostępne są binarne baseline'y OR, majority vote i disagreement.
- Eksperyment Monte Carlo zapisuje podstawowe metryki i konfigurację w JSON.
- Polityka reakcji zwraca konserwatywne etykiety, bez wysyłania komend do sprzętu.
- Testy obejmują podstawowe własności generatora, metryki, klasyfikację, powtarzalność i walidację konfiguracji.

### 1.2 Ograniczenia i ryzyka metodologiczne

1. **Wzorzec nie jest przyczyną.** `common` oznacza, że wszystkie flagi są dodatnie. Nie identyfikuje wspólnego źródła błędu.
2. **Brak modelu obserwacji i akcji.** Nie ma obiektów trajektorii, timestampów, reprezentacji VLA, propozycji akcji, wykonania ani skutku w świecie.
3. **Brak formalnej diagnosability.** Klasyfikator czterech wzorców nie definiuje obserwowalności, równoważności obserwacyjnej ani zbioru możliwych przyczyn.
4. **Brak niezależnych źródeł dowodu.** Nie ma modelu różnych sensorów/punktów widzenia, jakości informacji ani wspólnego czynnika latentnego z etykietami przyczyn.
5. **Baseline'y mają ograniczony zakres.** Porównanie binarne mierzy wykrycie co najmniej jednego błędu, a nie poprawność diagnozy przyczyny. Majority vote i disagreement nie są jeszcze oceniane w pełnym protokole kalibracji.
6. **Brak kalibracji i podziałów danych.** Nie ma rozdzielonych train/validation/calibration/test, ustalania progów przy docelowym FPR ani raportowania niepewności statystycznej.
7. **Rekonfiguracja nie jest wykonaniem.** Obecna polityka mapuje wzorce flag na etykiety. Nie ma safety gateway, modelu dynamiki, ograniczeń, planowania ról, rollback ani walidacji skutków.
8. **Brak closed-loop.** Akcje robotów nie zmieniają wspólnego stanu środowiska ani obserwacji pozostałych robotów.
9. **Brak adapterów VLA.** Nie ma integracji backbone'ów, datasetów ani timestamped failure labels.
10. **Izolacja zależności projektu wymaga poprawy.** Główny `requirements.txt` zawiera zależności aplikacji webowej i płatnych dostawców API; workflow CI instaluje cały ten zestaw przed testami. Minimalny eksperyment `vla_team` powinien mieć osobny, lekki zestaw zależności i nie wymagać kluczy API.
11. **Brak widocznego kontraktu instalacji pakietu.** Nie znaleziono `pyproject.toml`, `setup.cfg` ani `tox.ini`; pakiet działa jako moduł z katalogu repozytorium, ale nie ma jawnego standardowego opisu instalacji.
12. **Audyt nie obejmował pełnego drzewa wszystkich historycznych modułów.** Nie przenosić ani nie usuwać Sentinel/IPI/stigmergii bez osobnej mapy importów, testów i historii.

## 2. Zasady architektoniczne

- Zachować temat i zadania Z1–Z8 z karty doktorskiej.
- Utrzymać `vla_team/` jako jedyną aktywną ścieżkę kodową doktoratu.
- Oddzielić warstwę domenową, integracje modeli, symulację, diagnozę, politykę bezpieczeństwa i ewaluację.
- Kod domenowy i testy syntetyczne muszą działać bez internetu, kluczy API, GPU i sprzętu.
- Adaptery do zewnętrznych modeli/danych są opcjonalnymi dodatkami; import pakietu bazowego nie może importować bibliotek ciężkich ani wywoływać sieci.
- Wszystkie eksperymenty muszą mieć jawne konfiguracje, seedy, wersję kodu, manifest danych i zapis surowych wyników.
- Każda predykcja musi odróżniać: wykrycie ryzyka, diagnozę klasy awarii, identyfikację przyczyny i pewność/niejednoznaczność.
- Nie wykonywać fizycznych działań. Warstwa wykonawcza w pierwszych wersjach jest symulatorem lub mockiem z fail-closed safety gate.

## 3. Docelowa architektura i odpowiedzialności

Docelowe moduły mogą być dodawane stopniowo; poniższy podział jest kontraktem, a nie twierdzeniem o aktualnym stanie.

### 3.1 Model domenowy — `vla_team/domain/`

- `types.py`: typy niemutowalne: RobotId, EpisodeId, Observation, ActionProposal, ActionExecution, Outcome, FailureLabel, FaultHypothesis, DiagnosisResult, SafetyDecision.
- `events.py`: zdarzenia z timestampem i identyfikatorem źródła.
- `schemas.py`: walidacja rekordów, jednostek, brakujących danych i zgodności czasowej.

Wymagane rozdzielenie:
- błąd percepcji;
- błąd interpretacji semantycznej;
- błąd propozycji akcji;
- błąd wykonania;
- niebezpieczny skutek;
- niepowodzenie zadania.

### 3.2 Zespół i komunikacja — `vla_team/agents/`

- `robot.py`: stan robota, identyfikator, model/sensor profile, historia lokalna.
- `team.py`: skład zespołu i synchronizacja epizodu.
- `communication.py`: opóźnienie, utrata, duplikacja, kolejność i ograniczenie pasma komunikatów.
- `information.py`: pochodzenie obserwacji, wspólne/niezależne źródła i lineage danych.

### 3.3 Modele VLA — `vla_team/models/`

- `base.py`: abstrakcyjny interfejs bez zależności od konkretnego frameworka.
- `adapters/`: osobne adaptery do wybranych modeli/checkpointów.
- `features.py`: ekstrakcja cech i zapis ich pochodzenia.
- `registry.py`: rejestr wersji modelu, wag, promptów, preprocessing i konfiguracji.

Adapter ma zwracać co najmniej: proposal, timestamp, model/version id, observation id i opcjonalne reprezentacje. Nie może ukrywać różnic w preprocessing ani przedstawiać adaptacji SAFE/VLA-Tug jako wiernej replikacji bez dowodu zgodności.

### 3.4 Percepcja i kontrolowane błędy — `vla_team/perception/`

- zachować i rozszerzyć `correlation.py`;
- `failure_injection.py`: niezależne, wspólne i częściowo wspólne zakłócenia;
- `causal_factors.py`: jawne wspólne czynniki (np. zasłonięcie, warunek oświetlenia, niejednoznaczność instrukcji);
- `dependence.py`: estymacja zależności na etykietach błędów;
- `matching.py`: dopasowanie marginalnej kompetencji bez użycia test labels;
- `provenance.py`: rozróżnienie zależności naturalnej, wspólnej przyczyny, współdzielonego wejścia i offline pairing.

Każdy generator musi testować rozkłady brzegowe, korelację, wspólne prawdopodobieństwo błędu i zachowanie w przypadkach granicznych. Nie utożsamiać parametru generatora z korelacją empiryczną bez raportowania estymatora i przedziału ufności.

### 3.5 Detekcja — `vla_team/detection/`

- `base.py`: interfejs detektora;
- `individual.py`: monitor pojedynczego robota;
- `calibration.py`: osobny zbiór kalibracyjny, progi i target FPR;
- `adapters/safe.py`, `adapters/vla_tug.py`: adaptery wyłącznie po zdefiniowaniu wspólnego kontraktu danych;
- `baselines.py`: detektor bez modelu, OR, majority vote, disagreement i niezależna weryfikacja.

Raportować FPR per-step i per-episode, TPR/recall, precision, PR-AUC, Brier/ECE, opóźnienie alarmu i przedziały niepewności. Nie dobierać progu na zbiorze testowym ani osobno po obejrzeniu wyników każdego poziomu korelacji.

### 3.6 Diagnoza i diagnosability — `vla_team/diagnosis/`

- `hypotheses.py`: jawny zbiór hipotez: nominal, fault-local(i), common-cause(k), multiple-local, unknown/out-of-model.
- `observations.py`: mapowanie hipotez na możliwe obserwacje/sygnatury.
- `identifiability.py`: równoważność obserwacyjna i zbiory hipotez nierozróżnialnych.
- `diagnosability.py`: warunki rozróżnialności w zadanym horyzoncie i przy określonym kanale informacji.
- `inference.py`: algorytm wnioskowania wraz z confidence/uncertainty.
- `metrics.py`: confusion matrix, false attribution, unknown recall, set-valued diagnosis, coverage i selective risk.

Wynik diagnozy nie może wymuszać jednej przyczyny, jeśli wiele hipotez jest zgodnych z obserwacjami. W takich przypadkach zwraca zbiór możliwych hipotez lub status unknown/non-identifiable.

### 3.7 Bezpieczeństwo i rekonfiguracja — `vla_team/safety/` oraz `vla_team/reconfiguration/`

- `safety/constraints.py`: ograniczenia stanu/akcji i inwarianty symulatora.
- `safety/gateway.py`: jedyne miejsce zatwierdzania/odrzucania propozycji.
- `safety/monitor.py`: runtime monitor i ocena ryzyka.
- `reconfiguration/policy.py`: polityka zależna od diagnozy, niepewności i kosztu.
- `reconfiguration/roles.py`: przydział i zmiana ról.
- `reconfiguration/verification.py`: warunki dopuszczenia zmiany i weryfikacja po zmianie.
- `reconfiguration/recovery.py`: safe stop, degraded mode, independent observation, rollback.

Fail-closed: brak diagnozy, błąd komunikacji, nieznany stan lub niezweryfikowana akcja nie mogą powodować automatycznego zezwolenia na ryzykowne wykonanie. Wersja początkowa wykonuje decyzje tylko w symulacji.

### 3.8 Symulacja — `vla_team/simulation/`

- `world.py`: wspólny stan świata i deterministyczny krok symulacji.
- `sensors.py`: obserwacje z różnych punktów widzenia.
- `dynamics.py`: ruch/akcje i ograniczenia.
- `scheduler.py`: synchronizacja i zdarzenia asynchroniczne.
- `scenarios/`: nominal, local fault, common cause, ambiguous, communication loss, distribution shift.
- `runner.py`: wykonanie closed-loop, snapshot i replay.

Offline paired trajectories i closed-loop muszą być oznaczone jako różne protokoły i raportowane osobno.

### 3.9 Eksperymenty i ewaluacja — `vla_team/experiments/`, `vla_team/evaluation/`

- wersjonowane konfiguracje YAML/JSON;
- runner z seedingiem i manifestem;
- ablations i factorial designs;
- metryki na poziomie kroku, epizodu i zespołu;
- bootstrap/interval estimates i testy statystyczne;
- eksport CSV/JSON oraz wykresów;
- raport z wersją repo, dataset/model hashes i pełną konfiguracją.

Każdy wynik musi być odtwarzalny z manifestu; nie nadpisywać wyników bez jawnego identyfikatora eksperymentu.

## 4. Minimalny kontrakt eksperymentu

Każdy epizod musi umożliwiać odtworzenie:
1. konfiguracji zespołu i robotów;
2. modelu, checkpointu, promptu i preprocessing;
3. źródła obserwacji oraz tego, które roboty dzieliły dane;
4. etykiety błędu i jej poziomu (perception/semantic/action/execution/outcome);
5. alarmu, progu i wersji detektora;
6. hipotez diagnozy, poziomu niepewności i identyfikowalności;
7. decyzji safety gate i polityki rekonfiguracji;
8. rzeczywiście wykonanej akcji w symulacji;
9. skutku i metryk zadania;
10. seed, commit SHA, dataset hash i timestamp.

## 5. Minimalny zestaw eksperymentów

- E1 / Z3: niezależne, częściowo zależne i wspólne błędy przy wyrównanych marginalnych error rates.
- E2 / Z4: detektory indywidualne przy rosnącej zależności i stałym protokole kalibracji.
- E3 / Z5: rozróżnianie nominal/local/common/multiple/unknown oraz jawne nierozróżnialne pary przyczyn.
- E4 / Z5: informacja zespołowa kontra indywidualny monitor, OR, majority, disagreement i independent verification.
- E5 / Z6: polityki reakcji dla diagnozy pewnej, niepewnej i nieidentyfikowalnej.
- E6 / Z7: closed-loop, w którym akcja jednego robota zmienia świat i obserwacje innych.
- E7 / Z8: ablacje komunikacji, różnorodności sensorów/modeli, wspólnych przyczyn i kosztu rekonfiguracji.
- E8 / Z8: analiza statystyczna, ograniczenia i raport odtwarzalności.

## 6. Wymagania testowe

1. Unit tests dla typów, walidacji i wszystkich klas błędów.
2. Property/statistical tests dla generatora (marginal rates, pairwise dependence, joint rates, degeneracies).
3. Tests of identifiability: przy identycznych obserwacjach różnych przyczyn system musi zwrócić unknown/set-valued diagnosis, nie arbitralną przyczynę.
4. Safety tests: każda niezweryfikowana/nieznana/niebezpieczna propozycja jest blokowana przez gateway.
5. Simulation integration tests: deterministyczny replay i wpływ akcji na wspólny świat.
6. Evaluation tests: poprawność metryk, kalibracji, przedziałów i agregacji.
7. CLI tests: walidacja konfiguracji, uruchomienie eksperymentu i JSON manifest.
8. Regression tests: cały istniejący zestaw testów repozytorium.

Testy statystyczne powinny używać tolerancji i seedów dobranych tak, aby były stabilne; ciężkie testy wielkoskalowe oznaczyć jako osobny profil, nie blokować nimi szybkiego CI.

## 7. Instalacja i CI

Docelowo rozdzielić:
- bazowy pakiet badawczy `vla_team` (lekki, bez API i GPU);
- dodatki `simulation`, `models`, `dev`;
- zależności aplikacji historycznej w jej własnym pliku/extra.

CI powinno:
- instalować minimalny pakiet i dev dependencies;
- uruchamiać lint/type checks, compileall i szybkie testy;
- nie wymagać kluczy ani sieci;
- mieć osobny workflow/profile dla testów integracyjnych modeli i dużych eksperymentów.

Nie zmieniać głównego `requirements.txt` ani workflow bez wcześniejszego sprawdzenia, które historyczne aplikacje ich potrzebują.

## 8. Kolejność implementacji

### Faza 0 — zakończony audyt wstępny
Potwierdzono aktualny stan wymienionych plików i ograniczenia szkieletu. Pełny audyt wszystkich historycznych katalogów i importów pozostaje osobnym zadaniem.

### Faza 1 — utwardzenie rdzenia syntetycznego
- jawne schematy zdarzeń i etykiet;
- walidacja generatora i testy property/statistical;
- metryki zależności i niepewności;
- poprawny kontrakt baseline'ów;
- osobny lekki sposób instalacji i testowania `vla_team`.

### Faza 2 — formalna diagnozowalność
- hipotezy przyczynowe;
- sygnatury obserwacji;
- równoważność obserwacyjna;
- jawne przypadki nierozróżnialne;
- metryki diagnozy zbiorowej i unknown.

### Faza 3 — dane i detektory VLA
- kontrakt trajektorii/timestampów;
- manifest datasetu i splitów;
- adaptery modeli i detektorów;
- kalibracja bez leakage;
- baseline SAFE/VLA-Tug z jawnym statusem adaptacji.

### Faza 4 — symulacja closed-loop
- wspólny stan świata;
- dynamika, sensory i komunikacja;
- odtwarzalne scenariusze common-cause;
- replay i rejestracja wykonanych działań.

### Faza 5 — safe runtime assurance i rekonfiguracja
- safety gateway;
- polityki zależne od diagnozy i unknown;
- zmiana ról, niezależna obserwacja, degraded mode i safe stop;
- testy niezmienników i skutków.

### Faza 6 — pełna ewaluacja
- eksperymenty E1–E8;
- ablations, statystyka, raporty i odtwarzalność;
- ograniczenia i mapowanie wyników na Z1–Z8.

## 9. Kryteria ukończenia projektu kodowego

Kod można uznać za kompletną bazę eksperymentalną rozprawy dopiero wtedy, gdy:
- pełny łańcuch danych od obserwacji do skutku jest rejestrowany;
- korelacja błędów jest mierzona i kontrolowana przy wyrównanych marginesach;
- diagnoza rozpoznaje przypadki identyfikowalne i jawnie odmawia przypisania przyczyny w przypadkach nierozróżnialnych;
- porównania baseline'ów używają uczciwego, ustalonego protokołu kalibracji;
- decyzje safety gate i rekonfiguracji są wykonywane w closed-loop symulatorze i testowane względem ograniczeń;
- wyniki są powtarzalne, statystycznie raportowane i odtwarzalne z manifestu;
- testy bazowe i regresyjne przechodzą;
- dokumentacja jasno odróżnia symulację, offline pairing i sprzęt.

Ukończenie kodu nie oznacza samo w sobie ukończenia doktoratu, potwierdzenia oryginalności ani certyfikacji bezpieczeństwa.

## 10. Najbliższe zadanie implementacyjne

Pierwszym kodowym krokiem po tej specyfikacji jest Faza 1: utwardzenie rdzenia syntetycznego i jego kontraktów. Nie zaczynać od pobierania dużych modeli VLA, integracji z płatnymi API ani fizycznego sprzętu. Zachować istniejące moduły jako kompatybilny baseline, a nowe interfejsy dodawać stopniowo z testami regresji.
