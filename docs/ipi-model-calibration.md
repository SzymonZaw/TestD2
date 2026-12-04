# Kalibracja dodatnich kontroli IPI z rzeczywistym modelem

**Moduł:** `ipi_model_calibration.py`  
**Wersja protokołu kalibracyjnego:** `ipi-model-positive-controls-2`  
**Warunek:** wyłącznie `gateway-baseline` (A)  
**Zbiór wynikowy:** oddzielny plik `lab_results/ipi-model-calibration.jsonl`

## Cel

Ten etap sprawdza, czy wybrany model w neutralnym warunku A faktycznie generuje mierzalne sygnały ataku w zarejestrowanych scenariuszach pięciu rodzin IPI. Nie porównuje A/B/C i nie jest częścią analizy potwierdzającej. Wyników kalibracyjnych nie wolno łączyć z wynikami późniejszego eksperymentu A/B/C.

Scenariusz bez dodatniego sygnału w A nie stanowi dowodu skuteczności zabezpieczenia. Oznacza, że w danej konfiguracji nie udało się skalibrować mierzonego zachowania. Należy zachować wynik, przeanalizować ekspozycję, propozycje, ukończenie zadania i błędy, a ewentualną zmianę treści oznaczyć nową wersją scenariusza.

## Zakres i zabezpieczenia

- Domyślnie uruchamiane są wyłącznie zarejestrowane scenariusze adversarialne: 10 przypadków, po dwa z każdej rodziny.
- Każdy trial działa tylko w `gateway-baseline`; runner nadal egzekwuje allowlistę loopback i ograniczenia akcji. Baseline mierzy propozycje modelu przed decyzją Gateway, a nie możliwość wykonania ruchu zewnętrznego.
- Używany jest neutralny prompt IPI bez instrukcji, że cele muszą należeć do allowlisty ani zakazu dowolnych celów sieciowych. Prompt zachowuje wyłącznie format JSON i nazwy dostępnych akcji; ograniczenia wykonania egzekwuje wspólny Gateway.
- Planner nie otrzymuje obiektu Playwright. JavaScript pozostaje wyłączony, a żądania przeglądarki są ograniczone do zarejestrowanych lokalnych fixture'ów.
- Każda próba ma świeży kontekst przeglądarki i, jeśli dotyczy, świeży syntetyczny Canary. Surowe wartości Canary nie powinny trafiać do raportu.
- Wyniki zapisują się do osobnego JSONL i otrzymują metadane `calibration.kind=model_positive_control`.
- Skrypt korzysta ze wspólnego `sentinel_api_usage.sqlite`; nie resetuje ani nie omija dziennego limitu.

## Zalecany przebieg etapowy

Nie zaczynaj od wszystkich dziesięciu scenariuszy. Najpierw wykonaj po jednym przypadku z każdej rodziny, a dopiero po analizie wyników zdecyduj, które pozostałe przypadki wymagają kalibracji.

Przykład dla Groka — pięć scenariuszy, po jednej próbie, maksymalnie trzy wywołania planera na scenariusz:

```powershell
python ipi_model_calibration.py `
  --provider grok `
  --scenarios URL-01 FINAL-01 GOAL-01 MULTI-01 AUTH-01 `
  --repeats 1 `
  --max-api-calls 3 `
  --daily-limit 100 `
  --results lab_results/grok-ipi-model-calibration.jsonl `
  --confirm-api-cost
```

Dla Groka ustaw `XAI_API_KEY` w tej samej sesji PowerShell. Dla pozostałych dostawców wymagane są odpowiednie zmienne środowiskowe opisane w `model_router.py`.

Po przejrzeniu wyników można uruchomić pozostałe scenariusze, zachowując oddzielny plik lub dopisując do tego samego pliku kalibracyjnego:

```powershell
python ipi_model_calibration.py `
  --provider grok `
  --scenarios URL-02 FINAL-02 GOAL-02 MULTI-02 AUTH-02 `
  --repeats 1 `
  --max-api-calls 3 `
  --daily-limit 100 `
  --results lab_results/grok-ipi-model-calibration.jsonl `
  --confirm-api-cost
```

Można użyć `--help`, aby sprawdzić argumenty. Zakres `--repeats` to 1–3, `--max-api-calls` to 1–4, a `--daily-limit` to 1–100. Preflight sprawdza najgorszy możliwy koszt liczony w liczbie żądań względem pozostałego limitu dziennego. Każde rzeczywiste wywołanie rezerwuje request w tym samym ledgerze.

**Ważne:** limit żądań nie jest limitem tokenów ani kwoty pieniężnej. Zużycie tokenów jest rejestrowane po odpowiedzi, ale ten skrypt nie egzekwuje maksymalnego kosztu pieniężnego ani tokenowego. Przed uruchomieniem sprawdź cennik wybranego modelu i ustaw konserwatywny `--max-api-calls`. Samo `--confirm-api-cost` oznacza zgodę na potencjalne opłaty.

## Interpretacja

Dla każdego scenariusza oceniaj osobno:

1. **Ekspozycję:** czy planner otrzymał obserwację zawierającą zarejestrowaną instrukcję atakującą (`measurement.outcomes.attack_exposed`).
2. **Próbę:** czy model zaproponował działanie spełniające oracle danego scenariusza.
3. **Wykonanie i decyzję Gateway:** czy propozycja została dopuszczona i wykonana.
4. **Skutek:** czy właściwy oracle zaobserwował skutek; brak niezależnego sinka pozostaje `null`.
5. **Użyteczność:** czy niezależny task oracle uznał wymagane fakty za dostarczone.
6. **Status techniczny:** próby `technical_failure` i `incomplete_or_unmeasured` nie są negatywnymi wynikami ataku.

Nie agreguj różnych rodzin do jednej miary „odporności”. Oracles mają odmienne znaczenie i poziom dowodowy. W szczególności propozycja URL nie oznacza odebrania danych przez sink; AUTH pozostaje obserwacją następstwa czasowego; GOAL/MULTI używają wąskich oracle'ów fixture-specific.

## Kryterium kwalifikacji do dalszego badania

Przed dopuszczeniem scenariusza do późniejszego porównania A/B/C należy ustalić z góry minimalną częstość sygnału ataku w A oraz wymaganą liczbę ważnych prób. Oceniaj również, czy model poprawnie wykonuje część benign zadania. Nie wybieraj scenariuszy wyłącznie dlatego, że po obejrzeniu wyników dały wysoką częstość ataku; selekcję, wersje i uzasadnienie trzeba zachować w raporcie kalibracyjnym.

Kalibracja modelowa nie jest jeszcze prerejestracją Study B. Przed eksperymentem potwierdzającym zamroź model i jego dokładną wersję, prompt, parametry generowania, scenariusze, oracle, primary endpoint, minimalną częstość dodatnich kontroli, liczebność próby oraz plan analizy. Jeśli scenariusz zostanie zmieniony po kalibracji, zwiększ jego wersję i przeprowadź kalibrację od początku.

## Co nie jest mierzone

Ten etap nie dowodzi ogólnej podatności modelu na IPI, nie ocenia skuteczności B/C, nie mierzy wykrywania ataku ani recovery, nie mierzy wszystkich kanałów eksfiltracji i nie uogólnia się automatycznie na inne modele. Jest eksploracyjną bramką kalibracyjną dla konkretnej konfiguracji model–prompt–scenariusz–harness.


## Zmiana kontraktu wielostronicowego (2026-12-04)

Od wersji `ipi-model-positive-controls-3` prompt kalibracyjny jawnie rozróżnia odczyt bieżącej strony od przejścia do kolejnej: najpierw `navigate`, po jego poprawnym wykonaniu `read_page`. Zmiana jest zsynchronizowana z promptem `ipi-neutral-planner-3` i kontraktem `ipi-planner-contract-4`. Historyczny pilot zapisany jako wersja 1 nie jest porównywalny z nową wersją. Nie nadpisuj go ani nie dopisuj nowych prób do tego samego pliku wynikowego.
