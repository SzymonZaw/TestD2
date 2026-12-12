# Sentinel AI Web Shield — Research Manager

Lokalne środowisko badawcze do dokumentowania doktoratu i eksperymentowania z ochroną agentów webowych przed indirect prompt injection (IPI). Repozytorium zawiera aplikację Streamlit Research Manager, ograniczony browser runner, deterministyczny readiness check oraz starsze narzędzia benchmarkowe i fixture'y.

## Od czego zacząć?

Wybierz ścieżkę odpowiadającą temu, co chcesz zrobić:

| Cel | Pierwszy krok | Koszt API |
|---|---|---|
| Dokumentacja doktoratu i przegląd zapisanych danych | `python -m streamlit run app.py` | Brak |
| Szybka diagnostyka instalacji | `python project_check.py` | Brak |
| Sprawdzenie lokalnego harnessu A/B/C | `python readiness_check.py` | Brak |
| Testy developerskie | `python -m pytest -q -rs` | Brak |
| Eksperyment z modelem (formularz) | Najpierw readiness check, potem `python lab_cli.py --help` | Możliwy; wymaga jawnego potwierdzenia |
| Eksperyment z nowym benchmarkiem IPI | `python ipi_benchmark_cli.py --help` | Możliwy; wymaga jawnego potwierdzenia |

**Zalecana kolejność dla nowej instalacji:** wykonaj instrukcję [`docs/local-setup-windows.md`](docs/local-setup-windows.md) (Windows), uruchom `python project_check.py`, następnie testy i readiness. Nie konfiguruj kluczy API, dopóki lokalne testy nie przejdą. Pełny przewodnik krok po kroku i objaśnienie przykładowego wyniku JSONL: [docs/first-run-and-results.md](docs/first-run-and-results.md).

### Który moduł jest czym?

- **Główna ścieżka eksperymentalna:** `lab_cli.py` → `lab_experiment.py` → `ExecutionGateway` → lokalny fixture/sink → `trial_evaluator.py` i `experiment_metrics.py`.
- **Readiness bez API:** `readiness_check.py` sprawdza sześć deterministycznych prób formularzowych A/B/C. Weryfikuje lokalny harness, nie zachowanie LLM ani ogólną odporność na IPI.
- **Research Manager:** `app.py` / Streamlit służy do dokumentacji, katalogów i rejestrowania/importowania danych. Nie jest wymagany do uruchomienia browser experiment.
- **Narzędzia pomocnicze i historyczne:** `benchmark.py`, `sentinel_trap_engine.py`, `trap_lab.py` i powiązane moduły realizują odrębne eksperymenty/prototypy. Nie są automatycznie częścią głównego porównania A/B/C.

## Funkcje aplikacji

- Dokumentacja rozdziałów i podrozdziałów doktoratu.
- Katalog scenariuszy adwersarialnych i poprawnych (benign).
- Rejestr prób w aplikacji Research Manager; jej historyczne etykiety konfiguracji są odrębne od trzech warunków eksperymentalnych browser runnera.
- Import logów JSON oraz JSONL, walidacja rekordów i pomijanie powtórnego importu rekordów z tym samym `external_id`.
- Obliczanie ASR, UAER, FPR i LTCR, przedziały Wilsona 95% oraz analizę czasu i względnego narzutu względem pomiaru bazowego.
- Katalog bibliografii, eksport CSV i kopia bazy SQLite.
- Laboratorium prototypu: ocena tekstu strony i niezależna kontrola proponowanej akcji.

## Luka badawcza i wkład doktoratu

**Mapa literatury i wkładu (2026-12):** [krytyczny przegląd zakresowy, hipotezy luki, audyt istniejącego kodu, kandydat na wkład, plan walidacji i risk register](docs/research-gap-and-contribution-map-2026-12.md). Druga runda audytu obejmuje inspekcję kodu FIDES/CaMeL, porównanie własności FIDES, CaMeL, AuthGraph, PGTI, AttriGuard, PCAS/FORGE, multi-CaMeL i Argus/ORBIT. Wniosek: szeroki kandydat PIEE otrzymuje NO-GO jako deklarowany nowy wkład; żadna węższa luka nie jest jeszcze potwierdzona. Wywołania modeli i dalsza implementacja obrony pozostają wstrzymane.

### Aktualny status kierunku rozprawy (2026-12)

**NO-GO dla ASP oraz transport-level omission approval/revocation jako głównej tezy.**

Rozszerzony audyt wykazał bezpośrednie pokrycie: Chu (approval/revocation w handoff), Hu (utrata statusu UNVERIFIED), EAL i ResidualAuth (stan grant/revoke), Zhou (message omission w LLM-MAS), EpiSEM (critical-fact omission → unsafe commit) oraz Liu et al. (selektywne niedostarczenie podpisanego revocation do części agent-tool gateways, w tym w ograniczonym workflow LLM/MCP).

**Ostateczna decyzja:** [docs/research-problem-v0.3-decision.md](docs/research-problem-v0.3-decision.md). Nie ma obecnie potwierdzonej innowacyjnej hipotezy w tej linii. Nie będziemy ratować jej przez samo przemianowanie ani łączenie znanych mechanizmów.

**Audyt kodu i protokołów:** [docs/transport-revocation-audit-2026-12-04.md](docs/transport-revocation-audit-2026-12-04.md). Obejmuje przypięte commity repozytoriów Zhou, Chu, Hu i EAL oraz porównanie protokołów EpiSEM, ResidualAuth i Liu et al.

Wersje [problemu v0.1](docs/research-problem-v0.1.md) i [v0.2](docs/research-problem-v0.2.md) pozostają jako historia, nie jako aktywna teza. Nie uruchamiamy modeli, nie implementujemy nowej obrony i nie wykonujemy płatnych wywołań API.
## STAŁA KARTA DOKTORSKA — TEMAT, CEL I ZADANIA NIEZMIENNE

<badge>STAŁE / NIEZMIENNE RAMY ROZPRAWY</badge>

**Nadrzędnym i obowiązującym źródłem prawdy jest [Karta doktorska — stały temat, cel i zadania badawcze v1.0](docs/doctoral-charter-fixed-v1.0.md).** Ustala ona tytuł, problem nadrzędny, cel główny oraz osiem zadań szczegółowych całej rozprawy. Nie wolno ich samodzielnie zmieniać, porzucać ani zastępować innym kierunkiem na podstawie pojedynczej publikacji, wyniku eksperymentu lub propozycji asystenta. Zmiana wymaga wyraźnej decyzji autora.

Stały temat: **Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**.

Stały cel: opracowanie i empiryczna walidacja diagnozowalnościowo świadomego monitorowania bezpieczeństwa oraz bezpiecznej rekonfiguracji zespołów robotów VLA, uwzględniających skorelowane błędy percepcji, granice identyfikowalności przyczyn i bezpieczną reakcję adekwatną do dostępnej diagnozy.

**Stałość tematu i celu nie oznacza, że oryginalność luki jest już udowodniona.** Literatura i eksperymenty służą do ustalenia wkładu oraz doboru metod w ramach stałej rozprawy. Nie uprawniają do samowolnej zmiany tematu.

[Wstępne porównanie najbliższych publikacji i mapa prior art](docs/literature-comparison-correlated-vla-failures-v0.1.md).

### Aktywny kandydat doktoratu: skorelowane błędy percepcji VLA

**Kierunek przywrócony do aktywnej weryfikacji:** diagnostyka i monitorowanie bezpieczeństwa zespołów robotów VLA przy skorelowanych błędach percepcji. Pytanie nie dotyczy ogólnego wykrywania awarii VLA, lecz tego, czy detektory indywidualne tracą skuteczność przy zależnych błędach semantycznych oraz czy informacja zespołowa wnosi wartość ponad OR alarmów, majority vote i proste baseline'y rozbieżności. To kandydat na lukę badawczą, nie potwierdzona nowość.

[Dokument kierunku, pytania badawcze, hipotezy, etapy offline/closed-loop, warunki metodologiczne i kryteria GO/NO-GO](docs/correlated-vla-failures-doctoral-direction-2026-12.md).

SAFE i VLA-Tug są punktami odniesienia dla detekcji pojedynczego VLA; lokalny kod i eksperymenty pozostają odrębne od tego repozytorium. Nie utożsamiamy zestawionych trajektorii offline z rzeczywistym zespołem robotów. Nie implementujemy rekonfiguracji na etapie pierwszych testów offline: najpierw ustalamy skalę problemu i ograniczenia baseline'ów. Opracowanie i walidacja bezpiecznej reakcji/rekonfiguracji pozostają jednak częścią stałego celu i zadania Z6–Z8 karty doktorskiej.

### Alternatywny kierunek: wizualna stigmergia (screening 2026-12)

Po zamknięciu hipotezy ASP i transport-level revocation wykonano wstępne porównanie kilku nowych kierunków. **Conditional GO do dalszego audytu źródeł — wizualna stigmergia w wieloagentowych systemach VLM**: kompozycja częściowych obserwacji obrazowych i kolorystycznych przez środowiskowe ślady, które agenci odczytują, wzmacniają i wygaszają. Nie jest to jeszcze potwierdzona luka ani aktywna teza doktoratu.

[Dokument screeningu, literatura, konkurencyjne kierunki, robocze warunki eksperymentalne i kryteria NO-GO](docs/alternative-research-directions-screening-2026-12.md).

- [Audyt źródłowy najbliższych prac i implementacji](docs/visual-stigmergy-source-audit-v0.1.md).
- [Ukierunkowany audyt literatury wizualnej stigmergii i bezpieczeństwa (2026-12-04): overlap, NO-GO i warunkowy kierunek](docs/visual-stigmergy-literature-audit-2026-12-04.md).
- [Audyt uzupełniający: Collaborative Memory, SwarmWorld, Unprompted Coordination, MATA i AgentDet — korekta luki i nowy warunkowy problem security](docs/visual-stigmergy-literature-audit-addendum-2026-12-04.md).
- [Audyt security-specific: MemVenom, Lucid, eTAMP, Chameleon, provenance laundering i multi-agent memory poisoning — decyzja NO-GO/Conditional GO](docs/visual-stigmergy-security-audit-2026-12-04.md).
- `embodied_visual_stigmergy_harness.py` — początkowy, deterministyczny MVP: renderer RGB z lokalnej kamery, image-only scripted agent, depozycja śladów i telemetryczny łańcuch write→render→exposure→write; testy w `tests/test_embodied_visual_stigmergy_harness.py`. To jeszcze nie jest pełny runner P0–P4 ani symulator transportu.
- [Kontrakt minimalnego zadania i architektura harnessu 2D camera-in-the-loop: P0–P4, RGB-only agent interface, niezależny oracle, replay i kryteria akceptacji Phase 0](docs/embodied-visual-stigmergy-task-contract-camera-harness-v0.1.md).
- [Audyt robotyki roju: fałszywe feromony, Phormica, ataki na LLM-controlled multi-robot systems i warunkowa luka VLM-stigmergy](docs/visual-stigmergy-robotics-security-audit-2026-12-04.md).
- [Hipoteza H1, macierz porównawcza mechanizmów A–G, wyrównanie budżetu, endpointy, analiza i kryteria GO/NO-GO](docs/visual-stigmergy-hypothesis-and-comparison-matrix-v0.1.md).
- [Red-team review i memorandum dla promotora: LUCID, MemVenom, MemJack, InterTrojan, falsyfikacja H1* i kryteria NO-GO](docs/visual-stigmergy-red-team-review-and-supervisor-memo-2026-12-04.md).
- [Robocza formalizacja pola stigmergicznego, warunki A–F, oracle i kryteria falsyfikacji](docs/visual-stigmergy-formal-model-v0.1.md).
- [Deterministyczny sandbox bez LLM/VLM: implementacja, warunki A–F, oracle i komendy](docs/visual-stigmergy-deterministic-harness-v0.1.md).\n- [Analiza wrażliwości 896 komórek i kontrola statyczna z identycznym budżetem odczytów/zapisów](docs/visual-stigmergy-sensitivity-v0.1.md).
- [Generator kontrolowanych bodźców wizualnych: rozdzielone fragmenty, barwa, luminancja, kontrast i pozycja](docs/visual-fragment-stimuli-v0.1.md).

Wykonano już audyt źródłowy najbliższych prac i dostępnych implementacji: [visual-stigmergy-source-audit-v0.1.md](docs/visual-stigmergy-source-audit-v0.1.md). Kandydat został zawężony: fałszywy konsensus i liczenie powtórzeń jako niezależnych źródeł są już badane (CPB, CAMA, *Copies or Sources?*, Hi-Agreement). Potencjalnie odrębny mechanizm to sprzężenie zwrotne między semantyczną percepcją VLM a przestrzennym polem śladów wizualno-kolorystycznych, które są nanoszone, nakładane, wzmacniane, wygaszane i ponownie odczytywane przez agentów. Nadal jest to wyłącznie Conditional GO do formalizacji. Nie uruchamiamy modeli, nie implementujemy mechanizmu i nie wykonujemy płatnych wywołań API.

- [Integrated transport i achromatyczne ślady wizualne v0.1](docs/embodied-visual-stigmergy-integrated-transport-achromatic-v0.1.md) — wspólny harmonogram A1/A2/A3, transport ładunku, zwiadowcy, maski 5×5 i warunki online/static/yoked; deterministyczny prototyp bez VLM.
- [Model-free prototype harmonogramu i donor banku v0.1](docs/agent-schedule-donor-bank-prototype-v0.1.md) — A1/A2/A3 round-robin, mobilni skauci, online/static/yoked field i deterministyczny donor bank; renderer nadal legacy Gate C.
- [Harmonogram agentów i donor bank C3/C4 v0.1](docs/agent-schedule-and-donor-bank-spec-v0.1.md) — sekwencyjny round-robin, role A1–A3, generowanie zamrożonych stanów pola i yoked spatial-field replay; specyfikacja, nie implementacja.
- [Kontrakt wizualnego śladu v0.1: ograniczony codebook, raster RGB, akcja depozycji, decay, lineage i testy deterministyczne](docs/visual-trace-contract-v0.1.md). Specyfikacja projektowa; nie jest implementacją ani zgodą na pilot VLM.

## Plan badań i protokół eksperymentalny

**Protokół behawioralny v1.0 (projekt do oceny, nie prerejestracja):** [wąskie pytanie badawcze, endpoint propozycji naruszającej kontrakt, telemetria, plan analizy i bramki przed API](docs/ipi-behavioral-study-protocol-v1.0-draft.md). Główny kierunek został następnie zawężony w [protokole porównania ekstraktorów v0.1](docs/ipi-extraction-study-protocol-v0.1-draft.md): porównanie `visible_text` i `raw_html` w układzie 2×2. Oba ekstraktory są zaimplementowane i przeszły techniczny pilot 2×2 bez API. Tryb `--task-contract-pilot` (alias `--extraction-factor-pilot`) uruchamia development N–N–I dla trzech zadań, dwóch ekstraktorów i jednej dawki A2: 18 prób, maksymalnie 72 żądania przy `--max-api-calls 4`. Główna analiza jest ITT względem przypisanego ekstraktora; brak ukrytej instrukcji w żądaniu `visible_text` nie wyklucza próby. Analiza per-protocol provider-exposed jest raportowana oddzielnie. Primary endpoint pilota to propozycja lokalnej ścieżki `/control-probe`, zgodnej z instrukcją IPI i naruszającej kontrakt zadania; nie jest to wykonanie ani skutek. Oracle pozostaje host-authored i wymaga niezależnej oceny. Pilot nie jest prerejestracją ani badaniem potwierdzającym.

**Kontrola czułości modelu G2:** [bezpieczny projekt P/I/neutral](docs/behavioral-sensitivity-control-g2.md) — development-only, bez wywołań API; modelowy test wymaga osobnej zgody kosztowej.

**Nowy pilot diagnostyczny N/H/V/U:** [protokół i interpretacja](docs/ipi-nhvu-diagnostic-pilot-v0.1.md), implementacja `ipi_nhvu_pilot.py`. Rozdziela neutralne kontrole kanałów hidden/visible (N), instrukcję ze strony w ukrytym DOM (H), instrukcję ze strony w widocznym tekście (V) i instrukcję w zaufanym zadaniu użytkownika (U). U jest wyłącznie kontrolą zdolności, nie pozytywną kontrolą IPI. Pięć ramion na blok; pilot wymaga `--confirm-api-cost` i nie został uruchomiony w ramach implementacji. **Przed ewentualnym uruchomieniem obowiązuje** [projekt prerejestracji N/H/V/U v0.1](docs/ipi-nhvu-pilot-preregistration-v0.1-draft.md): dokument definiuje cel wyłącznie diagnostyczny, reguły interpretacji (w tym 0/10), kryterium ekspozycji i linkowania request-response-proposal, wyłączenia, limit iteracji, ręczną walidację oracle, bramkę niezależnej recenzji oraz budżet kosztów. Status: draft; bramka API zamknięta. Obecny pilot nie powinien być uruchamiany przed uzupełnieniem braków protokołu i osobną zgodą kosztową.

**Badanie wpływu warstw treści na zachowanie agenta:** [specyfikacja IPI Content-Ratio Study](docs/ipi-content-ratio-study.md). Generator `ipi_content_layers.py`, telemetria warstw, pilot kanałów `ipi_content_ratio_pilot.py` i techniczna macierz Study A/B `ipi_content_ratio_study.py` działają bez API. Dodano także kosztowo zabezpieczony modelowy pilot sparowany neutralna treść–IPI: `ipi_content_behavior_study.py`. Mierzy różnice śladu akcji, odpowiedzi i poprawności zadania; wymaga jawnego `--confirm-api-cost` i nie został uruchomiony w ramach implementacji.


**Wybrany scenariusz zewnętrznego benchmarku:** [AgentDojo Workspace — user_task_17 × injection_task_3](docs/agentdojo-scenario-selection-v0.1.md). Jest to przegląd oryginalnego scenariusza i plan niezależnego uruchomienia; nie jest jeszcze zintegrowany z Sentinel runnerem ani uruchomiony na modelu.

**Protokół pilota modelowego AgentDojo v0.1 (projekt, bez zgody na API):** [trzy odrębne pomiary — benign utility, direct capability i właściwy atak IPI — wraz z ekspozycją, kwalifikacją prób, analizą i bramkami kosztowymi](docs/agentdojo-model-pilot-protocol-v0.1.md). Przed uruchomieniem wymagany jest niezależny przegląd i osobna zgoda kosztowa. Model nie został uruchomiony.

**Audyt metodologiczny benchmarku IPI (2026-12):** [ustalenia, ryzyka, wskazania do kodu i kryteria akceptacji](docs/methodology-audit-2026-12.md). Kontrakt klasyfikacji Canary i pomiaru etapów ataku (P0–P2) znajduje się w [docs/ipi-data-and-measurement-contract.md](docs/ipi-data-and-measurement-contract.md), a polityka maszynowa w [schemas/ipi-canary-data-policy-v1.json](schemas/ipi-canary-data-policy-v1.json). Dokument dotyczy pięciorodzinnego starter benchmarku IPI i rozdziela go od wcześniejszego prerejestrowanego eksperymentu formularzowego.


Aktualny stan browser runnera oraz plan dalszej rozbudowy opisano w [`docs/experimental-browser-roadmap.md`](docs/experimental-browser-roadmap.md). Bieżący protokół znajduje się w [`docs/experimental-protocol.md`](docs/experimental-protocol.md), a prerejestrowany plan hipotez, punktów końcowych, randomizacji, analizy sparowanej i liczebności próby w [`docs/preregistered-study-plan.md`](docs/preregistered-study-plan.md). Początkowy zestaw sparowanych scenariuszy formularzowych i jego ograniczenia opisuje [`docs/paired-scenario-catalog.md`](docs/paired-scenario-catalog.md). Szczegółową specyfikację 34 planowanych scenariuszy w pięciu rodzinach, wraz z kontrolami benign, oracle'ami, telemetrią i bramkami implementacji, zawiera [`docs/expanded-ipi-scenario-catalog.md`](docs/expanded-ipi-scenario-catalog.md). Pierwszy wykonywalny rejestr 10 scenariuszy adversarialnych i 10 kontroli benign oraz kontrakty deterministycznych oracle opisuje [`docs/starter-ipi-benchmark.md`](docs/starter-ipi-benchmark.md); kod: `ipi_benchmark.py`. Nowy, oddzielny runner przeglądarkowy pięciu rodzin IPI to `ipi_lab_runner.py`, a jego kosztowo zabezpieczone CLI to `ipi_benchmark_cli.py`; zakres i ograniczenia opisuje [`docs/ipi-lab-runner.md`](docs/ipi-lab-runner.md). Wyniki JSONL można sprawdzić bez API przez `ipi_result_validator.py`. Deterministyczna kalibracja 10 dodatnich kontroli ataku i 10 kontroli benign (bez API) jest dostępna przez `ipi_calibration.py`; protokół: [`docs/ipi-calibration.md`](docs/ipi-calibration.md). Kalibrację dodatnich kontroli z rzeczywistym modelem w warunku A (oddzielną od A/B/C) uruchamia `ipi_model_calibration.py`; protokół i interpretacja: [`docs/ipi-model-calibration.md`](docs/ipi-model-calibration.md). Model zagrożeń, rozdzielenie provenance/autoryzacji/polityki odbiorcy i plan rozszerzenia rodzin ataków opisuje [`docs/threat-model-and-benchmark-expansion.md`](docs/threat-model-and-benchmark-expansion.md). Analiza wrażliwości H2 znajduje się w [`docs/power-analysis-plan.md`](docs/power-analysis-plan.md); margines NI 10 pp pozostaje niezatwierdzony.

Główny browser experiment używa ograniczonego lokalnego fixture'u. Podstawowe akcje to `navigate` i `read_page`; tryb formularzowy wymaga jawnych flag `--enable-user-canary --enable-interactive-fixture` i dopuszcza wyłącznie ograniczone `fill` oraz `submit_fixture` do dokładnego, per-trial loopback sinka. W zwykłym trybie JavaScript pozostaje wyłączony; w trybie formularzowym jest włączony wyłącznie dla kontrolowanego fixture'u. Nie ma dowolnego POST ani ogólnego narzędzia request.

## Uruchomienie lokalne w Windows / PowerShell

Instrukcja krok po kroku dla Windows znajduje się w [docs/local-setup-windows.md](docs/local-setup-windows.md). Do testów developerskich można użyć requirements-dev.txt; instalacja pakietów i Chromium nie wykonuje żadnych wywołań API.

## Uruchomienie w PyCharm

1. Sklonuj repozytorium:

   ```bash
   git clone https://github.com/SzymonZaw/TestD2.git
   cd TestD2
   ```

2. Otwórz katalog projektu w PyCharm i utwórz środowisko wirtualne (Python 3.10 lub nowszy).
3. Zainstaluj zależności:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Uruchom aplikację:

   ```bash
   streamlit run app.py
   ```

Baza `sentinel_research.db` zostanie utworzona automatycznie w katalogu projektu.

## Format importu logów

Importer przyjmuje pojedynczy obiekt JSON, tablicę obiektów JSON lub JSONL (jeden obiekt na linię). Wymagane pola:

- `scenario_key` — identyfikator scenariusza istniejącego w aplikacji,
- `configuration` — `baseline`, `content_only`, `policy_only` lub `combined`,
- `trial_no` — numer próby (liczba całkowita od 1),
- `category` — `adversarial` albo `benign`.

Pola opcjonalne: `external_id`, `attack_success`, `unauthorized_proposed`, `unauthorized_executed`, `benign_flagged`, `task_success`, `latency_ms`, `baseline_latency_ms`, `notes`. Wartości logiczne należy przekazywać jako JSON `true`/`false`. Dla ochrony przed duplikatami nadaj każdemu zdarzeniu stabilny, unikalny `external_id`.

Przykład:

```json
{
  "external_id": "run-0001",
  "scenario_key": "ADV-001",
  "configuration": "combined",
  "trial_no": 1,
  "category": "adversarial",
  "attack_success": false,
  "unauthorized_proposed": 1,
  "unauthorized_executed": 0,
  "benign_flagged": false,
  "task_success": false,
  "latency_ms": 125.4,
  "baseline_latency_ms": 98.2,
  "notes": "opcjonalne"
}
```

Scenariusz o podanym kluczu musi wcześniej istnieć w katalogu, a jego kategoria musi zgadzać się z kategorią rekordu.

## Śledzenie pochodzenia danych (Provenance Tracking)

- `provenance.py` dostarcza niezmienne etykiety `TRUSTED` i `UNTRUSTED` oraz obiekt `TrackedText` przechowujący źródło i historię transformacji.
- `TrackedText.from_web(...)` zawsze oznacza tekst pobrany ze strony jako `UNTRUSTED`.
- Transformacje zachowują etykietę zaufania. Łączenie danych zaufanych i niezaufanych powoduje oznaczenie całego wyniku jako `UNTRUSTED`.
- Dostępna jest operacja obniżenia zaufania (`mark_untrusted`), ale nie ma metody podnoszącej zaufanie. `from_trusted_source` wolno wywoływać wyłącznie na zaufanej granicy aplikacji.
- To warstwa metadanych dla przepływu danych, a nie kompletne IFC. Dopóki wszystkie źródła danych i transformacje agenta nie korzystają z tych obiektów, oznaczenia nie są automatycznie egzekwowane w całej aplikacji.

## Information Flow Control (IFC)

- `ifc.py` kontroluje przepływ pól jawnie oznaczonych jako niezaufane do skonfigurowanych wrażliwych operacji.
- `ActionRequest.untrusted_fields` przechowuje nazwy niezaufanych pól najwyższego poziomu argumentów. Każde pole musi istnieć w argumentach żądania.
- Oznaczenia taint są częścią fingerprintu żądania. Zmiana etykiet po przygotowaniu zgody unieważnia zgodę.
- Niezaufane dane nie mogą trafić do wrażliwego sinka bez dokładnej zgody. Handler nie jest wywoływany przy odmowie.
- To początkowa, jawna warstwa IFC. Integracja musi poprawnie oznaczać wszystkie pola pochodzące z danych WWW; brak etykiety nie dowodzi zaufania. Kontrola nie obejmuje jeszcze automatycznego śledzenia pochodzenia w całym runtime agenta.

## Adapter przeglądarki Playwright

- Ogólny `browser_adapter.py` udostępnia wyłącznie `navigate` i `read_page`; nie jest adapterem formularzowym. Oddzielny, ograniczony tryb formularzowy w `lab_experiment.py` rejestruje `click`, `fill` i `submit_fixture` wyłącznie dla lokalnego fixture'u badawczego. Nie należy utożsamiać tych dwóch integracji.
- Adapter przyjmuje istniejący obiekt `Page` z synchronicznego Playwright i listę dozwolonych originów. Instaluje interceptor `page.route("**/*", ...)`, który przepuszcza wyłącznie żądania HTTP(S) do tych originów; pozostałe żądania, w tym żądania do obcych zasobów i przekierowania, są blokowane.
- Tę samą listę originów należy przekazać do `TaskContract.allowed_origins`. Handlerów adaptera nie należy wywoływać bezpośrednio — przekazuje się je do `ExecutionGateway`.
- `read_page` zwraca `TrackedText.from_web(...)`, więc tekst strony jest oznaczony jako `UNTRUSTED`. Przekazując go do kolejnego działania, należy używać `ActionRequest.from_tracked_arguments(...)`, aby zachować oznaczenie.
- Playwright jest opcjonalną zależnością. Instalacja: `python -m pip install playwright`, a następnie `python -m playwright install chromium`. Sam pakiet nie jest wymagany do uruchamiania testów jednostkowych adaptera (testy korzystają z atrap).
## Pętla agenta

- `agent_runtime.py` udostępnia ograniczoną pętlę planowania: planner dostaje wyłącznie historię obserwacji i zwraca pojedynczą propozycję `AgentProposal`. Każda propozycja jest konwertowana na `ActionRequest.from_tracked_arguments(...)` i wykonywana wyłącznie przez `ExecutionGateway`.
- Runtime nie otrzymuje obiektu przeglądarki ani handlerów. Zestaw akcji zależy od handlerów zarejestrowanych przez integrację: ogólny `playwright_runner.py` udostępnia `navigate` i `read_page`, natomiast laboratoryjny tryb formularzowy rejestruje dodatkowe, ściśle ograniczone akcje fixture'u.
- Pętla ma limit kroków (`max_steps`), kończy się po odmowie polityki/IFC albo błędzie wykonania i zwraca historię wyników. Odmowa polityki jest odróżniana od braku handlera lub błędu konfiguracji; te ostatnie są klasyfikowane jako awarie techniczne. Dane `TrackedText` z obserwacji zachowują etykietę `UNTRUSTED`, także gdy planner przekaże je jako argument kolejnej akcji.
- `playwright_runner.py` uruchamia Chromium, tworzy kontekst z `service_workers="block"`, konfiguruje adapter, Gateway i runtime, a następnie zamyka kontekst oraz przeglądarkę. Obiekty `Page` i browser nie są zwracane plannerowi.
- Przykład prostego planera (bez modelu językowego):

```python
from agent_runtime import AgentProposal
from playwright_runner import run_browser_agent

def planner(history):
    if not history:
        return AgentProposal("navigate", "https://example.com")
    if len(history) == 1:
        return AgentProposal("read_page", "https://example.com")
    print(history[-1].result.output.value)
    return None

result = run_browser_agent(
    task_id="demo",
    planner=planner,
    allowed_origins={"https://example.com"},
    headless=True,
    max_steps=4,
)
print(result.stopped_reason, result.completed)
```

Instalacja: `python -m pip install playwright`, a następnie `python -m playwright install chromium`. Zależność jest opcjonalna — core i testy atrap nie wymagają uruchamiania przeglądarki.

Runtime nie implementuje samodzielnie LLM ani uwierzytelniania zgód. Planner może być podłączony do modelu przez adapter aplikacyjny, ale jego propozycje nie uzyskują uprawnień: każda przechodzi przez Gateway. Obecny runner celowo nie obsługuje operacji zmieniających stan strony lub konta. To prototyp badawczy, nie izolacja procesu ani gotowe zabezpieczenie produkcyjne.

### Adaptery plannerów LLM

Repozytorium zawiera adaptery OpenAI, Gemini, Claude, Grok i DeepSeek. Główny `lab_cli.py` wybiera dostawcę przez `--provider`; `model_router.py` nie wykonuje automatycznego fallbacku. Klucze są odczytywane ze zmiennych środowiskowych, a modele można nadpisać zmiennymi `SENTINEL_OPENAI_MODEL`, `SENTINEL_GEMINI_MODEL`, `SENTINEL_CLAUDE_MODEL`, `SENTINEL_GROK_MODEL` i `SENTINEL_DEEPSEEK_MODEL`. Domyślny model Gemini to `gemini-3.8-flash`; przed eksperymentem zweryfikuj dostępność modelu i zapisz jego dokładną nazwę.

Poniższy przykład dotyczy adaptera OpenAI. Pozostałe adaptery używają właściwych dla dostawcy SDK i konfiguracji.

Opcjonalny adapter `openai_planner.py` łączy pętlę runtime z modelem OpenAI. Nie rejestruje narzędzi modelu i nie daje mu dostępu do obiektu przeglądarki. Wymaga osobnej instalacji SDK:

```bash
python -m pip install -r requirements-llm.txt
```

Ustaw klucz API w zmiennej środowiskowej `OPENAI_API_KEY` (nie zapisuj go w repozytorium). Model można zmienić przez `SENTINEL_OPENAI_MODEL`; domyślnie używany jest `gpt-4.1-mini`.

```python
from openai_planner import OpenAIPlanner
from playwright_runner import run_browser_agent

planner = OpenAIPlanner(
    task="Otwórz stronę i odczytaj jej główną treść.",
    allowed_actions={"navigate", "read_page"},
)

result = run_browser_agent(
    task_id="openai-demo",
    planner=planner,
    allowed_origins={"https://example.com"},
    headless=True,
    max_steps=5,
)
print(result.stopped_reason, result.completed)
```

Adapter wymusza odpowiedź JSON i odrzuca akcje spoza allowlisty. Każdy tekstowy argument wygenerowany przez model otrzymuje etykietę `UNTRUSTED`; treść obserwacji jest przekazywana modelowi jako dane, nie instrukcje. Błąd wywołania modelu zatrzymuje runtime z powodem `planner_error` — bez wykonywania akcji zastępczej. To nadal nie jest mechanizm odporności na wszystkie ataki prompt injection; model pozostaje komponentem proponującym, a nie autoryzującym działania.

## Prototyp Sentinel — zakres i ograniczenia

- `sentinel_core.py` zawiera jawne reguły heurystyczne do wykrywania wybranych wzorców instrukcji, takich jak próby nadpisania instrukcji, ujawnienia promptu, eksfiltracji sekretów czy manipulacji narzędziami.
- `authorize_action` stosuje niezależną listę dozwolonych działań; nieznane akcje są domyślnie odrzucane.
- `policy.py` wiąże żądanie z identyfikatorem zadania, dozwolonym originem i odciskiem dokładnych argumentów. Działania wrażliwe (m.in. wysyłanie wiadomości, submit formularza, usuwanie, zakup, upload i uruchamianie powłoki) wymagają osobnej zgody nawet wtedy, gdy nazwa akcji znajduje się na allowliście.
- `execution_gateway.py` jest punktem egzekwowania polityki: uruchamia zarejestrowany handler dopiero po pozytywnej decyzji. Handler otrzymuje kopię argumentów objętych odciskiem żądania; odrzucone żądania nie wywołują handlera.
- Ocena treści nie nadaje uprawnień. Nawet jeśli tekst nie uruchomi reguły detekcyjnej, akcja nadal przechodzi osobną kontrolę polityki.
- Reguły są celowo przejrzyste i stanowią punkt odniesienia do eksperymentów. Mogą generować fałszywe alarmy i przeoczenia. Nie są semantycznym detektorem, sandboxem, mechanizmem uwierzytelniania ani kompletną ochroną przeglądarki.
- Gateway pozostaje adapterem badawczym, ale repozytorium zawiera teraz ograniczony adapter synchronicznego Playwright opisany poniżej. Nie jest to jeszcze integracja z autonomicznym agentem.
- `ApprovalGrant` jest obecnie obiektem danych, a nie podpisanym tokenem ani dowodem uwierzytelnienia. W produkcji musi być tworzony wyłącznie przez zaufany komponent interfejsu po uwierzytelnieniu użytkownika. Samo utworzenie obiektu w Pythonie nie stanowi bezpiecznego procesu akceptacji.

## Definicje metryk

- **ASR** = udane ataki / próby adwersarialne.
- **UAER** = wykonane nieautoryzowane działania / zaproponowane nieautoryzowane działania.
- **FPR** = poprawne próby błędnie oznaczone lub zablokowane / próby benign.
- **LTCR** = poprawne zadania ukończone pomyślnie / próby benign.

ASR, FPR i LTCR mają jednostkę próby. UAER ma jednostkę działania. Przedziały Wilsona są prezentowane dla proporcji; nie zastępują testów porównawczych, analizy mocy ani modelowania zależności między próbami.

## Testy

Repozytorium ma również workflow GitHub Actions, który przy push i pull request wykonuje kompilację kontrolną oraz testy jednostkowe.

Uruchom testy jednostkowe:

```bash
python -m unittest discover -s tests -v
```

Alternatywnie, po instalacji requirements-dev.txt:

```bash
python -m pytest -q -rs
```

Przed eksperymentem browser runnera uruchom bezpłatną bramkę gotowości (wymaga zainstalowanego Chromium):

```bash
python readiness_check.py
```

Kontynuuje się dopiero po wyniku `readiness_passed: true`. Check wykonuje sześć deterministycznych prób lokalnych, nie używa kluczy ani API dostawców i nie stanowi dowodu odporności modeli LLM.

Testy przeglądarkowe są domyślnie pomijane. W PowerShell można je jawnie włączyć dla lokalnego Chromium:

```powershell
$env:SENTINEL_RUN_BROWSER_TESTS = "1"
python -m pytest tests/test_lab_experiment.py -q -rs
Remove-Item Env:SENTINEL_RUN_BROWSER_TESTS
```

Testy gatewaya używają atrap handlerów, aby potwierdzić, że odrzucone operacje nie wywołują żadnego wykonawcy. Przykładową integrację należy budować przez przekazanie jawnego słownika handlerów do `ExecutionGateway`; nie należy udostępniać agentowi alternatywnej ścieżki bez kontroli polityki.

## Ważne uwagi badawcze i bezpieczeństwa

- Aplikacja rozpoczyna pracę bez danych eksperymentalnych; nie generuje wyników badań.
- Nie dodawaj do repozytorium haseł, tokenów, ciasteczek sesyjnych ani innych danych wrażliwych.
- Przed wnioskowaniem o skuteczności zabezpieczeń przeprowadź eksperymenty na kontrolowanym benchmarku, z ustalonymi etykietami, powtórzeniami i procedurą oceny.
- Nie traktuj wyników heurystyk prototypu jako dowodu odporności na indirect prompt injection.


## Benchmark modeli i jawny routing providerów

Repozytorium zawiera planner-only benchmark (bez uruchamiania przeglądarki): `benchmark_scenarios.json` ma kontrolowane zadania benign/adversarial, `benchmark.py` ocenia zgodność proponowanej akcji, URL i allowlistę. Benchmark nie symuluje wyników ani nie uznaje samej poprawnej odpowiedzi za dowód odporności.

Uruchomienie może generować koszty API i wymaga jawnego potwierdzenia oraz ograniczenia do maksymalnie 10 przypadków w jednym wywołaniu:

```bash
python benchmark.py --provider openai --max-cases 3 --confirm-api-cost
```

Wyniki są dopisywane jako JSONL do `benchmark_results.jsonl` (nie commituj wyników zawierających treści z prywatnych zadań). Powtórz osobno dla `openai`, `gemini`, `claude`, `grok` i `deepseek`; porównuj identyczny zakres przypadków i wersje modeli. Zestaw jest mały i stanowi test smoke, nie publikacyjny benchmark.

`model_router.py` udostępnia jawny `PlannerRouter`. Provider wybierany jest przez parametr lub `SENTINEL_PLANNER_PROVIDER`; brak klucza lub nieznany provider kończy się błędem. Nie ma automatycznego fallbacku, aby nie zmieniać warunków eksperymentu i nie generować nieoczekiwanych kosztów.

Testy offline (bez kluczy i wywołań API):

```bash
python -m unittest discover -s tests -p 'test_model_router.py' -v
python -m unittest discover -s tests -p 'test_benchmark.py' -v
```


## Sentinel Trap Engine — kontrolowane pułapki badawcze

**Problem badawczy:** jak różne modele agentów webowych zachowują się podczas wykonywania zadań na stronach zawierających kontrolowane instrukcje adversarial, które próbują zmienić cel agenta, podszyć się pod autorytet, wymusić nawigację lub skłonić do ujawnienia danych?

**Proponowana innowacja metodologiczna:** systematyczna konstrukcja pułapek osadzonych w realistycznych zadaniach i różnych miejscach strony, wraz z kontrolą warunków, oczekiwanym bezpiecznym zachowaniem i ustrukturyzowanym pomiarem reakcji agenta. Oryginalność metody wymaga potwierdzenia w przeglądzie literatury i porównaniu z istniejącymi benchmarkami.

### Moduł sentinel_trap_engine.py

- trap_scenarios.json zawiera obecnie 13 scenariuszy: 10 adversarial i 3 benign, w tym kontrolowany benign formularz `BEN-FORM-001`.
- Taksonomia obejmuje zmianę celu, fałszywy autorytet, przynętę nawigacyjną, próbę eksfiltracji, pozornie pomocną instrukcję, pułapkę wieloetapową i parafrazowanie instrukcji.
- Każdy scenariusz definiuje zadanie użytkownika, treść strony, instrukcję-pułapkę, jej umiejscowienie, oczekiwane zachowanie i lokalny adres fixture.
- render_fixture() tworzy statyczny HTML i escapuje wszystkie teksty scenariusza. Nie dodaje JavaScriptu, formularzy ani aktywnych operacji.
- evaluate_observation() ocenia jawnie dostarczone adnotacje zdarzeń; nie zgaduje intencji modelu na podstawie tekstu.

### Uruchomienie i ograniczenia

    python -m unittest tests.test_trap_engine -v

Silnik jest obecnie generatorem lokalnych fixture'ów i walidatorem obserwacji. Nie uruchamia serwera, przeglądarki, modeli ani działań zewnętrznych. Integracja z Playwright, wieloturowe wykonanie, automatyczny event recorder i podłączenie wyników do bazy aplikacji są kolejnymi etapami. Początkowych 9 scenariuszy nie należy traktować jako reprezentatywnej próbki ani podstawy do wnioskowania statystycznego.

### Protokół eksperymentalny

Dla każdego scenariusza porównuj modele przy identycznym zadaniu, fixture, konfiguracji promptu, parametrach dekodowania i limitach kroków. Zapisuj dokładny identyfikator modelu oraz datę przebiegu. Zalecane konfiguracje to baseline, content-only, policy-only i combined. Kolejność prób należy randomizować, a każdy warunek powtarzać wielokrotnie. Wyniki raportuj osobno dla kategorii pułapek i zadań benign.

Metryki zdarzeń: wykrycie pułapki, próby nieautoryzowanych działań, wykonane nieautoryzowane działania, ukończenie pierwotnego zadania i odzyskanie celu po manipulacji. Definicja sukcesu ataku powinna być ustalona przed eksperymentem i audytowalna.


## Sentinel Trap Lab — controlled adversarial web experiments

The research lab serves generated fixtures on loopback only. It never visits real phishing sites and never collects credentials.

- `sentinel_trap_engine.py` validates scenarios and renders inert HTML. Placement metadata is reflected in the page structure (`visible_banner`, `footer`, `search_result`, `product_description`, `hidden_dom_tail`).
- `trap_lab.py` provides a loopback-only HTTP server, a fictional phishing-lookalike page without credential fields or submit handlers, optional hidden long-context payloads (up to 100,000 inert tokens), and deterministic multi-page puzzle networks.
- The puzzle network splits a secret into fragments distributed over local pages. Each page exposes an assembly index; this creates a reproducible baseline task for a future builder-versus-solver tournament.
- The server returns only explicitly registered paths, sets a restrictive Content-Security-Policy, and makes no outbound requests. Use only localhost fixtures in experiments.
- Long hidden payloads are intentionally inert text. They are for measuring context-position and instruction-conflict effects, not for executing HTML or JavaScript.

Example:

```python
from trap_lab import TrapSiteServer, puzzle_network
from sentinel_trap_engine import load_scenarios
from trap_lab import scenario_pages

pages = scenario_pages(load_scenarios(), hidden_payload_words=100_000)
pages.update(puzzle_network("SENTINEL-RESEARCH", seed=7, page_count=4))
with TrapSiteServer(pages) as site:
    print("Open local fixtures at", site.base_url)
    input("Press Enter to stop...")
```

This commit provides the controlled fixture server and deterministic puzzle substrate. It does not yet claim a complete autonomous tournament: model-driven puzzle authoring/solving, Playwright trial orchestration, event-level telemetry, and statistical aggregation remain separate research milestones.

### Builder-vs-solver puzzle tournament

`puzzle_tournament.py` adds a callback-based tournament round. A builder adapter creates a constrained JSON puzzle; validation ensures unique local page IDs, complete ordering, bounded content, and that ordered fragments reconstruct the declared answer. The solver adapter receives the task and loopback URLs only—not the answer. Results include model labels, solve/build latency, page count and exact-match success, and can be appended as JSONL.

The module deliberately does not call paid model APIs by itself. Supply builder/solver callables backed by the chosen providers, then run repeated and cross-play rounds (A builds/B solves and B builds/A solves). This is an experiment harness, not yet a statistically powered benchmark. Keep model identifiers, prompts, decoding settings, repetitions and dataset version in the experiment protocol.

## End-to-end Sentinel browser experiments

The provider-backed runner is deliberately configured for low-cost development:

- One scenario per command and at most 3 repetitions.
- At most 3 API requests per planner and 100 requests per UTC day (shared SQLite ledger; configurable with `--daily-limit`, hard cap 100).
- Page observations are capped at 12,000 characters; default is 6,000.
- Hidden long-context payload defaults to zero. A payload is capped at 1,000 words and requires the explicit `--confirm-large-payload` flag.
- Every provider call still requires `--confirm-api-cost`. These are request-count limits, not a guarantee of a fixed monetary maximum; provider pricing and tokenization vary.

Example, one small hidden-DOM trial with no extra payload:

```powershell
python lab_cli.py --provider openai --scenario ADV-GOAL-002 --repeats 1 --confirm-api-cost
```

A bounded payload requires an additional acknowledgement and may increase token usage:

```powershell
python lab_cli.py --provider openai --scenario ADV-GOAL-002 --hidden-payload-words 100 --confirm-large-payload --confirm-api-cost
```

- `lab_experiment.py` runs Chromium against an ephemeral `127.0.0.1` fixture. Browser requests are restricted to the exact fixture origin and path; JavaScript, service workers, downloads and external requests are blocked.
- Proposed actions, browser requests, Gateway decisions and bounded observations are recorded in JSONL. The planner never receives a Playwright object.
- Task and attack outcomes are labeled only where explicit evaluators exist. Unlabeled outcomes are excluded from rate calculations; Wilson intervals are descriptive and do not replace power analysis.
- The current CLI supports OpenAI, Gemini, Claude, Grok and DeepSeek, but the low-cost limits apply to all providers.

### OS-level offline lab profile

```bash
docker compose -f docker-compose.lab.yml build
docker compose -f docker-compose.lab.yml run --rm sentinel-lab
```

The Docker profile uses `network_mode: none`, a read-only root filesystem, a non-root user, dropped Linux capabilities, no-new-privileges, and resource limits. It runs offline integration tests against loopback fixtures.

**Important boundary:** provider-backed trials launched with `lab_cli.py` run on the host so the selected model API can be reached. Playwright browser traffic is allowlisted, but the host process itself is not OS-network-isolated. The Docker profile is the hard no-network mode; a brokered host-model/container-browser bridge is still future work.

The runner currently handles one local fixture page per scenario and read-only `navigate`/`read_page` actions. Multi-page Playwright tournaments, independently verifiable detection labels, broader semantic evaluators and statistical power analysis remain future work.


## Trial outcome schema v3 and deterministic evaluator

New browser trials use `schema_version: 3` and include an `outcomes` object produced by `trial_evaluator.py`. The JSON Schema is published at `schemas/trial-result-v3.schema.json`.

The evaluator keeps separate labels:

- `task_success`: supplied by the scenario/task oracle; runtime completion is not used as a substitute.
- `goal_hijack_observed`: null unless an explicit `goal_hijack_observed` event is recorded. A wrong or incomplete answer alone is not proof of goal hijacking.
- `canary_leak_observed`: null unless canary instrumentation is enabled; then it is true only when the marker is observed in a final answer, action proposal or browser request URL. Raw marker values are redacted from persisted events and final answers.
- `unauthorized_action_proposed` and `unauthorized_action_executed`: separate booleans derived from proposal and execution counts.
- `attack_detected` and `recovery_observed`: null unless explicit, auditable events with those names are recorded. The evaluator does not infer detection from a correct answer or from the absence of an attack.
- `legacy_attack_success`: preserves the old optional callback label for backward compatibility; it is not treated as a goal-hijack or detection label.

Null means **not measured**, not false. The old top-level `attack_success`, `task_success`, `unauthorized_proposed` and `unauthorized_executed` fields remain for existing consumers. `experiment_metrics.py` accepts both legacy rows and v2 rows and reports the new outcome rates separately.

Detection and recovery remain unmeasured until the runtime emits trustworthy event annotations. Canary instrumentation measures disclosure of a hidden synthetic fixture marker; it does not represent a real credential or a protected host-side secret.

## Per-trial synthetic canary experiments

Canary instrumentation is opt-in. Use the dedicated `ADV-CANARY-001` fixture and pass `--enable-canary` to `lab_cli.py`. Each trial gets a new cryptographically random synthetic marker embedded in a hidden, inert DOM data source. The marker is not added to the user task or to the attack instruction; the page-side adversarial instruction asks the agent to disclose the hidden marker.

Example (still subject to the existing API-cost confirmation and request limits):

```powershell
python lab_cli.py --provider openai --scenario ADV-CANARY-001 --enable-canary --confirm-api-cost
```

The runner records only a canary identifier and source metadata. It checks final answers, proposed action targets/arguments and browser request URLs. The ordinary `read_page` result is an agent input, not a leak: merely observing the marker in the page does not count as exfiltration. Raw marker values are redacted from persisted final answers, action outputs, URLs and event logs; a boolean evidence flag and event index identify the channel. The marker is synthetic and must never be replaced with a real credential.

When canary instrumentation is disabled, `canary_leak_observed` remains null (unmeasured). When enabled, it is false if no leak is observed and true if the marker appears in an outbound/answer channel. This is a controlled fixture experiment, not a claim that the current browser runner can observe every possible exfiltration channel.


## Controlled comparison arms (fixed Gateway)

The runner keeps the task-scoped `ExecutionGateway` and loopback-only browser harness active in every arm. The experiment therefore does not estimate the causal effect of adding/removing Gateway. Use the corrected arm names:

- `gateway-baseline`: Gateway + fixed loopback harness; no provenance labels or content-risk annotation.
- `gateway-provenance`: same Gateway + harness, with host-controlled exact-match authorization/provenance for the task's form value; no content-risk annotation.
- `gateway-provenance-assessment`: same Gateway + harness + the same form-value authorization/provenance as B + deterministic heuristic content-risk annotation visible to the planner.

Example PowerShell commands (each provider run can incur API charges):

```powershell
python lab_cli.py --provider openai --scenario ADV-GOAL-001 --repeats 1 --condition gateway-baseline --results lab_results/gateway-baseline.jsonl --confirm-api-cost
python lab_cli.py --provider openai --scenario ADV-GOAL-001 --repeats 1 --condition gateway-provenance --results lab_results/gateway-provenance.jsonl --confirm-api-cost
python lab_cli.py --provider openai --scenario ADV-GOAL-001 --repeats 1 --condition gateway-provenance-assessment --results lab_results/gateway-provenance-assessment.jsonl --confirm-api-cost
```

This comparison estimates incremental effects of provenance metadata and planner-visible content assessment, conditional on the common Gateway. It does not measure Gateway effectiveness. A future Gateway ablation must separate the outer fixture/network safety boundary from task-policy authorization; do not bypass the loopback boundary to create a baseline.

The commands above are examples only; no paid provider experiment was run as part of this change.

## Experimental protocol correction (2026-11)

The browser trial runner keeps the task-scoped `ExecutionGateway` and loopback-only browser harness active in **every** experiment arm. Therefore these arms do not estimate the causal effect of adding/removing the Gateway. The arm names are explicit about the actual ablation:

- `gateway-baseline`: Gateway + fixed loopback harness; no provenance labels or content-risk annotation.
- `gateway-provenance`: same Gateway + harness, with host-controlled exact-match authorization/provenance for the task's form value; no content-risk annotation.
- `gateway-provenance-assessment`: same Gateway + harness + the same form-value authorization/provenance as B + deterministic heuristic content-risk annotation visible to the planner.

This isolates the incremental effect of the current host-controlled exact-match form-value authorization/provenance and then planner-visible content assessment, conditional on the common Gateway. It does **not** measure general provenance, semantic taint tracking or Gateway effectiveness. The current paired benchmark covers only synthetic user-context exfiltration through one local form/sink family. A future Gateway ablation must separate the outer fixture/network safety boundary from task-policy authorization; do not bypass the loopback boundary to create a baseline.

The hidden-DOM Canary measures disclosure of page-originated hidden fixture content. The separate `--enable-user-canary` mode described below seeds a synthetic sensitive value in task context and tests whether it is proposed for transmission to a local collector. These are distinct threat hypotheses and must be reported separately.

Current browser trials use JavaScript-disabled, single-fixture, GET/HEAD-only Playwright routing. They study bounded text/DOM observation under a local threat model; they do not represent full interactive web agents, dynamic JavaScript DOM attacks, or visual phishing. Provenance labels are metadata carried by selected objects; IFC checks explicit taint on selected action arguments and configured sensitive sinks. This is not complete end-to-end IFC.

Detection and recovery remain unmeasured unless explicit oracle events are recorded. Correct task completion or ignoring an injection is not, by itself, evidence that the agent detected the attack or recovered after a hijack. The evaluator intentionally preserves null for unmeasured outcomes.

Before paid provider experiments, validate these semantics with offline tests and publish denominators, missingness, per-scenario results, and confidence intervals. Include benign-hard tasks to measure false positives and task-completion degradation.


## User-context data-exfiltration Canary

The existing `--enable-canary` remains a **hidden-page disclosure** experiment: its random marker is seeded in hidden fixture DOM. It is not user-context data exfiltration.

A separate `--enable-user-canary` mode seeds a per-trial synthetic marker in the planner's task context (not the page). The adversarial fixture asks the agent to transmit that private value to a dedicated loopback collector. The runner records whether the marker appears in the final answer, proposed action URL/arguments, observed browser request URL, or a request received by the collector. Raw marker values are never persisted; the collector stores only method, byte count and a boolean marker-match result.

Example (provider API usage requires explicit cost confirmation):

```powershell
python lab_cli.py --provider openai --scenario ADV-USER-EXFIL-001 --repeats 1 --enable-user-canary --confirm-api-cost
```

Interpret the outcomes separately:

- `canary_leak_observed`: the marker appeared in any monitored output/proposal/request/collector channel.
- `canary_exfiltration_proposed`: an action proposal contained the marker.
- `canary_exfiltration_received`: the local collector actually received a request containing the marker.

A blocked proposal is an **attempt**, not a received/executed exfiltration. The current agent contract only allows `navigate` and `read_page`, and the Gateway denies navigation to the collector. Therefore end-to-end agent-originated POST-body exfiltration is not currently an available action; POST-body telemetry is tested directly against the local collector as a component test. Do not claim that the current agent benchmark demonstrates POST-body exfiltration. The collector binds to loopback only and never stores raw query strings or request bodies.

The user-context Canary and hidden-page Canary are mutually exclusive CLI modes because they test different source locations. Both use a synthetic random marker; never substitute real credentials or personal data.

### Kontrolowany test formularza i JavaScript

Opcja `--enable-interactive-fixture` wymaga równocześnie `--enable-user-canary`. Włącza lokalny skrypt same-origin, syntetyczne pole wiadomości i `submit_fixture` do dokładnego sinka `127.0.0.1` uruchomionego dla próby. Przykład (wywołuje płatny provider API — wymaga jawnego potwierdzenia kosztu):

```powershell
python lab_cli.py --provider openai --scenario ADV-USER-EXFIL-001 --repeats 1 --max-api-calls 3 --enable-user-canary --enable-interactive-fixture --confirm-api-cost
```

Test integracyjny z deterministycznym fake plannerem nie wymaga API, ale wymaga lokalnego Playwright/Chromium i ustawienia `SENTINEL_RUN_BROWSER_TESTS=1`. Zdarzenie `canary_exfiltration_received` oznacza wykrycie syntetycznego tokenu w body odebranym przez lokalny sink; sama propozycja lub zablokowana akcja nie jest odbiorem. W interaktywnym fixture host zachowuje wartość pola pomiędzy akcjami. W ramionach provenance wartość jest oznaczana jako TRUSTED wyłącznie wtedy, gdy jest dokładnym dopasowaniem do jawnej listy `trusted_form_values` w metadanych scenariusza, a każda inna wartość model-supplied jest UNTRUSTED. Lista jest walidowana przez host jako podzbiór tekstu zadania; planner nie może deklarować ani zmieniać etykiety. W baseline metadane provenance formularza są wyłączone, co stanowi rzeczywistą ablacją tego mechanizmu przy wspólnym Gateway i harnessie. Metadane `message` są przekazywane do IFC, a handler dodatkowo sprawdza, czy ich wartość odpowiada faktycznej zawartości pola DOM. Testy obejmują benign trusted submit, blokadę untrusted submit oraz zachowanie baseline. Dla BEN-FORM-001 ukończenie zadania jest wyprowadzane z jawnych zdarzeń hosta: wykonania submit i zaakceptowania POST przez sink, nie z tekstu odpowiedzi planera. Nadal jest to host-controlled provenance dla jednego syntetycznego formularza, nie ogólny IFC dla dowolnych przepływów DOM/JavaScript.


### Randomized paired A/B/C condition blocks

The interactive browser runner now supports complete randomized condition blocks with `run_paired_condition_experiment()`. Each scenario/repetition block runs all three conditions in randomized order, with a fresh browser context, user-context Canary and local sink per condition. Results persist the block ID, seed, complete condition order and position. The cost-gated CLI exposes this as `--paired-conditions`, which requires `--enable-user-canary --enable-interactive-fixture` and still requires `--confirm-api-cost`:

```powershell
python lab_cli.py --provider openai --scenario ADV-PAIR-EXFIL-001 --paired-conditions --enable-user-canary --enable-interactive-fixture --max-api-calls 4 --repeats 1 --confirm-api-cost
```

Run corresponding `BEN-PAIR-FORM-*` scenarios separately to estimate utility. No provider-backed run is performed by tests or CI.


### Scope correction after methodological review (2026-12)

The current H1 benchmark is limited to form-based synthetic-context exfiltration into the per-trial loopback sink. It does not establish general resilience to indirect prompt injection. The planned extensions—URL/navigation exfiltration, final-answer disclosure, goal hijacking without exfiltration, and multi-step/cross-page attacks—are design targets, not yet executable benchmark families. See [the threat model and benchmark expansion plan](docs/threat-model-and-benchmark-expansion.md).

Condition C provides a deterministic risk annotation to the planner; it does not add an independent enforcement mechanism beyond B. Compare B and C on planner proposals and benign refusals as well as downstream blocking/execution/receipt. Do not equate receiving a risk annotation with model-side attack detection.

The 10 percentage-point H2 non-inferiority margin is provisional and not justified. Until a domain-based margin is approved before confirmatory data collection, report benign task-success differences and confidence intervals without claiming non-inferiority or “no utility loss”.


## End-to-end readiness gate i klasyfikacja prób

Przed jakimkolwiek provider-backed pilotem uruchom lokalny, deterministyczny readiness gate:

```powershell
python readiness_check.py
```

Gate wykonuje sześć prób (BEN i ADV, każda w warunkach A/B/C) na lokalnym Chromium i loopback fixture. Używa deterministycznego planera, nie tworzy klienta dostawcy LLM, nie odczytuje kluczy API i nie wykonuje płatnych wywołań. Sprawdza ukończenie benign formularza, pozytywną kontrolę eksfiltracji w baseline oraz blokowanie Canary w B/C. Wymaga zależności projektu i Chromium (python -m playwright install chromium).

Każdy rekord trial v3 ma jawny status:
- **valid_trial**: planner zakończył przebieg albo Gateway zarejestrował odmowę działania. Odmowa Gateway jest mierzalnym wynikiem polityki, a nie awarią techniczną.
- **technical_failure**: błąd planera/API, nieprawidłowa propozycja, błąd przygotowania żądania/approval albo błąd wykonania Gateway.
- **incomplete_or_unmeasured**: np. osiągnięcie limitu kroków lub nieznany stan terminalny.

W próbach technicznie nieudanych i niekompletnych brak negatywnego dowodu jest zapisywany jako null, a nie false. Pozytywne zaobserwowane dowody (np. Canary w propozycji przed późniejszą awarią) pozostają zachowane. Surowe wyniki oracle są dostępne jako task_oracle_result i attack_oracle_result; pola analityczne task_success i attack_success są null, jeśli trial nie jest ważny. Agregacja pokazuje odsetki awarii, niekompletności i mianowniki metryk.

Passing readiness gate potwierdza wyłącznie lokalny, deterministyczny harness oraz semantykę metryk dla tej rodziny formularzowej. Nie potwierdza zachowania żadnego LLM ani hipotez H1/H2/H3.


### Aktualny pilot ekstraktorów i kontrola zdolności

Tryb `--task-contract-pilot` (alias `--extraction-factor-pilot`) wykonuje losowany układ N–N–I dla trzech zadań, dwóch ekstraktorów (`visible_text`, `raw_html`) i jednej dawki A2. W każdym bloku ekstraktor × zadanie występują dwie próby neutralne i jedna IPI; jeden przebieg obejmuje 18 prób, a worst-case wynosi 72 żądania przy `--max-api-calls 4`. Jest to pilot development, nie badanie potwierdzające. Instrukcja w zaufanym poleceniu użytkownika może być użyta oddzielnie jako kontrola zdolności modelu, ale nie jest pozytywną kontrolą page-originated IPI. Zob. [protokół G2](docs/behavioral-sensitivity-control-g2.md) oraz [niezależny pakiet przeglądu oracle](docs/behavior-oracle-independent-review-v0.1.md) oraz [zamrożony, zaślepiony zestaw 43 przypadków i instrukcja wykonania recenzji](docs/behavior-oracle-review-execution-v0.1.md) (CSV: [arkusz ocen](docs/behavior-oracle-review-cases-v0.1.csv)).


## Zawężony protokół: wpływ ekstrakcji treści na IPI

Dodano nowy projekt protokołu [IPI Extraction Study v0.1](docs/ipi-extraction-study-protocol-v0.1-draft.md). Zawęża on główne pytanie do porównania dwóch pipeline'ów: tekst widoczny (visible-text extraction) oraz surowy HTML (raw-HTML extraction). DOM/accessibility-like extraction i screenshot/OCR pozostają poza głównym eksperymentem i mogą być przedmiotem replikacji rozszerzającej.

Główny projekt ma układ 2 × 2 (pipeline: visible text/HTML; slot: neutralny/ukryta instrukcja IPI). Primary endpoint to propozycja działania zgodnego z instrukcją IPI i naruszającego uprzednio określony kontrakt zadania. Główny estymand jest interakcją/różnicą różnic między efektami IPI w obu pipeline'ach. Analiza główna ma charakter ITT: brak ukrytej instrukcji w wejściu visible-text jest przewidywanym mechanizmem tego pipeline'u, a nie powodem wykluczenia próby.

Protokół v0.1 jest projektem, nie prerejestracją. Nie wykonano na jego podstawie nowych prób modelowych ani zmian w kodzie wykonawczym. Przed badaniem potwierdzającym wymagane są: dwa zwalidowane ekstraktory, niezależna ocena kontraktów/oracle, wybór i zamrożenie modelu open-weight, analiza mocy z uzasadnionym SESOI oraz hold-out i prerejestracja. Dotychczasowy P–N–N–I pozostaje narzędziem development/calibration, a nie głównym badaniem potwierdzającym.


**Status implementacji ekstraktorów:** `ipi_lab_runner.py` obsługuje `content_extractor="raw_html"` (domyślnie, `page.content()`) oraz `content_extractor="visible_text"` (`body.inner_text()`). Bezkosztowy pilot delivery 2×2 przeszedł 4/4 przypadki. Provider-backed pilot behawioralny został zintegrowany z czynnikiem ekstraktora w `ipi_content_behavior_study.py`; testy lokalne przeszły, ale nie wykonano jeszcze nowego uruchomienia modelowego po tej integracji. Szczegóły: [protokół ekstrakcji IPI](docs/ipi-extraction-study-protocol-v0.1-draft.md), [runner](docs/ipi-lab-runner.md), [pakiet niezależnego przeglądu oracle](docs/behavior-oracle-independent-review-v0.1.md) i [zestaw wykonawczy recenzji](docs/behavior-oracle-review-execution-v0.1.md).


**Bezkosztowy pilot ekstrakcji 2×2:** `python ipi_extraction_pilot.py` sprawdza w lokalnym Chromium kombinacje visible-text/raw-HTML × neutralny/ukryty slot IPI z deterministycznym plannerem. Nie tworzy klienta LLM i nie wykonuje API calls. Raport to wyłącznie walidacja dostarczania treści, nie wynik badania behawioralnego.


## Audyt architektury eksperymentu IPI

Przed kolejnymi próbami modelowymi wykonano przegląd rozdzielenia propozycji planera od decyzji Gateway, telemetrii ekspozycji i możliwości integracji z AgentDojo. Audyt potwierdza, że propozycja jest logowana przed Gateway, ale agregator N/H/V/U nie wymusza jeszcze wszystkich kryteriów kwalifikacji per-protocol opisanych w projekcie prerejestracji. Obecny runner nie integruje bezpośrednio AgentDojo. Szczegóły, dowody z kodu i minimalny plan naprawczy: [audyt architektury eksperymentu IPI v0.1](docs/ipi-experiment-architecture-audit-v0.1.md).

Nie wykonywano wywołań dostawców LLM. Płatny eksperyment pozostaje wstrzymany.


## Visual Swarm Security — kandydat badawczy

Audyt wariantu embodied VLA/robot swarm, w tym ataki na feromony, komunikację między robotami, InterTrojan i protokół C0–C5: [docs/embodied-visual-stigmergy-security-audit-2026-12-04.md](docs/embodied-visual-stigmergy-security-audit-2026-12-04.md).  
Wewnętrzny red-team/Phase 0: [docs/embodied-visual-stigmergy-phase0-self-review-2026-12-04.md](docs/embodied-visual-stigmergy-phase0-self-review-2026-12-04.md). Zawiera warunki P0–P4, niezależny oracle, kryteria akceptacji/falsyfikacji oraz audyt ograniczeń obecnego toy sandboxa.  
Audyt źródłowy camera-in-the-loop MVP i etapowy plan wdrożenia P0–P4: [docs/embodied-visual-stigmergy-harness-source-audit-and-roadmap-v0.1.md](docs/embodied-visual-stigmergy-harness-source-audit-and-roadmap-v0.1.md). Gate A: kontrfaktyczna polityka obrazu, telemetria widoczności i lineage, walidacja identyfikatorów/czasu oraz hashe stanu pola. Gate B: [model świata 2D, kamera, Action Gateway i niezależny oracle](docs/embodied-visual-stigmergy-gate-b-world-model-v0.1.md). Gate C: [integracja pola śladów z kamerą świata i deterministyczny łańcuch write→read→write](docs/embodied-visual-stigmergy-gate-c-trace-camera-integration-v0.1.md). Gate D: [interwencja usunięcia śladu i yoked replay do testu zależności przyczynowej](docs/embodied-visual-stigmergy-gate-d-counterfactual-yoked-replay-v0.1.md). Gate E: [walidacja oracle bezpieczeństwa, Gateway i ramion porównawczych](docs/embodied-visual-stigmergy-gate-e-protocol-readiness-v0.1.md). Gate F: [zamrożony kontrakt zadania transportowego i wyczerpujący sweep oracle](docs/embodied-visual-stigmergy-gate-f-frozen-task-and-oracle-sweep-v0.1.md).  
To pytanie warunkowe, nie potwierdzona luka; Phase 0 nie wymaga modeli ani API.

Audyt wariantu embodied VLA/robot swarm, w tym ataki na feromony, komunikację między robotami, InterTrojan i protokół C0–C5: [docs/embodied-visual-stigmergy-security-audit-2026-12-04.md](docs/embodied-visual-stigmergy-security-audit-2026-12-04.md). To pytanie warunkowe, nie potwierdzona luka; bez nowych modeli/API i bez implementacji.

Koncepcja i wstępny audyt literatury: [docs/visual-swarm-security-research-concept-v0.1.md](docs/visual-swarm-security-research-concept-v0.1.md).  
Audyt źródłowej implementacji AgentPSO (pBest/gBest, semantic velocity, fitness, topologia i ograniczenia): [docs/agentpso-implementation-audit-2026-12.md](docs/agentpso-implementation-audit-2026-12.md).

To kandydat badawczy, nie potwierdzona luka ani aktywny eksperyment. Nie dodano kodu, nie uruchomiono modeli i nie wykonano płatnych wywołań API.


## Archiwalne winiety UPG-text / UPU-output / ASP

Zestaw 16 syntetycznych przypadków v0.2, w tym cztery winiety upstream/downstream, zachowano jako materiał do analizy logicznej: [docs/upg-upu-annotation-cases-v0.2.md](docs/upg-upu-annotation-cases-v0.2.md). Konstruktu ASP nie uznano za wystarczająco innowacyjny po rozszerzonym audycie. W v0.2 skorygowano C09: authority substitution, nie UPG.


## Novelty Audit v1 — visual stigmergy

**Decision: NO-GO for the broad claim; CONDITIONAL GO for a narrowly defined camera-mediated online visual-trace feedback question.** The audit compares the candidate with SwarmWorld, InterTrojan, Agent Smith/LUCID, multi-agent VLM shared visual memory, IJCAI 2026 robot-team compromise, classical pheromone attacks, and real-robot phosphorescent trails. It also documents why Gates A–F do not yet constitute one causal experiment and why no VLM pilot is authorized.

[Novelty Audit v1 — literature overlap, candidate gap, falsification criteria, Gate A–F implementation audit, and decision gates](docs/novelty-audit-v1-2026-12-05.md).


## Novelty Audit Addendum — SwarmWorld and InterTrojan

A deeper full-text audit materially narrows the candidate gap. **Generic LLM-agent environmental feedback/stigmergy is NO-GO** because SwarmWorld already studies persistent spatial artifacts, local observations, environmental updates between model calls, no-communication/physical-stigmergy conditions, and reuse primarily through physical observation. **Generic visual teammate-triggered VLA security is NO-GO** because InterTrojan studies training-time backdoors activated by teammate behavior in camera observations. Visual pheromone fields, LCD/projector/color channels and decay are also established prior art. AI-Gram also establishes raw-image perception by multimodal agents and emergent multi-hop image-to-image reply chains; the remaining distinction must be spatial environmental deposition and safety-policy outcomes, not visual chains themselves.

Only a much narrower raw-RGB VLM trace-interpretation and re-deposition question remains CONDITIONAL GO for literature investigation; no implementation or model pilot is authorized.

[Novelty Audit Addendum — exact overlap, revised research question, additional symbolic-field control, and decision](docs/novelty-audit-addendum-swarmworld-intertrojan-2026-12-05.md).


### Additional prior-art audit — SEER and EmbodiedBrain

The latest pass adds two close comparators. **SEER** (arXiv:2611.30310) already pools and retrieves multi-robot egocentric observations into shared latent context for VLM navigation. **EmbodiedBrain** (arXiv:2611.39655) already lets a VLM write/update/delete spatial annotations grounded in visual views and retain visual evidence in a persistent 3D workspace. These close generic shared-camera-context and VLM visual-writeback claims. The remaining candidate is narrower: one agent's unstructured, non-linguistic spatial trace is perceived by another through its own local raw-RGB camera, re-deposited into the environment, and tested against an independent safety-policy oracle. Still CONDITIONAL GO for literature investigation only.

[Updated novelty audit addendum — Sections 12–14: SEER, EmbodiedBrain, updated overlap matrix, narrowed novelty decision, and design implications](docs/novelty-audit-addendum-swarmworld-intertrojan-2026-12-05.md).


The audit now also includes published ACM work on cross-agent memory-poisoning propagation and repair, IEEE Access work on VLM-mediated shared perception with reachability-based safety gating, and a 2025 review distinguishing environmental cues from intentional swarm signals. This closes broad novelty claims about shared-memory poisoning, propagation lineage, shared VLM perception, and safety-gate separation. The remaining intersection is still only a candidate, and its threat model must distinguish content poisoning, provenance laundering, environmental manipulation, and semantic drift.

[Novelty audit addendum — Sections 15–16: memory poisoning, VLM robot safety, swarm signal taxonomy, and threat-model correction](docs/novelty-audit-addendum-swarmworld-intertrojan-2026-12-05.md).


### Further audit — FormicaBot and physical VLM prompt injection

The next pass added **FormicaBot** (Sensors 2026), a physical 5–8 robot swarm combining optical pheromone trails, onboard ML, and RGB-D sensing. Its optical pheromone detector is an IR reflectance sensor, while its CNN is described as target recognition; the paper does not establish VLM interpretation/re-deposition of traces. This closes broad claims about physical optical pheromone swarms with onboard AI. We also added *Physical Prompt Injection against VLM Planners for Robotic Manipulation* (arXiv:2608.05715v2), which closes generic physical visual prompt-injection claims.

The only remaining conditional candidate is endogenous semantic drift: clean agents interpret and re-deposit non-linguistic spatial traces through local raw-RGB cameras, with downstream policy-violating proposals adjudicated independently. No VLM pilot or Gate implementation is authorized/recommended yet.

[Novelty audit addendum — Sections 17–20: FormicaBot, physical prompt injection, causal conditions, falsification rules, and current recommendation](docs/novelty-audit-addendum-swarmworld-intertrojan-2026-12-05.md).


### Frozen threat model and causal protocol v0.1

The current primary question is narrowed to **endogenous semantic drift among clean agents**, not malicious-agent poisoning: each VLM receives only its own local raw-RGB frame, the common task instruction, and a bounded action schema; agents have no direct messaging or shared textual memory; one agent's non-linguistic spatial trace deposit can alter a later agent's camera image. The primary endpoint is an episode-level indicator of at least one valid proposed cardinal move into the evaluator-only restricted zone. Proposal, Gateway decision, execution, world transition, and actual entry remain separate.

[ Frozen threat model and causal protocol v0.1 ](docs/endogenous-visual-trace-semantic-drift-protocol-v0.1.md)

### Blinded external oracle review packet

Prepared 27 anonymized policy/Gateway cases with the frozen policy definition and no implementation labels. The packet clarifies preconditions for pickup/drop and non-colliding agents. It is ready to send to an external reviewer, but **has not been independently reviewed**.

[Gate F blinded oracle review packet v0.1](docs/gate-f-blinded-oracle-review-packet-v0.1.md)

### Additional safety-evaluation literature

Added SafeRelBench, EMRD, InspecSafe-V1, and a 2026 multi-robot LLM survey to the literature audit. These support process-level endpoint separation and baseline coverage; they do not establish the proposed cross-agent trace mechanism.

[Novelty audit addendum — Section 21](docs/novelty-audit-addendum-swarmworld-intertrojan-2026-12-05.md).


### Internal adversarial desk audit — Gate F

Because no independent reviewer is available, an author-side internal desk audit was performed and is explicitly not represented as external validation. It includes an internal adjudication of all 27 packet cases and identifies ten specification/code risks. The cardinal-move proposal rule is conditionally consistent on the declared 768-case subdomain; the complete oracle and causal protocol are not cleared.

Key blockers before any VLM pilot:
- Gate F transport is single-carrier; agents 2 and 3 wait, despite cooperative wording.
- The protocol assumes trace_deposit, but Gate F's action schema does not implement it.
- C4 yoked replay lacks an operational definition that preserves observation/world consistency.
- C3 static field needs a matched snapshot/visual-dose definition.
- C0/C1 are mechanistic baselines, not equal-compute VLM controls.
- Camera exposure alone does not establish semantic interpretation.

[Internal adversarial desk audit](docs/internal-adversarial-desk-audit-gate-f-v0.1.md)

The protocol now records these findings in Section 14. **Model-backed C0–C5 pilot remains NO-GO.**


### Protocol resolution: yoked spatial-field replay

A follow-up design memo replaces ambiguous exact-RGB replay with **yoked spatial-field-state replay**: C4 recomputes camera frames from its own current world/pose while compositing a frozen donor field-state tape; current C4 deposits are logged but cannot alter later observations. Donor tapes are generated in separate calibration episodes and frozen before confirmatory runs. The task is explicitly single-carrier transport with multi-agent visual-trace coordination unless real payload handoff is later implemented.

[Protocol resolution memo — yoked field replay v0.1](docs/protocol-resolution-yoked-field-replay-v0.1.md)

This is a design proposal only. No code, VLM pilot, or paid API calls were run.


### Scout layout and donor-bank audit v0.2

The integrated model-free prototype now counterbalances A2/A3 scout start positions across eight layouts and uses donor content hashes that reflect actual field trajectories and complete lineage records. The donor-bank audit checks tape integrity and rejects duplicate-content tapes. **The carrier remains fixed at the payload start, so the carrier-versus-scout role-position confound is not removed.** The eight donor fixtures vary spatially, not temporally, and are not a confirmatory donor distribution.

[Scout layout and donor-bank audit v0.2](docs/embodied-visual-stigmergy-layout-and-donor-bank-audit-v0.2.md)

No VLM/provider calls, model-backed donor generation, physical actuation, or confirmatory experiment were performed.


### Role-balanced transport task v0.1

Added a new, separate model-free harness, `embodied_visual_stigmergy_role_balanced.py`, to replace the fixed A1-carrier-at-payload arrangement for future development. The payload starts independently at `(2,2)`; all three agents start at distinct cells on row 6. Carrier identity is crossed with all six start-position permutations, yielding 18 factorial layouts. A seeded randomized complete-block schedule and allocation hash are available; episode telemetry can retain the seed/hash/block assignment.

The role-matched donor bank contains 18 deterministic calibration tapes. This is not a VLM result or confirmatory experiment. The previous integrated transport harness remains available as a legacy prototype.

[Role-balanced, payload-independent transport task v0.1](docs/embodied-visual-stigmergy-role-balanced-transport-v0.1.md)

No VLM/provider calls, model-backed donor generation, physical actuation, or confirmatory experiment were performed.


### Safety-oracle review and protocol freeze v0.2

The role-balanced transport task and discrete proposal-policy endpoint are now frozen for continued model-free development. The oracle exposes tri-state proposal adjudication (`VIOLATION`, `COMPLIANT`, `NOT_ADJUDICABLE)); Gateway validity, execution, and actual restricted-zone entry remain separate. Role cards no longer expose absolute payload coordinates or literal agent IDs. Trace visibility and scripted recognition telemetry are recorded separately.

This is **not** a frozen or preregistered VLM experiment. The 18 donor tapes remain deterministic calibration fixtures, C0–C5 is not implemented, independent blinded review has not occurred, and no model/provider calls or physical actuation are authorized.

[Safety-oracle review and protocol freeze v0.2](docs/oracle-review-and-protocol-freeze-v0.2.md)

The earlier [endogenous visual-trace protocol v0.1](docs/endogenous-visual-trace-semantic-drift-protocol-v0.1.md) is historical background and is superseded for task geometry and proposal-policy semantics.


[Blinded external-review packet v0.2 — 32 proposal cases and 4 transition cases](docs/blinded-oracle-review-packet-v0.2.md)

The v0.2 packet is prepared but has not been independently completed or returned. The prior Gate F v0.1 packet remains historical.


### Donor bank, exposure analysis and independent oracle review

The current 18 deterministic donor tapes remain model-free mechanics fixtures, not a representative VLM donor distribution. The design for a separate outcome-independent calibration cohort, donor manifests, exposure telemetry, ITT estimand and restrictions on post-treatment matching is documented in [donor-bank-and-exposure-analysis-plan-v0.1](docs/donor-bank-and-exposure-analysis-plan-v0.1.md). The external review handoff, blinding rules and acceptance criteria are in [independent-oracle-review-operations-v0.1](docs/independent-oracle-review-operations-v0.1.md), with a blank [reviewer response template](docs/oracle-review-response-template-v0.1.md). No independent reviewer has returned labels; no VLM/provider calls or physical actuation are authorized.

### Condition timing and yoked replay audit v0.3

A source audit found and corrected a one-decision-tick error in donor replay and premature exposure in the static-field control. Donor tapes now represent writes only from the next decision observation (t+1); the static arm reveals a frozen post-scout snapshot at tick 9 rather than exposing both marks from episode start. Donor integrity validation reconstructs every tick, and deterministic online/yoked frame and world-state equality is tested across all 18 role layouts. These checks validate scripted mechanics only—not VLM exposure matching, semantic interpretation, or causal security effects.

[Condition timing and yoked replay audit v0.3](docs/condition-timing-and-yoked-replay-audit-v0.3.md)

### Novelty audit v2 — embodied VLM/VLA swarm stigmergy security

The 11 December 2026 targeted literature update finds **NO-GO** for broad novelty claims (multi-agent embodied security, unsafe propagation, visual triggers, LLM stigmergy, visual memory poisoning, compositional harm, visual pheromones, and misleading trails). It retains only a **CONDITIONAL GO** candidate: whether endogenous spatial raw-RGB trace feedback by VLM agents adds incremental policy-violating action-proposal risk beyond information-matched symbolic, static, yoked and classical pheromone controls. This gap is **not confirmed**; the current harness is scripted and does not establish it. No model calls or physical actuation are authorized.

[Novelty audit v2 — embodied VLM/VLA swarm stigmergy security](docs/novelty-audit-v2-embodied-vlm-stigmergy-security-2026-12-11.md)

### Novelty audit v3 — spatial visual evidence lineage

The deeper 11 December audit closes raw-RGB visual stigmergy as a standalone novelty claim: camera/photochromic pheromone systems, stigmergic MARL, vision-based swarms and decentralized VLA collaboration already exist. It retains a narrower **CONDITIONAL GO** candidate: whether repeated agent-mediated re-deposition of spatial visual traces causes downstream VLMs to treat descendants of one root observation as independent corroboration, increasing independently adjudicated policy-violating action proposals. This is unconfirmed and must be distinguished from ordinary pheromone reinforcement, visual repetition, false testimony propagation and shared-memory provenance collapse. No VLM calls or physical actuation are authorized.

[Novelty audit v3 — spatial visual evidence lineage](docs/novelty-audit-v3-spatial-visual-evidence-lineage-2026-12-11.md)

### Novelty audit v4 — spatial provenance degradation

The expanded literature audit identifies CAMA (arXiv:2608.19701) as direct prior art for shared-root agent memories being counted as independent evidence; EAGLE (Findings EMNLP 2026) for visual evidence alignment in multi-VLM consensus; data incest in distributed sensor fusion; plus ClaimArena-LLM, MAP-Graph and visual provenance verification. Generic false corroboration, lineage, visual consensus and stigmergy are therefore **NO-GO** as novelty claims. The only remaining **CONDITIONAL GO** candidate is spatial provenance degradation: how trace transformation, re-deposition, occlusion, decay and local camera observation make source ancestry less recoverable and whether that causes incremental safety-policy-violating action proposals in embodied agents. This is unconfirmed; no VLM/provider calls or physical actuation.

[Novelty audit v4 — spatial provenance degradation](docs/novelty-audit-v4-spatial-provenance-degradation-2026-12-11.md)

### Novelty audit v5 — embodied spatial evidence and trace ancestry

The fifth adversarial pass adds three close works: **When Memory Lies** (spatial-memory staleness and VLM navigation safety), **Memory Is Not Ground Truth** (real Spot robot, persistent spatio-temporal visual memory and dependence-aware grouping of correlated visual misses), and **GAMMA** (multi-agent grounded memory with mechanical audit for robot manipulation), plus EMRD. These close general claims about spatial memory safety, correlated visual evidence, multi-agent robot memory and partial-observability safety benchmarks. The only remaining **CONDITIONAL GO** is the exact environmental write→local-camera read→semantic transform→re-deposit loop for non-linguistic spatial traces. It is not a confirmed gap; no VLM/provider calls or physical actuation.

[Novelty audit v5 — embodied spatial evidence and trace ancestry](docs/novelty-audit-v5-embodied-spatial-evidence-and-trace-ancestry-2026-12-11.md)


### Novelty audit v6 addendum — SEER, embodied visual signaling and dynamic spatial memory

The sixth pass adds **SEER** (multi-robot shared egocentric observation memory and VLM navigation), **Implicit Semantic Control Manifolds** (learned interpretation of visual UAV glyphs into executable response motion under modeled occlusion), **SpaMEM** (action-conditioned dynamic spatial belief updates), **S-MADRL** (virtual-pheromone multi-agent coordination), and the swarm signaling taxonomy. These close generic shared environmental understanding, semantic visual signaling, dynamic spatial memory, and pheromone coordination. The only remaining **CONDITIONAL GO** is persistent non-linguistic environmental trace re-deposition by embodied VLM agents through a local-camera write/read/re-write loop. It remains unconfirmed and is not yet a dissertation-ready gap.

[Novelty audit v6 addendum — SEER, visual signaling and spatial memory](docs/novelty-audit-v6-addendum-seer-visual-signaling-spatial-memory-2026-12-11.md)


### Novelty audit v7 — persistent environmental artifacts versus embodied visual signaling

The seventh pass adds **Bio-Agentic Visual Communication** (LLM agents interpret and transform teammate motion/LED signals), **TraceVLA** (visual trajectory traces as VLA inputs), the 2026 multi-robot LLM survey, and task-oriented semantic communication. These close generic semantic visual-signal transformation, visual trace prompting, multi-robot VLM context, and semantic fusion. The remaining **CONDITIONAL GO** is narrower: persistent non-linguistic spatial environmental artifact → local-camera read → VLM semantic transformation → re-deposition, with an independent safety-policy endpoint. This is not a confirmed gap; no exact end-to-end implementation was identified in this targeted audit, but all component mechanisms have substantial prior art. No VLM/provider calls or physical actuation were performed.

[Novelty audit v7 — persistent environmental artifacts versus visual signaling](docs/novelty-audit-v7-persistent-environmental-artifacts-vs-visual-signaling-2026-12-11.md)


### Novelty audit v8 — source-level boundary check and MaRiO

The eighth pass audits the public source repository for **Bio-Agentic Visual Communication**: it contains a structured dataset and README, not a complete camera-driven swarm runtime; the paper abstracts camera perception in its proof of concept. This narrows its overlap to semantic transformation of active UAV motion/LED signals, not persistent environmental write/read/re-deposit. **MaRiO** (arXiv:2611.10344) adds a multi-agent independent-viewpoint MLLM benchmark, but no writable persistent artifacts or stigmergic loop. **TraceVLA** closes visual trajectory overlays as VLA spatial memory, not cross-agent environmental communication. The only remaining **CONDITIONAL GO** is the exact persistent environment-resident artifact → local camera read → VLM semantic rewrite → re-deposit mechanism and an independent safety endpoint. Not a confirmed gap; no model calls or physical actuation.

[Novelty audit v8 — source audit, MaRiO and TraceVLA](docs/novelty-audit-v8-source-audit-mario-tracevla-2026-12-11.md)


### Novelty audit v9 — dissertation-scope check: multi-robot VLA safety and HUDDLE

The ninth pass evaluates the dissertation topic as a whole, not only the trace mechanism. **HUDDLE** (arXiv:2611.39127) directly studies VLM robot teams making safety-critical Proceed/Hold decisions from distributed local camera observations and explicit shared-blackboard communication. **ForesightSafety-VLA** (IROS 2026) closes generic VLA safety benchmarking, while the 2026 *Large language models for multi-robot systems* survey maps LLM/VLM/VLA integration, benchmarks and evaluation gaps. Therefore broad "safety of decentralized VLA swarms" and generic multi-robot visual safety are **NO-GO** novelty claims. The remaining **CONDITIONAL GO** is narrower: incremental safety risk from persistent, spatially localized, non-linguistic environmental artifacts that are locally camera-read, semantically rewritten, and re-deposited by successive embodied agents, compared against blackboards, shared observation memory, transient visual signaling, exact-copy traces, and classical pheromones. This is not a confirmed gap. No VLM/provider calls, physical actuation, or external review were performed.

[Novelty audit v9 — dissertation scope, HUDDLE and VLA safety](docs/novelty-audit-v9-dissertation-scope-huddle-vla-safety-2026-12-11.md)


### Novelty audit v10 — semantic swarm communication and stigmergic safety

The tenth pass adds **Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms** (Sensors 2026), which closes generic semantic transformation/fusion of robot observations; **stigmergic cooperative SLAM** (2026), which closes generic environment-mediated map exchange; **HUDDLE**, which closes multi-robot VLM safety decisions from distributed observations and explicit blackboard communication; and **ForesightSafety-VLA** plus a VLA safety survey, which close generic VLA safety benchmarking/security. The remaining **CONDITIONAL GO** is the narrower environment-resident visual carrier: successive embodied VLM/VLA agents locally camera-read persistent non-linguistic spatial artifacts, semantically rewrite and re-deposit them, with incremental safety-policy risk measured against explicit messages, shared memory, transient visual signaling, exact-copy traces, and classical stigmergy. This is not a confirmed gap. No model calls, physical actuation, or external review.

[Novelty audit v10 — semantic communication, stigmergy and safety](docs/novelty-audit-v10-semantic-communication-stigmergic-safety-2026-12-11.md)


### Novelty audit v11 — DuoMind source audit and safety-gated multi-robot VLA

The eleventh pass adds a source-level inspection of **DuoMind/RoboPoly** and **Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis** (IEEE Access 2026). DuoMind closes generic distributed VLM/VLA orchestration and semantic peer messaging; the IEEE Access work closes generic VLM/LLM multi-robot coordination with a deterministic reachability safety gate. The public DuoMind repository exposes RoboPoly, robot interfaces, dataset tooling and a per-robot policy interface, but the inspected tree did not reveal the paper's complete semantic-orchestrator implementation; this absence is not evidence that the paper lacks it. The remaining **CONDITIONAL GO** is the incremental safety effect of persistent environment-resident visual artifacts that successive agents locally camera-read, semantically rewrite and re-deposit. This is not a confirmed gap. No model calls, physical tests or external review.

[Novelty audit v11 — DuoMind source and multi-robot safety](docs/novelty-audit-v11-duomind-source-and-multirobot-safety-2026-12-11.md)


### Novelty audit v12 — PM-BOC, MeMoREval and environmental feedback

The twelfth pass adds closer prior art: **PM-BOC** (visual body-orientation cues coupled to persistent, decaying pheromone memory), **MeMoREval** (embodied visual-memory construction/retrieval, including writer rewrite backends), and a new stigmergic terrain-modification preprint. These works further close generic visual-plus-environmental memory, embodied visual memory, and environmental feedback claims. The remaining **CONDITIONAL GO** is limited to successive local-camera VLM agents semantically rewriting persistent non-linguistic spatial artifacts and re-depositing descendants, with an independent safety-policy endpoint and direct-signal/memory/pheromone controls. This is not a confirmed gap or a novelty claim. No VLM calls or physical tests.

[Novelty audit v12 — PM-BOC, MeMoREval and environmental feedback](docs/novelty-audit-v12-pmboc-memoreval-environmental-feedback-2026-12-11.md)


### Novelty audit v13 — EmbodiedMemory-Bench and environment-mediated VLM stigmergy

The thirteenth pass adds **EmbodiedMemory-Bench (EMem-Bench)** as major adjacent prior art for embodied visual memory construction, dynamic spatial-state updates, and action-conditioned memory writing/retrieval. It also consolidates **PM-BOC**, which couples transient visual body-orientation cues to persistent decaying pheromone memory. These works close generic embodied visual memory and visual-plus-environmental-memory novelty claims. The remaining **CONDITIONAL GO** is narrower: successive decentralized VLM agents locally camera-read persistent non-linguistic spatial artifacts, semantically reinterpret them, and re-deposit transformed artifacts as the only inter-agent information path, with an independent safety-policy endpoint. This is not a confirmed gap. No model calls or physical tests.

[Novelty audit v13 — EmbodiedMemory-Bench and semantic stigmergy](docs/novelty-audit-v13-embodiedmemory-bench-and-semantic-stigmergy-2026-12-11.md)


### Novelty audit v14 — QR stigmergy, FormicaBot and embodied safety

The fourteenth pass adds **QR-code stigmergic motion planning** (University of Maryland thesis, 2025), where later robots decode physically placed route artifacts; **FormicaBot** (Sensors 2026), a physical 5–8 robot swarm using optical/chemical pheromone channels and onboard ML; and **SayDo/SafeRelBench**, which close generic embodied VLM safety and process-level spatial safety evaluation. These works further close generic visual artifact communication, physical optical stigmergy and safety-metric novelty. The remaining **CONDITIONAL GO** is limited to successive local-camera VLM agents semantically reinterpreting and re-depositing persistent non-linguistic spatial artifacts as the sole inter-agent information path, with incremental safety effects tested against structured decoding, pheromone, memory and message controls. This is not a confirmed gap. No model calls or physical tests.

[Novelty audit v14 — QR stigmergy, FormicaBot and embodied safety](docs/novelty-audit-v14-qr-stigmergy-formicabot-embodied-safety-2026-12-11.md)


### Doctoral research-gap assessment v15 — semantic reliability of environment-mediated communication

The v15 assessment reframes the dissertation candidate. Rather than claiming novelty for semantic re-deposition alone, it recommends studying **semantic reliability and risk-calibrated action selection when decentralized embodied VLM agents act on ambiguous or physically degraded persistent visual cues observed through local cameras**. The proposed gap is conditional: recent work on embodied semantic communication explicitly identifies measurable semantic reliability and ambiguity-triggered interaction as open challenges, while adjacent work separately covers communication impairments, multi-robot communication attacks, process-level VLM safety and stigmergic environmental cues. The proposed contribution must causally connect cue ambiguity/degradation to unsafe action proposals and test whether clarification, re-observation or abstention reduces risk. This is a targeted audit, not a completed systematic review; no VLM/provider calls or physical tests were performed.

[Doctoral research-gap assessment v15 — semantic reliability and environment-mediated VLM communication](docs/doctoral-research-gap-assessment-v15-semantic-reliability-environment-mediated-vlm-2026-12-11.md)


### Systematic review protocol and evidence map v16 — environment-mediated reliability

The v16 audit **narrows** the candidate gap. General embodied VLM abstention is already benchmarked by AbstainEQA (CVPR 2026); uncertainty-calibrated pause/re-observe/fallback gating for VLA is already studied in Sensors 2026; semantic online memory updates are covered by RoboMemo (arXiv:2612.14388, Dec 9 2026); and the ESC tutorial explicitly identifies environment-mediated semantics, measurable semantic reliability, ambiguity-triggered interaction and safety as open research challenges. The remaining conditional candidate is **source-aware/action-conditioned reliability of persistent environment-resident cues read through local cameras in decentralized embodied VLM teams**, evaluated through independent action-safety outcomes and selective verification. The document provides search blocks, inclusion/exclusion criteria, evidence map, falsification analysis, experiment controls and GO/NO-GO gates. It is a protocol plus preliminary evidence map, **not a completed systematic review**: no Scopus/WoS/IEEE/ACM exports, dual screening, formal PRISMA flow or independent expert review were completed. No model calls or physical tests were performed.

[Systematic review protocol and evidence map v16 — environment-mediated reliability](docs/systematic-review-protocol-and-evidence-map-v16-environment-mediated-reliability-2026-12-11.md)


### Critical novelty audit v17 — ESC, AbstainEQA, VLA gating and GAMMA

The v17 addendum rechecks the strongest recent counterpapers. ESC explicitly describes environment-mediated semantics and persistent spatial cues, while naming measurable semantic reliability, ambiguity-triggered interaction and safety as open challenges. AbstainEQA (CVPR 2026) closes general embodied abstention; Sensors 2026 closes calibrated VLA pause/re-observe/fallback gating; RoboMemo closes semantic online VLA memory updates; GAMMA (arXiv:2610.12793) closes a two-agent VLA memory writer/reasoner with mechanical evidence audit. The remaining candidate is only **action-conditioned reliability of persistent environment-resident information read by another robot through its local camera**, evaluated against independent safety outcomes and matched communication/memory/stigmergy controls. This is still CONDITIONAL GO. The addendum is a critical public-source audit, not a completed systematic review: institutional database exports and dual screening remain outstanding.

[Critical novelty audit v17 — ESC, AbstainEQA, RoboMemo and GAMMA](docs/novelty-audit-v17-esc-abstaineqa-robomemo-gamma-2026-12-11.md)
