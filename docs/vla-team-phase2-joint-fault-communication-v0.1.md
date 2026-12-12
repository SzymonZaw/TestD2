# Faza 2 — wspólny model awarii i dostępności komunikatów v0.1

## Cel

Rozszerzyć probabilistyczną diagnozę tak, aby brak komunikatu mógł być:
- neutralnym skutkiem niezależnego dropoutu;
- informacją zależną od hipotezy awarii (np. robot w stanie awarii częściej traci łączność).

Moduł nie utożsamia braku wiadomości z negatywną obserwacją. Modeluje rozkład łączny
\(P(O, M \mid H)\), gdzie \(O\) oznacza latentny ślad obserwacji, \(M\) maskę
dostępności komunikatów, a \(H\) hipotezę diagnostyczną.

## Implementacja

- `vla_team/joint_diagnosis.py`: `JointHypothesisModel`, `diagnose_joint`,
  `sample_joint_episode` i `JointSample`.
- Każda sygnatura przechowuje pełny ślad bool oraz maskę dostarczenia bool.
- Obserwacja odebrana musi zgadzać się z latentną wartością; brak (`None`) musi
  odpowiadać pozycji niedostarczonej.
- Posterior wykorzystuje jednocześnie wartości i wzorzec braków.
- Symulator zachowuje latentną prawdę i maskę, aby można było oceniać diagnozę bez
  przecieku etykiety do samego obserwatora.

## Dwa rozdzielone przypadki eksperymentalne

1. **Dropout niezależny od awarii:** rozkład dostępności jest taki sam pod
   wszystkimi hipotezami. Sam brak wiadomości nie zmienia względnego posterioru.
2. **Dropout informacyjny:** rozkład dostępności zależy od hipotezy. Brak wiadomości
   może zwiększyć posterior awarii, ale tylko w granicach jawnie przyjętego modelu.

Testy jednostkowe pokazują oba przypadki i kontrolują zachowanie samplera.

## Ograniczenia

- Rozkłady łączne są zadawane ręcznie przez eksperymentatora; nie są estymowane,
  uczone ani kalibrowane na rzeczywistych danych sieciowych lub robotycznych.
- Wynik identyfikuje hipotezę tylko względem zadanego modelu i progu credible mass.
- To nie jest jeszcze model opóźnień, burst loss, topologii sieci, zależności
  czasowych ani przyczynowej dynamiki awarii.
- Nie jest to integracja z głównym eksperymentem Monte Carlo ani walidacja
  closed-loop; nie steruje fizycznymi robotami.
- Zależność między awarią i dropoutem musi być uzasadniona pomiarem lub
  eksperymentalną interwencją, a nie przyjęta jako fakt.

## Mapowanie na kartę doktorską

Rozszerzenie wspiera Z2–Z3 (jawne modelowanie obserwacji i zależności), Z5
(granice identyfikowalności przy brakach informacji) i przygotowuje grunt pod Z6.
Nie zmienia stałego tematu, celu ani zadań Z1–Z8 z karty doktorskiej.
