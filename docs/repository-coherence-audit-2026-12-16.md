# Audyt spójności repozytorium z tematem doktoratu — 2026-12-16

**Repozytorium:** `SzymonZaw/TestD2`  
**Gałąź:** `main`  
**Nadrzędny dokument:** [stała karta doktorska](doctoral-charter-fixed-v1.0.md)  
**Zakres:** inwentaryzacja plików, punktów wejścia, testów, workflow, zależności i dokumentów.  
**Status:** audyt źródłowy; nie jest zmianą tematu ani decyzją o usunięciu dokumentów formalnych.

## 1. Wniosek

Repozytorium ma jeden zadeklarowany aktywny temat doktoratu, ale jego zawartość nie została jeszcze do niego oczyszczona. Problem nie polega wyłącznie na tym, że istnieją stare pliki. W repozytorium nadal są kompletne, równoległe ścieżki kodu, testów, dokumentacji, zależności i CI dla wcześniejszych programów badawczych. To powoduje, że repozytorium wygląda jak kilka projektów połączonych w jednym miejscu.

Karta doktorska jednoznacznie wyklucza z zakresu rozprawy bezpieczeństwo agentów webowych/IPI, Sentinel, IPI jako osobny program oraz wizualną stigmergię. Te linie nie mogą pozostawać równorzędnymi podprojektami aktywnego repozytorium doktoratu.

**Docelowa zasada:** na gałęzi `main` pozostaje jeden projekt: diagnozowalność i bezpieczna rekonfiguracja zespołów robotów VLA przy skorelowanych błędach percepcji. Git zachowuje historię wcześniejszych prac; nie ma potrzeby utrzymywać ich jako aktywnych katalogów, testów, zależności i workflow w bieżącym drzewie.

## 2. Najpoważniejsza niespójność formalna — dokument rozprawy

Pliki `Doktorat.pdf` i `Doktorat.txt` zawierają inny tytuł i cel rozprawy:

> Ochrona agentów AI wykorzystujących przeglądarki internetowe przed atakami typu Indirect Prompt Injection z uwzględnieniem kontekstu.

To nie jest zwykły prototyp ani stary moduł. `Doktorat.txt` zawiera metrykę rozprawy i dane uczelni/promotora. Jest więc potencjalnie dokumentem formalnym, a nie tylko artefaktem programistycznym.

Jednocześnie `docs/doctoral-charter-fixed-v1.0.md` ustanawia inny temat: **Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**.

**Decyzja autora (16 grudnia 2026 r.):** `Doktorat.pdf` i `Doktorat.txt` są przestarzałymi artefaktami wcześniejszego tematu Sentinel/IPI i nie mają reprezentować aktualnej rozprawy VLA. Usunięto je z `main` wraz z workflow `extract-dissertation.yml`. Wcześniejsza wersja pozostaje w historii Git; repozytorium aktywne nie publikuje już starego tytułu ani metryki rozprawy.

## 3. Inwentaryzacja i decyzje

### A. Aktywny rdzeń doktoratu — ZACHOWAĆ

- `vla_team/` — główny pakiet badawczy.
- `tests/test_vla_team*.py` oraz testy integracyjne bezpośrednio związane z diagnozą, korelacją, reconfiguration, RGB, MuJoCo, VLA i trace.
- `scripts/` — tylko skrypty uruchamiające/analizujące eksperymenty VLA.
- `schemas/` — schematy epizodów VLA i danych zespołowych.
- `configs/doctoral-experiment-matrix-v1.0.json`.
- `results/` — wyłącznie wyniki eksperymentów VLA z manifestem, konfiguracją i pochodzeniem.
- `notebooks/` — tylko przygotowanie/inference/eksperymenty SmolVLA i eksperymenty supervisorów VLA.
- `docs/doctoral-*`, `docs/vla-team-*`, protokoły RGB, diagnozy, synchronizacji, MuJoCo, SmolVLA i powiązane audyty literatury VLA.
- `app.py` — aktualny interfejs Streamlit dla VLA; wywołanie `vla_team.cli` używa argumentów zgodnych z parserem CLI i oczekuje JSON na stdout.
- `pyproject.toml` — pakiet instaluje wyłącznie `vla_team*`; to właściwy kierunek.

### B. Sentinel / browser agents / IPI — USUNĄĆ Z AKTYWNEGO REPOZYTORIUM VLA

Karta doktorska wyklucza ten temat. Zachowywanie pełnego programu w `main` nie jest potrzebne do odtwarzalności, ponieważ Git zachowuje historię commitów. Kandydaci do usunięcia obejmują:

**Kod root-level:** `agent_runtime.py`, `api_usage.py`, `behavior_oracle.py`, `benchmark.py`, `benchmark_scenarios.json`, `browser_adapter.py`, `browser_worker.py`, `canary_manager.py`, `claude_planner.py`, `deepseek_planner.py`, `execution_gateway.py`, `exfiltration_sink.py`, `experiment_metrics.py`, `gemini_planner.py`, `grok_planner.py`, `ifc.py`, `interactive_fixture.py`, wszystkie `ipi_*.py`, `lab_cli.py`, `lab_experiment.py`, `log_importer.py`, `model_router.py`, `openai_planner.py`, `playwright_runner.py`, `policy.py`, `provenance.py`, `provider_request_telemetry.py`, `puzzle_tournament.py`, `readiness_check.py`, `sentinel_core.py`, `sentinel_trap_engine.py`, `statistical_analysis.py` (po potwierdzeniu braku współdzielenia), `trap_lab.py`, `trap_scenarios.json`, `trial_evaluator.py`, `windows_job_sandbox.py`.

**Testy:** `tests/test_agent_*.py`, `test_api_usage.py`, `test_behavior_oracle.py`, `test_benchmark.py`, `test_browser_*.py`, `test_canary_manager.py`, `test_*_planner.py`, `test_exfiltration_sink.py`, `test_experiment_metrics.py`, `test_ipi_*.py`, `test_lab_*.py`, `test_model_router.py`, `test_prototype.py`, `test_provenance.py`, `test_provider_request_telemetry.py`, `test_puzzle_tournament.py`, `test_security_hardening.py`, `test_trap_*.py`, `test_trial_evaluator.py`, `test_url_scope_hardening.py`, `test_windows_job_sandbox.py`.

**Infrastruktura:** `Dockerfile.lab`, `docker-compose.lab.yml`, `.github/workflows/browser-integration.yml`, `.env.example` (zawiera wyłącznie klucze i ustawienia providerów Sentinel), oraz stare workflow/konfiguracje, które służą wyłącznie tym testom.

**Dokumentacja:** dokumenty o IPI, Sentinel, AgentDojo, agentach przeglądarkowych, policy gateway i alternatywnych kierunkach niezgodnych z kartą. Nie usuwać dokumentów literaturowych, które zawierają użyteczne źródła dla VLA; oceniać każdy dokument po treści, nie tylko po nazwie.

### C. Wizualna stigmergia / embodied visual stigmergy — USUNĄĆ Z AKTYWNEGO REPOZYTORIUM VLA

To odrębny, rozbudowany prototyp z własnym modelem świata, eksperymentami, testami, dokumentacją i roadmapą. Karta wyraźnie mówi, że stigmergia nie jest tematem tej rozprawy.

**Kod:** `embodied_visual_stigmergy_*.py`, `visual_stigmergy_*.py`, `visual_stimuli.py` oraz skrypty `scripts/run_visual_stigmergy_*.py`, `scripts/run_visual_team_simulator.py`, `scripts/generate_visual_stimuli.py`.

**Testy:** `tests/test_embodied_visual_stigmergy_*.py`, `tests/test_visual_stigmergy_*.py`, `tests/test_visual_stimuli.py`, `tests/test_visual_team_simulator.py`.

**Dokumentacja:** `docs/visual-*.md`, `docs/embodied-visual-stigmergy-*.md`, `docs/agent-schedule-*.md`, `docs/donor-bank-*.md`, `docs/endogenous-visual-trace-*.md`, dokumenty Gate B–F i dokumenty yoked replay/trace field. Wyjątki wymagają uzasadnienia bezpośrednim związkiem z RQ1–RQ5 lub Z1–Z8.

### D. Pliki wymagające indywidualnej decyzji — NIE USUWAĆ AUTOMATYCZNIE

- `Doktorat.pdf`, `Doktorat.txt`, `.github/workflows/extract-dissertation.yml`: konflikt z aktualną kartą, ale możliwe znaczenie formalne.
- `statistical_analysis.py`, `experiment_metrics.py`, `provenance.py`: nazwy ogólne; usunąć dopiero po sprawdzeniu importów w aktywnym VLA.
- `results/*`: sprawdzić manifest i temat; nie archiwizować wyników VLA tylko dlatego, że mają starszą datę.
- `docs/literature-*.md`: część może zawierać źródła wspólne lub istotne dla Z1; decyzja po treści.
- `vla_team/team_behavior_oracle.py`: pozostawić warunkowo jako evaluator offline; obecny zakres testuje podstawowe inwarianty decyzji, ale nie jest pełną oceną jakości diagnozy ani dowodem bezpieczeństwa.
- `api_usage.py`, `agent_runtime.py`, `behavior_oracle.py` i `docs/legacy-agent-modules-and-vla-boundary-v1.0.md`: nie mają uzasadnienia w aktywnym VLA po usunięciu browser-agent pipeline; powinny odejść razem z tą linią, a nie pozostawać jako mini-projekt.

## 4. Potwierdzone problemy techniczne i wykonane naprawy

### Naprawione w tym audycie

1. `project_check.py` opisywał Sentinel, wymagał Playwright/Chromium i SDK providerów oraz proponował uruchomienie `lab_cli.py` i `readiness_check.py`. Został przepisany na kontrolę środowiska VLA: Streamlit, pandas, Plotly, Pillow, pytest i MuJoCo. Nie wymaga już Playwright ani SDK dostawców.
2. `tests/test_project_check.py` zostały dopasowane do nowego zakresu i sprawdzają, że puste nadpisanie listy modułów jest respektowane.
3. `requirements.txt` zawierał biblioteki dostawców LLM i Playwright związane z dawnym projektem. Usunięto `openai`, `anthropic`, `google-genai` i `playwright`. Pozostawiono zależności aktualnego UI, RGB, testów i MuJoCo.
4. `app.py` jest spójny z `vla_team.cli`: parser przyjmuje argumenty używane przez aplikację, a CLI zwraca obiekt JSON na stdout.

### Potwierdzone problemy wymagające usunięcia lub naprawy

1. `Dockerfile.lab` kopiuje i instaluje `requirements-llm.txt`, którego nie ma w drzewie repozytorium. Build tej starej ścieżki jest uszkodzony. Ponieważ dotyczy Sentinel/browser lab, rekomendacja: usunąć Dockerfile i compose razem z tym programem, nie reaktywować go.
2. `.github/workflows/browser-integration.yml` uruchamia wyłącznie dawny test browser-agent/Sentinel. Po usunięciu Playwright z `requirements.txt` workflow faktycznie zakończył się błędem na kroku instalacji Chromium (run [49889937365](https://github.com/SzymonZaw/TestD2/actions/runs/49889937365)). Nie powinien być częścią CI projektu VLA.
3. `python-tests.yml` i `python-checks.yml` wykonują niemal identyczny pełny zestaw komend. Po oczyszczeniu drzewa należy zostawić jeden workflow pełnego testowania, zachowując osobne workflow dla ciężkiej symulacji MuJoCo i szybkiego rdzenia VLA.
4. `extract-dissertation.yml` automatycznie publikuje tekst z `Doktorat.pdf`; wymaga decyzji z sekcji 2, ponieważ obecny PDF opisuje wcześniejszy temat IPI.
5. `requirements.txt` nie instaluje stosu LeRobot/SmolVLA/PyTorch. To nie jest błąd samego core (który ma pozostać lekki), ale dokumentacja musi wyraźnie rozdzielać wspólne środowisko projektu od osobnego, kontrolowanego przygotowania checkpointu. Nie dodawać bezrefleksyjnie PyTorch do wspólnych zależności ani nie zmieniać wersji domyślnego stosu Colab.
6. `pyproject.toml` nazywa cały pakiet „dependency-free”, mimo że część funkcjonalności wymaga MuJoCo, Pillow lub zewnętrznego stosu LeRobot. Opis powinien dotyczyć wyłącznie rdzenia Monte Carlo albo zostać uogólniony, aby nie sugerować, że cały zestaw modułów jest bez zależności.
7. Dwa workflow pełnego testowania obejmują obecnie także testy niezgodnych linii badawczych. Po usunięciu starych programów trzeba uruchamiać pełną pozostałą suite, a nie tylko `test_vla_team*.py`, ponieważ testy integracyjne VLA mają też nazwy takie jak `test_mujoco_team_simulator.py`, `test_team_reconfiguration.py`, `test_synchronized_perception.py` i `test_diagnosis_evidence_integration.py`.

## 5. Spójność architektury VLA — problemy wewnątrz aktywnego zakresu

Samo usunięcie starych linii nie ukończy doktoratu. W aktywnym pakiecie nadal istnieją etapy i prototypy, które trzeba uporządkować:

1. **Kilka poziomów symulacji:** syntetyczny `team_simulator`, wizualny `visual_team_simulator` i MuJoCo `mujoco_team_simulator`. Powinny być opisane jako hierarchia walidacji tego samego modelu, z jednym wspólnym kontraktem epizodu i jasną rolą każdego backendu, a nie trzy równoległe produkty.
2. **Kilka modeli diagnozy:** `diagnosability`, `probabilistic_diagnosis`, `joint_diagnosis`, `simulation_diagnosis`, `evidence_diagnosis`, `multichannel_diagnosis`, `local_fault_diagnosis` pozostają wyspecjalizowanymi modelami/adapterami. Ich wspólnym wyjściem do rekonfiguracji jest teraz wersjonowany kontrakt `DiagnosisEvidence`; nie są jednak jeszcze jednym zunifikowanym algorytmem diagnozy ani wspólnym modelem hipotez.
3. **Rozdzielone odpowiedzialności decyzji:** `TeamMonitoringRunner` pozostaje ścieżką proposal-only i coarse alarm response; `OnlineEvidenceSupervisor` to odrębny abstrakcyjny supervisor progresu; `DiagnosisReconfigurationPipeline` jest wspólnym wejściem dowodów do jedynego `DiagnosisAwareRoleAllocator`. Nie są to równorzędne alokatory. Pełne połączenie z wykonaniem VLA nadal nie istnieje.
4. **Niepełny łańcuch VLA:** SmolVLA adapter, capture i proposal bridge nie oznaczają jeszcze zweryfikowanego multi-robot inference ani closed-loop VLA. Karta i checklist słusznie oznaczają te braki jako BLOCKED/NOT STARTED. Nie należy dodawać kolejnych adapterów przed domknięciem jednego rzeczywistego, reprodukowalnego inference path.
5. **Safety:** `SafetyGateway` jest numeryczną bramką fail-closed, nie formalnym shieldem ani collision checkerem. Ma pozostać jednym punktem kontroli, ale jego kontrakt i ograniczenia muszą być wspólne dla wszystkich backendów.
6. **RGB:** czerwony marker jest baseline'em pikselowym. Kalibracja tego markera nie jest kalibracją detektora semantycznego VLA. Temporalne cechy są obecnie obliczane, ale nie stanowią jeszcze zwalidowanej przyczynowej diagnozy semantycznej.
7. **Zależność błędów:** syntetyczny parametr korelacji, offline pairing i rzeczywiście zmierzona korelacja błędów VLA muszą być raportowane oddzielnie. Pojedynczy eksperyment syntetyczny nie realizuje Z3.

## 6. Zalecana kolejność porządkowania

1. Rozstrzygnąć status `Doktorat.pdf/txt` względem karty VLA.
2. Usunąć z `main` linie Sentinel/IPI/browser-agent i visual stigmergy, razem z ich testami, dokumentacją, zależnościami, skryptami i workflow. Historia pozostaje w Git.
3. Usunąć nieużywane root-level moduły agentów webowych i dokument `legacy-agent-modules...`; nie zostawiać ich jako osobnego „archiwum projektu” w aktywnym repozytorium.
4. Zostawić jeden workflow pełnej suite; zachować workflow VLA core, MuJoCo i tylko te eksperymenty VLA, które nadal są potrzebne.
5. Ujednolicić dokumentację: jeden README, jedna architektura docelowa, jeden master checklist i jeden roadmap. Starsze notatki implementacyjne oznaczyć jako superseded albo usunąć, jeśli nie wnoszą dowodów.
6. Zweryfikować wspólny kontrakt diagnozy na niezależnych danych i ograniczyć rozbieżności pomiędzy modelami diagnozy; nie dodawać kolejnych równoległych modułów.
7. Dopiero potem rozwijać rzeczywiste inference VLA, synchronizację wielu agentów i closed-loop evaluation.

## 7. Zasada końcowa

Repozytorium ma reprezentować jeden projekt doktorski, a nie historię wszystkich pomysłów, które pojawiały się po drodze. Historia commitów jest archiwum. Gałąź `main` powinna zawierać wyłącznie kod, dane, dokumentację i CI potrzebne do realizacji aktualnej karty doktorskiej.

**Po decyzji autora pliki `Doktorat.pdf/txt` i workflow ekstrakcji zostały usunięte z `main`; historia Git zachowuje ich poprzednią wersję.**


## 8. Wykonanie porządkowania — 2026-12-16

Na polecenie autora potwierdzono, że `Doktorat.pdf` i `Doktorat.txt` są przestarzałymi artefaktami wcześniejszego tematu Sentinel/IPI i nie mają reprezentować aktualnej rozprawy VLA. Usunięto oba pliki z `main` oraz workflow `.github/workflows/extract-dissertation.yml`, który automatycznie odtwarzał stary tekst. Historia Git zachowuje wcześniejsze wersje.

Usunięto z aktywnego drzewa:
- stare moduły browser-agent/Sentinel/IPI oraz powiązane testy;
- stare środowisko browser-lab, pliki przykładowej konfiguracji sekretów i browser-integration workflow;
- root-level moduły visual-stigmergy/embodied-visual-stigmergy, ich skrypty i testy;
- dokumentację protokołów IPI, AgentDojo, browser-agent, visual stigmergy, donor-bank i ich dawnych audytów;
- dawne notatki alternatywnych kierunków (AgentPSO, audyty novelty dotyczące visual-stigmergy, stare plany IPI/ASP i dokumenty o proweniencji agentów webowych);
- nieużywany evaluator browser-agent oraz tymczasowy `vla_team.team_behavior_oracle`, który nie był częścią kanonicznego pipeline'u;
- osierocony `tests/test_paired_experiment.py`, który importował usunięty `lab_experiment.py`;
- stare schematy IPI/trial-result (`ipi-canary-data-policy-v1`, `trial-result-v2/v3`);
- zduplikowany workflow `python-checks.yml`; pełne testy pozostają w `python-tests.yml`.

Zaktualizowano README tak, aby nie opisywał usuniętych modułów. `project_check.py` uruchamia teraz pełny pozostały zestaw testów zamiast wyłącznie testów o nazwie `test_vla_team*.py`.

### Pozostały zakres prac — nie uznawać repozytorium za w pełni uporządkowane

1. Sprawdzić pozostałe dokumenty problemu badawczego i literatury pod kątem zgodności z kartą; usunięcie starych programów nie potwierdza jeszcze luki naukowej.
2. Ujednolicić wewnątrz `vla_team/` wielość API diagnozy, monitorowania i rekonfiguracji. W szczególności ustalić kanoniczny kontrakt diagnozy i jedną ścieżkę decyzji końcowej.
3. `vla_team.visual_team_simulator` pozostaje jako uproszczony, wczesny backend wizualny S1 tego samego problemu VLA. Przywrócono jego runner `scripts/run_visual_team_simulator.py` i testy `tests/test_visual_team_simulator.py`. Jest odrębny od usuniętej linii visual-stigmergy, ale nie zastępuje MuJoCo ani nie stanowi walidacji VLA/real-robot.
4. Zaktualizować master checklistę i roadmapę po kolejnych zmianach; nie zmieniać statusów DONE/BLOCKED bez nowych dowodów.
5. Uruchomić CI po zakończeniu usuwania i sprawdzić, czy pełna suite nie ma osieroconych importów ani testów.

**Stan:** główne obce linie kodu i ich aktywne CI zostały usunięte z `main`. Pełna suite na commicie `399942a188ecebc6064cfd5b36ccb25ed116ea76` zakończyła się sukcesem: 309 testów. VLA team research core również zakończył się sukcesem na commicie `c58697beb9a2b3e3f44b5da9666ca8756cd6e175`.


Dodatkowa kontrola wykazała, że pełna suite nadal zawierała osierocony test `tests/test_paired_experiment.py`, importujący usunięty `lab_experiment.py`; test został usunięty. Wcześniej omyłkowo usunięty runner i test wizualnego symulatora S1 zostały przywrócone, ponieważ ten moduł jest opisany jako wczesny backend walidacyjny VLA, a nie jako visual-stigmergy. Po przywróceniu ponownie uruchomiono CI; pełna suite zakończyła się sukcesem (309 testów, commit `399942a`).


## 9. Refaktoryzacja wspólnej ścieżki decyzji — 2026-12-16

Wprowadzono `DiagnosisReconfigurationPipeline` w `vla_team/diagnosis_evidence.py` jako wspólne wejście dla dowodów źródłowych do rekonfiguracji. RGB offline replay i MuJoCo korzystają teraz z tego samego obiektu; pojedynczym stanowym allocatorem pozostaje `DiagnosisAwareRoleAllocator` z `team_reconfiguration.py`. Funkcja `apply_diagnosis_evidence` pozostaje niskopoziomowym adapterem kompatybilności.

Naprawiono błąd histerezy powrotu: licznik clear/recovery nie rośnie przy niepełnej komunikacji lub veto safety. Test regresyjny sprawdza, że po takich przerwach robot musi ponownie uzyskać pełną wymaganą liczbę kolejnych czystych diagnoz przy kompletnych łączach i zgodzie safety wszystkich robotów.

Zaktualizowano dokument granic architektury, kontrakt diagnozy i master checklistę. Nie zmieniono statusów dotyczących fizycznych danych, semantycznego detektora, formalnego safety ani VLA closed-loop — te ograniczenia pozostają.

**Granica refaktoryzacji:** nie scalono `diagnosability.py`, `probabilistic_diagnosis.py`, `joint_diagnosis.py`, `multichannel_diagnosis.py` i `local_fault_diagnosis.py` w jeden algorytm, ponieważ rozwiązują różne zadania/źródła dowodów. Ich ujednolicenie naukowe wymaga wspólnego modelu hipotez i porównania na tych samych danych, a nie mechanicznego połączenia API. `TeamMonitoringRunner` nie przekazuje coarse alarm index do allocatora, bo nie jest to wystarczająca identyfikacja konkretnego uszkodzonego robota.
