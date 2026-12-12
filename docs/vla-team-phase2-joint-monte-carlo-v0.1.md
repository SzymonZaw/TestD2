# Faza 2 — Monte Carlo porównania diagnozy łącznej i marginalnej v0.1

## Cel

Połączyć model wspólnego prawdopodobieństwa awarii i dostępności komunikatów z
odtwarzalnym protokołem Monte Carlo. Porównanie ma odpowiedzieć, czy jawne
wykorzystanie wzorca braków komunikacji wnosi informację diagnostyczną ponad
diagnozę, która marginalizuje brakujące wiadomości.

## Model eksperymentalny

Przestrzeń hipotez obejmuje wszystkie binarne wektory błędów robotów. Prior
wektorów jest generowany z mieszaniny:
- z prawdopodobieństwem \(\rho\) wszystkie roboty współdzielą jedno losowanie
  Bernoulliego o parametrze \(p\);
- z prawdopodobieństwem \(1-\rho\) każdy robot losuje błąd niezależnie z
  prawdopodobieństwem \(p\).

Dzięki temu marginalne prawdopodobieństwo błędu pozostaje równe \(p\), a
pairwise Pearson correlation wynosi \(\rho\) dla \(0<p<1\).

Warunkowo względem wektora błędów:
- alarm każdego detektora jest generowany z zadanej czułości lub FPR;
- dostępność wiadomości każdego robota jest generowana z prawdopodobieństwem
  dropout zależnym od tego, czy dany robot jest w stanie błędu.

Wspólny model używa \(P(O,M\mid H)\), a model marginalny używa
\(P(O\mid H)=\sum_M P(O,M\mid H)\). Oba modele mają ten sam prior i te same
marginalne likelihoodi obserwacji.

## Uruchomienie

```bash
python -m vla_team.joint_cli --episodes 5000 --robots 3 --marginal-error 0.2 --correlation 0.4 --sensitivity 0.85 --fpr 0.05 --nominal-dropout 0.05 --faulty-dropout 0.45 --seed 17
```

Dla kontroli negatywnej ustaw `--nominal-dropout` i `--faulty-dropout` na tę samą wartość. Wtedy wzorzec braków nie powinien wnosić informacji o stanie błędu.

## Raportowane miary

- set-valued coverage, identified fraction, false attribution i selective risk;
- 95% Wilson intervals dla coverage i identified fraction;
- multiclass Brier score, negative log-likelihood i top-label ECE (10 binów);
- OR, majority vote i disagreement na odebranych alarmach, z 95% Wilson intervals dla recall i FPR.

Baseline'y agregujące traktują brak alarmu jako brak odebranego alarmu i nie modelują dostępności jawnie. To celowo prosty punkt odniesienia, nie równoważny probabilistyczny model komunikacji.

## Ograniczenia i interpretacja

- Enumeracja jest ograniczona do 2–5 robotów; pełna przestrzeń hipotez i sygnatur rośnie wykładniczo.
- Hipotezy są dokładnymi binarnymi wektorami błędów, a nie semantycznymi klasami przyczyn VLA.
- Prior, detektor i dropout są zadane eksperymentatorowi. Nie są estymowane ani kalibrowane na rzeczywistych danych.
- Dropout zależny od błędu jest kontrolowaną interwencją. Nie dowodzi, że rzeczywista awaria powoduje utratę łączności.
- Jest to jeden krok czasowy: brak opóźnień, burst loss, topologii sieci i dynamiki awarii.
- Wynik syntetyczny nie jest walidacją fizycznych robotów, formalną gwarancją bezpieczeństwa ani safety case.

## Mapowanie na kartę doktorską

Protokół wspiera Z2–Z3 przez kontrolowany model błędów i kanału komunikacji oraz Z5 przez
porównanie informacji dostępnej w diagnozie. Przygotowuje empiryczny punkt wyjścia
do Z6, ale nie implementuje rekonfiguracji. Temat, cel i zadania Z1–Z8 z karty
doktorskiej pozostają bez zmian.
