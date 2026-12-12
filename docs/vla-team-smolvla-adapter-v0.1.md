# Pierwszy rzeczywisty VLA do integracji: SmolVLA

## Decyzja techniczna

Pierwszym kandydatem do adaptera offline jest checkpoint **lerobot/smolvla_base** (SmolVLA, około 450M parametrów; model card wskazuje licencję Apache-2.0).

Uzasadnienie:
- kompaktowy checkpoint, około 907 MB wag w repozytorium modelu;
- autorzy opisują możliwość uruchamiania na CPU i sprzęcie konsumenckim;
- istnieje oficjalna integracja z LeRobot i publiczny kod;
- wejściem są obrazy RGB, stan sensomotoryczny i instrukcja, a wyjściem ciągłe akcje;
- to praktyczniejszy pierwszy adapter niż 7B OpenVLA lub większy pi0.5 przy niepotwierdzonym GPU.

Źródła:
- SmolVLA — architektura, możliwości i twierdzenie o CPU: https://huggingface.co/blog/smolvla
- Oficjalna dokumentacja LeRobot: https://huggingface.co/docs/lerobot/smolvla
- Implementacja polityki: https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/modeling_smolvla.py
- Implementacja processorów: https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/processor_smolvla.py
- Checkpoint i licencja: https://huggingface.co/lerobot/smolvla_base
- OpenVLA — model 7B i ograniczenia licencji bazowego Llama 2: https://github.com/openvla/openvla
- OpenPI — wymagania GPU dla pi0/pi0.5: https://github.com/Physical-Intelligence/openpi

## Dlaczego nie zamrażamy SmolVLA jako jedynego modelu rozprawy

To wybór inżynieryjny dla pierwszej integracji, nie teza naukowa ani stwierdzenie, że SmolVLA jest najlepszym VLA. W dalszej ewaluacji można dodać drugi backbone, aby badać wpływ podobieństwa modeli i architektur na korelację błędów.

SmolVLA jest modelem bazowym. Oficjalna dokumentacja zaleca dostrojenie do docelowego zadania; wyniki na innym robocie lub zbiorze nie gwarantują skuteczności w naszym scenariuszu.

## Kontrakt rzeczywistego inference

Adapter rozdziela cztery operacje:

1. `batch_builder(VLAObservation)` — tworzy surowe pola LeRobot z obserwacji badawczej (nazwy kamer, RGB, state/proprioception, task). To jedyne miejsce zależne od konkretnego datasetu lub robota.
2. Checkpointowy `preprocessor` — wykonuje mapowanie nazw cech, normalizację według statystyk checkpointu, dodanie batch dimension, przygotowanie instrukcji/tokenizację i przeniesienie danych na urządzenie.
3. `policy.select_action(preprocessed_batch)` — zwraca kolejną akcję z wewnętrznej kolejki chunków.
4. Checkpointowy `postprocessor` — przywraca skalę/jednostki akcji przed zapisaniem propozycji.

W `from_pretrained` adapter:
- ładuje `SmolVLAPolicy.from_pretrained(checkpoint)`;
- przenosi model na CUDA, jeśli jest dostępne, w przeciwnym razie na CPU;
- tworzy dopasowane pipeline'y przez `make_pre_post_processors`;
- nie wymaga tych ciężkich importów podczas importowania rdzenia badawczego.

**Ważna uwaga do przykładu w model card:** opublikowany quick-start tworzy `batch = preprocess(frame)`, ale w pokazanym wywołaniu `select_action` przekazuje ponownie `frame`. Implementacja SmolVLA pobiera tokeny językowe i maski z batcha, więc kontrakt kodu wymaga przekazania do `select_action` wyniku preprocessora. Adapter kieruje się kontraktem implementacji i processor pipeline, nie tą niespójnością w przykładzie.

Polityka utrzymuje wewnętrzną kolejkę akcji. Metoda `reset()` adaptera przekazuje reset do polityki na granicy epizodu. Dla eksperymentów multi-robot każdy agent powinien mieć osobną instancję polityki/adaptera, aby kolejki i stan nie mieszały się między robotami.

## Integracja w repozytorium

`vla_team/smolvla_adapter.py`:
- wymaga jawnego buildera surowego batcha oraz pre/postprocessorów;
- sprawdza typ i niepustość danych po obu etapach przygotowania;
- opakowuje `select_action(preprocessed_batch)`;
- konwertuje wynik postprocessingu do płaskiego, skończonego wektora i zachowuje oryginalny shape;
- zwraca propozycję, nie wykonuje akcji na robocie;
- oferuje reset kolejki na granicy epizodu;
- nie wymaga LeRobot/PyTorch do importowania i testowania rdzenia.

## Powtarzalny smoke test offline

Po zainstalowaniu kompatybilnego LeRobot można wykonać pojedyncze inference na pierwszej klatce wybranego epizodu datasetu:

```bash
python -m vla_team.smolvla_smoke --dataset-id lerobot/libero --episode 0
```

Alternatywnie po instalacji pakietu:

```bash
vla-team-smolvla-smoke --dataset-id lerobot/libero --episode 0
```

Skrypt korzysta z publicznego wzorca LeRobotDataset, buduje `VLAObservation`, uruchamia adapter wraz z processorami checkpointu i zapisuje JSON z czasem inference oraz kształtem akcji. Nie wykonuje akcji. Pierwsze uruchomienie może pobrać dataset i checkpoint; dlatego smoke test jest opt-in i nie należy do zwykłego CI.

## Status i ograniczenia

**Status: kontrakt adaptera został utwardzony i przetestowany z atrapami buildera, processorów i polityki. Rzeczywiste pobranie checkpointu i inference nadal nie zostały wykonane.**

Do prawdziwego testu potrzebne są:
1. kompatybilny checkout LeRobot i zależności SmolVLA;
2. dostęp do checkpointu Hugging Face;
3. prawdziwy fixture z datasetu zgodnego z checkpointem, wraz z jego statystykami;
4. builder surowych pól zgodny z nazwami kamer, kształtami i wymiarami state wymaganymi przez checkpoint;
5. smoke test na CPU (lub dostępnym GPU) z pomiarem czasu i pamięci;
6. sprawdzenie, czy wynik po postprocessingu ma oczekiwany kształt i jednostki.

Nie zakładamy, że dowolny obraz RGB i dowolny wektor stanu są zgodne z checkpointem. Nie deklarujemy jeszcze zgodności z LIBERO ani z lokalnym datasetem VLA-Tug. Nie uruchamiamy modelu na fizycznym robocie.
