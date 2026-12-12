# Etap 0 — powtórzenia wieloseedowe i sparowane porównanie v0.1

## Cel

Uzupełnić jednoseedową siatkę wrażliwości o niezależne powtórzenia Monte Carlo. Dla każdego seeda metody joint i marginal oceniają te same wygenerowane epizody; różnica metryk jest więc sparowana wewnątrz powtórzenia.

## Implementacja

- `vla_team/repeated_runs.py` uruchamia eksperyment dla jawnej listy unikalnych seedów.
- Raportuje różnice joint-minus-marginal dla NLL, multiclass Brier, ECE, set-valued coverage i identified fraction.
- 95% (domyślnie) percentile bootstrap jest liczony po niezależnych seedach, nie po epizodach.
- `vla_team/repeated_cli.py` udostępnia uruchomienie z CLI.

Przykład:

```powershell
python -m vla_team.repeated_cli --episodes 10000 --robots 3 --marginal-error 0.1 --correlation 0.6 --nominal-dropout 0.05 --faulty-dropout 0.25 --seed-start 100 --seed-count 10 --bootstrap-samples 2000 > results/repeated-rho06-gap02.json
```

## Interpretacja i ograniczenia

- Powtórzenia seedów są jednostkami replikacji Monte Carlo.
- Joint i marginal są porównywane na tych samych epizodach w obrębie seeda; bootstrap resampluje całe seedy, zachowując parowanie.
- Przy 10 seedach przedziały bootstrap są orientacyjne i mogą być niestabilne; dla mocniejszych wniosków należy zwiększyć liczbę niezależnych seedów.
- To nadal syntetyczny model z ręcznie zadanymi priorami i likelihoodami. Przedziały nie opisują niepewności co do rzeczywistych zespołów VLA.
- Nie wykonujemy tu bootstrapu epizodowego; nie traktujemy 10 000 epizodów z jednego seeda jako 10 000 niezależnych eksperymentalnych replikacji.

## Status

Kod i testy implementują runner wieloseedowy dla pojedynczej konfiguracji. Nie jest to jeszcze wieloseedowa wersja całej siatki korelacja × dropout gap.
