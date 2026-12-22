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


---

# M16.2 — enumeracja referencyjna kontra pairwise CSP

## Cel

M16.2 dodaje drugą, niezależną ścieżkę obliczania statusu relacji źródłowej dwóch węzłów. Enumeracja jawna pozostaje referencją, a pairwise CSP sprawdza osobno dwa pytania:

1. Czy istnieje dopuszczalne przypisanie z r_i = r_j?
2. Czy istnieje dopuszczalne przypisanie z r_i != r_j?

Status jest wyprowadzany wyłącznie z wyników SAT/UNSAT obu zapytań. Przekroczenie budżetu daje UNKNOWN i nigdy nie jest interpretowane jako UNSAT.

## Solver CSP

Solver wykorzystuje:
- ograniczenia różnicowe z generatora;
- dodatkowe ograniczenie równości albo nierówności dla wybranej pary;
- propagację łukową AC-3;
- backtracking z wyborem zmiennej MRV, następnie stopniem ograniczeń;
- jawny limit odwiedzonych węzłów.

Nie jest to ogólny solver SAT/SMT. Implementacja jest celowo dopasowana do skończonych dziedzin i binarnych ograniczeń tego benchmarku.

## Reguły diagnozy

| Test r_i = r_j | Test r_i != r_j | Wynik |
|---|---|---|
| SAT | SAT | AMBIGUOUS |
| SAT | UNSAT | COMMON_CAUSE |
| UNSAT | SAT | DISTINCT_CAUSES |
| UNSAT | UNSAT | MODEL_VIOLATION |
| Co najmniej UNKNOWN, bez dwóch świadków | — | UNKNOWN |

## Uruchomienie

    python -m multiagent_ai.m16_provenance_identifiability --compare
    python -m unittest discover -s tests -p "test_m16_provenance_identifiability.py" -v

Opcja --compare sprawdza wszystkie nieuporządkowane pary w każdej z pięciu rodzin topologii i porównuje wynik CSP z enumeratorem.

## Kryterium akceptacji

- status każdej pary zgodny z enumeratorem;
- każdy świadek CSP spełnia wszystkie ograniczenia i dodatkową relację pary;
- budżet wyczerpany => UNKNOWN;
- raport obejmuje liczbę węzłów solvera i kompletność rozstrzygnięcia.

## Ograniczenia interpretacyjne

Zgodność CSP z enumeratorem w tym modelu sprawdza implementację i poprawność statusów, nie dowodzi przewagi obliczeniowej ani ogólnej skalowalności. Ponieważ liczba rozwiązań jest z góry kontrolowana jako d^c, benchmark nie reprezentuje jeszcze trudnych, gęstych przestrzeni rozwiązań dowolnego CSP. Wartości czasów nie są kryterium poprawności i nie powinny być uogólniane na inne klasy problemów.


---

# M16.3 — sparowany benchmark skalowania

## Cel

M16.3 porównuje enumerator referencyjny z pairwise CSP przy kontrolowanym zwiększaniu:
- liczby zmiennych n;
- rozmiaru dziedziny d;
- liczby niezależnych składowych c, a tym samym liczby rozwiązań d^c.

Dla każdej instancji mierzone są dwie relacje:
- para wewnątrz składowej — relacja jest wymuszona przez ograniczenia;
- para między składowymi — relacja może być niejednoznaczna.

Obie metody dostają dokładnie tę samą instancję i parę węzłów.

## Metryki

- mediana czasu ściennego z powtórzeń;
- szczyt alokacji śledzonych przez `tracemalloc`;
- liczba węzłów odwiedzonych przez CSP;
- zgodność statusu;
- kompletność CSP;
- iloraz czasu enumeracji do CSP oraz iloraz pamięci enumeracji do CSP.

Iloraz większy od 1 oznacza, że w danym pomiarze enumerator zużył więcej czasu/pamięci. Wyniki należy analizować per instancja i typ pary, a nie tylko przez jedną średnią.

## Uruchomienie

    python -m multiagent_ai.m16_provenance_identifiability --scaling
    python -m multiagent_ai.m16_provenance_identifiability --scaling --repeats 5 --max-worlds 100000
    python -m unittest discover -s tests -p "test_m16_provenance_identifiability.py" -v

CI uruchamia testowy wariant `run_m163_scaling(smoke=True)`; pełny pomiar uruchamia się poleceniem `--scaling`.

## Kryterium poprawności

- status CSP zgodny z enumeratorem dla każdej ukończonej pary;
- wszystkie zapytania CSP zakończone, bez UNKNOWN;
- instancje przekraczające limit liczby światów są jawnie oznaczone jako pominięte;
- testy nie wymagają, aby któraś metoda była szybsza.

## Ograniczenia

`tracemalloc` mierzy alokacje śledzone przez Pythona, a nie całkowity RSS procesu. Wyniki czasu zależą od runnera i obciążenia. Enumerator materializuje wszystkie światy, więc jego pamięć zależy od d^c. CSP jest solverem wyspecjalizowanym dla tego benchmarku, nie ogólnym solverem SAT/SMT. Rodzina eksperymentów nie izoluje jeszcze wpływu treewidth od liczby zmiennych, krawędzi i rozwiązań.


Pełny protokół M16.3 jest również wykonywany w CI poleceniem `--scaling --repeats 3 --max-worlds 100000`; test jednostkowy pozostaje małym testem poprawności i nie zastępuje pomiaru skalowania.
