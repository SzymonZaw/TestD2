# Etap 0 — analiza wrażliwości diagnozy łącznej v0.2

## Cel

Sprawdzić, jak przewaga probabilistycznej diagnozy łącznej nad diagnozą marginalizującą dostępność komunikatów zmienia się wraz z:
- korelacją błędów w zespole;
- różnicą dropout między robotem nominalnym i robotem z błędem.

## Szybki test pilotażowy

Przed dużą siatką uruchom mały test, który sprawdza cały przepływ i szacuje koszt obliczeń:

```powershell
python -m vla_team.sensitivity_cli --episodes 300 --robots 3 --correlations 0 0.5 1 --dropout-gaps 0 0.25 0.5 --seed 42 --output results/sensitivity-pilot.json
```

To 9 konfiguracji po 300 epizodów. Po zakończeniu plik zawiera kompletny JSON.

## Pełniejszy eksperyment

Przykład siatki 30 konfiguracji:

```powershell
python -m vla_team.sensitivity_cli --episodes 10000 --robots 5 --marginal-error 0.1 --detector-sensitivity 0.85 --detector-fpr 0.05 --nominal-dropout 0.05 --correlations 0 0.2 0.4 0.6 0.8 1.0 --dropout-gaps 0 0.1 0.2 0.3 0.4 --seed 42 --output results/sensitivity-10k.json
```

## Postęp, checkpoint i wznowienie

- CLI wypisuje postęp na stderr po każdej zakończonej konfiguracji, np. [12/30].
- Gdy podano `--output`, zapisuje atomowy checkpoint po każdej komórce siatki.
- Po przerwaniu uruchom ponownie dokładnie tę samą komendę, dodając `--resume`.
- Wznowienie sprawdza zgodność parametrów i siatki; nie pozwala przypadkowo połączyć wyników z innym eksperymentem.
- Po zakończeniu plik wyjściowy zostaje zastąpiony kompletnym raportem JSON.
- Bez `--output` postęp jest wyświetlany, ale nie ma checkpointu do wznowienia.

Przykład wznowienia:

```powershell
python -m vla_team.sensitivity_cli --episodes 10000 --robots 5 --marginal-error 0.1 --detector-sensitivity 0.85 --detector-fpr 0.05 --nominal-dropout 0.05 --correlations 0 0.2 0.4 0.6 0.8 1.0 --dropout-gaps 0 0.1 0.2 0.3 0.4 --seed 42 --output results/sensitivity-10k.json --resume
```

## Optymalizacja obliczeń

Eksperyment ma skończoną przestrzeń obserwacji częściowych. Diagnoza jest teraz obliczana tylko raz dla każdego unikalnego wzorca obserwacji, a następnie ponownie wykorzystywana. Losowanie sygnatur korzysta z preobliczonych dystrybuant i wyszukiwania binarnego. Raport zawiera liczbę unikalnych wzorców i liczbę ponownie użytych diagnoz.

Optymalizacja nie zmienia definicji modelu ani metryk; zachowuje generator liczb losowych i kolejność losowania hipotez oraz sygnatur.

Raport zachowuje wartość `dropout_gap` zadaną na osi siatki. Pole `effective_dropout_gap` pokazuje faktycznie zastosowaną różnicę po ograniczeniu prawdopodobieństwa dropout do maksymalnie 1.

## Metryki

Wynik JSON zawiera osobny rekord dla każdej komórki siatki oraz różnicę joint-minus-marginal dla NLL, Brier, ECE i set-valued coverage. Ujemna różnica NLL/Brier oznacza niższy błąd metryki dla diagnozy łącznej.

## Kontrola negatywna

Dla dropout gap równego zero prawdopodobieństwo niedostarczenia wiadomości jest takie samo przy robocie nominalnym i uszkodzonym. Zgodnie z konstrukcją modelu sama dostępność komunikatu nie wnosi wtedy informacji o hipotezie awarii. Posterior joint i marginal powinien być identyczny numerycznie.

## Ograniczenia

- Jest to skończony, syntetyczny model z jednym krokiem czasowym.
- Korelacja błędów wynika z wymiany Bernoulliego, a dropout jest warunkowo niezależny między robotami przy zadanym wektorze awarii.
- Likelihood detektora i kanału komunikacji są określane przez eksperymentatora.
- Każda komórka używa tego samego seeda, ale osobne konfiguracje nie współdzielą jawnie tych samych latentnych losowań epizod po epizodzie.
- Różnice wyników są estymatami Monte Carlo, nie dowodem empirycznym dotyczącym rzeczywistych robotów VLA.
- Do wnioskowania porównawczego należy zwiększyć liczbę epizodów, wykonać wiele seedów i raportować przedziały ufności dla różnic sparowanych.

## Kryteria odbioru

- powtarzalność siatki dla identycznej konfiguracji;
- jawna kontrola negatywna przy zerowej różnicy dropout;
- walidacja parametrów siatki;
- CLI emituje poprawny JSON i raportuje postęp;
- checkpoint jest atomowy, a wznowienie pomija ukończone komórki;
- testy jednostkowe i smoke test CI przechodzą.
