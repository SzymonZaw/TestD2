# Master checklist kompletności kodu doktorskiego v1.0

Data: 2026-12-16  
Repozytorium: `SzymonZaw/TestD2`, gałąź `main`  
Temat: **Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**

> Dokument operacyjny do śledzenia kompletności implementacji i dowodów. Status DONE oznacza wyłącznie spełnienie opisanego kryterium w jego zadeklarowanym zakresie. Test jednostkowy nie jest dowodem walidacji fizycznej, a symulacja nie jest dowodem bezpieczeństwa rzeczywistego robota.

## 1. Zasady statusów i dowodów

- **DONE** — istnieje wskazany artefakt, a kryterium akceptacji zostało sprawdzone w zadeklarowanym zakresie.
- **PARTIAL** — istnieje część implementacji lub testów, ale kryterium końcowe nie jest spełnione.
- **BLOCKED** — dalsze wykonanie wymaga brakującego zasobu, danych, decyzji lub walidacji.
- **NOT STARTED** — brak wystarczającej implementacji lub dowodu.

Każde zamknięcie pozycji wymaga: (1) ścieżki do kodu/danych/dokumentu, (2) testu lub artefaktu eksperymentalnego, (3) zapisanej konfiguracji i wersji, (4) jawnego zakresu wniosku. Statusy dotyczą stanu repozytorium na dzień powyżej i muszą być aktualizowane po nowych commitach.

## 2. Rama doktoratu i pytania badawcze

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| TH-01 | Zachować temat, cel, Z1–Z8 i GQ/RQ1–RQ5 zgodnie z kartą; zmiany ramy tylko po jawnej decyzji autora. | DONE | `docs/doctoral-charter-fixed-v1.0.md` |
| TH-02 | Przegląd literatury z reprodukowalną strategią wyszukiwania, kryteriami włączenia/wyłączenia, macierzą porównawczą i analizą bliskich prac; luka potwierdzona dowodami. | PARTIAL | Karta definiuje zakres, ale sama nie dowodzi nowości; potrzebny audyt literatury. |
| TH-03 | Każdy wynik przypisany do RQ i zadania Z1–Z8; rozdzielone wyniki negatywne, ograniczenia i hipotezy. | PARTIAL | Rama istnieje; potrzebna pełna mapa wyników rozprawy. |

## 3. Dane, przechwytywanie i pochodzenie

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| DATA-01 | Wersjonowane epizody, manifesty, ślady online i osobne etykiety offline; ground truth nie może być dostępny diagnozie online. | DONE | `vla_team/episode.py`, `trace_store.py`; testy repozytorium. |
| DATA-02 | Pipeline datasetu RGB temporalnego z przypiętą rewizją, jawnie nazwanymi kamerami i kontrolą metadanych. | PARTIAL | `vla_team/perception_dataset.py`, `scripts/build_temporal_perception_dataset.py`; wynik datasetu należy potwierdzać artefaktem z konkretnego uruchomienia. |
| DATA-03 | Protokół zsynchronizowanego wejścia dla co najmniej dwóch robotów: timestampy, identyfikatory, referencje RGB, SHA-256, niezależne pomiary fizyczne, kontrola skew i odrzucanie GT. | DONE | `vla_team/synchronized_perception.py`, `scripts/diagnose_synchronized_perception.py`, `tests/test_synchronized_perception.py`, `docs/physical-synchronized-perception-protocol-v0.1.md`; DONE dotyczy walidatora/ingestora, nie danych fizycznych. |
| DATA-04 | Rzeczywiste, sparowane i zsynchronizowane nagrania z minimum dwóch fizycznych robotów, wraz z niezależnym kanałem pomiarowym i niezależną anotacją offline. | BLOCKED | Repozytorium nie zawiera obecnie takich nagrań ani potwierdzonych etykiet. |
| DATA-05 | Udokumentowana kalibracja progów detektora na zbiorze kalibracyjnym oddzielonym od testu. | PARTIAL (tooling) | `vla_team/rgb_detector_calibration.py`, `scripts/calibrate_rgb_detector.py`, `docs/rgb-annotation-and-calibration-protocol-v0.1.md`; brak fizycznego datasetu i wyników empirycznych. |
| DATA-06 | Weryfikacja jakości danych: brakujące klatki, duplikaty, synchronizacja, rozkłady klas, zgodność robotów/kamer, błędy anotacji i raport wykluczeń. | PARTIAL | Walidator anotacji sprawdza schemat, głosy anotatorów, hash, duplikaty i przeciek splitów; brak raportu rzeczywistego datasetu i pełnej kontroli synchronizacji całej sesji. |

## 4. Percepcja RGB i detekcja

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| PER-01 | Ekstrakcja cech RGB i cech temporalnych z jawnie określonym wejściem/wyjściem. | DONE | `vla_team/image_features.py`, `feature_temporal.py`; cechy niskopoziomowe, nie semantyczne. |
| PER-02 | Monitor anomalii akcji i monitor temporalny z testami regresji. | DONE | `vla_team/action_anomaly.py`, `detectors.py`, `feature_temporal.py`. |
| PER-03 | Uruchamianie detektora na rzeczywistych klatkach RGB, a nie tylko odczyt wcześniej zapisanej wartości confidence. | PARTIAL | `vla_team/rgb_perception_pipeline.py` dekoduje RGB i wykonuje rzeczywisty detektor czerwonego markera; to wąski baseline kolorystyczny, nie detektor semantyczny. |
| PER-04 | Jeden end-to-end interfejs RGB → preprocessing → detektor → cechy temporalne → wynik z identyfikatorem modelu i kalibracji. | PARTIAL | `scripts/run_rgb_perception_pipeline.py` łączy dekodowanie klatek, detektor, cechy RGB/temporalne i diagnozę; próg detektora jest konfigurowany, ale wymaga kalibracji na danych zadaniowych. |
| PER-05 | Ocena detektora: precision/recall, FPR przy ustalonym progu, opóźnienie, stabilność temporalna, OOD i przedziały ufności. | PARTIAL (evaluation tooling) | Raport obejmuje precision/recall/F1/FPR/specificity/accuracy, balanced accuracy i Wilson 95% dla recall/FPR; brak fizycznych wyników, latency, OOD i episode-cluster bootstrap. |

## 5. Korelacja błędów i diagnoza

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| DIA-01 | Jawny model lokalnych, wspólnych, niezależnych i out-of-model awarii oraz ich obserwacji. | PARTIAL | Istnieją modele syntetyczne i eksperymentalne; zakres klas wymaga ujednolicenia z danymi VLA. |
| DIA-02 | Diagnoza zbiorowa rozróżnia identified, ambiguous, unknown; nie przypisuje przyczyny, gdy hipotezy są obserwacyjnie równoważne. | DONE | `diagnosability.py`, `probabilistic_diagnosis.py`, `joint_diagnosis.py`, `simulation_diagnosis.py`, `evidence_diagnosis.py`, `multichannel_diagnosis.py`; zakres modeli jest skończony i eksperymentalnie zadany. |
| DIA-03 | Parametry prawdopodobieństwa są estymowane/kalibrowane na danych treningowo-kalibracyjnych, a nie arbitralnie wpisywane. | NOT STARTED | Tabele prawdopodobieństw są obecnie określane przez eksperymentatora. |
| DIA-04 | Ewaluacja identyfikowalności: candidate-set coverage, fałszywa atrybucja, recall lokalnej/wspólnej awarii, unknown/ambiguous rate i OOD recall. | PARTIAL | Są eksperymenty syntetyczne; brak kompletnej walidacji na rzeczywistych śladach VLA. |
| DIA-05 | Połączenie rzeczywistych śladów RGB, VLA, komunikacji i diagnozy w jednym strumieniu czasowym. | NOT STARTED | Moduły istnieją oddzielnie; brak pełnego pipeline'u end-to-end. |
| DIA-06 | Pomiar zależności błędów przy dopasowanej kompetencji marginalnej robotów i odrębne raportowanie korelacji naturalnej, wymuszonej i offline-paired. | PARTIAL | Eksperymenty korelacji syntetycznej istnieją; brakuje walidacji empirycznej VLA na sparowanych robotach. |
| DIA-07 | Porównanie rodzin diagnozy na wspólnych scenariuszach, hipotezach, epizodach i metrykach, z zachowaniem natywnych semantyk wyjścia. | PARTIAL | `vla_team/shared_diagnosis_benchmark.py`, `scripts/run_shared_diagnosis_benchmark.py`, `tests/test_shared_diagnosis_benchmark.py`; generator i sparowany evaluator działają dla joint/marginal na S0–S6 i S8. S7 (open-set) i S9 (temporal) są jawnie pominięte; adaptery pozostałych rodzin diagnozy nadal brak. Protokół: `docs/diagnosis-model-comparison-protocol-v1.0.md`. Wspólny epizod dla joint/marginal, jednokrokowej bramki nadzorczej i alokatora ról: `vla_team/shared_episode_pipeline.py`, manifest `vla-team-research-manifest-0.1`, wynik `vla-team-shared-episode-result-0.1`, testy `tests/test_shared_episode_pipeline.py`. Wielokrokowa integracja syntetyczna została dodana: `vla_team/shared_episode_pipeline.py::run_shared_multistep_pipeline`, `scripts/run_shared_multistep_pipeline.py`, `tests/test_shared_multistep_pipeline.py`, wynik `vla-team-shared-multistep-result-0.1`. Wszystkie polityki supervisora oraz temporalna diagnoza/alokator otrzymują ten sam `SensorEvidenceTrace` na seed. Alokator jest jednak równoległym overlayem analitycznym, nie zmienia komend symulatora; komunikacja i safety są stałe. DIA-07 pozostaje PARTIAL. |

## 6. VLA, checkpoint i inference

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| VLA-01 | Adapter VLA z jawnym kontraktem obserwacji/propozycji akcji i walidacją kształtów. | PARTIAL | `vla_interface.py`, `smolvla_adapter.py`, `smolvla_normalization.py`; bridge zapisuje propozycje, nie wykonuje ich. |
| VLA-02 | Wybrany, wersjonowany checkpoint z SHA-256, konfiguracją, rewizją procesora i manifestem środowiska. | BLOCKED | Nie wskazano zatwierdzonego checkpointu do eksperymentu end-to-end. |
| VLA-03 | Rzeczywiste załadowanie wag i co najmniej jeden powtarzalny inference test na wejściu zgodnym z kontraktem. | BLOCKED | CPU preflight zakończył się `INFERENCE_SKIPPED`; `policy_weights_loaded:false`. |
| VLA-04 | Potwierdzona normalizacja/denormalizacja dla dokładnych kluczy, wymiarów i jednostek użytego checkpointu; test round-trip i brak zgadywania mapowań. | PARTIAL | Guard wykrywa brak canonical keys w bazowym processorze; poprawny mapping dla wybranego checkpointu nie został potwierdzony. |
| VLA-05 | Wieloagentowy runtime z niezależnymi instancjami, zsynchronizowanymi obserwacjami, identyfikatorami robotów i semantyką akcji. | NOT STARTED | Dwie instancje adaptera w bridge nie stanowią jeszcze zweryfikowanego runtime'u dwóch robotów. |
| VLA-06 | Pomiar jakości propozycji, latencji, pamięci i stabilności na ustalonym benchmarku, z poprawnym odniesieniem do akcji referencyjnych. | NOT STARTED | Brak potwierdzonego inference i uzgodnionej semantyki porównania. |

## 7. Rekonfiguracja ról i zadań

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| REC-01 | Allocator ról reaguje na identified/ambiguous/unknown, stosuje histerezę i nie wyklucza robota na podstawie niejednoznacznej diagnozy. | DONE | `vla_team/team_reconfiguration.py` i testy. |
| REC-02 | Decyzja allocator'a jest zintegrowana z pętlą symulatora; owner/standby/hold wpływa na przydział celów sterownika referencyjnego. | DONE | `vla_team/mujoco_team_simulator.py`; wyłącznie symulacja i kontroler referencyjny. |
| REC-03 | Automatyczna diagnoza lokalnego błędu kamery wykorzystuje niezależny kanał pomiarowy w symulacji i przekazuje wynik do allocator'a. | DONE | `vla_team/local_fault_diagnosis.py` i integracja MuJoCo; niezależny kanał jest idealizowanym proxy geometrycznym. |

| REC-04 | Licznik powrotu robota do zespołu rośnie wyłącznie przy kolejnych jednoznacznych czystych diagnozach, pełnej komunikacji i zgodzie safety wszystkich robotów. | DONE (software logic) | `vla_team/team_reconfiguration.py`; test regresyjny utraty komunikacji i veto safety. |
| REC-04 | Przydział uwzględnia kompetencje, dostępność, zasięg, osiągalność, ograniczenia geometryczne, konflikt zasobów i koszt przełączenia. | NOT STARTED | Obecny allocator jest logiczny; nie rozwiązuje pełnego problemu wykonalności zadania. |
| REC-05 | Obsługa rollback, recovery, utraty łączności, konfliktów zadań i degradacji z audytowalnymi powodami. | PARTIAL | Histereza/recovery i fail-closed hold istnieją; pełne rollback i wielozadaniowe konflikty nie są domknięte. |
| REC-06 | Wykazanie przewagi nad baseline'ami: bez diagnozy, diagnoza bez rekonfiguracji, rekonfiguracja bez korelacji, proste OR/voting/hold. | NOT STARTED | Wymaga wspólnego benchmarku i zamrożonych konfiguracji. |
| REC-07 | Decyzja allocator'a wpływa na abstrakcyjne komendy i postęp zadania; sparowane porównanie dynamicznego właściciela ze stałym właścicielem na identycznych dowodach. | DONE (abstract execution model) | `vla_team/reconfiguration_execution.py`, `tests/test_reconfiguration_execution.py`, integracja w `vla_team/shared_episode_pipeline.py::run_shared_multistep_pipeline`. Nie jest to jeszcze integracja z per-robotową dynamiką ani fizyką MuJoCo. |
| REC-08 | Kontrolowane lokalne i wspólne błędy percepcji, dropout skierowanych łączy, veto safety; wspólne ślady dla dynamicznego i statycznego właściciela. | DONE (simulation protocol v0.2; CI pending) | `vla_team/shared_episode_pipeline.py`, CLI `scripts/run_shared_multistep_pipeline.py`, schema `schemas/vla-team-shared-multistep-result-0.2.schema.json`, testy w `tests/test_shared_multistep_pipeline.py`. |
| REC-09 | MuJoCo: lokalny/wspólny dropout niezależnego kanału odległościowego jest reprezentowany jako brak pomiaru; diagnoza zwraca unknown, a supervisor fail-closed zatrzymuje ruch. | DONE (implementation; CI pending) | `vla_team/mujoco_team_simulator.py`, `vla_team/local_fault_diagnosis.py`, `tests/test_mujoco_team_simulator.py`, `tests/test_local_fault_diagnosis.py`. Kanał range to nadal proxy geometryczne, nie fizyczny sensor. |

## 8. Safety i wykonanie akcji

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| SAFE-01 | Fail-closed numeric SafetyGateway z limitami stanu/akcji, delta limits, stale/missing state i replay protection. | DONE | `vla_team/safety_gateway.py` i testy; tylko zadeklarowany zakres numeryczny. |
| SAFE-02 | SafetyGateway weryfikuje rzeczywiste VLA proposals przed ich wykonaniem; niedozwolona propozycja nigdy nie trafia do wykonawcy. | NOT STARTED | MuJoCo gateway filtruje cele kontrolera referencyjnego; VLA proposals pozostają proposal-only. |
| SAFE-03 | Walidacja geometrii, kolizji, osiągalności, dynamiki i ograniczeń zależnych od zadania. | NOT STARTED | Brak pełnego collision checker / modelu dynamiki / constraint validation. |
| SAFE-04 | Niezależne testy adwersarialne granicy wykonawczej: stale, missing, replay, NaN/Inf, błędne mapowanie, utrata komunikacji, przypadki brzegowe. | PARTIAL | Część testów gateway istnieje; pełny zestaw na granicy symulatora/wykonawcy pozostaje do wykonania. |
| SAFE-05 | Formalne uzasadnienie lub weryfikacja własności bezpieczeństwa dla jasno zdefiniowanego modelu i założeń. | NOT STARTED | Obecny gateway nie jest formalnie zweryfikowanym shieldem i nie daje gwarancji fizycznego bezpieczeństwa. |
| SAFE-06 | Rozdzielne logowanie propozycji, decyzji gateway, wykonania, skutku w świecie i wyniku zadania. | PARTIAL | Ślady zawierają część tych statusów; pełny wspólny kontrakt end-to-end nie jest domknięty. |

## 9. Symulator i walidacja fizyczna

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| SIM-01 | Syntetyczny symulator zespołu i eksperymenty lokalnych/wspólnych błędów. | DONE | `team_simulator.py` i eksperymenty w `vla_team/`. |
| SIM-02 | Wizualny symulator 2D do inspekcji scenariuszy i śladów. | DONE | S1 v0.1; model uproszczony, nie fizyka ani semantyczne VLA. |
| SIM-03 | MuJoCo z dwoma robotami, hazardem, renderowanym RGB, dropoutami i logowaniem diagnozy. | DONE | `mujoco_team_simulator.py`; kontroler referencyjny, proxy geometryczne i uproszczony model. |
| SIM-04 | Closed-loop z rzeczywistymi propozycjami VLA, gdzie zatwierdzone akcje zmieniają świat i kolejne obserwacje. | NOT STARTED | Aktualnie VLA nie steruje robotami w pętli. |
| SIM-05 | Powtarzalny benchmark z zamrożonymi scenariuszami, seedami, konfiguracją i artefaktami. | PARTIAL | Są eksperymenty wieloseedowe i artefakty; potrzebny jeden zamrożony protokół całościowy. |
| PHYS-01 | Przechwycenie zsynchronizowanych RGB i niezależnych pomiarów z minimum dwóch fizycznych robotów. | BLOCKED | Brak danych/sprzętowego przechwytywania w repozytorium. |
| PHYS-02 | Walidacja pipeline'u na fizycznych danych z niezależnymi anotacjami i analizą niepewności. | BLOCKED | Nie można zamknąć bez PHYS-01 i procedury anotacji. |
| PHYS-03 | Bezpieczny eksperyment na sprzęcie z zatwierdzonymi limitami, nadzorem i procedurą awaryjną. | BLOCKED | Brak fizycznego wykonawcy i zweryfikowanego safety case. |

## 10. Benchmark, baseline'y i statystyka

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| EVAL-01 | Porównanie OR, majority vote, disagreement, independent verification i prostego hold. | PARTIAL | Część wariantów występuje w eksperymentach; kompletne porównanie na wspólnych danych nie jest zamknięte. |
| EVAL-02 | Baseline'y: no diagnosis/no reconfiguration, diagnosis only, reconfiguration without correlation awareness, proposed method. | NOT STARTED | Potrzebny wspólny interfejs i benchmark. |
| EVAL-03 | Metryki: unsafe proposal, unsafe execution, task success, precision/recall/FPR, false attribution, time-to-detect, hold rate, recovery, communication, latency. | PARTIAL | Wybrane metryki są raportowane w eksperymentach syntetycznych; brak pełnego zestawu. |
| EVAL-04 | Ablacje korelacji, kanałów niezależnych, progów, persistence/hysteresis, niepewności i kosztu rekonfiguracji. | PARTIAL | Istnieją analizy wrażliwości i eksperymenty korelacji; potrzebny kompletny plan ablation. |
| EVAL-05 | Przedziały ufności i statystyka z poprawną jednostką resamplingu (np. whole-seed bootstrap), liczebnościami i mianownikami. | PARTIAL | Zweryfikowany artefakt eksperymentu correlated-channel zawiera whole-seed bootstrap; nie obejmuje jeszcze całego benchmarku. |
| EVAL-06 | Test końcowy na odseparowanym zbiorze i raport bez strojenia na teście. | NOT STARTED | Wymaga zamrożenia danych, progów i protokołu. |

## 11. Reprodukowalność, CI i dokumentacja

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| REP-01 | Każdy eksperyment zapisuje commit, konfigurację, seed, wersje zależności, dataset/model revision i hash artefaktów. | PARTIAL | Manifesty istnieją, lecz należy ujednolicić pola dla wszystkich eksperymentów. |
| REP-02 | Testy jednostkowe/integracyjne dla kontraktów danych, diagnozy, allocator'a, gateway i symulatora. | PARTIAL | Testy są rozbudowane, ale nie oznacza to walidacji fizycznej ani kompletnego end-to-end. |
| REP-03 | CI dla testów i kontroli statycznych; status każdego istotnego commita zapisany i sprawdzony. | PARTIAL | Workflows istnieją; przed zamknięciem każdej pozycji trzeba sprawdzić konkretny run. |
| REP-04 | Jedna komenda/konfiguracja odtwarza eksperyment i generuje maszynowo walidowany raport. | NOT STARTED | Brak zunifikowanego runnera całego benchmarku. |
| REP-05 | Audyt kodu aktualizowany wraz z integracjami i ograniczeniami. | DONE | `docs/doctoral-code-completeness-audit-and-integration-roadmap-v1.0.md`; wymaga dalszych aktualizacji. |
| REP-06 | Każda istotna tabela/figura w rozprawie jest generowana z wersjonowanego artefaktu i skryptu. | NOT STARTED | Należy ustanowić pipeline wyników publikacyjnych. |

## 12. Dowody wymagane do rozprawy

| ID | Artefakt końcowy | Status |
|---|---|---|
| THESIS-01 | Systematyczny przegląd literatury i macierz pokrycia bliskich prac | NOT STARTED |
| THESIS-02 | Formalny model zespołu, awarii, obserwacji i diagnozowalności | PARTIAL |
| THESIS-03 | Udokumentowany protokół i empiryczny pomiar korelacji błędów VLA | PARTIAL |
| THESIS-04 | Reprodukowalne porównanie detektorów indywidualnych i zespołowych | NOT STARTED |
| THESIS-05 | Analiza granic identyfikowalności, w tym przypadków równoważnych obserwacyjnie | PARTIAL |
| THESIS-06 | Metoda reakcji/rekonfiguracji i porównanie z baseline'ami | PARTIAL |
| THESIS-07 | Closed-loop benchmark z rzeczywistym inference VLA albo jawnie uzasadniony zakres symulacyjny | NOT STARTED |
| THESIS-08 | Analiza statystyczna, ablations, ograniczenia i warunki stosowalności | PARTIAL |
| THESIS-09 | Fizyczna walidacja, jeśli autor zamierza formułować twierdzenia o sprzęcie fizycznym | BLOCKED |
| THESIS-10 | Powiązanie wszystkich twierdzeń rozprawy z kodem, danymi, konfiguracją i artefaktem | NOT STARTED |

## 13. Kolejność realizacji i zależności

Kolejność poniżej minimalizuje ryzyko budowania integracji na niezweryfikowanych wejściach. Nie oznacza, że każdy etap musi zakończyć się sukcesem; wynik negatywny lub wykazana nieidentyfikowalność są poprawnym wynikiem badawczym.

1. **P0 — Zamrożenie kontraktów i dowodów:** ujednolicić ObservationPacket/DetectorOutput/Diagnosis/ActionProposal/ExecutionRecord, wersje, timestampy, robot/camera IDs, provenance i rozdzielenie online/offline. Uzupełnić manifest eksperymentu.
2. **P1 — End-to-end RGB detector:** uruchomić jawnie wybrany detektor na rzeczywistych klatkach, dodać preprocessing, kalibrację, temporal aggregation i replay test. Nie używać confidence dostarczonego przez caller jako substytutu wykonania detektora.
3. **P2 — Checkpoint i SmolVLA inference:** wybrać checkpoint, potwierdzić jego processor/normalization keys bez zgadywania, wykonać kontrolowany inference test i zapisać pełny audyt wejść/wyjść. Nie ruszać domyślnego stosu PyTorch/torchvision/TorchCodec środowiska Colab.
4. **P3 — Wieloagentowe ślady i diagnoza:** zsynchronizować RGB, propozycje VLA, komunikację i detektory; zintegrować diagnozę z prawdziwymi śladami; kalibrować prawdopodobieństwa na wydzielonych danych.
5. **P4 — Bezpieczny bridge i wykonalna rekonfiguracja:** podłączyć VLA proposal do walidowanego action mappera i SafetyGateway; dodać geometrię/kolizje/osiągalność; rozszerzyć allocator o możliwości robotów, koszty, rollback i konflikty. Do tego czasu nie wykonywać VLA actions.
6. **P5 — Zamrożony benchmark:** zdefiniować scenariusze, baseline'y, metryki, seed plan, test split, statystykę i automatyczny raport. Wykonać ablations i sensitivity.
7. **P6 — Walidacja fizyczna (warunkowa):** dopiero po dostępności sprzętu, niezależnego pomiaru, zatwierdzonego safety case i procedurze nadzoru. Bez niej wnioski pozostają symulacyjne/offline.

### Główne zależności

- P1 wymaga DATA-02/06 i kalibracyjnego protokołu DATA-05.
- P2 wymaga jawnego checkpointu i poprawnego kontraktu VLA; P3 zależy od P1 i P2.
- P3 zależy od DATA-01/03 oraz DIA-01/02; empiryczna kalibracja wymaga DATA-04 lub innego uzasadnionego zbioru oznaczonego.
- P4 zależy od P2, P3 i SAFE-03/04; reconfiguration-only w symulatorze nie spełnia tego warunku.
- P5 zależy od zamkniętych kontraktów P1–P4 albo od jawnie ograniczonego, symulacyjnego benchmarku.
- P6 zależy od DATA-04, SAFE-03/05 i bezpiecznego sprzętowego wykonawcy.

## 14. Definicja ukończenia kodu doktorskiego

Kod można uznać za kompletny względem deklarowanego zakresu rozprawy dopiero wtedy, gdy:

1. Każde pytanie badawcze ma co najmniej jeden jasno określony eksperyment i wynik.
2. Istnieje odtwarzalny przepływ danych od obserwacji przez VLA/percepcję/diagnozę/safety/rekonfigurację do wykonania albo jawnie uzasadniony i konsekwentnie utrzymany zakres bez fizycznego wykonania.
3. Propozycja, decyzja safety, wykonanie i skutek są osobnymi, audytowalnymi zdarzeniami.
4. Baseline'y, metryki, zbiory i statystyka są zamrożone przed testem.
5. Wyniki można odtworzyć z commitów, konfiguracji i artefaktów.
6. Każde twierdzenie o bezpieczeństwie jest ograniczone do zweryfikowanego modelu, założeń i środowiska.
7. Brak sprzętu fizycznego lub inference VLA jest jawnie traktowany jako ograniczenie, a nie maskowany symulacją lub testem jednostkowym.

**Nie jest warunkiem ukończenia** samo dodanie kolejnych modułów lub zwiększenie liczby testów jednostkowych. Warunkiem jest domknięcie łańcucha dowodowego i eksperymentalnego dla pytań badawczych.

## 15. Najważniejsze blokery na dzień 2026-12-16

1. Brak wykonania detektora na rzeczywistych klatkach RGB w zintegrowanym pipeline.
2. Brak wybranego checkpointu i potwierdzonego SmolVLA inference z audytem normalizacji.
3. Brak rzeczywistych śladów wieloagentowych łączących VLA, percepcję, komunikację i diagnozę.
4. Brak pełnej wykonalności zadaniowej rekonfiguracji oraz geometrycznego/formalnego safety layer.
5. Brak zamrożonego benchmarku porównującego kompletne baseline'y.
6. Brak sparowanych danych fizycznych z dwóch robotów; dlatego nie ma podstaw do twierdzeń o skuteczności fizycznej.

## 16. Powiązane dokumenty

- [Stała karta doktorska](doctoral-charter-fixed-v1.0.md)
- [Protokół porównania modeli diagnozy v1.0](diagnosis-model-comparison-protocol-v1.0.md)
- [Audyt kompletności kodu i roadmapa integracji](doctoral-code-completeness-audit-and-integration-roadmap-v1.0.md)
- [Protokół zsynchronizowanej percepcji fizycznej v0.1](physical-synchronized-perception-protocol-v0.1.md)

---
Ostatnia aktualizacja: 2026-12-16. Statusy są migawką stanu repozytorium, a nie deklaracją ukończenia rozprawy.


### Aktualizacja postępu P1 — 2026-12-16

Dodano `vla_team/rgb_perception_pipeline.py`, `scripts/run_rgb_perception_pipeline.py`, `tests/test_rgb_perception_pipeline.py` i `docs/rgb-perception-pipeline-v0.1.md`. Pipeline czyta rzeczywiste pliki RGB, dekoduje je przez Pillow, oblicza score czerwonego markera, ekstrakt RGB oraz temporalną różnicę cech, a następnie przekazuje detekcje i zsynchronizowane cue niezależnego sensora do istniejącej diagnozy. Testy używają generowanych obrazów i syntetycznych cue; nie są walidacją fizyczną. Detektor jest wąskim baseline'em kolorystycznym, nie rozpoznaje semantycznie hazardów. Temporalne różnice są logowane, ale nie są jeszcze fuzjowane z diagnozą przyczynową. Kalibracja progu i test na rzeczywistych nagraniach pozostają otwarte.


## 12. Architektura i spójność integracji (przegląd 2026-12-16)

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| ARCH-01 | Jednoznacznie odróżnić coarse alarm response od diagnozowalnościowego allocator'a ról. | DONE | `alarm_response.py` jest modułem kanonicznym, `reconfiguration.py` tylko shimem kompatybilności; `team_reconfiguration.py` pozostaje kanonicznym allocator'em; `docs/vla-team-architecture-boundaries-v1.0.md`. |
| ARCH-02 | Opisać granice integracji runner, RGB ingestion i MuJoCo oraz zakazać nieuzasadnionego mapowania alarmu zespołu na tożsamość uszkodzonego robota. | DONE | README i `docs/vla-team-architecture-boundaries-v1.0.md`. |
| ARCH-03 | Workflow CI powinny uruchamiać się przy zmianach modułów zależnych i testów integracyjnych. | PARTIAL | Rozszerzono ścieżki VLA/MuJoCo i dedykowane testy; wymaga potwierdzenia zielonych przebiegów po commitach. |
| ARCH-04 | Konfiguracja zależności deweloperskich powinna być spójna między `pyproject.toml` i `requirements-dev.txt`. | DONE | Opcjonalna grupa `dev` zawiera pytest i Playwright jak plik requirements-dev. |

Zmiany ARCH-01/02 porządkują nazewnictwo i kontrakty, nie łączą jeszcze
fizycznego RGB ingest, TeamMonitoringRunner i MuJoCo w jeden runtime.
DIA-05 pozostaje NOT STARTED, a semantyczny detektor człowieka/awarii
pozostaje poza zakresem obecnego czerwonego baseline'u.


## 13. Wspólny kontrakt diagnozy i replay RGB → allocator (2026-12-16)

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| DIA-05 | Wersjonowany kontrakt diagnozy z walidacją statusu, robot IDs, kroku, czasu, źródła i okna obserwacji; wspólny adapter do allocator'a. | DONE (software contract) | `vla_team/diagnosis_evidence.py` (`DiagnosisReconfigurationPipeline`); testy walidacji i wspólnego wejścia decyzyjnego. |
| INT-01 | RGB pipeline emituje kontrakt diagnozy, a kontrolowany eksperyment przekazuje go do allocator'a. | DONE (offline replay) | `DiagnosisReconfigurationPipeline` → `vla_team/rgb_reconfiguration_experiment.py`; `scripts/run_rgb_reconfiguration_experiment.py`; test lokalnego handoff i niejednoznaczności. |
| INT-02 | MuJoCo używa tego samego kontraktu dla automatycznej diagnozy i wejścia zewnętrznego. | DONE (simulation adapter) | `DiagnosisReconfigurationPipeline` → `mujoco_team_simulator.py` oraz `--diagnosis-evidence-json`; workflow MuJoCo sprawdza integrację. |
| INT-03 | Rzeczywiste dane fizyczne są podłączone do czasu rzeczywistego kontrolera robota. | NOT STARTED | Replay offline nie jest runtime'em sprzętowym; brak sprzętowego transportu, atestacji i egzekucji. |
| PER-05 | Semantyczny detektor zagrożeń zwalidowany na anotowanym zbiorze. | NOT STARTED | Czerwony marker pozostaje wyłącznie baseline'em pikselowym. |

Wynik replay ma status `logical_role_allocation_only_no_robot_actions_executed`.
Łączność i zatwierdzenia bezpieczeństwa są wymaganymi, jawnymi wejściami
per-step; nie są domyślnie uznawane za dostępne lub zatwierdzone.


## 14. Anotacje RGB i kalibracja detektora — 2026-12-16

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| ANN-00 | Generator nieoznaczonego szablonu anotacji z fizycznych capture JSONL, walidacją obrazu i SHA-256. | DONE (tooling) | `scripts/create_rgb_annotation_template.py`, `create_annotation_template`; nie tworzy etykiet. |
| ANN-01 | Wersjonowany schemat anotacji klatki z niezależnymi głosami co najmniej dwóch anotatorów i adjudykacją rozbieżności. | DONE (schema/tooling) | `vla_team/rgb_detector_calibration.py`; testy walidacji etykiet i adjudykacji. |
| ANN-02 | Walidacja plików RGB, SHA-256, duplikatów próbek i powtórzeń obrazu pomiędzy splitami. | DONE (software validation) | Walidator kalibracji; test hash mismatch i split leakage. |
| ANN-03 | Podział train/calibration/test na poziomie całego epizodu bez przecieku. | DONE (split validator) | `vla-team-rgb-episode-split-0.1`; testy walidacji rozłączności i pełnego pokrycia. |
| CAL-01 | Wybór progu na calibration split i raport testu z progiem zamrożonym. | DONE (software method) | `calibrate_red_marker_detector`; CLI i test syntetyczny. |
| CAL-02 | Przekazanie raportu kalibracji do RGB pipeline wraz z calibration ID. | DONE (software integration) | `--calibration-report` w `scripts/run_rgb_perception_pipeline.py`; test metadanych. |
| CAL-03 | Empiryczna kalibracja na fizycznych, podwójnie anotowanych danych. | BLOCKED | Brak fizycznych klatek, anotacji i raportu wynikowego w repozytorium. |
| CAL-04 | Ocena OOD, latencji i niepewności uwzględniającej klastrowanie epizodów. | NOT STARTED | Wilson 95% jest raportowany dla binomialnych recall/FPR; nie zastępuje bootstrapu klastrowego ani testów OOD. |

Narzędzia nie tworzą ani nie anotują danych automatycznie. Status DONE dotyczy
wyłącznie walidatora i metody programowej; nie oznacza empirycznej walidacji
detektora.


## 15. Wspólny benchmark decyzyjny na tych samych epizodach

`vla_team/shared_episode_pipeline.py` tworzy manifest eksperymentu, generuje deterministyczne epizody S0–S6 i S8 oraz zachowuje jeden identyfikator epizodu przez diagnozę joint/marginal, jednokrokową bramkę fail-closed i kanoniczny alokator ról. Etykieta prawdy jest wyodrębniona jako offline-only. Uruchomienie: `python -m vla_team.research_cli shared-episode-pipeline --episodes 100 --seed 17 --output results/shared-episode-pipeline-v0.1.json`.

Zakres jest celowo ograniczony: komunikacja i approvals safety są w tej wersji ustawione jako dostępne/zaakceptowane; supervisor to jednokrokowa bramka, a nie wielokrokowy eksperyment progresu; alokacja jest logiczna, nie wykonuje ruchów. Wcześniejsze wyniki `paired-supervisor` nie są sparowane z tymi epizodami i nie mogą być zestawiane jako takie. Dalsza integracja wymaga adaptera wejścia/odtwarzania dla `SensorEvidenceTrace` oraz wspólnego harmonogramu zdarzeń i ground truth.


## 16. Wielokrokowy wspólny strumień diagnozy, supervisora i rekonfiguracji

Dodano `run_shared_multistep_pipeline` do `vla_team/shared_episode_pipeline.py`
oraz komendę `shared-multistep-pipeline`. Na każdy seed powstaje jeden
`SimulationTrace` i jeden zaszumiony `SensorEvidenceTrace`. Wszystkie pięć
polityk supervisora wykonuje wielokrokową symulację na tym samym obiekcie
dowodowym; diagnoza temporalna i kanoniczny alokator przetwarzają te same
obserwacje krok po kroku. Raport zapisuje episode ID, SHA-256 całego strumienia
i SHA-256 każdej obserwacji, wyniki polityk oraz oddzielne ground truth.

Zakres: synthetic abstract progress simulation; komunikacja jest założona jako
dostępna, a approvals safety jako pozytywne. Decyzje rekonfiguracji są obecnie
rejestrowane równolegle i nie zmieniają komend postępu. Static-role baseline
jest tylko porównaniem liczby zmian ról/hold/exclusions, nie porównaniem task
success. Wniosek o skuteczności wykonawczej rekonfiguracji pozostaje otwarty.

## 11. Plan niskokosztowej realizacji i poziomy walidacji

Szczegółowy plan wykonawczy znajduje się w
`docs/doctoral-low-cost-execution-plan-v1.0.md`. Przyjęto etapowanie:
(A) główny benchmark 3–10 agentów w symulacji, (B) offline VLA na
wspólnych/paired danych, (C) jeden fizyczny demonstrator do walidacji
przechwytywania, komunikacji i bezpiecznego nadzoru, (D) opcjonalnie dwa
fizyczne roboty. Poziomy te nie są zamienne i nie wolno formułować wniosków
o fizycznym zespole na podstawie poziomu A–C.

| ID | Wymaganie i kryterium akceptacji | Status | Dowód / brak |
|---|---|---|---|
| HW-01 | Główny plan eksperymentalny nie wymaga zakupu trzech robotów; rozdziela symulację, offline VLA i fizyczną walidację. | DONE (plan) | `docs/doctoral-low-cost-execution-plan-v1.0.md`; plan nie jest jeszcze wykonanym eksperymentem. |
| HW-02 | Wybrany jeden fizyczny demonstrator z potwierdzonym interfejsem, kamerą/czujnikami, zasilaniem i procedurą awaryjną. | NOT STARTED | Nie wybrano ani nie zweryfikowano konkretnego modelu. |
| HW-03 | Dwa fizyczne roboty do zsynchronizowanego eksperymentu zespołowego. | OPTIONAL / BLOCKED | Możliwe pożyczenie lub dostęp laboratoryjny; nie jest wymagane do rozpoczęcia etapów A–C, ale potrzebne do bezpośrednich twierdzeń o fizycznym zespole. |
| HW-04 | Zatwierdzenie przez promotora, że proporcja symulacja/offline/fizyczna walidacja jest zgodna z wymaganiami rozprawy. | BLOCKED | Wymaga konsultacji akademickiej. |

Statusy HW-01 dotyczą dokumentacji planu, a nie walidacji technicznej. Istniejące statusy PHYS-01/02 dotyczące rzeczywistych danych z minimum dwóch robotów pozostają BLOCKED do czasu pozyskania takich danych. Nie obniżono wymagań dowodowych; zmieniono kolejność i priorytet wydatków.

## 12. Wykonanie decyzji rekonfiguracji w benchmarku abstrakcyjnym

Nowy moduł `vla_team/reconfiguration_execution.py` mapuje decyzje allocator'a na komendy jednego właściciela zadania (`advance`/ `hold`) i aktualizuje wspólny postęp zadania. Benchmark porównuje dynamiczny przydział z właścicielem statycznym na tych samych obserwacjach, diagnozach i warunku bezpieczeństwa. Testy pokrywają handoff po identyfikacji uszkodzonego właściciela, fail-closed dla diagnozy ambiguous/unknown oraz HOLD przy dodatnim/brakującym sygnale bezpieczeństwa.

**Ograniczenie:** to osobny model abstrakcyjnego wykonania zadania, a nie integracja z per-robotowym stanem `team_simulator.py`, dynamiką MuJoCo ani sprzętem. Obecna heurystyka temporalna często nie identyfikuje jednoznacznie lokalnej awarii; wówczas model celowo zatrzymuje zadanie. Wyniki nie mogą być przedstawiane jako dowód przewagi fizycznej rekonfiguracji.

## 13. Kontrolowane czynniki eksperymentalne v0.2

Pipeline obsługuje lokalny primary miss, wspólny primary miss, cross-channel common cause, niezależny dropout skierowanych łączy komunikacyjnych oraz veto safety per robot. Prawdopodobieństwa są jawne i walidowane w zakresie [0,1]. Warunki operacyjne są losowane deterministycznie na podstawie seeda i zapisywane per krok; offline etykiety lokalnych i wspólnych przyczyn nie są przekazywane diagnozie. Dynamiczny i statyczny właściciel są oceniani na tym samym śladzie dowodów, łączności i safety. Przy niedostępności dowolnego skierowanego łącza lub veto dowolnego robota obecna polityka przechodzi w `team_hold`.
Pipeline wylicza również epizodową, sparowaną różnicę dynamiczny minus statyczny (postęp, advance/hold, unsafe attempts i task success) z bootstrapem po parach.

Przykładowe ustawienia CLI i zalecany eksperyment czynnikowy opisano w `docs/doctoral-low-cost-execution-plan-v1.0.md`. Prawdopodobieństwa demonstracyjne nie są kalibracją empiryczną; należy raportować zrealizowane liczby zdarzeń i niepewność.
## 14. Odporność MuJoCo na brak niezależnego pomiaru range

MuJoCo obsługuje `local_range_dropout` i `shared_range_dropout`. Brak pomiaru jest jawnie kodowany jako `None`; agregat zespołowy staje się niedostępny, supervisor zatrzymuje zespół, a lokalna diagnoza nie identyfikuje awarii kamery, jeżeli choć jeden niezależny pomiar w oknie jest niedostępny. Testy obejmują awarię lokalną kamery i range tego samego robota oraz skorelowaną awarię obu kanałów w całym zespole. Nie jest to model kalibrowanego fizycznego czujnika.
