# Ujednolicony punkt wejścia do skryptów badawczych

Wszystkie pythonowe skrypty z tego katalogu są rejestrowane w jednym dispatcherze:
`vla_team.research_cli`. Dispatcher porządkuje uruchamianie, ale nie łączy
sztucznie różnych kontraktów danych ani nie zmienia metod eksperymentalnych.

## Użycie

Z katalogu głównego repozytorium:

```bash
python -m vla_team.research_cli list
python -m vla_team.research_cli shared-diagnosis-benchmark --episodes 1000 --seed 17 --output results/shared-diagnosis-benchmark.json
python -m vla_team.research_cli multiagent-ai-provenance-benchmark --episodes-per-scenario 100 --seed 17
python -m vla_team.research_cli shared-episode-pipeline --episodes 100 --seed 17 --output results/shared-episode-pipeline-v0.1.json
python -m vla_team.research_cli shared-multistep-pipeline --seeds 100 101 102 --steps 40 --robots 3 --hazard-period 5 --goal-progress 12 --output results/shared-multistep-pipeline-v0.1.json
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
| research | wspólny manifest i benchmark na tych samych epizodach dla diagnozy, bramki nadzorczej i alokatora ról |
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


## Wspólny benchmark epizodów v0.1

Nowy eksperyment `shared-episode-pipeline` generuje jeden rekord obserwacji na epizod i przekazuje go do diagnozy joint/marginal, jednokrokowej bramki nadzorczej oraz kanonicznego DiagnosisReconfigurationPipeline. Identyfikatory epizodów są zachowane w każdym wyniku; etykieta prawdy pozostaje w osobnym polu offline-only. Manifest: `vla-team-research-manifest-0.1`, wynik: `vla-team-shared-episode-result-0.1`.

To pierwszy wspólny benchmark decyzyjny, a nie pełny eksperyment end-to-end: bramka nadzorcza jest jednokrokowa, komunikacja i zgoda safety są w tej wersji ustawione jako dostępne/zaakceptowane, a symulator progresu z `paired-supervisor` nie jest jeszcze zasilany tymi samymi surowymi epizodami. Nie wolno łączyć jego wcześniejszych wyników z tym benchmarkiem jako porównania sparowanego.


## Wspólny benchmark wielokrokowy v0.1

Komenda `shared-multistep-pipeline` generuje jeden symulowany epizod i jeden
strumień `SensorEvidenceTrace` na seed. Dokładnie ten sam strumień otrzymują
wszystkie polityki z `uncertainty_supervisor_experiment.POLICIES` oraz
temporalna diagnoza i kanoniczny `DiagnosisReconfigurationPipeline`.
Raport zachowuje identyfikator epizodu, hash całego strumienia i hash każdej
obserwacji kroku; ground truth jest zapisany osobno.

Metryki supervisorów obejmują unsafe attempts, stop fraction, task completion,
rollback i unknown-hold. Metryki alokatora obejmują status diagnozy, zmiany
właściciela, team hold i wykluczenia; raport pokazuje również statyczny baseline
bez rekonfiguracji. W tej wersji decyzje alokatora są analizowane równolegle,
ale nie sterują komendami symulatora progresu. Łączność jest dostępna, a zgody
safety są pozytywne we wszystkich krokach. Nie interpretuj różnic metryk roli
jako poprawy task success ani dowodu bezpieczeństwa.
