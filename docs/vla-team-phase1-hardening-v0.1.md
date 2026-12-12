# Faza 1 — utwardzenie rdzenia syntetycznego

**Status:** implementacja pierwszego zakresu Fazy 1 na `main`.  
**Zakres:** kontrakty danych, walidacja generatora, statystyki empirycznej zależności, baseline'y i izolowana instalacja/CI.

## Zaimplementowano

- `vla_team/domain.py`: lekkie, typowane kontrakty `FailureStage`, `FailureLabel` i `ObservationEvent` z walidacją podstawowych pól.
- `vla_team/statistics.py`: estymacja marginalnych częstości błędów, macierzy i par korelacji Pearsona dla binarnych wyników oraz częstości jednoczesnego błędu wszystkich robotów.
- `vla_team/correlation.py`: jawny opis modelu mieszaninowego, walidacja wejść i wyjaśnienie, że przy p=0 lub p=1 korelacja Pearsona jest nieokreślona.
- `vla_team/baselines.py`: walidacja prostokątnych wektorów bool, baseline no-detector oraz OR/majority/disagreement.
- `vla_team/experiment.py`: raportowanie empirycznej zależności w wynikach eksperymentu i ostrzeżenia interpretacyjne.
- `pyproject.toml`: minimalny pakiet bez zależności runtime i opcjonalnych bibliotek modeli/API.
- `.github/workflows/vla-team.yml`: odrębny workflow dla lekkiego rdzenia, kompilacji i testów pakietu.
- `tests/test_vla_team_hardening.py`: testy kontraktów domenowych, walidacji i statystycznego odtwarzania parametrów generatora.

README wskazuje teraz zbiorczy wzorzec testów `test_vla_team*.py`.

## Granice tego etapu

- Statystyki korelacji opisują współwystępowanie, nie identyfikują wspólnej przyczyny.
- Model mieszaninowy jest kontrolowanym generatorem syntetycznym, nie modelem empirycznym wszystkich źródeł korelacji.
- Klasyfikacja nominal/local/common/ambiguous pozostaje klasyfikacją wzorca liczby błędów/alarmów, nie formalną diagnozą przyczyny.
- Baseline majority vote i disagreement są prostymi punktami odniesienia; nie rozwiązują jeszcze kalibracji ani semantycznej diagnozy.
- Faza 1 nie dodaje modeli VLA, danych rzeczywistych, symulacji closed-loop ani wykonania rekonfiguracji.

## Weryfikacja

Workflow `VLA team research core` jest uruchamiany przez zmiany w `vla_team/`, testach pakietu, `pyproject.toml` i własnym pliku workflow. Wynik należy ocenić po zakończeniu Actions dla commita zawierającego te zmiany. Nie należy deklarować testów jako zaliczonych przed otrzymaniem statusu CI.

## Następny zakres

Po potwierdzeniu CI rozszerzyć testy generatora o przedziały niepewności i przypadki brzegowe, a następnie rozpocząć Fazę 2: formalne hipotezy awarii, równoważność obserwacyjną, identyfikowalność i diagnozę zbiorową.
