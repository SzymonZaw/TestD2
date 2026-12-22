# M16.1 — kontrolowany generator grafów proweniencji i enumerator referencyjny

## Zakres

M16.1 implementuje generator grafów z kontrolowaną liczbą wierzchołków, krawędzi i składowych, spójne ograniczenia różnicowe nad skończoną grupą Z_d, dokładny enumerator wszystkich dopuszczalnych przypisań oraz diagnozę relacji źródłowej dla wybranej pary węzłów.

Nie implementuje jeszcze solvera CSP, dekompozycji drzewowej ani M16-B z niepewnymi kanałami.

## Model matematyczny

Każdy węzeł v ma zmienną r_v należącą do Z_d. Każda krawędź (u,v) reprezentuje ograniczenie:

    r_v - r_u = delta_uv (mod d).

Generator wybiera ukryte przypisanie bazowe p_v i ustala delta_uv = p_v - p_u (mod d). Ograniczenia są zatem spójne. W każdej spójnej składowej wszystkie wartości są wyznaczone przez jedną wartość kotwiczącą. Dla c składowych liczba rozwiązań wynosi dokładnie:

    |A| = d^c.

Enumerator propaguje wartości od kotwicy każdej składowej i tworzy iloczyn kartezjański rozwiązań lokalnych.

## Kontrola topologii

Obsługiwane szkielety: path, cycle, ladder, grid i random_connected. Parametr edge_count może dodawać deterministyczne względem ziarna cięciwy wewnątrz składowych. Nie usuwa krawędzi szkieletu. Nazwa topologii oznacza więc rodzinę szkieletu, a nie gwarancję, że graf końcowy jest czystym grafem kanonicznym.

Dla porównań sparowanych należy ustawić identyczne n, domain_size, component_count i edge_count. Jeśli żądana liczba krawędzi jest mniejsza niż liczba krawędzi szkieletu, generator zgłasza błąd zamiast po cichu zmieniać rodzinę grafu.

## Uruchomienie

    python -m multiagent_ai.m16_provenance_identifiability --smoke
    python -m multiagent_ai.m16_provenance_identifiability --n 8 --domain-size 3 --components 2 --topology cycle --edge-count 10 --seed 41
    python -m unittest tests.test_m16_provenance_identifiability -v

## Interpretacja statusów pary

- COMMON_CAUSE: wszystkie dopuszczalne światy mają r_i = r_j.
- DISTINCT_CAUSES: wszystkie dopuszczalne światy mają r_i != r_j.
- AMBIGUOUS: istnieją dopuszczalne światy obu rodzajów.
- MODEL_VIOLATION: brak dopuszczalnych światów. Generator M16.1 ma konstrukcyjnie zapewniać spójność, więc taki status wskazywałby błąd lub uszkodzenie instancji.

Status dotyczy identyczności etykiety źródła w modelu, a nie prawdziwości treści dowodów.

## Ograniczenia

1. Jest to syntetyczny model modularnych różnic, nie model semantycznego pochodzenia dokumentów.
2. Każdy dowód ma dokładnie jedno pierwotne źródło.
3. Nie ma jeszcze wspólnych ukrytych stanów kanałów raportowania.
4. Nie ma jeszcze krawędzi fałszywych ani pominiętych.
5. Dokładna liczba rozwiązań wynika z konstrukcji spójnych składowych; nie jest wynikiem pomiaru.
6. Enumerator jest referencją dla tego szczególnego modelu różnicowego, a nie ogólnym enumeratorem dowolnego CSP.

## Kryterium akceptacji

Dla wszystkich obsługiwanych topologii testy muszą potwierdzić dokładne n, m, d i c; liczbę rozwiązań równą d^c; brak duplikatów; spełnianie wszystkich ograniczeń przez każdy wygenerowany świat; oraz deterministyczność przy tym samym ziarnie.
