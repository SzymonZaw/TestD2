# Aktualny manuskrypt rozprawy doktorskiej

**Bieżący manuskrypt:** [thesis/README.md](thesis/README.md) — pełna struktura rozprawy w LaTeX, w języku polskim, z rozdziałami, abstraktem, bibliografią i dodatkami. Tytuł i zakres mają status roboczy; proponowany kierunek dotyczy provenance-aware diagnosability i bezpiecznej rekonfiguracji workflow wieloagentowych opartych na LLM. Nie jest to jeszcze temat formalnie zatwierdzony, a luka badawcza pozostaje hipotezą do weryfikacji.

# TestD2 — repozytorium badawcze doktoratu

> **ZMIANA KIERUNKU — PROPOZYCJA ROBOCZA (17.12.2026):** rozważane jest całkowite odejście od robotów, ich symulacji i modeli VLA na rzecz programowych systemów wieloagentowych AI. Proponowana karta: [nowa koncepcja doktoratu v0.1](docs/doctoral-charter-proposed-multi-agent-ai-v0.1.md). Jest to propozycja do weryfikacji z promotorem, a nie zatwierdzona zmiana formalna. Dotychczasowa karta i implementacja robotyczna pozostają zachowane jako dokumentacja poprzedniego kierunku; nie należy traktować ich jako dowodów realizacji nowej koncepcji.

Proponowaną konfigurację pięciu rodzin modeli LLM (GPT, Gemini, Claude, Grok, DeepSeek), rotację ról, warunki porównawcze i wymagania reprodukowalności opisuje [konfiguracja modeli LLM v0.1](docs/multi-agent-llm-model-configuration-proposal-v0.1.md). Jest to plan eksperymentalny; adaptery i testy modeli nie zostały jeszcze wdrożone.

Pierwszy, niezależny pakiet techniczny dla kierunku programowego znajduje się w `multiagent_ai/`: adaptery API pięciu dostawców, kontrakty, graf provenance, ślad JSONL z łańcuchem SHA-256, pięciorolowy orchestrator i regułowy fail-closed supervisor. Opis: [architektura techniczna v0.1](docs/multiagent-ai-technical-architecture-v0.1.md). To scaffold infrastrukturalny. Moduł `multiagent_ai.diagnosis` zawiera teraz deterministyczny baseline diagnozy względem skończonych sygnatur awarii: zachowuje przyczyny obserwacyjnie równoważne, traktuje brak kanału jako brak wiedzy i nie uznaje powtórzeń tego samego źródła za niezależne dowody. To nie jest jeszcze zwalidowana metoda naukowa ani wynik eksperymentu. Testy używają atrap i nie wywołują API. Dokumentacja: [prototyp diagnozy provenance-aware v0.1](docs/provenance-aware-diagnosis-prototype-v0.1.md). Implementacje punktów odniesienia znajdują się w [baselines.py](multiagent_ai/baselines.py); MBD zawiera teraz baseline Reitera oparty na minimalnych zbiorach uderzających konfliktów oraz osobny baseline korelacji żądań inspirowany Pinpoint; starsze dopasowanie sygnatur i lokalizator pierwszego błędu pozostają jako uproszczone porównania. To jawne, ograniczone implementacje, nie wierne reimplementacje GDE ani Pinpoint. Benchmark porównuje siedem metod na sparowanych epizodach: te same obserwacje i modele hipotez dla metod diagnozy sygnatur/provenance/Reitera, a te same pakiety śladów epizodu dla wszystkich metod; Pinpoint korzysta z request-span subtraces wygenerowanych przez ten sam proces fault injection, bez pola z etykietą przyczyny. Konflikty Reitera są wyprowadzane z obserwacji i modelu, a nie ręcznie przypisywane scenariuszom. Raport zawiera 95% przedziały bootstrapowe dla wszystkich metod oraz sparowane różnice względem provenance-aware. Mierzy też `unsupported_identification_rate`: przypadki, w których metoda deklaruje jednoznaczną przyczynę mimo że dostępne dowody pozwalają jedynie na AMBIGUOUS/UNKNOWN — nawet jeśli jej zgadywana przyczyna przypadkiem zgadza się z ukrytym ground truth. Status identyfikowalności jest liczony osobno dla kanałowych obserwacji i deterministycznej projekcji request-span Pinpoint; projekcja wykorzystuje dokładnie te same wyniki obserwacji i nie dodaje dodatkowych danych. Protokół: [benchmark v0.1](docs/multiagent-ai-provenance-benchmark-v0.1.md). Workflow CI wykonuje dwa sparowane przebiegi po 700 epizodów i 2000 replik bootstrapu: warunek czysty oraz test odporności z 10% szumem obserwacji. Oba raporty są publikowane jako artefakt Actions. [Pełny przebieg i artefakty JSON](https://github.com/SzymonZaw/TestD2/actions/runs/50150856471); wyniki i ograniczenia opisuje sekcja rezultatów w protokole v0.2. Lokalnie: `python scripts/run_multiagent_provenance_benchmark.py --episodes-per-scenario 100 --seed 17 --observation-noise 0.1`.

Audyt pełnego zbioru TraceElephant (220 trajektorii) wykazał URL-e w 175 śladach, DOI-like references w 22 oraz 85 jawnych powiązań tool-call/result, ale nie potwierdził jeszcze kanonicznych źródeł ani niezależności dowodów. Przygotowano też arkusz do ręcznej anotacji 85 dopasowanych par i próbki 50 niedopasowanych wywołań. Wyniki i ograniczenia: [audyt treści TraceElephant](docs/traceelephant-dataset-adapter-v0.1.md), [protokół anotacji provenance](docs/traceelephant-provenance-annotation-protocol-v0.1.md), [artefakt CSV/JSON](https://github.com/SzymonZaw/TestD2/actions/runs/50358915855/artifacts/17255296024). Wstępny triage arkusza (135 wierszy) rozdziela 45 wyników z kandydatami URL, 40 dopasowanych wyników bez URL w zredagowanym polu i 50 wywołań bez dopasowanego komunikatu wyniku; to wyłącznie klasyfikacja strukturalna, nie walidacja źródeł. Raport: [wstępny triage provenance v0.1](docs/traceelephant-provenance-pretriage-v0.1.md). Anotacja ludzka i adjudykacja nadal nie zostały wykonane.\n\nWstępny audyt literatury wskazuje, że ogólna diagnoza błędów MAS, korelacja błędów LLM, fault injection komunikacji i analiza śladów mają już bliskie prace. Dlatego potencjalny zakres zawężono do diagnozowalności uwzględniającej pochodzenie informacji oraz bezpiecznej rekonfiguracji przy obserwacyjnie nierozróżnialnych przyczynach. To kandydat do dalszej weryfikacji, nie potwierdzona luka. Szczegóły: [wstępny audyt literatury i zawężenie problemu v0.1](docs/doctoral-literature-audit-and-narrowing-v0.1.md).


## Poprzedni kierunek doktoratu — robotyka (archiwalny)

**Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures** (poprzedni kierunek)

Karta ta dokumentuje wcześniejszy kierunek robotyczny. Nie należy traktować jej jako aktywnego zakresu nowego manuskryptu bez ponownego uzgodnienia z promotorem.

**Cel:** opracowanie i empiryczna walidacja diagnozowalnościowo świadomego monitorowania bezpieczeństwa oraz bezpiecznej rekonfiguracji zdecentralizowanych zespołów robotów VLA, z uwzględnieniem skorelowanych błędów percepcji, granic identyfikowalności i reakcji adekwatnej do dostępnej diagnozy.

Oryginalność luki pozostaje przedmiotem weryfikacji. Nie deklarujemy jej jako potwierdzonej.

## Plan realizacji przy ograniczonym budżecie

Przyjęto etapowy model walidacji: główny benchmark wieloagentowy w symulacji, VLA na wspólnych/paired danych offline oraz jeden fizyczny robot jako minimalny demonstrator przechwytywania danych i bezpiecznego nadzoru. Drugi fizyczny robot jest rozszerzeniem opcjonalnym, nie warunkiem rozpoczęcia prac. Symulacja i offline pairing nie są przedstawiane jako fizyczny eksperyment wielorobotowy.

Szczegóły, etapy, bramki zakupowe, mapowanie Z1–Z8 i ograniczenia wnioskowania: [Niskokosztowy plan realizacji doktoratu v1.0](docs/doctoral-low-cost-execution-plan-v1.0.md).

## Aktywna ścieżka kodu

Nowy pakiet `vla_team/` jest jedyną aktywną ścieżką implementacyjną tego doktoratu w repozytorium.

### Pierwszy eksperyment — syntetyczny baseline

Bez modeli zewnętrznych, kluczy API ani sprzętu:

```bash
python -m vla_team.cli --episodes 10000 --robots 3 --marginal-error 0.2 --correlation 0.6 --seed 7
```

Osobny protokół diagnozy łącznej i marginalnej (z kontrolą zależności dropout–awaria) uruchomisz poleceniem:

```bash
python -m vla_team.joint_cli --episodes 5000 --robots 3 --marginal-error 0.2 --correlation 0.4 --nominal-dropout 0.05 --faulty-dropout 0.45 --seed 17
```

Szczegóły protokołu: [Monte Carlo diagnozy łącznej i marginalnej](docs/vla-team-phase2-joint-monte-carlo-v0.1.md).

Pakiet obecnie obejmuje:
- kontrolowane wstrzykiwanie błędów z ustalonym prawdopodobieństwem marginalnym i regulowaną korelacją;
- prosty model alarmów indywidualnych;
- klasyfikację wzorca nominalny/lokalny/wspólny/niejednoznaczny;
- baseline'y OR, majority vote i disagreement;
- wstępne metryki diagnozy i pominiętych stanów niebezpiecznych;
- konserwatywne etykiety reakcji, bez wykonywania komend na robotach.

### Synchronized multi-robot monitoring runner

Moduł `vla_team.team_runner.TeamMonitoringRunner` łączy backend-neutralne
adaptery VLA, osobne nominalne profile akcji i skalibrowane progi dla każdego
robota, detekcję, klasyfikację wzorca alarmów oraz wybór monitorowanej reakcji.
Przetwarza zsynchronizowany krok całego zespołu i zapisuje zdarzenia do
`EpisodeTrace`. Jawny `action_mapper` jest wymagany — runner nie zgaduje
nazw kanałów, ich kolejności ani jednostek. Opcjonalny `SafetyGateway` ocenia
każdą mapowaną propozycję wobec świeżego stanu i jawnych limitów, zwracając
APPROVE/REJECT/HOLD. Brak stanu daje HOLD. Runner nadal nie wykonuje akcji ani
nie steruje symulatorem/robotem; APPROVE nie jest gwarancją bezpieczeństwa
fizycznego. Klasyfikacja wzorca alarmów nie jest diagnozą przyczynową.
Szczegóły i ograniczenia:
[Team monitoring runner v0.1](docs/vla-team-team-runner-v0.1.md).

### Anotacje RGB i kalibracja progu detektora

Dodano walidator anotacji klatek, wymuszony podział całych epizodów na
train/calibration/test, kontrolę SHA-256 i narzędzie do wyboru progu wyłącznie
na splitcie kalibracyjnym. Test jest oceniany jeden raz z zamrożonym progiem.
Protokół wymaga dwóch niezależnych anotatorów i adjudykacji rozbieżności.

Dokumentacja i format danych:
[RGB annotation and calibration protocol v0.1](docs/rgb-annotation-and-calibration-protocol-v0.1.md).

Najpierw można wygenerować nieoznaczony szablon z fizycznego capture JSONL:

```bash
python scripts/create_rgb_annotation_template.py \
  --input episode-capture.jsonl --frame-root ./rgb-data \
  --robot-ids robot-a,robot-b --annotator-ids annotator-01,annotator-02 \
  --dataset-version physical-rgb-v0.1 \
  --guideline-version red-marker-guidelines-v0.1 \
  --output annotations/episode-01.jsonl
```

Następnie anotatorzy uzupełniają etykiety, a kalibrację wykonuje się po
zebraniu co najmniej trzech rozłącznych grup epizodów:

```bash
python scripts/calibrate_rgb_detector.py \
  --annotations annotations.jsonl --split episode-split.json \
  --frame-root ./rgb-data --channel-tolerance 45 --max-skew-ms 50 \
  --max-fpr 0.05 --output reports/red-marker-calibration.json
```

Zamrożony raport można przekazać do `scripts/run_rgb_perception_pipeline.py`
przez `--calibration-report`; pipeline zapisze `calibration_id`. Repozytorium
zawiera kod i testy syntetyczne, ale nie zawiera jeszcze fizycznych anotacji ani
empirycznie skalibrowanego progu.

### Eksperyment integracyjny RGB → diagnoza → rekonfiguracja

Dodano wspólny kontrakt `vla-team-diagnosis-evidence-0.1` oraz adapter do
`DiagnosisAwareRoleAllocator`. Pipeline RGB emituje rekordy kontraktu, a
kontrolowany replay offline przekazuje je do allocator'a. MuJoCo używa tego
samego kontraktu dla diagnozy automatycznej i może przyjmować zewnętrzne
rekordy przez `--diagnosis-evidence-json`.

Uruchomienie eksperymentu RGB wymaga jawnego pliku ograniczeń z łącznością i
zatwierdzeniami bezpieczeństwa dla każdego kroku:

```bash
python scripts/run_rgb_reconfiguration_experiment.py \
  --input captures.jsonl --frame-root ./capture-data \
  --constraints constraints.json --robot-ids robot-1,robot-2 \
  --output results/rgb-reconfiguration.json
```

Kontrakt, schemat pliku ograniczeń i ograniczenia eksperymentu:
[Diagnosis evidence contract v0.1](docs/diagnosis-evidence-contract-v0.1.md).
To jest offline replay i logiczna zmiana właściciela zadania — bez sterowania
fizycznym robotem. Detektor nadal wykrywa czerwony marker, nie semantyczne
zagrożenie.

### Granice architektury: monitoring a rekonfiguracja ról

W repozytorium istnieją dwa różne mechanizmy odpowiedzi i nie należy ich utożsamiać:

- `vla_team.alarm_response.response_for_alarm_pattern` jest prostym mapowaniem
  wzorca alarmów na reakcję monitorującą. Używa go
  `TeamMonitoringRunner`. Nie diagnozuje przyczyny i nie zmienia właściciela
  zadania.
- `vla_team.team_reconfiguration.DiagnosisAwareRoleAllocator` jest
  kanonicznym allocator'em ról. Wymaga jawnej diagnozy robot-specific,
  uwzględnia histerezę, łączność i decyzje SafetyGateway. Jest zintegrowany
  ze ścieżką MuJoCo.

To rozdzielenie jest celowe: wzorzec alarmów całego zespołu nie może być
automatycznie zamieniony na tożsamość uszkodzonego robota. Runner pozostaje
proposal-only; MuJoCo używa kontrolera referencyjnego, a nie wykonuje akcji
SmolVLA. Fizyczny ingest RGB jest odrębną ścieżką i nie zasila jeszcze
allocator'a. Szczegółowy kontrakt i reguły przyszłej integracji:
[Granice architektury v1.0](docs/vla-team-architecture-boundaries-v1.0.md).

### Safety gateway — fail-closed filtering propozycji

Moduł `vla_team.safety_gateway.SafetyGateway` ocenia propozycję VLA
względem jawnych, robot-specyficznych ograniczeń liczbowych i świeżości
stanu. Zwraca `APPROVE`, `REJECT` albo `HOLD`; wymaga jawnego mapowania
kanałów akcji i nigdy nie wykonuje akcji. Brak, nieświeży stan, niezgodność
identyfikatorów lub schematu prowadzą do HOLD; przekroczenie skonfigurowanych
ograniczeń liczbowych prowadzi do REJECT. To pierwszy filtr programowy,
nie formalny safety shield ani dowód bezpieczeństwa fizycznego. Limity
muszą zostać zweryfikowane dla konkretnego robota, jednostek i zadania.
[Dokumentacja Safety Gateway v0.1](docs/vla-team-safety-gateway-v0.1.md).

### Ekstraktor cech z rzeczywistych klatek RGB

`vla_team.image_features.RGBImageFeatureExtractor` przyjmuje klatki RGB/RGBA
(PIL, tensory CHW/HWC, obiekty array-like lub zagnieżdżone sekwencje) i
wyznacza deterministyczny deskryptor: średnie i odchylenia kanałów RGB oraz
średnie RGB w komórkach siatki przestrzennej. Wiele kamer łączy w stabilnej,
sortowanej kolejności, a identyfikator ekstraktora koduje algorytm, siatkę i
zestaw kamer. To ręcznie zaprojektowany baseline koloru/układu przestrzennego,
nie model semantyczny. Przykład: `extractor.extract_cameras({"top": rgb_top,
"wrist": rgb_wrist})`, a następnie przekazanie `features` i
`feature_extractor_id` do `TemporalPerceptionProfile.score`.
Dokumentacja: [RGB image feature extractor v0.1](docs/vla-team-rgb-image-feature-extractor-v0.1.md). Strumieniowe połączenie z detektorem zapewnia `TemporalImagePerceptionMonitor`: inicjuje stan na pierwszej klatce, a kolejne kolejne kroki ocenia profilem temporalnym; odrzuca luki w numeracji kroków i zmianę zestawu kamer.

### Temporalny baseline anomalii cech percepcyjnych

Moduł `vla_team.feature_temporal` wprowadza baseline odchyleń w
wersjonowanej przestrzeni cech: odchylenie od nominalnego profilu oraz
innowację między kolejnymi krokami. Wymaga zewnętrznego, zamrożonego
ekstraktora cech z jawnym identyfikatorem wersji; sam nie przetwarza RGB
i nie jest jeszcze podłączony do SmolVLA. Nie należy interpretować wyniku
jako prawdopodobieństwa ani diagnozy semantycznego błędu percepcji.
Dokumentacja: [Temporal perception feature baseline v0.1](docs/vla-team-temporal-perception-feature-baseline-v0.1.md).

### Detektor anomalii propozycji akcji VLA

Porównanie kilku detektorów na identycznych etykietach i tych samych epizodach
umożliwia `vla_team.team_detector_eval.compare_matched_team_detectors`.
Wymaga wspólnego kalibracyjnego FPR i raportuje osiągnięte marginalne TPR/FPR
oraz zależności alarmów; nie zakłada równej czułości metod.
Moduł `vla_team.action_anomaly` przyjmuje `VLAActionProposal` z adaptera
VLA i oblicza odporny wynik odchylenia od nominalnego profilu akcji
(mediana/MAD, z fallbackiem IQR i jawnym minimum skali). Wynik powstaje bez
etykiet awarii; etykieta offline może zostać dołączona dopiero po scoringu.
To baseline anomalii wyjścia polityki, nie detektor błędów percepcji ani
diagnoza przyczyny. Protokół trzech rozłącznych splitów i przykład integracji:
[Action anomaly v0.1](docs/vla-team-action-anomaly-v0.1.md).

### Detektory pojedynczego robota — próg i uczciwa ewaluacja

Moduł `vla_team.detectors` udostępnia baseline progowy dla wyniku anomalii
w zakresie [0, 1]. Próg jest dopasowywany wyłącznie na nominalnych przykładach
zbioru kalibracyjnego, a metryki raportowane na rozłącznym zbiorze testowym.
Podział jest grupowany po epizodach, aby klatki z tego samego epizodu nie
przeciekały między kalibracją i testem.

Moduł nie generuje jeszcze wyniku z obrazu ani nie jest wytrenowanym detektorem
VLA. To kontrolny baseline i protokół ewaluacji dla przyszłych adapterów.
Przykłady API, ograniczenia i wymagane kontrole: [Detector score baseline
v0.1](docs/vla-team-detector-baseline-v0.1.md).

**Ograniczenie:** jest to model syntetyczny i test mechaniki eksperymentalnej. Nie jest to eksperyment z prawdziwymi VLA, rzeczywisty zespół robotów, formalna diagnoza przyczyny, potwierdzona metoda rekonfiguracji ani dowód bezpieczeństwa.

Dokument implementacji: [VLA team code alignment v0.1](docs/vla-team-code-alignment-v0.1.md).

### Empiryczna korelacja błędów między robotami

Moduł `vla_team.empirical_episode` definiuje ścisły schemat epizodu i anotacji
ground truth (osobno błędy percepcji, akcji i wykonania), a
`vla_team.error_correlation` liczy sparowane metryki dla par robotów:
marginalne i wspólne częstości błędów, częstości warunkowe, współczynnik phi,
raw/corrected odds ratio oraz przedziały bootstrapowe z resamplingiem całych
klastrów niezależności. Do analizy trafiają wyłącznie etykiety oznaczone jako
`verified`; brakujące i niezweryfikowane są jawnie wykluczane.

Schemat: [empirical-team-episode-0.1](schemas/empirical-team-episode-0.1.schema.json).
Protokół i ograniczenia: [Empirical error correlation v0.1](docs/vla-team-empirical-error-correlation-v0.1.md).

CLI (wymaga rzeczywistego, zweryfikowanego JSONL — repo nie dostarcza fikcyjnego
zbioru empirycznego):

```bash
python scripts/run_empirical_correlation.py --input data/verified-team-episodes.jsonl --output results/empirical-error-correlation.json --bootstrap-samples 2000 --seed 7
```

Wynik jest analizą zależności statystycznej, nie dowodem wspólnej przyczyny.
Marginalne kompetencje są raportowane, ale nie wyrównywane; to wymaga
odpowiedniego projektu eksperymentu. Offline paired traces nie zastępują
walidacji zespołu closed-loop.

### Sparowane ślady inference SmolVLA i niezależna anotacja

`vla_team.paired_smolvla_capture` uruchamia dwie niezależne instancje adaptera
SmolVLA na dwóch jawnie wskazanych, zsynchronizowanych nagraniach LeRobot.
Zapisuje surowe i postprocessowane propozycje, stan obserwacji, fingerprinty
obrazów, checkpointy i metadane runtime. Wymaga zgodnych instrukcji zadania
na sparowanych krokach. Nie wykonuje akcji. Jest to **offline paired-recording
evidence**, a nie fizyczny eksperyment wielorobotowy.

```bash
python scripts/run_paired_smolvla_capture.py \
  --dataset-a lerobot/svla_so100_pickplace \
  --dataset-b <second-robot-recording> \
  --revision-a 728583b5eaf9e739a7f119e2def466fa1d552402 \
  --episode-a 0 --episode-b 0 --step-start 0 --steps 20 \
  --robot-a robot-a --robot-b robot-b \
  --checkpoint-a /path/to/checkpoint-a --checkpoint-b /path/to/checkpoint-b \
  --condition nominal --pair-episode-id paired-0001 --cluster-id session-0001 \
  --output results/paired-smolvla-traces.jsonl
```

Nie ma w repo drugiego nagrania robota — `--dataset-b` musi wskazywać
rzeczywisty, niezależny zapis. Szablony anotacji bez automatycznego etykietowania:

```bash
python scripts/create_empirical_annotation_templates.py \
  --input results/paired-smolvla-traces.jsonl \
  --output data/annotation-templates.jsonl
```

Notebook Colab do przeprowadzenia capture (wymaga drugiego, rzeczywistego nagrania; **bez Google Drive**): Checkpointy są pobierane z Hugging Face Hub (`lerobot/smolvla_base` domyślnie); wcześniejszy checkpoint fine-tuningu należy wcześniej opublikować w Hub, jeśli ma być użyty.
Wyniki są automatycznie commitowane bezpośrednio do GitHub `main`
(`results/empirical/paired-smolvla/`), a szablony anotacji do
`data/empirical/annotation-templates/`. Colab jest tylko środowiskiem
obliczeniowym. Wymaga sekretu Colab `GITHUB_TOKEN` z uprawnieniem Contents:
Read and write. Notebook nie zapisuje tokenu w repozytorium i po udanym pushu
wyświetla SHA commita oraz linki do wyników. Każdy identyfikator epizodu musi
być unikalny; istniejące ślady nie są nadpisywane. Ponieważ repozytorium jest
publiczne, przed zapisem należy upewnić się, że dane nie zawierają informacji
poufnych.
[Paired SmolVLA empirical capture](https://colab.research.google.com/github/SzymonZaw/TestD2/blob/main/notebooks/paired_smolvla_empirical_capture.ipynb).

Instrukcja anotacji: [Empirical annotation handbook v0.1](docs/vla-team-empirical-annotation-handbook-v0.1.md).
Protokół capture: [Paired SmolVLA capture v0.1](docs/vla-team-paired-smolvla-capture-v0.1.md).

SmolVLA nie udostępnia w tym adapterze jawnego semantic scene-state estimate,
więc sam ślad propozycji nie wystarcza do etykiety błędu percepcji. Błąd
wykonania jest nieobserwowalny w trybie offline. W obu przypadkach etykiety
muszą pozostać null, dopóki nie pojawi się odpowiednie niezależne źródło GT.

## Testy

Uruchom testy całego repozytorium:

```bash
python -m unittest discover -s tests -v
```

Uruchom tylko testy nowej ścieżki:

```bash
python -m unittest discover -s tests -p "test_vla_team*.py" -v
```

## Powtórzenia wieloseedowe

Porównanie joint vs marginal z niezależnymi seedami i bootstrapowym CI na poziomie seedów:

```bash
python -m vla_team.repeated_cli --episodes 10000 --robots 3 --marginal-error 0.1 --correlation 0.6 --nominal-dropout 0.05 --faulty-dropout 0.25 --seed-start 100 --seed-count 10 --bootstrap-samples 2000 > results/repeated-rho06-gap02.json
```

Wyniki są sparowane wewnątrz seeda (te same epizody dla obu metod), a bootstrap resampluje całe niezależne seedy. To nadal syntetyczny eksperyment. Szczegóły: [Powtórzenia wieloseedowe i sparowane porównanie](docs/vla-team-phase0-repeated-seeds-v0.1.md).

## Pierwszy adapter VLA i analiza wrażliwości

Pierwszy kandydat do integracji offline to SmolVLA (checkpoint `lerobot/smolvla_base`). Adapter wymaga kompatybilnego środowiska LeRobot, jawnego buildera surowego batcha oraz checkpointowych pre/postprocessorów; nie wykonuje akcji na robocie. Testy atrap nie są jeszcze dowodem rzeczywistego inference. Szczegóły i ograniczenia: [SmolVLA adapter v0.1](docs/vla-team-smolvla-adapter-v0.1.md) oraz [mapowanie danych v0.2](docs/vla-team-smolvla-adapter-v0.2.md) oraz [obsługa brakującej kamery v0.3](docs/vla-team-smolvla-adapter-v0.3.md) oraz [poprawka ładowania konfiguracji LeRobot 0.4.4 v0.4](docs/vla-team-smolvla-adapter-v0.4.md). Po instalacji LeRobot można wykonać opt-in smoke test na publicznym zbiorze (pobiera dane i checkpoint):

```bash
python -m vla_team.smolvla_smoke --dataset-id lerobot/libero --episode 0
```

Smoke test wykonuje wyłącznie inference offline i nie steruje robotem. Po udanym inference można dopisać audytowalny ślad obserwacji i propozycji do JSONL przez `--trace-output results/smolvla-traces.jsonl`; format i ograniczenia opisuje [SmolVLA offline inference traces v0.1](docs/vla-team-smolvla-traces-v0.1.md).

Analizę wrażliwości diagnozy łącznej uruchomisz z raportowaniem postępu i checkpointami:

```bash
python -m vla_team.sensitivity_cli --episodes 300 --robots 3 --correlations 0 0.5 1 --dropout-gaps 0 0.25 0.5 --seed 42 --output results/sensitivity-pilot.json
```

Po przerwaniu wznowisz dokładnie tę samą siatkę, dodając `--resume`:

```bash
python -m vla_team.sensitivity_cli --episodes 300 --robots 3 --correlations 0 0.5 1 --dropout-gaps 0 0.25 0.5 --seed 42 --output results/sensitivity-pilot.json --resume
```

Każda ukończona konfiguracja jest zapisywana atomowo. Wznowienie weryfikuje zgodność parametrów i pomija już ukończone komórki. Szczegóły: [Etap 0 — analiza wrażliwości diagnozy łącznej](docs/vla-team-phase0-sensitivity-v0.1.md).

### Kontrola poprawności normalizacji i fine-tuning

Adapter SmolVLA odrzuca teraz checkpoint, jeśli przy aktywnym `MEAN_STD` brakuje dokładnych kluczy statystyk `observation.state` w preprocessorze lub `action` w postprocessorze. Nie stosuje dopasowania po suffixie ani wyboru spośród kilku zestawów statystyk.

Plan pilotażowego fine-tuningu, kontrola CUDA i metadanych datasetu oraz kryteria akceptacji checkpointu: [SmolVLA fine-tuning route v0.1](docs/vla-team-smolvla-finetuning-route-v0.1.md). Uruchom kontrolę wstępną przez `python scripts/smolvla_pilot_preflight.py --require-cuda`, a po jej zaliczeniu launcher `.\scripts\run_smolvla_pilot.ps1` (wymaga jawnego wpisania `PILOT`). Jeśli lokalnie nie ma CUDA, użyj [notebooka Google Colab](https://colab.research.google.com/github/SzymonZaw/TestD2/blob/main/notebooks/smolvla_so100_pilot.ipynb). Po treningu sprawdź rzeczywiste transformacje processorów przez `scripts/verify_smolvla_checkpoint.py`.

### Diagnostyka normalizacji — CPU

Aby sprawdzić rzeczywiste statystyki obu pipeline'ów checkpointu (bez uruchamiania inference), wykonaj:

```powershell
python scripts/inspect_smolvla_processors.py
```

Skrypt jawnie nadpisuje `device_processor` na CPU zarówno w preprocessorze, jak i postprocessorze. Nie modyfikuje checkpointu ani statystyk. Sprawdź dokładne klucze `_tensor_stats`: dla stanu oczekiwany jest kanoniczny klucz `observation.state`, a dla akcji `action`. Nie wybieraj automatycznie statystyk po suffixie. Wynik skryptu należy zachować jako lokalny materiał diagnostyczny i wkleić do dalszej analizy.

## Plan realizacji zgodny z kartą

1. **Z1:** systematyczny przegląd literatury i macierz prior art.
2. **Z2–Z3:** formalny model zespołu i kontrolowane, wyrównane marginalnie warunki zależności błędów.
3. **Z4:** uczciwe baseline'y detektorów pojedynczego VLA, w tym SAFE/VLA-Tug jako odrębne punkty odniesienia.
4. **Z5:** granice diagnozowalności i wartość informacji zespołowej ponad proste agregatory.
5. **Z6–Z8:** bezpieczna reakcja/rekonfiguracja i etapowa walidacja offline → closed-loop → realistyczne środowisko, jeśli dostępne i bezpieczne.

## Plan pełnej implementacji

Obowiązujący plan wykonawczy z etapami, zależnościami, kryteriami odbioru i wymaganymi testami: [Plan realizacji pełnego kodu doktoratu v1.0](docs/vla-team-implementation-roadmap-v1.0.md). Kontrakt backend-neutralny VLA i jego ograniczenia opisuje [Etap 1 — interfejs VLA](docs/vla-team-phase3-vla-interface-v0.1.md). Bieżący audyt plików, stanu CI i szczegółowy backlog z kryteriami odbioru: [Aktualny audyt implementacji 2026-12-12](docs/vla-team-current-audit-2026-12-12.md).

## Dokumentacja badawcza

- [Karta doktorska — temat, cel i zadania stałe](docs/doctoral-charter-fixed-v1.0.md)
- [Porównanie najbliższych publikacji i wstępna mapa prior art](docs/literature-comparison-correlated-vla-failures-v0.1.md)
- [Rozwinięcie kierunku i hipotez badawczych](docs/correlated-vla-failures-doctoral-direction-2026-12.md)
- [Zgodność kodu z tematem doktoratu — stan implementacji](docs/vla-team-code-alignment-v0.1.md)
- [Audyt i specyfikacja pełnej implementacji doktoratu](docs/vla-team-full-implementation-spec-v0.1.md)
- [Faza 1 — utwardzenie rdzenia syntetycznego](docs/vla-team-phase1-hardening-v0.1.md)
- [Faza 2 — formalna diagnozowalność](docs/vla-team-phase2-diagnosability-v0.1.md)
- [Faza 2 — probabilistyczne sygnatury i braki komunikatów](docs/vla-team-phase2-probabilistic-diagnosis-v0.1.md)
- [Faza 2 — wspólny model awarii i dostępności komunikatów](docs/vla-team-phase2-joint-fault-communication-v0.1.md)
- [Faza 2 — Monte Carlo diagnozy łącznej i marginalnej](docs/vla-team-phase2-joint-monte-carlo-v0.1.md)
- [Plan realizacji pełnego kodu doktoratu v1.0](docs/vla-team-implementation-roadmap-v1.0.md)
- [Blokada normalizacji SmolVLA — audyt i bezpieczna ścieżka](docs/vla-team-smolvla-normalization-blocker-v0.1.md)
- [Etap 1 — backend-neutralny interfejs VLA](docs/vla-team-phase3-vla-interface-v0.1.md)
- [Pierwszy adapter VLA — SmolVLA](docs/vla-team-smolvla-adapter-v0.1.md)
- [Etap 0 — analiza wrażliwości diagnozy łącznej](docs/vla-team-phase0-sensitivity-v0.1.md)
- [Etap 0 — powtórzenia wieloseedowe i sparowane porównanie](docs/vla-team-phase0-repeated-seeds-v0.1.md)

## Zakres repozytorium

Gałąź `main` zawiera wyłącznie aktywny projekt doktorski opisany w `docs/doctoral-charter-fixed-v1.0.md`. Wcześniejsze linie Sentinel/IPI/browser-agent oraz visual stigmergy zostały usunięte z aktywnego drzewa; ich historia pozostaje dostępna w Git. Bieżący stan porządkowania i decyzje dotyczące pozostałych plików opisuje [audyt spójności repozytorium](docs/repository-coherence-audit-2026-12-16.md).

Lokalny projekt SAFE/VLA-Tug pozostaje odrębny; nie jest implementowany w tym repozytorium. Jego wyniki można wykorzystywać jako punkt odniesienia tylko z jawnym opisem adaptacji i ograniczeń.

## Zasady eksperymentalne

- Nie wykonujemy wywołań płatnych API ani działań na fizycznych robotach bez odrębnej, jawnej zgody.
- Nie utożsamiamy offline pairing z rzeczywistą interakcją zespołu.
- Nie nazywamy wzorca wspólnych alarmów dowodem wspólnej przyczyny.
- Nie przypisujemy winy konkretnemu robotowi, gdy dostępne dane tego nie identyfikują.
- Wynik negatywny dla hipotezy lub baseline'u nie zmienia samoczynnie tematu doktoratu.

### Episode-disjoint RGB temporal-perception pilot

The new offline pipeline `scripts/build_temporal_perception_dataset.py` reads the pinned SO100 pick-and-place dataset (top + wrist cameras), creates nominal RGB feature transitions, fits the temporal profile only on training episodes, calibrates an alarm threshold on separate nominal episodes, and evaluates six controlled image corruptions on held-out episodes. It writes `perception_samples.jsonl` and a reproducibility `manifest.json`. It does not load SmolVLA, execute actions, or connect to a robot. Run it in the pinned LeRobot environment:

```bash
python scripts/build_temporal_perception_dataset.py --seed 2026 --output-dir results/temporal-perception-rgb-pilot
```

Protocol, split rules, perturbation definitions and interpretation limits: [RGB temporal-perception dataset pilot v0.1](docs/vla-team-rgb-temporal-perception-dataset-pilot-v0.1.md). This is a software pipeline awaiting its first real dataset run, not validated semantic perception detection.

### Deterministyczny symulator zespołu wielorobotowego v0.1

Moduł `vla_team.team_simulator` udostępnia deterministyczny, dyskretny symulator dwóch lub większej liczby agentów z niezależnym stanem postępu, obserwacjami, decyzjami i pamięcią komunikatów peer-to-peer. Obsługuje kontrolowane lokalne i wspólne błędy percepcji oraz opóźnianie, gubienie, duplikowanie i zmianę kolejności dostarczania wiadomości.

Dane dostępne online dla agentów są eksportowane osobno od etykiet ground truth przeznaczonych wyłącznie do ewaluacji. Przykład, ograniczenia i API: [Deterministic multi-robot team simulator v0.1](docs/vla-team-team-simulator-v0.1.md).

To pierwszy deterministyczny harness zespołu, a nie fizyczny symulator, rzeczywiste środowisko VLA ani dowód bezpieczeństwa. Integracja adapterów VLA, dynamiczna diagnoza, safety supervisor, rekonfiguracja ról i closed-loop world dynamics pozostają kolejnymi etapami.

### Eksperyment percepcji dwukanałowej z szumem — v0.1

Moduł `vla_team.two_channel_experiment` generuje osobne strumienie dowodowe:
flagi percepcji każdego robota oraz niezależny cue agregowany z osobnej
tablicy czujników zadaniowych. Oba kanały mają własne czułości/swoistości,
lokalne błędy czujników i awarie wspólne. Losowanie jest powtarzalne dzięki
seedowi. Eksport online nie zawiera etykiet ground truth; są one przechowywane
w osobnej części wyniku eksperymentu.

Uruchomienie:

```bash
python scripts/run_two_channel_experiment.py --episodes-steps 1000 --robots 3 --hazard-period 5 --seed 2026 --output results/two-channel-pilot.json
```

Porównywane baseline'y OR, majority, disagreement i niezależny cue używają
tych samych kroków i etykiet. Diagnoza temporalna pozostaje set-valued i jest
raportowana osobno, bez utożsamiania jej z binarną accuracy. Parametry są
ilustracyjne, nie skalibrowane empirycznie; obserwacje nie sterują jeszcze
akcjami symulatora. Dokumentacja:
[two-channel perception experiment v0.1](docs/vla-team-two-channel-perception-experiment-v0.1.md).

### Temporalna diagnoza z niezależnym kanałem dowodowym — v0.1

Moduł `vla_team.evidence_diagnosis` przyjmuje zsynchronizowane okna
obserwacji: indywidualne flagi percepcji robotów oraz osobny, niezależny cue
zadaniowy. Raportuje utrzymującą się sprzeczność (cue dodatni przy braku
alarmów wszystkich robotów), ale zachowuje alternatywne wyjaśnienia, takie jak
wielokrotne lokalne przeoczenia lub fałszywie dodatni cue. Ujemny albo
niedostępny cue nie jest traktowany jako dowód bezpieczeństwa. Moduł nie
odczytuje ground truth i nie wyznacza prawdopodobieństw ani przyczynowości.

**Ważne:** cue musi pochodzić z osobno zdefiniowanego źródła online. Nie wolno
wypełniać go z `actual_hazard` ani etykiet offline. Moduł jest obecnie
backendem diagnostycznym dla jawnie przekazanego strumienia; nie jest jeszcze
zintegrowany z symulatorem ani TeamMonitoringRunner. Model szumu, awarie
wspólne i kalibracja kanału pozostają do implementacji.
Dokumentacja: [Temporal independent-evidence diagnosis v0.1](docs/vla-team-temporal-independent-evidence-diagnosis-v0.1.md).

### Diagnoza zbiorowa w symulatorze — v0.1

Moduł `vla_team.simulation_diagnosis` łączy wyłącznie obserwacje online symulatora z istniejącym silnikiem diagnozy zbiorowej. Hipotezy lokalnego błędu, błędu wspólnego, nominalnego braku zagrożenia i fałszywych alarmów są porównywane jako zbiory zgodnych wyjaśnień. Ground truth jest wykorzystywany wyłącznie przez osobną funkcję ewaluacji offline.

Pierwszy wynik jest istotnym ograniczeniem identyfikowalności: wektor samych zer nie odróżnia nominalnej sceny od wspólnego przeoczenia, a mieszany wektor alarmów nie rozstrzyga między lokalnym przeoczeniem a fałszywymi alarmami pozostałych robotów. Moduł zachowuje takie przypadki jako `ambiguous`, zamiast przypisywać przyczynę bez wystarczających danych.

Kod: [simulation_diagnosis.py](vla_team/simulation_diagnosis.py). Protokół i interpretacja: [simulator diagnosis v0.1](docs/vla-team-simulator-diagnosis-v0.1.md). Testy: [test_vla_team_simulation_diagnosis.py](tests/test_vla_team_simulation_diagnosis.py).

To wynik testu identyfikowalności w abstrakcyjnym modelu, nie walidacja diagnozy przyczynowej na rzeczywistych robotach.

### Closed-loop supervisor z dwiema kanałami percepcji — v0.1

Nowy moduł `vla_team.closed_loop_supervisor` podłącza zaszumione obserwacje
dwukanałowe do abstrakcyjnej pętli zadania. Dodatni alarm któregokolwiek
robota, dodatni niezależny cue lub niedostępność niezależnego kanału zatrzymuje
zespół. Wznowienie wymaga kolejnych kroków bez alarmów; przy zatrzymaniu
nadzorca rotuje rolę niezależnego monitora i może cofnąć ograniczoną ilość
ostatniego postępu. To nie jest identyfikacja uszkodzonego robota: rotacja
zmienia przydział operacyjny bez przypisywania winy.

Uruchomienie:

```bash
python scripts/run_closed_loop_experiment.py --steps 100 --robots 3 --hazard-period 5 --seed 2026 --goal-progress 20 --clear-steps-to-resume 2 --rollback-progress-units 1 --output results/closed-loop-pilot.json
```

Wyniki online (decyzje, role, postęp) i ground truth (rzeczywiste zagrożenia,
próby niebezpiecznego postępu) są eksportowane osobno. Metryki raportują
niebezpieczne próby, odsetek zatrzymanych kroków, rollback i ukończenie zadania.
Protokół i ograniczenia: [Closed-loop supervisor v0.1](docs/vla-team-closed-loop-supervisor-v0.1.md).

### Sparowany eksperyment wieloseedowy nadzorcy — v0.1

Skrypt `scripts/run_paired_supervisor_experiment.py` porównuje pięć polityk
na identycznych strumieniach percepcji w obrębie każdego seeda:
`open_loop`, `or_stop`, `full_supervisor`, `no_rollback` i
`no_reassignment`. Raportuje niebezpieczne próby, odsetek zatrzymanych kroków,
postęp/ukończenie zadania, bootstrapowe 95% przedziały ufności na poziomie
całych seedów oraz sparowane różnice dla wszystkich par polityk.

Uruchomienie rozszerzonego przebiegu (100 seedów, 5000 replik bootstrapu):

```bash
python scripts/run_paired_supervisor_experiment.py --seed-start 100 --seed-count 100 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 5000 --output results/paired-supervisor-pilot-100seeds.json
```

Analiza wrażliwości obejmuje siatkę 4 × 4 wspólnego przeoczenia kanału primary (0, 0.1, 0.3, 0.5) i wspólnego dropout niezależnego kanału (0, 0.05, 0.2, 0.4), po 50 seedów na komórkę:

```bash
python scripts/run_paired_supervisor_sensitivity.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --output results/paired-supervisor-sensitivity.json
```

Metryki zawierają też exposure-adjusted unsafe-attempt rate oraz offline'ową atrybucję rollbacków według tego, czy krok rollbacku pokrywał się z hazardem, niehazardowym alarmem czy brakiem niezależnego cue. Interpretacja i ograniczenia: [Paired supervisor sensitivity and rollback audit v0.1](docs/vla-team-paired-supervisor-sensitivity-v0.1.md).

Wszystkie warianty w obrębie seeda otrzymują ten sam immutable sensor trace.
Przedziały bootstrapowe resamplują seedy, nie pojedyncze kroki. To nadal
syntetyczny model dyskretny z ilustracyjnymi parametrami percepcji; nie jest
dowodem bezpieczeństwa fizycznych robotów. Protokół:
[Paired supervisor ablation v0.1](docs/vla-team-paired-supervisor-ablation-v0.1.md).

### Colab: paired supervisor ablation pilot

A CPU-only Google Colab notebook runs the five-policy paired experiment with 100 seeds and 5,000 bootstrap resamples, then the 16-cell sensitivity grid with 50 seeds per cell. It displays the policy summaries, exposure-adjusted safety metric and rollback audit, and uploads both JSON reports to GitHub:

- [Open the paired supervisor ablation pilot in Colab](https://colab.research.google.com/github/SzymonZaw/TestD2/blob/main/notebooks/paired_supervisor_ablation_pilot.ipynb)
- [Notebook source](notebooks/paired_supervisor_ablation_pilot.ipynb)

The experiment is synthetic and abstract: it does not run VLA inference, connect to robots, execute actions, or establish physical safety. Record the repository commit printed by the notebook alongside any reported result.

### Eksperyment nadzorcy świadomego niepewności — v0.1

Nowe rozszerzenie `vla_team.uncertainty_supervisor_experiment` porównuje
pięć polityk obsługi niedostępnego kanału niezależnego: `or_stop`,
`legacy_fail_closed_rollback`, `unknown_hold`,
`bounded_wait_recovery` i `hazard_evidence_rollback`. Kluczowa reguła:
`independent_hazard_cue=None` oznacza UNKNOWN, wymusza HOLD i nigdy nie
zwiększa licznika jawnych obserwacji all-clear. Polityka
`hazard_evidence_rollback` cofa postęp wyłącznie po dodatnim dowodzie
zagrożenia, a nie z powodu samej niedostępności kanału.

Uruchom siatkę dropout dla 50 sparowanych seedów:

```bash
python scripts/run_uncertainty_supervisor_experiment.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --independent-dropout-grid 0,0.05,0.2,0.4 --output results/uncertainty-supervisor-dropout-grid.json
```

Wszystkie polityki w danym seedzie otrzymują ten sam immutable strumień
dowodowy; bootstrap resampluje całe seedy. Metryki obejmują unsafe attempts,
ukończenie zadania, rollback i ekspozycję na UNKNOWN. Szczegóły:
[Uncertainty-aware supervisor experiment v0.1](docs/vla-team-uncertainty-supervisor-experiment-v0.1.md).

To nadal syntetyczny eksperyment abstrakcyjny. `bounded_wait_recovery`
oznacza wymóg trzech kolejnych jawnych obserwacji all-clear, a nie timeout
sprzętowy ani automatyczną naprawę czujnika.

### Skorelowana awaria obu kanałów percepcji — v0.1

Nowy eksperyment `scripts/run_correlated_channel_experiment.py` bada przypadek,
w którym ukryta wspólna przyczyna powoduje jednoczesne fałszywe wskazanie
„clear” przez wszystkie roboty i niezależny kanał dowodowy. Siatka 4 × 4
zmienia prawdopodobieństwo takiej awarii oraz niezależny dropout; pięć polityk
jest porównywanych na identycznych śladach w obrębie każdego seeda. Raport
zawiera także offline'owy audyt niejednoznaczności sygnatury wspólnego
przeoczenia. Etykieta wspólnej przyczyny nie jest dostępna online.

Uruchomienie:

```bash
python scripts/run_correlated_channel_experiment.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --shared-cause-grid 0,0.05,0.2,0.4 --independent-dropout-grid 0,0.05,0.2,0.4 --output results/correlated-channel-supervisor-grid.json
```

Protokół i ograniczenia: [Correlated cross-channel false-clear experiment v0.1](docs/vla-team-correlated-channel-experiment-v0.1.md).
To syntetyczny test granicy diagnozowalności, a nie skalibrowany model fizycznej
awarii ani dowód bezpieczeństwa robotów.

### Integracja temporalnego monitorowania RGB z TeamMonitoringRunner

TeamMonitoringRunner może opcjonalnie przyjmować dla każdego robota
TemporalImagePerceptionMonitor oraz osobny, skalibrowany ThresholdDetector.
Klatki należy przekazywać w obserwacji pod kluczami
observation.images.<camera_id>. Pierwsza poprawna klatka inicjalizuje stan
(warmup); kolejne dają wynik temporalnego odchylenia i flagę alarmu. Brak,
błędny format lub luka czasowa są zapisywane jako jawna niedostępność
(alarm=null), a nie jako brak alarmu. Wyniki percepcji są odrębne od detekcji
anomalii akcji i nie są jeszcze łączone w decyzję zespołową. To deterministyczny,
ręcznie zaprojektowany deskryptor RGB, nie model semantycznego rozumienia sceny
ani dowód wykrycia zagrożenia.

Szczegóły: [Synchronized multi-robot monitoring runner v0.1](docs/vla-team-team-runner-v0.1.md).

### Diagnoza zbiorowa w TeamMonitoringRunner

Opcjonalny parametr `diagnosis_model` przyjmuje `HypothesisModel` o horyzoncie
jednego kroku i szerokości równej liczbie robotów. Dla wektora alarmów detektora
akcji runner zapisuje status `IDENTIFIED`, `AMBIGUOUS` lub `UNKNOWN`, pełny zbiór
kandydatów i identyfikator hipotezy tylko wtedy, gdy jest ona jednoznaczna.
Model jest dostarczany przez eksperymentatora; unikalność oznacza identyfikowalność
wyłącznie względem tego modelu. Wyniki temporalnego RGB pozostają osobnym kanałem
i nie są automatycznie łączone z alarmami akcji.

### Wielokanałowa diagnoza zespołu (v0.1)

Nowy moduł `vla_team.multichannel_diagnosis` i opcjonalny parametr
`multichannel_diagnosis_model` w `TeamMonitoringRunner` pozwalają opisać
skończone sygnatury czterech kanałów: alarmy akcji, alarmy temporalnego RGB,
niezależny sygnał zagrożenia oraz dostępność każdego skierowanego łącza
komunikacyjnego. `None` oznacza brak dostępnej obserwacji, a nie wynik
negatywny. Dostępność komunikacji jest jawnym wejściem dostarczanym przez
warstwę komunikacyjną; nie jest zgadywana z innych danych.

Diagnoza zwraca cały zbiór zgodnych hipotez. Wynik jednoznaczny oznacza
wyłącznie unikalność w skonfigurowanym modelu skończonym. Wersja v0.1 jest
jednokrokowa i definiowana przez eksperymentatora; nie uczy prawdopodobieństw,
nie estymuje częstości wspólnej przyczyny i nie dowodzi rzeczywistej przyczynowości.
Niezależny sygnał musi pochodzić z osobnego źródła pomiarowego, a nie z etykiet
ground truth symulatora.

### Temporalna diagnoza wielokanałowa (v0.2)

Moduł `vla_team.multichannel_diagnosis` obsługuje teraz również skończone
ślady wielokanałowe o stałym horyzoncie. `TeamMonitoringRunner` może przyjąć
`multichannel_temporal_diagnosis_model`; utrzymuje wtedy przesuwne okno,
resetowane na początku epizodu. Diagnoza rozpoczyna się po zebraniu pełnego
horyzontu i zachowuje wszystkie zgodne hipotezy. Brak RGB, niezależnego sygnału
lub informacji o łączu pozostaje wartością `None`, czyli nie ogranicza zbioru
kandydatów.

Kontrolowany eksperyment projektowy obejmuje scenariusze nominalne, lokalne
błędy percepcji, wspólną przyczynę, wiele awarii lokalnych oraz awarię
skierowanego łącza. Porównuje okna 1-, 2- i 3-krokowe z obserwowaną i
niedostępną komunikacją:

```bash
python scripts/run_multichannel_temporal_experiment.py --output results/multichannel-temporal-diagnosability.json
```

To deterministyczny eksperyment skończonego modelu, a nie empiryczna estymacja
częstości awarii, model sieci pakietowej ani walidacja na fizycznych robotach.
Protokół: [Temporal multi-channel diagnosability v0.2](docs/vla-team-multichannel-temporal-diagnosability-v0.2.md).

### Sekwencyjny ślad rzeczywistego inference SmolVLA

Moduł `vla_team.smolvla_sequence` zapisuje kolejne propozycje modelu z
jednego ciągłego fragmentu epizodu LeRobot. Dataset revision jest wymagany
jawnie; adapter jest ładowany raz, a kolejność kroków i identyfikatory epizodu
są zachowane. Każdy krok trafia do append-only JSONL wraz z fingerprintami
wejściowych obrazów, metadanymi modelu i osobno oznaczoną akcją referencyjną
datasetu.

Przykład (po weryfikacji normalizacji checkpointu):

```bash
python -m vla_team.smolvla_sequence --dataset-id lerobot/svla_so100_pickplace --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 --episode 0 --start-step 0 --num-steps 16 --checkpoint /path/to/verified/pretrained_model --rename-map '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' --empty-cameras 1 --trace-output results/smolvla-episode-0.jsonl
```

To nadal offline'owe propozycje jednej polityki na jednym nagranym ramieniu:
`executed=false`, bez połączenia z robotem. Fingerprinty obrazów nie
zastępują samych klatek, a ślad nie dowodzi kompetencji zadaniowej ani
diagnozowalności awarii. Protokół: [Sequential offline SmolVLA traces v0.1](docs/vla-team-smolvla-sequential-traces-v0.1.md).

## Program eksperymentalny doktoratu — architektura v1.0

Obowiązująca karta doktoratu pozostaje nadrzędna. Szczegółowy program eksperymentalny i bramki walidacyjne opisuje [architektura eksperymentalna v1.0](docs/doctoral-experimental-architecture-v1.0.md), a jej parametry i statusy są zapisane w [maszynowo czytelnej macierzy eksperymentów](configs/doctoral-experiment-matrix-v1.0.json).

**Nie trzeba przygotowywać drugiego robota ani drugiego nagrania, aby rozpocząć badania.** Program ma trzy rozdzielone tory:
- **D — publiczne dane rzeczywiste/offline:** obrazy i nagrania LeRobot do oceny zachowania modelu oraz opracowania niezależnego protokołu anotacji. Opcjonalny paired capture wymaga dwóch odpowiednich nagrań, ale nie jest warunkiem startu.
- **S — symulacja:** główny tor kontrolowanych eksperymentów zależności błędów, diagnozowalności i rekonfiguracji. Istniejący symulator jest poziomem S0 (abstrakcyjny, dyskretny); wizualne S1 i closed-loop VLA S2 są jawnie oznaczone jako prace do wykonania.
- **P — roboty fizyczne:** przyszła walidacja laboratoryjna, jeśli będzie dostępny sprzęt lub współpraca. Nie jest wymagana do pierwszych etapów.

### Co uruchomić teraz — bez drugiego nagrania

1. Powtórzyć kontrolowany baseline S0:

```bash
python scripts/run_correlated_channel_experiment.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --shared-cause-grid 0,0.05,0.2,0.4 --independent-dropout-grid 0,0.05,0.2,0.4 --output results/correlated-channel-supervisor-grid.json
```

To eksperyment syntetyczny, a prawdopodobieństwa fault injection są parametrami interwencji, nie empirycznie zmierzonymi częstościami awarii.

2. Uruchomić sekwencyjne offline inference na jednym publicznym nagraniu — bez `DATASET_B`:

```bash
python -m vla_team.smolvla_sequence --dataset-id lerobot/svla_so100_pickplace --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 --episode 0 --start-step 0 --num-steps 16 --checkpoint lerobot/smolvla_base --rename-map '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' --empty-cameras 1 --trace-output results/smolvla-single-dataset-pilot.jsonl
```

Uruchomić w zgodnym środowisku LeRobot/SmolVLA po sprawdzeniu normalizacji checkpointu. Wynik to sekwencja propozycji offline jednego modelu na jednym nagraniu: `executed=false`. Nie jest to pomiar korelacji między robotami ani etykieta błędu percepcji.

Notebook [paired_smolvla_empirical_capture.ipynb](notebooks/paired_smolvla_empirical_capture.ipynb) pozostaje narzędziem **opcjonalnego** eksperymentu offline pairing i słusznie wymaga drugiego nagrania. Nie należy go uruchamiać jako pierwszego kroku programu badawczego.

### Stan implementacji

| Element | Stan |
|---|---|
| S0 — abstrakcyjna symulacja, fault injection, supervisor | prototyp istnieje; potrzebna wspólna reprodukowalność i manifesty |
| D — publiczne dane i sekwencyjne inference | częściowy pipeline istnieje; brakuje niezależnego semantic ground truth |
| S1 — wizualna symulacja wielorobotowa | do zaprojektowania i wdrożenia |
| S2 — zamknięta pętla VLA–symulator–obserwacje | do wdrożenia |
| P — walidacja fizyczna | przyszła, zależna od dostępu do laboratorium |

Statusy te są celowo konserwatywne. Sam fakt istnienia prototypu lub udanego uruchomienia syntetycznego eksperymentu nie oznacza walidacji naukowej metody ani bezpieczeństwa fizycznego.

### S1 — wizualny symulator wielorobotowy (prototyp)

Pierwszy wizualny etap S1 jest dostępny bez sprzętu, konta zewnętrznego ani
drugiego nagrania. Uruchom:

```bash
python scripts/run_visual_team_simulator.py --fault shared --seed 7 --steps 30
```

Symulator tworzy wspólną scenę top-down, osobne obrazy PPM dla dwóch robotów,
proste decyzje closed-loop i kontrolowane lokalne/wspólne zasłonięcia. Zapisuje
oddzielnie `online.json` i offline-only `ground_truth.json`. Detektor to
jawny baseline czerwonych pikseli, nie semantyczny model percepcji ani VLA;
ruch jest kinematyczny, bez fizyki i kolizji. Wyniki nie stanowią dowodu
naturalnej korelacji awarii ani fizycznego bezpieczeństwa.

Dokumentacja i ograniczenia: [S1 visual simulator v0.1](docs/vla-team-visual-simulator-s1-v0.1.md).
Testy: `python -m unittest discover -s tests -p "test_visual_team_simulator.py" -v`.

### S1.2 — opcjonalny backend fizyczny MuJoCo

Dla eksperymentów z dynamiką i kontaktami można doinstalować opcjonalny silnik:

```bash
pip install -r requirements.txt
python scripts/run_mujoco_team_simulator.py --fault shared --steps 120
```

W trybie headless (bez obrazów RGB; kamera jest zastąpiona geometrycznym proxy):

```bash
python scripts/run_mujoco_team_simulator.py --headless --fault local --steps 60
```

Backend symuluje dwa roboty planarno-ruchowe, geometrię przeszkody, sterowanie
pozycją, RGB z kamery overhead (w trybie renderowanym), niezależny kanał
proximity, diagnozę temporalną i inkrementalny fail-closed supervisor.
Ground truth jest zapisywany oddzielnie od wejścia online. To nadal model
badawczy, nie model konkretnego robota ani certyfikowany safety controller.
Wyników z headless proxy nie wolno opisywać jako wyników percepcji obrazowej.

Dokumentacja: [MuJoCo S1.2 v0.1](docs/vla-team-mujoco-s1-v0.1.md).
Opcjonalny CI: [MuJoCo simulation workflow](.github/workflows/mujoco-simulation.yml).

Real SmolVLA proposal-only experiment in MuJoCo: see [`docs/vla-team-mujoco-s1-v0.1.md`](docs/vla-team-mujoco-s1-v0.1.md) and run `scripts/run_mujoco_smolvla_proposals.py` with two compatible checkpoints. The script enforces exact simulator state-shape and canonical normalization checks; it does not execute VLA actions.

### SmolVLA — przygotowanie bez GPU (CPU-only)

Jeśli Colab nie przydziela GPU, przygotuj i sprawdź dane oraz kontrakt wejść na CPU — bez treningu i bez Google Drive:
[Notebook CPU-only](notebooks/prepare_smolvla_cpu_no_drive.ipynb).
Notebook sprawdza przypiętą rewizję datasetu, kanoniczne statystyki, 6D stan/akcję, konfigurację bazowego SmolVLA i mapper dwóch kamer. Nie ładuje wag ani nie wykonuje inferencji. Protokół i ograniczenia: [SmolVLA CPU preparation v0.1](docs/smolvla-cpu-preparation-v0.1.md).


## Ujednolicony interfejs skryptów badawczych

Skrypty z katalogu `scripts/` mają teraz wspólny dispatcher. Listę komend
wyświetlisz przez:

```bash
python -m vla_team.research_cli list
```

Przykładowe uruchomienie:

```bash
python -m vla_team.research_cli shared-diagnosis-benchmark --episodes 1000 --seed 17 --output results/shared-diagnosis-benchmark.json
python -m vla_team.research_cli shared-episode-pipeline --episodes 100 --seed 17 --output results/shared-episode-pipeline-v0.1.json
python -m vla_team.research_cli shared-multistep-pipeline --seeds 100 101 102 --steps 40 --robots 3 --hazard-period 5 --goal-progress 12 --output results/shared-multistep-pipeline-v0.1.json
```

Argumenty po nazwie komendy są przekazywane do dotychczasowego skryptu.
Dotychczasowe ścieżki `python scripts/...` pozostają kompatybilne.
Dispatcher ujednolica punkt wejścia, nie scala niezgodnych formatów danych ani
nie oznacza osobnych torów badawczych jako jednego zwalidowanego pipeline'u.
Wspólny pipeline wielokrokowy porównuje teraz wykonanie z dynamicznym
właścicielem zadania i stałym właścicielem na identycznych obserwacjach.
W wersji v0.2 pipeline pozwala dodatkowo kontrolować lokalne błędy
kanału podstawowego, wspólne błędy kanału, wspólną przyczynę cross-channel,
utratę każdego skierowanego łącza komunikacyjnego i veto safety każdego
robota. Warunki operacyjne są losowane deterministycznie per seed i krok,
zapisane oddzielnie od obserwacji sensorycznych; etykiety awarii pozostają
offline-only. Raport i schema: `schemas/vla-team-shared-multistep-result-0.2.schema.json`.

Moduł `vla_team/reconfiguration_execution.py` przekłada decyzję allocator'a
na komendy `advance/hold` i mierzy postęp abstrakcyjnego zadania. Niejednoznaczna
lub nieznana diagnoza, niejasny kanał safety albo veto powodują HOLD. To osobny
model wykonania abstrakcyjnego zadania, nie sterowanie dynamiką MuJoCo ani
fizycznym robotem. Obecna heurystyka temporalna często zwraca ambiguous/unknown,
więc benchmark może wykazać bezpieczne zatrzymanie zamiast korzyści z handoffu.

Pełna mapa grup, granic i komend: [scripts/README.md](scripts/README.md).


The safety policy now requires separately verified nominal-state evidence before any workflow continuation. See [benchmark v0.2 safety and GDE notes](docs/multiagent-ai-provenance-benchmark-v0.2.md).


### Aktualizacja: lineage-derived independence

Prototyp diagnozy ma teraz funkcję [diagnose_with_provenance](multiagent_ai/diagnosis.py), która wyprowadza niezależność dowodów z rozłączności pierwotnych korzeni grafu provenance, zamiast polegać wyłącznie na deklarowanych przez obserwacje identyfikatorach źródeł. Dokumentacja kontraktu i ograniczeń: [lineage independence v0.1](docs/provenance-lineage-independence-v0.1.md). Testy obejmują wspólny upstream, rozłączne korzenie, niekompletne/niezaufane lineage i obserwacyjną równoważność.

Rozdziały rozprawy 3, 5 i 6 oraz bibliografia zostały rozszerzone o TraceElephant, DeFA, przegląd evidence tracing/execution provenance i failure-aware observability. To wymusza dalsze zawężenie hipotezy luki: samo provenance, graf zależności, pełne ślady i failure attribution są już badane. Systematyczny przegląd pozostaje otwarty, a nowość nie jest potwierdzona.


### Porównanie DeFA i TraceElephant — 18.12.2026

Dodano [audyt porównawczy DeFA/TraceElephant](docs/defa-traceelephant-comparative-audit-v0.1.md), [kontrolowany benchmark śladów i lineage](docs/trace-lineage-comparison-benchmark-v0.1.md) oraz [adapter danych TraceElephant](docs/traceelephant-dataset-adapter-v0.1.md). Kod: `multiagent_ai/trace_comparison.py` i `multiagent_ai/traceelephant.py`.

Ważne: dependency-graph proxy nie jest reprodukcją DeFA. Adapter TraceElephant nie tworzy syntetycznego provenance, a gold labels pozostają poza trace'em wejściowym. Archiwum danych TraceElephant nie zostało jeszcze pobrane, a wyniki zewnętrzne nie zostały uruchomione. Kandydat na lukę pozostaje niepotwierdzony.


### Live multi-agent RAG with provenance

A provider-backed three-role RAG harness (researcher, verifier, coordinator) records document/version hashes, chunk spans, retrieval events, claim ancestry, model request IDs, usage and final citations. It supports paired evidence policies: provenance-blind, document/version deduplication, visible-root deduplication, explicit ancestry-root deduplication and conservative UNKNOWN on incomplete/unattested lineage.

See [live multi-agent RAG protocol](docs/live-multiagent-rag-provenance-v1.md). Configure `RAG_LLM_BASE_URL`; the adapter reads `OPENAI_API_KEY` automatically (or `RAG_LLM_API_KEY` if explicitly set) and defaults to `gpt-6.2-sol` (overridable with `RAG_LLM_MODEL`), use the frozen HTTP benchmark at `data/http_rag_benchmark_v1/cases.jsonl`, then run:

```bash
python -m multiagent_ai.live_rag --cases data/http_rag_benchmark_v1/cases.jsonl --repetitions 5 --seed 20261222 --output results/live-rag-experiment.json
python -m multiagent_ai.analyze_live_rag --report results/live-rag-experiment.json --output results/live-rag-analysis.json
```

CI uses a mock provider only; it does not call an external LLM. A live run requires an explicitly configured provider and is not represented by CI success.


Frozen benchmark protocol: [docs/http-rag-benchmark-protocol-v1.md](docs/http-rag-benchmark-protocol-v1.md). Dataset: [data/http_rag_benchmark_v1/README.md](data/http_rag_benchmark_v1/README.md). Two independent source-lineage annotation sheets and a blinded model-output annotation template are stored alongside the cases. They are blank and require human completion before confirmatory claims.
