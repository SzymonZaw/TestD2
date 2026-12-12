# Etap 1 — backend-neutralny interfejs VLA v0.1

## Cel

Ustalić stabilny kontrakt między kodem badawczym a dowolnym modelem Vision-Language-Action bez wprowadzania zależności od konkretnego frameworka ML lub checkpointu.

## Elementy

- `VLAObservation`: instrukcja, identyfikatory epizodu/robota/kroku i jawne pola obserwacji.
- `VLAActionProposal`: propozycja akcji, identyfikator modelu, opcjonalne latent features i flaga przewidywanego zakończenia.
- `VLAAdapter`: protokół `model_id` + `propose(observation)`.
- `validate_adapter_output`: sprawdza zgodność epizodu, robota i kroku.
- `DeterministicStubVLA`: adapter testowy, nie jest modelem VLA i nie może być używany do wyników badawczych.

## Zasada bezpieczeństwa i separacji odpowiedzialności

Adapter zwraca wyłącznie propozycję akcji. Nie wykonuje jej. Decyzja o dopuszczeniu i wykonaniu akcji będzie należała do przyszłego safety supervisora i środowiska symulacyjnego.

## Kryteria odbioru

- brak zależności runtime od torch/transformers;
- poprawna walidacja identyfikatorów i skończonych wartości;
- opcjonalne latent features;
- odrzucenie odpowiedzi z niewłaściwego epizodu/robota/kroku;
- testy nie pobierają modelu i nie wymagają GPU.

## Ograniczenia

To wyłącznie kontrakt i testowy stub. Nie jest to integracja z rzeczywistym VLA, nie potwierdza możliwości wydobycia latentów z wybranego checkpointu i nie wykonuje akcji.
