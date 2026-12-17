# Ujednolicony punkt wejścia do skryptów badawczych

Wszystkie pythonowe skrypty z tego katalogu są rejestrowane w jednym dispatcherze:
`vla_team.research_cli`. Dispatcher porządkuje uruchamianie, ale nie łączy
sztucznie różnych kontraktów danych ani nie zmienia metod eksperymentalnych.

## Użycie

Z katalogu głównego repozytorium:

```bash
python -m vla_team.research_cli list
python -m vla_team.research_cli shared-diagnosis-benchmark --episodes 1000 --seed 17 --output results/shared-diagnosis-benchmark.json
python -m vla_team.research_cli paired-supervisor --seed-start 100 --seed-count 100 --steps 100 --robots 3 --output results/paired-supervisor.json
python -m vla_team.research_cli rgb-reconfiguration --input captures.jsonl --frame-root ./capture-data --constraints constraints.json --robot-ids robot-1,robot-2 --output results/rgb-reconfiguration.json
```

Argumenty po nazwie komendy są przekazywane bez zmian do dotychczasowego skryptu.
Dotychczasowe polecenia `python scripts/...` pozostają obsługiwane, aby nie
unieważniać notebooków, dokumentacji i istniejących procedur.

## Grupy

| Grupa | Zakres |
|---|---|
| diagnosis | modele diagnozy, kanały i benchmark porównawczy |
| supervision | nadzór, closed-loop abstrakcyjny, rekonfiguracja/polityki |
| rgb | obrazy, synchronizacja, anotacje, kalibracja i replay RGB |
| simulation | symulatory wizualny i MuJoCo |
| smolvla | preflight, procesory, checkpointy i propozycje offline |
| empirical | szablony anotacji i analiza zweryfikowanych danych |
| analysis | audyt zapisanych wyników |

`run_correlated_channel_experiment.py` i
`run_uncertainty_supervisor_experiment.py` pozostają odrębnymi interfejsami
uruchomieniowymi tej samej funkcji eksperymentalnej; różnią się zestawem
domyślnych/oczekiwanych argumentów i historycznym zastosowaniem. Nie należy
traktować ich jako dwóch niezależnych implementacji modelu.

## Granice integracji

- Dispatcher jest wspólnym interfejsem uruchamiania, nie automatycznym
  przepływem danych między wszystkimi eksperymentami.
- Każda ścieżka zachowuje własne wejścia, walidację, wyjścia i ograniczenia.
- RGB-to-reconfiguration to offline replay; nie steruje robotem.
- MuJoCo korzysta z kontrolera referencyjnego; propozycje SmolVLA nie są
  wykonywane.
- `run_smolvla_pilot.ps1` jest launcherem PowerShell i pozostaje uruchamiany
  bezpośrednio na Windows; nie jest komendą Pythona.
- Wszystkie komendy należy uruchamiać z checkoutu repozytorium, ponieważ
  dispatcher lokalizuje katalog `scripts/` względem pakietu.

## Testy

```bash
python -m unittest discover -s tests -p 'test_research_cli.py' -v
```
