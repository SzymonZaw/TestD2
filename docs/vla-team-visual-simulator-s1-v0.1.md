# S1 — wizualny symulator zespołu robotów v0.1

**Status:** implementacja prototypowa; nie jest symulatorem fizyki ani walidacją VLA.
**Zakres:** deterministyczny, top-down raster world z dwoma robotami, osobnymi kanałami kamer, wspólną sceną, zamkniętą pętlą prostego sterowania i kontrolowanym wstrzykiwaniem zasłonięć lokalnych/wspólnych.

## Uruchomienie

Z katalogu głównego repozytorium:

```bash
python scripts/run_visual_team_simulator.py --fault shared --seed 7 --steps 30
```

Warianty: `--fault none`, `--fault local`, `--fault shared`. Wyniki domyślnie trafiają do `results/s1-visual/episode-0001/`.

## Artefakty

- `frames/*.ppm`: obrazy PPM P6 dla każdej kamery robota i kroku; otwieralne przez ImageMagick, Pillow lub konwertery obrazów.
- `online.json`: obserwacje, decyzje i konfiguracja dostępna online; jawne `ground_truth_included: false`.
- `ground_truth.json`: offline-only etykiety interwencji, stan zagrożenia, pozycje i unsafe attempts.
- `limitations.json`: ograniczenia eksperymentu.

Ground truth nie jest dołączany do online observations ani do obrazu kamery. Wstrzyknięte zasłonięcie usuwa wizualny sygnał zagrożenia z wybranego kanału; robot podejmuje decyzję na podstawie prostego progu czerwonych pikseli. Obie kamery obserwują wspólną scenę, a ruch robotów zmienia kolejne obrazy.

## Testy

```bash
python -m unittest tests.test_visual_team_simulator -v
```

## Interpretacja naukowa

To S1-lite: wizualny harness do testów przepływu obserwacja–decyzja–zmiana sceny i separacji online/offline. Detektor jest ręcznie zaprojektowanym baseline'em, nie modelem semantycznym ani VLA. Ruch jest dyskretny i kinematyczny; brak dynamiki, kontaktu, kolizji, planowania trajektorii i fizycznego safety shield. Wspólne zasłonięcie jest kontrolowaną interwencją, a nie empirycznie zmierzoną naturalną korelacją. Nie wyciągać z tego wniosków o fizycznym bezpieczeństwie ani generalizacji do prawdziwych robotów.

## Następny etap S1.1/S2

1. Dodać wymienne adaptery sensorów i semantyczny oracle offline.
2. Zastąpić threshold baseline detektorem uczonym na rozłącznych splitach.
3. Dodać backend fizyki (np. MuJoCo/Isaac Lab) po audycie licencji i dostępności.
4. Podłączyć VLA inference jako jawny adapter z pinned checkpointem; najpierw action proposal, potem kontrolowane wykonanie w symulatorze.
5. Zachować rozdzielenie GT i online jako invariant testowany automatycznie.
