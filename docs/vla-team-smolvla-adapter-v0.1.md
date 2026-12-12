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
- Oficjalna dokumentacja LeRobot: https://github.com/huggingface/lerobot/blob/main/docs/source/smolvla.mdx
- Checkpoint i licencja: https://huggingface.co/lerobot/smolvla_base
- OpenVLA — model 7B i ograniczenia licencji bazowego Llama 2: https://github.com/openvla/openvla
- OpenPI — wymagania GPU dla pi0/pi0.5: https://github.com/Physical-Intelligence/openpi

## Dlaczego nie zamrażamy SmolVLA jako jedynego modelu rozprawy

To wybór inżynieryjny dla pierwszej integracji, nie teza naukowa ani stwierdzenie, że SmolVLA jest najlepszym VLA. W dalszej ewaluacji można dodać drugi backbone, aby badać wpływ podobieństwa modeli i architektur na korelację błędów.

SmolVLA jest modelem bazowym. Oficjalna dokumentacja zaleca dostrojenie do docelowego zadania; wyniki na innym robocie lub zbiorze nie gwarantują skuteczności w naszym scenariuszu.

## Integracja w repozytorium

vla_team/smolvla_adapter.py:
- ładuje SmolVLAPolicy.from_pretrained dopiero na żądanie;
- opakowuje select_action(batch);
- wymaga jawnego batch_builder odpowiedzialnego za preprocessing, mapowanie nazw kamer, normalizację i stan wymagany przez checkpoint;
- zamienia tensor akcji na płaski, skończony wektor i zachowuje jego kształt;
- nie wykonuje akcji na robocie;
- nie wymaga LeRobot/PyTorch do importowania i testowania rdzenia.

## Status i ograniczenia

**Status: adapter przygotowany i przetestowany z atrapą polityki; rzeczywiste pobranie checkpointu i inference nie zostały jeszcze wykonane.**

Do prawdziwego testu potrzebne są:
1. kompatybilny checkout LeRobot i zależności smolvla;
2. dostęp do checkpointu Hugging Face;
3. konkretny zestaw feature'ów: obrazy, state i task;
4. batch_builder zgodny z preprocessorami i statystykami checkpointu;
5. fixture z prawdziwego datasetu do smoke testu offline.

Nie uruchamiamy modelu na fizycznym robocie. Nie deklarujemy jeszcze zgodności z LIBERO ani z lokalnym datasetem VLA-Tug.
