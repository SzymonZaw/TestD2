# Faza 2 — formalna diagnozowalność (pierwszy rdzeń)

**Status:** implementacja prymitywów skończonego modelu obserwacji; nie jest to jeszcze kompletna teoria diagnozowalności dla dynamicznego systemu VLA.

## Co dodano

- `vla_team/diagnosability.py`: jawne hipotezy `nominal`, `fault_local`, `common_cause`, `multiple_local` i miejsce na `unknown_out_of_model`; model mapujący hipotezy na dopuszczalne ślady obserwacji; diagnoza zwracająca wszystkie hipotezy zgodne z obserwacją.
- Rozróżnienie wyników `identified`, `ambiguous` i `unknown`. Przy wielu zgodnych hipotezach algorytm nie wybiera arbitralnie przyczyny.
- Klasy równoważności obserwacyjnej oraz test identyfikowalności w zadanym horyzoncie.
- Metryki: false attribution, unknown recall, set-valued coverage, identified fraction i selective risk.
- Testy obejmujące lokalne przyczyny o identycznych sygnaturach, unikalną sygnaturę, ślad spoza modelu i rozdzielenie hipotez przez dłuższy horyzont.

## Definicja operacyjna w tym scaffoldzie

Dla hipotezy (H_i) model określa zbiór dopuszczalnych śladów obserwacji (Sigma_i). Dla zaobserwowanego śladu (sigma):

[
D(sigma) = {H_i : sigma in Sigma_i}.
]

- (|D(sigma)|=1): identyfikacja w ramach przyjętego modelu;
- (|D(sigma)|>1): diagnoza niejednoznaczna — zachowujemy zbiór kandydatów;
- (|D(sigma)|=0): obserwacja nieobsłużona przez model — wynik unknown/out-of-model.

Hipoteza jest identyfikowalna w zadanym horyzoncie wtedy i tylko wtedy, gdy każdy jej dopuszczalny ślad wyklucza ślady wszystkich alternatywnych hipotez. Jest to własność konkretnego modelu i horyzontu, a nie ogólna gwarancja dla rzeczywistych robotów.

## Ważne ograniczenia

1. Sygnatury są na razie jawnie podawane przez eksperymentatora; nie są wyuczone ani wyprowadzone z fizyki, modelu VLA czy sensorów.
2. Model jest skończony i deterministyczny na poziomie zbiorów dopuszczalnych śladów. Nie modeluje prawdopodobieństw, szumu, opóźnień, brakujących komunikatów ani zmiany topologii.
3. `common_cause` jest etykietą hipotezy, nie wnioskiem z jednoczesnych alarmów. Współwystępowanie błędów nie dowodzi wspólnej przyczyny.
4. `unknown` oznacza brak dopasowania w zadanym modelu; nie identyfikuje automatycznie nowego typu awarii.
5. Metryki mają charakter prototypowy. Walidacja wymaga jawnego ground truth, zdefiniowanego protokołu próbkowania i analizy niepewności.
6. To nie jest formalny dowód bezpieczeństwa, diagnoza przyczynowa dla VLA ani implementacja rekonfiguracji.

## Mapowanie na kartę doktorską

Etap rozwija Z2 i Z5 oraz przygotowuje ocenę RQ3/RQ4. Nie zmienia stałego tematu, celu ani Z1–Z8. Kolejny krok: rozszerzyć sygnatury do probabilistycznych/niepewnych obserwacji i jawnego modelowania braków komunikacji, a następnie związać diagnozę z ograniczeniami polityki reakcji z Z6.
