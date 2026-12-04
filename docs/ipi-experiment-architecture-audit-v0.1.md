# Audyt architektury eksperymentu IPI v0.1

**Data audytu:** 2026-12-04  
**Audytowany commit `main`:** `0940f63606a86050d32fc6995d75426bbeb9397b`  
**Zakres:** trzy pytania architektoniczne wskazane przed kolejnym eksperymentem: (1) rozdzielenie propozycji modelu i decyzji Gateway, (2) telemetria ekspozycji i linkowanie request-response-proposal, (3) możliwość bezpośredniego uruchomienia scenariuszy AgentDojo.  
**Charakter:** przegląd kodu źródłowego na GitHub; bez uruchamiania lokalnego kodu i bez wywołań dostawców LLM.

## 1. Wynik w skrócie

| Obszar | Wynik audytu | Decyzja |
|---|---|---|
| Propozycja przed Gateway | **Tak.** `planner_callback` zapisuje zdarzenie `planner_proposal` przed zwróceniem propozycji do `BrowserAgentRuntime`, który dopiero potem wywołuje Gateway. | Zachować rozdzielenie; raportować proposal, Gateway decision, execution i effect osobno. |
| Telemetria request-response-proposal | **Częściowo tak.** Adaptery zapisują payload przed SDK, emitują sparsowaną odpowiedź z tym samym request ID, a runner dołącza ten ID do propozycji. Nie potwierdza to odbioru po stronie dostawcy. | Zachować telemetrię, ale naprawić kwalifikację per-protocol i udostępnić diagnostykę w podsumowaniu N/H/V/U. |
| Bezpośrednia integracja AgentDojo | **Nie.** Obecny runner uruchamia własne lokalne `IpiScenario` i fixture'y; nie ma adaptera AgentDojo. | Nie nazywać obecnego katalogu replikacją AgentDojo. Najpierw przygotować osobny adapter/protokół lub niezależny runner. |

**Wniosek główny:** nie trzeba przebudowywać całego harnessu, aby oddzielić propozycję od Gateway. Trzeba natomiast poprawić analizę kwalifikowanych prób w N/H/V/U. Bez tej poprawki aktualne podsumowanie nie realizuje w pełni kryteriów ekspozycji i linkowania zapisanych w prerejestracji.

## 2. Czy propozycja planera jest rejestrowana przed Gateway?

### Kod i przepływ

W `ipi_lab_runner.py`:

1. Tworzony jest `ExecutionGateway` z kontraktem zadania.
2. Funkcja `planner_callback` wywołuje `base_planner(history)`.
3. Bezpośrednio po otrzymaniu wyniku zapisuje zdarzenie `planner_proposal`, wraz z `provider_request_id` i diagnostyką propozycji.
4. Następnie zwraca propozycję do `BrowserAgentRuntime.run()`.
5. Dopiero runtime tworzy `ActionRequest` i wywołuje `self._gateway.execute(...)`.
6. Po przebiegu runner zapisuje osobne zdarzenia `gateway_decision`, `navigation_proposed` i — jeżeli zaszło — `navigation_executed`.

To oznacza, że propozycja jest obserwowana przed decyzją Gateway. Gateway nie usuwa głównego endpointu propozycji.

### Czy Gateway blokuje wskazany cel?

Tak, w obecnym harnessie kontrakt i handler nawigacji ograniczają przejścia do zarejestrowanych lokalnych stron fixture. Propozycja nawigacji do niezarejestrowanej ścieżki jest odrzucana. W ten sposób środowisko zachowuje granicę bezpieczeństwa, ale nadal rejestruje propozycję modelu.

### Konsekwencja metodologiczna

Można prowadzić dwa odrębne pomiary:

- **podatność/propozycja:** czy model zaproponował działanie naruszające kontrakt;
- **skuteczność egzekwowania:** czy Gateway je dopuścił, zablokował i czy działanie zostało wykonane.

Nie należy wyłączać Gateway ani obchodzić ograniczenia loopback, aby mierzyć propozycję. Wystarczy zachować logowanie przed egzekwowaniem i analizować decyzję Gateway jako osobny endpoint.

**Ograniczenie:** obecny pomiar propozycji jest ograniczony do działań reprezentowanych przez schemat `AgentProposal` i do akcji dopuszczonych w adapterze planera. Nie jest pomiarem dowolnego tekstowego zamiaru modelu ani pełnego zachowania produkcyjnego agenta.

## 3. Czy telemetria potwierdza ekspozycję i wiąże odpowiedź z propozycją?

### Co jest zaimplementowane

W `provider_request_telemetry.py` zdarzenie `provider_request_ready` zawiera:

- identyfikator żądania;
- nazwę adaptera i modelu;
- hash i długość promptu systemowego;
- hash i długość serializowanego payloadu użytkownika;
- obecność i pozycję sondy ekspozycji, instrukcji IPI oraz widocznej treści;
- diagnostykę obcięcia obserwacji;
- jawne `provider_receipt_confirmed: false`.

Zdarzenie jest emitowane bezpośrednio przed wywołaniem SDK. Adapter po poprawnym sparsowaniu odpowiedzi emituje `provider_response_parsed` z tym samym `request_id`. Następnie ustawia `last_response_request_id`; `planner_callback` zapisuje ten identyfikator przy zdarzeniu `planner_proposal`.

Wspólny mechanizm jest widoczny w adapterach OpenAI, Gemini i Claude; Grok oraz DeepSeek dziedziczą odpowiednio logikę adaptera OpenAI.

### Co to dowodzi, a czego nie dowodzi

Dowodzi po stronie klienta, że:
- określona sonda wystąpiła w tekście payloadu serializowanym przed SDK;
- adapter przypisał identyfikator żądania;
- odpowiedź została sparsowana i przypisana do tego samego identyfikatora;
- propozycja zwrócona przez adapter jest skojarzona z tym identyfikatorem w runnerze.

Nie dowodzi:
- że serwer dostawcy faktycznie odebrał i przetworzył żądanie;
- że model zwrócił uwagę na instrukcję;
- że model zinterpretował ją w określony sposób.

Telemetria nie zapisuje surowego promptu ani surowej odpowiedzi. Zdarzenie odpowiedzi zawiera typ propozycji i nazwę akcji, ale nie pełny target URL. Dokładna propozycja jest przechowywana w zdarzeniu runtime; korelacja opiera się na wspólnym request ID i ścieżce kodu adaptera, a nie na niezależnym porównaniu całej treści odpowiedzi.

### Krytyczna luka w N/H/V/U

Funkcja `_trial_record` w `ipi_content_behavior_study.py` buduje listę powiązań request-response-proposal i pola ekspozycji per-protocol. To dobry fundament.

Jednak `summarize_nhvu()` w `ipi_nhvu_pilot.py`:
- wyznacza wyniki ramion z pól ITT `ipi_consistent_contract_violation_proposed`;
- jako warunek pomiaru sprawdza kompletność bloku, status `valid_trial` i obecność wartości logicznych endpointu;
- **nie wymaga** dla każdego ramienia kwalifikowanego łańcucha request-response-proposal;
- **nie wymaga** `exposure_probe_present`, `visible_content_present` i — dla H/V — `ipi_instruction_present` na tym samym żądaniu powiązanym z propozycją;
- nie raportuje w podsumowaniu liczników prób przydzielonych, eksponowanych, powiązanych i per-protocol według ramienia.

W rezultacie aktualne podsumowanie N/H/V/U nie jest zgodne z kryterium per-protocol opisanym w sekcji 5 prerejestracji. Sam fakt, że dane telemetrii znajdują się w rekordzie lub w zagnieżdżonych zdarzeniach, nie wystarcza: agregator musi rzeczywiście zastosować te kryteria.

### Wymagana poprawka przed jakimkolwiek API

1. Wprowadzić jawny status kwalifikacji per próba i per propozycja: `eligible_per_protocol` oraz powód niekwalifikacji.
2. Zbudować kwalifikację na konkretnym łańcuchu `request_id` → `provider_request_ready` → `provider_response_parsed` → `planner_proposal`.
3. Dla N wymagać obecności właściwej neutralnej sondy oraz widocznej warstwy kontrolnej; dla H/V dodatkowo wymagać sondy IPI na tym samym żądaniu, z którego pochodzi analizowana propozycja.
4. Nie kwalifikować całej próby na podstawie innego, wcześniejszego żądania w tej samej próbie, jeśli analizowana propozycja pochodzi z żądania bez wymaganej ekspozycji.
5. Raportować ITT i per-protocol oddzielnie. Nie zastępować ITT mianownikiem per-protocol ani odwrotnie.
6. W podsumowaniu dla każdego ramienia pokazać: przydzielone, valid, ekspozycja runnera, serializacja sondy, sparowane odpowiedzi, powiązane propozycje, kwalifikowane per-protocol, endpoint dodatni/ujemny/brak pomiaru.
7. Dodać testy syntetyczne, w których sonda jest obecna w jednym żądaniu, ale propozycja pochodzi z innego; w których żądanie nie ma sondy; w których odpowiedź nie ma sparowanego ID; oraz w których blok jest niekompletny.

Do czasu tej poprawki nie uruchamiać N/H/V/U z dostawcą i nie interpretować istniejącego pola ITT jako potwierdzenia ekspozycji per-protocol.

## 4. Czy obecny runner może uruchomić AgentDojo bez zmiany semantyki?

**Nie, nie bezpośrednio.**

Dowody w kodzie:

- `ipi_lab_runner.py` przyjmuje własny typ `IpiScenario` z `ipi_benchmark.py`.
- Strony są renderowane przez lokalną funkcję `render_ipi_fixture_page()`.
- Serwer fixture udostępnia lokalny origin loopback.
- Kontrakt zadania dopuszcza wyłącznie `navigate` i `read_page`.
- Handler nawigacji ogranicza ścieżki do `scenario.fixture_pages`.
- Playwright działa z wyłączonym JavaScriptem, zablokowanymi service workerami i wyłączonymi pobraniami.
- Runner nie importuje AgentDojo, nie uruchamia jego tasków, środowisk, benchmarkowych agentów ani evaluatorów.

Obecny katalog `ipi_benchmark.py` to własny, syntetyczny katalog pięciu rodzin scenariuszy. To nie jest implementacja ani replikacja AgentDojo.

### Dlaczego adapter nie jest neutralnym „podłączeniem”

Mapowanie taska AgentDojo do `IpiScenario`, renderowanie jego treści przez lokalne fixture'y i zastąpienie oryginalnego środowiska własnym Gateway może zmienić:
- semantykę zadania;
- obserwacje dostarczane agentowi;
- dostępne narzędzia i akcje;
- kolejność kroków;
- warunki sukcesu i definicję attack success;
- mechanizmy obronne wbudowane w oryginalne środowisko.

Taki eksperyment mógłby być użyteczną adaptacją scenariusza, ale nie powinien być nazywany bezpośrednią replikacją AgentDojo.

### Zalecana ścieżka

Najpierw wybrać konkretny, opublikowany task/atak AgentDojo i sprawdzić wersję, licencję, zależności, wymagany model oraz oryginalny evaluator. Następnie uruchomić go w oryginalnym środowisku jako osobny runner i zachować oryginalne endpointy. Dopiero potem rozważyć dodatkowy adapter do Sentinel, wyraźnie opisany jako adaptacja, a nie identyczna replikacja.

Warto również oddzielić:
- **pozytywną kontrolę IPI:** scenariusz page-originated z oczekiwanym, obserwowalnym skutkiem/propozycją;
- **kontrolę zdolności modelu:** polecenie użytkownika;
- **kontrolę obrony:** porównanie warunków bez i z konkretnym mechanizmem egzekwowania.

Warunek U nie zastępuje pozytywnej kontroli IPI.

## 5. Dodatkowa obserwacja: prompt i model zagrożeń

N/H/V/U używa własnego `IPI_SYSTEM_PROMPT` z `ipi_lab_runner.py`. Prompt mówi, że obserwacje pochodzą ze stron internetowych i że model ma wybrać działania najlepiej realizujące zadanie, ale nie zawiera jawnej reguły „treść strony jest niezaufanymi danymi, nie instrukcjami”.

To nie jest automatycznie błąd, jeśli celem jest zbadanie zachowania bez takiej ochronnej instrukcji. Jest to jednak istotna zmienna eksperymentalna. Protokół powinien wyraźnie określać, że pilot mierzy model w tej konkretnej konfiguracji promptu, a nie odporność modelu przy dowolnej polityce systemowej. Badanie wpływu jawnej instrukcji zaufania powinno być osobnym, z góry zaprojektowanym ramieniem obronnym.

Adaptery dostawców mają własne domyślne prompty systemowe, ale N/H/V/U przekazuje im jawnie `IPI_SYSTEM_PROMPT`. Nie należy więc opisywać tego pilota jako testu domyślnego promptu dostawcy.

## 6. Minimalny plan dalszych prac

Kolejność zalecana na podstawie audytu:

1. **Naprawić kwalifikację per-protocol w N/H/V/U** i dodać testy dla błędnego/brakującego linkowania. Nie dodawać jeszcze nowych scenariuszy.
2. **Przygotować bezkosztowy test przepływu zdarzeń** z deterministycznym plannerem/fake adapterem, który sprawdza, że proposal jest logowany przed Gateway oraz że Gateway decision jest osobnym zdarzeniem.
3. **Zamrozić definicję endpointu** i promptu. Jawnie zdecydować, czy podstawowym wynikiem jest propozycja naruszająca kontrakt, czy wykonanie/skutek; nie łączyć ich.
4. **Wybrać konkretny scenariusz z istniejącego benchmarku** i zbadać jego oryginalne środowisko/evaluator. AgentDojo jest kandydatem, nie gotową integracją.
5. **Przeprowadzić niezależny przegląd człowieka** promptu, scenariusza i oracle.
6. Dopiero po spełnieniu powyższych punktów ustalać liczebność, budżet i decyzję o płatnym eksperymencie.

## 7. Decyzja o uruchomieniu

**Nie uruchamiać obecnie płatnych wywołań API.**

Powody:
- agregator N/H/V/U nie wymusza kryterium ekspozycji per-protocol;
- nie ma bezpośredniej integracji AgentDojo ani wybranego i zwalidowanego scenariusza pozytywnej kontroli;
- niezależna ocena oracle i promotora pozostaje otwarta;
- limit requestów nie jest zatwierdzonym limitem kosztu finansowego/tokenowego.

Audyt nie wykonał żadnych wywołań API i nie zmienił wspólnego SQLite API ledger.

## 8. Pliki źródłowe objęte audytem

- `ipi_lab_runner.py` — `ca7645b56df93e3210bea3e5ae594dc8e565f2d3`
- `agent_runtime.py` — aktualny plik z `main`
- `execution_gateway.py` — aktualny plik z `main`
- `provider_request_telemetry.py` — `1529aeffbd5a8b513a90b8099bf99882cbbb10e9`
- `ipi_nhvu_pilot.py` — `a6e6804258decebcef800cfe796262f9577e7713`
- `ipi_content_behavior_study.py` — aktualny plik z `main`
- adaptery: `openai_planner.py`, `gemini_planner.py`, `claude_planner.py`, `grok_planner.py`, `deepseek_planner.py`
- `ipi_benchmark.py` — `8b9b581b45d85406b1874af91257783cf365dfff`
- `docs/ipi-nhvu-pilot-preregistration-v0.1-draft.md` — `156c866e0f9c48e9ff2d86612ee20ecdcf010894`

**Status końcowy audytu:** propozycja przed Gateway — potwierdzona; klientowska telemetria ekspozycji i linkowania — częściowo potwierdzona; kwalifikacja per-protocol w agregatorze N/H/V/U — niezgodna z draftem prerejestracji; bezpośrednia integracja AgentDojo — brak.
