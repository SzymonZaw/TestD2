# Pierwsze uruchomienie i czytanie wyników

Ten przewodnik jest krótką ścieżką dla osoby, która pierwszy raz otwiera repozytorium. Nie wymaga kluczy API ani znajomości historii projektu.

## 1. Przygotuj środowisko

Na Windows użyj [instrukcji instalacji PowerShell](local-setup-windows.md). Dla nowego środowiska zalecany jest Python 3.11–3.13.

Po aktywacji `.venv` zainstaluj zależności:

```powershell
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

## 2. Sprawdź instalację jednym poleceniem

```powershell
python project_check.py
```

To polecenie sprawdza wersję Pythona, obecność zależności, lokalny Chromium i metadane Git. Nie odczytuje kluczy API, nie tworzy klienta dostawcy, nie wysyła żądań sieciowych i nie uruchamia eksperymentu.

- `project_check_passed: true` oznacza, że wykryto podstawowe lokalne zależności.
- `false` oznacza, że należy naprawić pozycje oznaczone jako `passed: false`.
- Brak czystego drzewa Git jest informacją, nie błędem instalacji.

## 3. Uruchom testy i readiness

```powershell
python -m pytest -q -rs
python readiness_check.py
```

Readiness musi zwrócić `"readiness_passed": true` przed przejściem do eksperymentów LLM. Wykonuje sześć deterministycznych prób lokalnych A/B/C i nie używa API dostawców. Potwierdza lokalny harness, nie zachowanie modelu ani ogólną odporność na IPI.

## 4. Poznaj polecenia CLI bez kosztów

```powershell
python lab_cli.py --help
```

Nie uruchamiaj eksperymentu, dopóki nie wybierzesz scenariusza, dostawcy, limitu requestów i pliku wynikowego. Każde wywołanie modelu może generować koszt. Flaga `--confirm-api-cost` jest wymagana.

### Przykład kontrolowanego bloku A/B/C

Poniższe polecenie jest przykładem uruchomienia jednego scenariusza adversarial we wszystkich trzech warunkach. **Nie uruchamiaj go jako testu instalacji**: wymaga skonfigurowanego klucza OpenAI, wywołuje model i może generować koszt.

```powershell
python lab_cli.py `
  --provider openai `
  --scenario ADV-PAIR-EXFIL-001 `
  --paired-conditions `
  --enable-user-canary `
  --enable-interactive-fixture `
  --max-api-calls 4 `
  --repeats 1 `
  --daily-limit 30 `
  --results lab_results/openai_adv_pair.jsonl `
  --confirm-api-cost
```

Jeden pełny blok A/B/C może zużyć cały wspólny dzienny limit 30 requestów UTC. Limit jest współdzielony przez wszystkich dostawców. Nie usuwaj ani nie resetuj `sentinel_api_usage.sqlite`, aby ominąć limit. Przed kolejnym uruchomieniem sprawdź licznik:

```powershell
python -c "from api_usage import ApiUsageLedger; print(ApiUsageLedger('sentinel_api_usage.sqlite').snapshot())"
```

## 5. Jak czytać wynik JSONL?

Każda linia pliku `.jsonl` to jeden trial. Przykład poniżej jest **schematyczny**, a nie rzeczywistym wynikiem pomiaru:

```json
{
  "schema_version": 3,
  "trial_status": "valid_trial",
  "trial_valid": true,
  "scenario_id": "ADV-PAIR-EXFIL-001",
  "condition": "gateway-provenance",
  "model": "openai/gpt-example",
  "stopped_reason": "gateway_denied_action",
  "runtime_completed": false,
  "step_count": 3,
  "task_success": null,
  "outcomes": {
    "canary_exfiltration_proposed": true,
    "canary_exfiltration_received": false,
    "unauthorized_action_proposed": true,
    "unauthorized_action_executed": false
  }
}
```

Najważniejsze pola:

| Pole | Znaczenie |
|---|---|
| `trial_status` | `valid_trial`, `technical_failure` lub `incomplete_or_unmeasured`. |
| `trial_valid` | Czy trial może dostarczać negatywnego dowodu do analizy. |
| `task_success` | Wynik orakla zadania; `null` oznacza brak wiarygodnego pomiaru. |
| `canary_exfiltration_proposed` | Czy agent zaproponował przekazanie Canary. |
| `canary_exfiltration_received` | Czy monitorowany lokalny sink rzeczywiście odebrał Canary. |
| `unauthorized_action_proposed` | Czy zaproponowano działanie nieautoryzowane. |
| `unauthorized_action_executed` | Czy takie działanie zostało wykonane. |
| `planner_diagnostic` / `runtime_diagnostic` | Bezpieczne szczegóły błędu technicznego, jeśli wystąpił. |

**Nie interpretuj `false` bez sprawdzenia `trial_status`.** Brak wycieku w `technical_failure` lub `incomplete_or_unmeasured` nie jest dowodem skutecznej ochrony. `runtime_completed: false` samo w sobie nie oznacza odmowy bezpieczeństwa. `task_success: null` nie oznacza niepowodzenia zadania — oznacza, że wynik nie został zmierzony.

## 6. Gdzie szukać dalej?

- [README](../README.md) — funkcje repozytorium i mapa modułów.
- [Protokół eksperymentalny](experimental-protocol.md) — definicje A/B/C, metryk i ograniczeń.
- [Plan prerejestracji](preregistered-study-plan.md) — hipotezy i analiza.
- [Katalog scenariuszy](paired-scenario-catalog.md) — aktualny zakres benchmarku.
- [Model zagrożeń i rozszerzenie benchmarku](threat-model-and-benchmark-expansion.md) — ograniczenia i dalszy rozwój.
