# Etap 0 — analiza wrażliwości diagnozy łącznej v0.1

## Cel

Sprawdzić, jak przewaga probabilistycznej diagnozy łącznej nad diagnozą marginalizującą dostępność komunikatów zmienia się wraz z:
- korelacją błędów w zespole;
- różnicą dropout między robotem nominalnym i robotem z błędem.

## Uruchomienie

```bash
python -m vla_team.sensitivity_cli --episodes 1000 --robots 3 --correlations 0 0.3 0.6 0.9 --dropout-gaps 0 0.2 0.5 --seed 17
```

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
- CLI emituje poprawny JSON;
- testy jednostkowe i smoke test CI przechodzą.
