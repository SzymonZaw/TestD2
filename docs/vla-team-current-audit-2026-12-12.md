# Aktualny audyt implementacji doktoratu VLA — 2026-12-12

**Repozytorium:** `SzymonZaw/TestD2`  
**Audytowany ref:** `main`  
**Audytowany HEAD:** `921ede8bebd9496a59e0158c2d7c19ed90f483cd`  
**Zakres nadrzędny:** [stała karta doktorska](doctoral-charter-fixed-v1.0.md)  
**Status dokumentu:** audyt stanu kodu i backlog implementacyjny; nie jest zmianą tematu, celu ani zadań rozprawy.

## 1. Podsumowanie wykonawcze

Repozytorium zawiera działający, testowany rdzeń syntetyczny oraz pierwsze komponenty diagnozy skończonych hipotez, probabilistycznego wnioskowania z brakami komunikatów i backend-neutralnego kontraktu VLA. Jest to realny postęp inżynieryjny, ale **nie jest jeszcze kompletnym kodem badawczym doktoratu**.

Najważniejsze braki:
1. analiza wieloseedowa z sparowanymi przedziałami ufności i kompletnymi metrykami;
2. potwierdzone inference na prawdziwym checkpointcie SmolVLA;
3. rzeczywiste ślady VLA i uczciwe adaptery detektorów;
4. realistyczny model zależności/common-cause i zespół agentów;
5. dynamiczna diagnoza na sekwencjach, z estymacją/kalibracją modelu;
6. safety supervisor i działająca w symulacji rekonfiguracja;
7. closed-loop multi-robot simulation;
8. odtwarzalny runner, manifesty, konfiguracje i pełna ewaluacja.

**Ważne:** istniejący [plan realizacji v1.0](vla-team-implementation-roadmap-v1.0.md) już opisuje docelowe etapy. Ten audyt nie zastępuje planu — aktualizuje ocenę faktycznego stanu repozytorium na wskazanym HEAD i rozpisuje zadania na poziomie plików oraz testów.

## 2. Stan repozytorium potwierdzony w audycie

### 2.1 Aktywne pliki pakietu

W `vla_team/` znajdują się:
- `__init__.py`
- `domain.py`
- `statistics.py`
- `correlation.py`
- `baselines.py`
- `diagnosis.py`
- `diagnosability.py`
- `probabilistic_diagnosis.py`
- `joint_diagnosis.py`
- `experiment.py`
- `joint_experiment.py`
- `sensitivity.py`
- `cli.py`
- `joint_cli.py`
- `sensitivity_cli.py`
- `vla_interface.py`
- `smolvla_adapter.py`
- `smolvla_smoke.py`
- `reconfiguration.py`

### 2.2 Testy aktywnego pakietu

Istnieją testy:
- `test_vla_team_research.py`
- `test_vla_team_hardening.py`
- `test_vla_team_diagnosability.py`
- `test_vla_team_probabilistic_diagnosis.py`
- `test_vla_team_joint_diagnosis.py`
- `test_vla_team_joint_experiment.py`
- `test_vla_team_joint_model_properties.py`
- `test_vla_team_sensitivity.py`
- `test_vla_team_sensitivity_cli.py`
- `test_vla_team_vla_interface.py`
- `test_vla_team_smolvla_adapter.py`
- `test_vla_team_smolvla_smoke.py`

Nie znaleziono dedykowanego `tests/test_vla_team_reconfiguration.py`, testów safety gateway, symulatora wielorobotowego ani integracyjnych testów rzeczywistego VLA.

### 2.3 Infrastruktura

- `pyproject.toml` definiuje lekki pakiet bez zależności runtime i trzy komendy CLI.
- Extra `dev` jest pusty; nie zdefiniowano extra `smolvla`.
- `.github/workflows/vla-team.yml` izoluje testy rdzenia, kompilację i smoke testy CLI.
- Ogólne workflow `python-tests.yml` i `python-checks.yml` instalują pełny `requirements.txt`, obejmujący również zależności historycznej aplikacji i dostawców API.
- Nie znaleziono katalogu `configs/`, aktywnego katalogu `results/` ani standardowego manifestu eksperymentu dla pakietu VLA. Wyniki lokalne nie są automatycznie artefaktami repozytorium.
- Historyczne moduły Sentinel/IPI i visual stigmergy pozostają poza aktywną ścieżką doktoratu; audyt nie zaleca ich przenoszenia ani usuwania.

## 3. Macierz aktualnego stanu

| Obszar | Stan | Co faktycznie istnieje | Czego brakuje |
|---|---|---|---|
| Generator korelacji | Częściowo gotowy | Model mieszaninowy, marginesy i pairwise correlation | Naturalne/common-cause czynniki, różnorodność sensorów/modeli, dopasowanie marginalnej kompetencji na danych |
| Domenowy model zdarzeń | Częściowo gotowy | `FailureLabel`, `ObservationEvent` | Pełny epizod, akcja, wykonanie, wynik, pochodzenie danych i synchronizacja czasowa |
| Baseline'y | Częściowo gotowe | OR, majority, disagreement, no-detector | Wspólny protokół kalibracji, baseline niezależnej weryfikacji, pełne metryki epizodowe i czasowe |
| Diagnoza skończonych hipotez | Pierwsza wersja | Zbiory hipotez, sygnatury, równoważność obserwacyjna | Model dynamiczny, uczenie likelihood/prior, kalibracja i diagnoza z rzeczywistych śladów |
| Diagnoza probabilistyczna | Pierwsza wersja | Priory/likelihood zadawane ręcznie, częściowe ślady | Estymacja z danych, misspecification/OOD, model opóźnień i zależności dropoutu |
| Joint fault/communication | Syntetyczny protokół | Wspólny likelihood obserwacji i dostępności; marginalizacja; analiza siatki | Wiele kroków, topologia, burst loss, asynchroniczność, empiryczny model sieci |
| Statystyka eksperymentu | Częściowo gotowa | NLL, Brier, ECE, coverage, identified fraction, wybrane Wilson CI | Wieloseedowość, sparowane różnice epizodowe, bootstrap/CI dla różnic, średni rozmiar zbioru i pełne raportowanie |
| Interfejs VLA | Kontrakt gotowy | `VLAObservation`, `VLAActionProposal`, protokół i testowy stub | Pełny kontrakt trajektorii/manifestu i integracja z runnerem |
| SmolVLA | Adapter niezweryfikowany | Adapter LeRobot i opt-in smoke CLI; testy z atrapami | Potwierdzony builder zgodny z metadanymi checkpointu, rzeczywiste pobranie checkpointu i inference, zapis wersji/hashy |
| Detekcja VLA | Brak właściwej warstwy | Proste alarmy syntetyczne i agregatory | Interfejs detektora, SAFE/VLA-Tug adapters, kalibracja progów, etykiety timestamp-level |
| Zespół agentów | Brak | Parametryzowany wektor robotów w modelu syntetycznym | Osobne instancje agentów, role, pamięć lokalna i wspólny harmonogram |
| Symulacja | Brak | Brak wspólnego świata i dynamiki | Sensory, dynamika, scenariusze, replay i closed-loop |
| Safety/reconfiguration | Tylko etykiety reguł | `response_for_alarm_pattern` mapuje wzorzec alarmów na tryb reakcji | Safety gateway, ograniczenia, polityka oparta o diagnozę/niepewność, zmiana ról, rollback i walidacja skutków |
| Runner/reprodukowalność | Częściowo gotowe | CLI, seed, JSON i checkpoint/resume dla siatki | Konfiguracje wersjonowane, manifest kodu/modelu/danych, wspólny runner i artefakty wyników |
| CI | Rdzeń ma zielone CI | Testy pakietu i CLI | Lint/type checks, testy integracyjne/end-to-end, osobny workflow opt-in dla prawdziwego modelu |

## 4. Szczegółowy backlog implementacyjny

Priorytety:
- **P0** — potrzebne przed wyciąganiem mocnych wniosków z obecnego syntetycznego protokołu lub przed przejściem do kolejnego etapu;
- **P1** — zasadnicza implementacja doktoratu;
- **P2** — rozszerzenia i utwardzenie reprodukowalności.

### T0 — statystyczne zamknięcie obecnego protokołu (P0)

**Obecne pliki:** `joint_experiment.py`, `sensitivity.py`, `sensitivity_cli.py`, `joint_diagnosis.py`, testy joint/sensitivity.

**Dodać/zmienić:**
- `vla_team/evaluation/paired_metrics.py` — per-episode joint vs marginal NLL/Brier i sparowane różnice;
- `vla_team/evaluation/uncertainty.py` — bootstrap CI dla sparowanych różnic i agregacja po seedach;
- `vla_team/experiments/repeated_runs.py` — runner wielu niezależnych seedów, bez nadpisywania wyników;
- `configs/sensitivity/...` — jawne konfiguracje siatki i powtórzeń;
- rozszerzyć wynik o średni rozmiar zbioru hipotez, false attribution, unknown recall, coverage i identified fraction.

**Testy:**
- ten sam wygenerowany epizod oceniany przez joint i marginal;
- sparowanie zachowane w resamplingu bootstrap;
- identyczny dropout daje numerycznie zerową różnicę;
- niezależne seedy są rozpoznawane jako odrębne powtórzenia;
- CI nie są wyliczane przez traktowanie wszystkich epizodów z jednego seeda jako niezależnych powtórzeń eksperymentu.

**Odbiór:** raport wieloseedowy z CI dla różnic, pełnymi metrykami diagnozy i kontrolą negatywną. Wyniki 30 komórek z seed=42 pozostają pilotem, nie zastępują tego zadania.

### T1 — rzeczywiste inference SmolVLA (P0)

**Obecne pliki:** `smolvla_adapter.py`, `smolvla_smoke.py`, `vla_interface.py`.

**Dodać/zmienić:**
- `vla_team/models/lerobot_smolvla.py` — opcjonalna integracja i jawne sprawdzanie wersji LeRobot;
- `vla_team/datasets/lerobot.py` — builder dopasowany do konkretnego datasetu, feature names, shapes, normalizacji i statystyk checkpointu;
- `configs/models/smolvla_libero.json` — wersjonowana konfiguracja zgodnego zestawu;
- rozszerzyć manifest wyniku o checkpoint revision/hash, wersję LeRobot, processor config, device, dtype, seed i czas inference.

**Testy:**
- mały fixture zgodny z rzeczywistymi metadanymi;
- sprawdzenie nazw, kształtów i jednostek wejść/wyjść;
- opt-in integration test pobierający model;
- błąd niezgodnego datasetu/feature schema kończy się czytelnym komunikatem;
- potwierdzenie, że adapter zwraca proposal i nie wykonuje akcji.

**Odbiór:** udokumentowany, powtarzalny inference na prawdziwym checkpointcie. Do tego czasu status pozostaje „adapter testowany atrapami”, nie „zintegrowany SmolVLA”.

### T2 — kontrakt danych badawczych i manifest epizodu (P1)

**Obecne pliki:** `domain.py`, `vla_interface.py`.

**Dodać:**
- `vla_team/domain/episode.py` — episode, step, robot, observation, proposal, execution, outcome;
- `vla_team/domain/provenance.py` — źródła wspólne/niezależne, lineage i współdzielony kontekst;
- `vla_team/experiments/manifest.py` — commit SHA, konfiguracja, seed, model/checkpoint, dataset/split/hash i wersje preprocessingu;
- `schemas/vla-episode.schema.json` — walidowalny format JSONL.

**Testy:** round-trip serializacji, zgodność robot/episode/step, timestamp ordering, brakujące dane, ground-truth niedostępny w wejściu online.

**Odbiór:** każdy epizod można odtworzyć i prześledzić od obserwacji do wyniku.

### T3 — warstwa detektorów pojedynczego VLA (P1)

**Obecny stan:** brak katalogu `detection/`; istnieją wyłącznie proste baseline'y binarne i syntetyczne alarmy.

**Dodać:**
- `vla_team/detection/base.py` — wspólny kontrakt `score/predict`;
- `vla_team/detection/calibration.py` — kalibracja progów przy docelowym FPR;
- `vla_team/detection/baselines.py` — no-detector, proste cechy, OR/majority/disagreement i independent verification;
- `vla_team/detection/adapters/safe.py` oraz `vla_team/detection/adapters/vla_tug.py` — jawne adaptery/porty z oznaczeniem reimplementacji lub adaptacji;
- `vla_team/datasets/splits.py` — train/validation/calibration/test bez leakage.

**Testy:** wspólny input i output, kalibracja bez test leakage, FPR per-step/per-episode, TPR, precision/recall, PR-AUC, Brier/ECE i detection delay.

**Odbiór:** porównywalne wyniki detektorów na wspólnych śladach. Nie nazywać adaptacji wierną replikacją SAFE lub VLA-Tug bez osobnej walidacji.

### T4 — model naturalnych i wspólnych źródeł błędów (P1)

**Obecne pliki:** `correlation.py`, `statistics.py`, `joint_experiment.py`.

**Dodać:**
- `vla_team/perception/causal_factors.py` — jawne czynniki środowiskowe, obserwacyjne i modelowe;
- `vla_team/perception/failure_injection.py` — local, common-cause, partially shared i multiple-local;
- `vla_team/perception/dependence.py` — empiryczne zależności i niepewność estymacji;
- `vla_team/perception/marginal_matching.py` — wyrównanie marginalnej kompetencji bez użycia test labels;
- `vla_team/perception/provenance.py` — rozróżnienie wspólnego wejścia, podobieństwa modelu, warunku środowiska i offline pairing.

**Testy:** marginesy, korelacje, joint rates, źródła ground truth, przypadki degeneracyjne i testy przecieku etykiet.

**Odbiór:** znane i mierzone źródło zależności, a nie tylko zadany parametr `rho`.

### T5 — zespół agentów i komunikacja wielokrokowa (P1)

**Dodać:**
- `vla_team/agents/robot.py`, `team.py`, `roles.py`;
- `vla_team/communication/channel.py`, `network.py`;
- obsługę opóźnień, reorder, burst loss, partycji, topologii i współdzielonych komunikatów.

**Testy:** deterministyczne harmonogramy, izolacja stanu agentów, utrata/opóźnienie wiadomości i odtwarzanie sekwencji.

**Odbiór:** każdy robot ma własny stan, obserwację, propozycję i historię komunikacji; brak komunikatu nie jest automatycznie interpretowany jako brak awarii.

### T6 — dynamiczna diagnozowalność i estymacja (P1)

**Obecne pliki:** `diagnosability.py`, `probabilistic_diagnosis.py`, `joint_diagnosis.py`.

**Dodać:**
- `vla_team/diagnosis/dynamic_model.py` — przejścia stanów i czasowe sygnatury;
- `vla_team/diagnosis/identifiability.py` — równoważność w horyzoncie i jawne nierozróżnialne przyczyny;
- `vla_team/diagnosis/estimation.py` — uczenie likelihood/prior wyłącznie na danych treningowych;
- `vla_team/diagnosis/calibration.py` — kalibracja posteriorów i test misspecification/OOD;
- `vla_team/diagnosis/metrics.py` — false attribution, unknown recall, set-valued coverage, selective risk i set size.

**Testy:** nierozróżnialne przyczyny nie mogą być arbitralnie rozstrzygane; unknown/out-of-model; opóźnienia i dropout; kalibracja na oddzielnym zbiorze.

**Odbiór:** rozdzielenie strukturalnej identyfikowalności od probabilistycznej pewności.

### T7 — safety supervisor i bezpieczna rekonfiguracja (P1)

**Obecny plik:** `reconfiguration.py` zawiera jedynie prostą regułę mapującą wzorzec alarmów na etykietę reakcji.

**Dodać:**
- `vla_team/safety/constraints.py` — ograniczenia i inwarianty symulatora;
- `vla_team/safety/gateway.py` — jedyny punkt zatwierdzania/odrzucania propozycji;
- `vla_team/safety/monitor.py` — niezależny monitor runtime;
- `vla_team/reconfiguration/policy.py` — polityka uwzględniająca identified/ambiguous/unknown;
- `vla_team/reconfiguration/roles.py` — przydział i zmiana ról;
- `vla_team/reconfiguration/recovery.py` — independent observation, restriction, degraded mode, safe stop i rollback.

**Testy:** fail-closed, unknown nie powoduje przypisania winy, niezweryfikowana akcja jest blokowana, zmiana roli nie narusza ograniczeń, awaria monitora/komunikacji ma określoną reakcję.

**Odbiór:** polityka wykonywana i oceniana w symulacji, nie tylko zwracająca tekstową etykietę.

### T8 — closed-loop multi-robot simulation (P1)

**Dodać:**
- `vla_team/simulation/world.py`, `dynamics.py`, `sensors.py`, `scheduler.py`, `runner.py`;
- `vla_team/simulation/scenarios/` dla nominal/local/common/ambiguous/unknown/communication loss/shift;
- replay i logowanie propozycji, decyzji safety gate, wykonania i skutku jako oddzielnych zdarzeń.

**Testy:** deterministyczny replay, akcja jednego robota zmienia stan świata i późniejsze obserwacje innych, safety invariants, zakończenie epizodu.

**Odbiór:** pełna pętla observation → proposal → diagnosis → safety/reconfiguration → execution → outcome. Offline pairing musi pozostać osobnym protokołem.

### T9 — runner, statystyka i raportowanie (P1/P2)

**Dodać:**
- `vla_team/experiments/runner.py` i wersjonowane konfiguracje;
- `vla_team/evaluation/metrics.py`, `confidence_intervals.py`, `reports.py`;
- eksport CSV/JSON i wykresów;
- manifest artefaktów oraz identyfikatory runów.

**Testy:** odtwarzanie runu z manifestu, brak nadpisywania wyników, agregacja seedów, poprawne CI i kompletność raportu.

**Odbiór:** wyniki dają się odtworzyć bez ręcznego odgadywania argumentów CLI.

### T10 — CI i higiena zależności (P2)

**Obecne pliki:** `pyproject.toml`, `requirements.txt`, `.github/workflows/python-tests.yml`, `.github/workflows/python-checks.yml`, `.github/workflows/vla-team.yml`.

**Dodać/zmienić:**
- zdefiniować extras `dev` i opcjonalne `smolvla` z wersjami zgodnymi z przetestowanym środowiskiem;
- utrzymać lekki CI rdzenia bez GPU, sieci, kluczy i checkpointów;
- dodać osobny opt-in workflow dla real SmolVLA integration;
- rozdzielić lint/type checks od samego compileall;
- ograniczyć dublowanie pełnych testów historycznej aplikacji w dwóch workflow, bez naruszania jej zależności.

**Testy/odbiór:** czysta instalacja core/dev, szybki CI, pełna regresja repozytorium oraz jawnie opcjonalny test modelu.

## 5. Kolejność zależności

```text
T0: wieloseedowa statystyka obecnego protokołu
 |
T1: potwierdzone offline inference SmolVLA
 |
T2: wspólny kontrakt epizodu i manifest
 |
T3: detektory pojedynczego VLA
 |
T4 + T5: naturalne źródła zależności + zespół/komunikacja
 |
T6: dynamiczna diagnozowalność i estymacja
 |
T7: safety supervisor i rekonfiguracja
 |
T8: closed-loop simulation
 |
T9 + T10: pełna reprodukowalność, ewaluacja i CI
```

Dokumentację i testy kontraktowe można rozwijać równolegle. Nie należy jednak budować polityki rekonfiguracji na niezweryfikowanych założeniach o diagnozie ani deklarować bezpieczeństwa przed closed-loop testami.

## 6. CI i stan w chwili audytu

Na audytowanym HEAD `921ede8bebd9496a59e0158c2d7c19ed90f483cd`:
- `Python checks`: completed / success;
- `Python tests`: completed / success.

Ostatni widoczny `VLA team research core` run zakończony sukcesem dotyczył kodowego commita `1026dcc32b`; późniejsze zmiany do HEAD `921ede8` dotyczyły dokumentacji. Wcześniejsze runy VLA core dla commitów w tej serii również zakończyły się sukcesem.

Zielone CI potwierdza testowalność obecnego rdzenia, nie poprawność rzeczywistego inference, diagnozy przyczynowej, rekonfiguracji ani bezpieczeństwa fizycznego.

## 7. Decyzja wykonawcza — co robić teraz

Najbliższy zakres kodowy powinien być ograniczony do:
1. **T0:** wieloseedowy runner, sparowane metryki i CI dla obecnego syntetycznego modelu;
2. **T1:** rzeczywisty smoke test SmolVLA na zgodnym fixture i poprawiony builder danych;
3. **T2:** minimalny, wspólny manifest epizodu, aby dalsze moduły nie tworzyły niezgodnych formatów.

Dopiero po tym należy rozwijać detektory i realistyczny model zespołu. Nie tworzyć teraz pustych katalogów ani atrap modułów safety/simulation tylko po to, aby drzewo repozytorium wyglądało na kompletne.

## 8. Granice wnioskowania i zakres rozprawy

- Temat, cel, pytanie nadrzędne i zadania Z1–Z8 pozostają określone przez kartę doktorską v1.0.
- Audyt kodu nie jest pełnym systematycznym przeglądem literatury i nie potwierdza oryginalności luki.
- Ujemne różnice joint-minus-marginal w syntetycznym eksperymencie nie dowodzą przewagi w rzeczywistych zespołach VLA.
- Korelacja nie identyfikuje wspólnej przyczyny.
- Offline pairing nie jest closed-loop.
- Etykieta reakcji nie jest wykonaniem rekonfiguracji ani safety case.
- Wynik negatywny dla konkretnego modelu, algorytmu lub hipotezy nie zmienia automatycznie tematu doktoratu.
