# Faza 2 — probabilistyczne sygnatury i utrata komunikatów

**Status:** prototyp probabilistycznej diagnozy zbiorowej nad skończonym modelem sygnatur. Nie jest to jeszcze model wyuczony z danych VLA ani formalna gwarancja dla systemu fizycznego.

## Model

Dla hipotezy przyczynowej (H_i) definiujemy rozkład (P(\sigma\mid H_i)) nad kompletnymi śladami alarmów/obserwacji oraz prior (P(H_i)). Dla częściowego śladu (o), w którym brakujące wiadomości są oznaczone przez `None`, likelihood jest marginalizowany:

[
P(o\mid H_i)=\sum_{\sigma:\,\sigma\sim o}P(\sigma\mid H_i).
]

Następnie:

[
P(H_i\mid o)=\frac{P(o\mid H_i)P(H_i)}
{\sum_j P(o\mid H_j)P(H_j)}.
]

Algorytm zwraca najmniejszy uporządkowany zbiór hipotez, którego łączna masa posteriori osiąga zadany poziom `credible_mass`. Pojedynczy kandydat daje `identified`; kilka kandydatów — `ambiguous`; zerowe prawdopodobieństwo dowodów w całym modelu — `unknown`.

## Utrata komunikatów

`None` oznacza brak dostępnej obserwacji, a nie alarm=False, brak awarii ani nominalne zachowanie. Funkcja `apply_message_dropout` umożliwia kontrolowane maskowanie komunikatów, zachowując oddzielnie kompletny ślad źródłowy.

## Dodane elementy

- `vla_team/probabilistic_diagnosis.py`: walidowany model likelihood/prior, marginalizacja brakujących obserwacji, posterior i diagnoza zbiorowa.
- Kontrolowany mechanizm utraty komunikatów z ziarnem RNG.
- Testy dokładnych obserwacji, braków częściowych, całkowitego braku wiadomości, zerowego likelihood, powtarzalności i walidacji.

## Ograniczenia i ostrożność interpretacyjna

1. Rozkłady sygnatur i priory są zadawane przez eksperymentatora. Nie są estymowane z danych ani kalibrowane.
2. Model zakłada, że mechanizm braków jest reprezentowany przez maskę obserwacji. Nie modeluje jeszcze zależności utraty pakietów od awarii, obciążenia sieci, czasu ani topologii.
3. Braki są marginalizowane przy założeniu, że sam fakt braku jest ignorowany jako dowód. Jeśli dropout jest informacyjny (np. awaria robota powoduje utratę łączności), trzeba modelować wspólny rozkład awarii i dostępności komunikatu.
4. Posterior zależy od poprawności likelihood i prior; nie jest automatycznie prawdopodobieństwem obiektywnej przyczyny.
5. `identified` oznacza singleton w wybranym zbiorze wiarygodnym przy zadanym progu, nie absolutną pewność ani formalną identyfikowalność.
6. Wspólna sygnatura lub korelacja nie dowodzi wspólnej przyczyny.

## Następny krok badawczy

Estymować likelihood z kontrolowanych eksperymentów z ground truth; rozdzielić niezależne, wspólne i informacyjne braki komunikatów; porównać posterior/set-valued diagnosis z OR, majority vote, disagreement i niezależnymi monitorami przy wyrównanych marginalnych FPR/TPR. Wyniki raportować z przedziałami niepewności i analizą wrażliwości na priory.
