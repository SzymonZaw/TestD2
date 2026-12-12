# Porównanie najbliższych publikacji — skorelowane błędy i diagnostyka zespołów VLA

**Status:** wstępny audyt źródłowy pełnych tekstów / stron projektu; nie jest to jeszcze systematyczny przegląd literatury.  
**Data:** 12 grudnia 2026 r.  
**Powiązana karta nadrzędna:** [Stały temat, cel i zadania doktoratu](doctoral-charter-fixed-v1.0.md).

## 1. Wniosek dla doktoratu

Literatura już obejmuje:
- diagnozowanie i izolowanie awarii w zespołach wielorobotowych;
- social diagnosis, czyli diagnozę opartą na informacjach i zachowaniu innych robotów;
- współdzielenie informacji percepcyjnej w celu korygowania błędnych obserwacji;
- rozproszoną detekcję awarii w rojach;
- detekcję i predykcję awarii pojedynczych VLA na podstawie cech latentnych, kalibrację alarmów i klasyfikację trybów awarii.

Dlatego **nie są nowością same**: multi-robot fault diagnosis, peer diagnosis, social diagnosis, cooperative perception, latent VLA failure detection, kalibracja alarmów, ani bezpieczna rekonfiguracja po awarii.

Wstępny, węższy obszar do dalszej weryfikacji to połączenie następujących elementów: (i) semantyczne/common-mode błędy polityk VLA, (ii) jawnie manipulowana i mierzona zależność błędów przy wyrównanej kompetencji marginalnej, (iii) diagnostyczna identyfikowalność błędu lokalnego versus wspólnego, (iv) pomiar wartości informacji zespołowej ponad proste agregatory i (v) bezpieczna reakcja/rekonfiguracja przy niepewnej lub niemożliwej diagnozie. **Nie potwierdzono jeszcze, że żaden istniejący artykuł nie obejmuje tego przecięcia.** To jest precyzyjny zakres dalszego audytu, a nie deklaracja odkrytej luki.

## 2. Macierz porównawcza

| Publikacja | Co rzeczywiście robi | Typ awarii / informacji | Związek z doktoratem | Czego nie wolno twierdzić |
|---|---|---|---|---|
| **Fault Detection and Diagnosis in Multi-Robot Systems: A Survey** (Sensors, 2019) | Przegląd FDD w MRS: błędy planowania i koordynacji, diagnoza społeczna, rozproszone FDD, fault-tolerant architectures | Lokalne awarie, plan/coordination faults, wzorce zachowania zespołu, ograniczenia komunikacji i wiedzy | Ustanawia, że diagnoza społeczna i rozproszona diagnoza wielorobotowa są znane od dawna | Nie wolno przedstawiać diagnozowania zespołu ani wykorzystania zachowania innych robotów jako nowości |
| **Dealing with Perception Errors in Multi-Robot System Coordination** (IJCAI 2007) | Roboty dołączają informacje o cechach środowiska do komunikatów koordynacyjnych; późniejsze obserwacje zespołu aktualizują wiarygodność zdarzenia i mogą wstrzymać aktywność | Niepewność/błędy percepcji sensorowej w koordynacji; wymiana dowodów o obserwowanych cechach | Bardzo bliskie idei wykorzystania informacji zespołu do korekty percepcji. Autorzy wskazują jako przyszły kierunek analizę awarii percepcji członków na podstawie komunikatów koordynacyjnych i zmianę polityki zespołu | Nie wolno twierdzić, że wykorzystanie obserwacji innych robotów do korygowania percepcji albo zmiana koordynacji w reakcji na błąd są nieznane |
| **A Distributed Approach for Fault Detection in Swarms of Robots** (AAMAS 2024) | Rozproszony klasyfikator pozwala każdemu robotowi wykrywać awarie własne i innych; testy symulacyjne dla różnych zachowań i proporcji robotów uszkodzonych | Awarie robotów/komponentów widoczne w pomiarach i zachowaniu roju; także wiele robotów wadliwych | Bliski baseline dla rozproszonej detekcji wielu uszkodzonych agentów | Nie wolno twierdzić, że rozproszona detekcja wielu wadliwych robotów jest nowa |
| **Federated fault diagnosis method for collaborative self-diagnosis and cross-robot peer diagnosis** (PLOS ONE, 2025) | Federacyjne uczenie lokalnych modeli samodiagnozy oraz wzajemna diagnoza na podstawie zgodności zachowania grupy | Głównie odchylenia komponentowe, prędkość i kierunek robotów w stałej formacji i przy wspólnych komendach | Bardzo bliski peer diagnosis; ograniczony do spójności kinematycznej/koordynacji i określonego scenariusza ruchu | Nie wolno twierdzić, że cross-robot peer diagnosis jest nowa. Nie należy jednak utożsamiać kinematycznych odchyleń z semantycznym błędem VLA |
| **SAFE: Multitask Failure Detection for Vision-Language-Action Models** (NeurIPS 2025) | MLP/LSTM nad cechami wewnętrznymi VLA; pojedynczy score awarii; funkcjonalna kalibracja conformal; OpenVLA, π0, π0-FAST; symulacja i robot rzeczywisty | Niepowodzenia trajektorii pojedynczego VLA: m.in. imprecise insertion, oscillation, missed grasp, freeze, object slip | Główny baseline dla indywidualnego monitoringu latentnego VLA; w artykule nie znaleziono ewaluacji wielorobotowej ani manipulacji korelacją między robotami | Nie wolno twierdzić, że SAFE już rozwiązuje lub obala problem skorelowanych awarii zespołu; brak eksperymentu multi-robot w sprawdzonym tekście nie dowodzi braku wszystkich pokrewnych prac |
| **VLA-Tug: Failure Prediction and Classification in VLA Models via Calibrated Latent Probing** (arXiv 2026) | Sekwencyjny probe nad latentami VLA; wczesny score, predykcja trybu awarii, kalibracja FPR i early TPR; dataset 3,180 epizodów | Awaria pojedynczego VLA, onset i typ awarii; steering demonstracyjny | Aktualny baseline dla predykcji, klasyfikacji i kalibracji awarii pojedynczego VLA | Nie wolno utożsamiać gwarancji kalibracji na epizodach exchangeable z gwarancją w zespole skorelowanych robotów. Autorzy wskazują ograniczenie exchangeability pod shift, nieanalizowany wybór backbone embedding i heurystyczny steering |
| **FailureSpot: Label-Efficient Timestamp-Level Failure Detection for VLA Models** (arXiv 2026) | Sygnały weak supervision z action chunks + active learning i gęste etykiety onsetu; MLP/LSTM na cechach VLA | Czasowo zlokalizowane błędy akcji pojedynczej polityki | Istotny baseline dla poprawnej etykiety czasu początku awarii; wpływa na definicję zdarzenia i etykiet | Nie wolno utożsamiać timestamp-level labels z diagnozą przyczyny ani z analizą zależności między robotami |

## 3. Szczegóły kluczowych źródeł

### 3.1. Multi-robot FDD survey (2019)

Przegląd omawia różnice między awariami planowania i koordynacji, social diagnosis, wykorzystanie wzorców formacji, rozproszone mechanizmy FDD oraz trudności izolowania źródła awarii. Podkreśla, że większa liczba robotów dostarcza więcej informacji, ale zwiększa koszt monitorowania i diagnozy. Opisuje również metody, w których monitoring zespołu jako jednego systemu wykrywa więcej awarii niż monitorowanie każdego członka oddzielnie.

**Konsekwencja:** diagnoza zespołowa i obserwowanie relacji między robotami są istniejącą klasą metod. W doktoracie trzeba wskazać, czym semantyczne błędy polityk VLA i kontrolowana zależność błędów różnią się od znanych awarii planu, komunikacji, kinematyki i komponentów.

Źródło: https://www.mdpi.com/1424-8220/19/18/4019

### 3.2. Farinelli et al., IJCAI 2007

Praca opisuje koordynację z niepewną percepcją: robot dołącza informacje o cechach, które uruchomiły działanie zespołowe, do komunikatu koordynacyjnego; nowe obserwacje zespołu zmieniają zaufanie do zdarzenia i oczekiwaną użyteczność kontynuowania działania. W konkluzji autorzy jawnie wskazują przyszłe badanie awarii percepcji członków na podstawie komunikatów koordynacyjnych i zmianę polityki koordynacji.

**Konsekwencja:** koncepcyjny rdzeń „wykorzystaj komunikaty zespołu do oceny błędu percepcji i zmień koordynację” ma wcześniejszy odpowiednik. Różnicę trzeba wykazać na poziomie nowoczesnych semantycznych polityk VLA, zależności common-mode, formalnej diagnozowalności i rygorystycznej walidacji, nie przez samą wymianę obserwacji.

Źródło: https://ijcai.org/proceedings/2007/337

### 3.3. Carminati et al., AAMAS 2024

Autorzy prezentują rozproszony model ML, który pozwala robotom roju wykrywać awarie własne i innych. Wykonują eksperymenty dla zachowań aggregation, dispersion, flocking i homing oraz dla wielu wadliwych robotów. Wskazują, że w flocking podobne zachowanie robotów może uczynić robota wadliwego trudnym do rozpoznania — istotny analog do sytuacji, w której zgodność zachowania nie gwarantuje poprawności.

**Konsekwencja:** trzeba porównać z metodami opartymi na cechach zachowania i sprawdzić, czy wspólny semantyczny błąd VLA pozostaje niewidoczny dla takich detektorów.

Źródło: https://ifmas.csc.liv.ac.uk/Proceedings/aamas2024/pdfs/p253.pdf

### 3.4. Qin & Wang, PLOS ONE 2025

Praca łączy federacyjne self-diagnosis z peer diagnosis. Część grupowa opiera się na spójności prędkości i kierunku w scenariuszu stałej formacji, identycznych poleceń i skoordynowanego ruchu. Eksperyment obejmuje trzy roboty z czujnikami prędkości i żyroskopami oraz wstrzykiwane odchylenia prędkości/kierunku. Autorzy sami wskazują potrzebę dalszych badań nad diagnozą usterek na poziomie całej grupy na podstawie dynamiki zespołu.

**Konsekwencja:** peer diagnosis jest bezpośrednio znana, ale sprawdzony zakres jest kinematyczny i komponentowy, a nie semantyczno-latentny VLA. To ważne rozróżnienie, lecz samo nie wystarcza do dowodu luki.

Źródło: https://pmc.ncbi.nlm.nih.gov/articles/PMC12286325/

### 3.5. SAFE, NeurIPS 2025

SAFE uczy detektor nad wewnętrznymi cechami VLA i przewiduje skalarny score awarii; używa funkcjonalnej kalibracji conformal. Oceniono OpenVLA, π0 i π0-FAST, symulację i rzeczywistego Franka. Analizowane przykłady obejmują m.in. imprecise insertion, oscillatory motions, missed grasps, freeze i object slip. W sprawdzonym tekście nie znaleziono eksperymentu z wieloma robotami, kontrolą korelacji błędów między agentami ani diagnozą common-mode.

**Konsekwencja:** SAFE jest baseline'em dla Z4. Należy odróżnić score awarii pojedynczej trajektorii od zespołowego stanu ryzyka. Brak multi-robot w tym artykule nie dowodzi, że żadne inne prace nie wypełniają tej luki.

Źródło: https://proceedings.neurips.cc/paper_files/paper/2025/file/392d0d05e2f514063e6ce6f8b370834c-Paper-Conference.pdf

### 3.6. VLA-Tug, arXiv 2026

VLA-Tug używa sekwencyjnego probe nad latentami VLA, przewiduje wczesny alarm i typ awarii, a progi kalibruje z kontrolą FPR i early TPR. Publikuje dataset 3,180 epizodów. Autorzy wskazują ograniczenia: gwarancje kalibracji zależą od exchangeability między kalibracją a testem i słabną przy silnym shift; wybór źródłowego backbone embedding nie został systematycznie przeanalizowany; steering jest heurystyczny i poza zakresem ewaluacji pracy.

**Konsekwencja:** gwarancje z kalibracji epizodów pojedynczego robota nie przenoszą się automatycznie na zależne epizody kilku robotów. To ważny problem do formalnego zbadania. Nie zakładać jednak, że VLA-Tug jest już dowodem niepowodzenia monitorów przy korelacji.

Źródło: https://arxiv.org/abs/2611.08425

### 3.7. FailureSpot, arXiv 2026

FailureSpot skupia się na dokładnym oznaczaniu początku awarii w czasie, krytykując przypisywanie etykiety całej nieudanej trajektorii do wszystkich jej kroków. Wykorzystuje action-derived weak supervision oraz active learning do uzyskania timestamp-level labels.

**Konsekwencja:** doktorat musi rozdzielać moment początku błędu semantycznego, moment niebezpiecznej propozycji, moment alarmu i ewentualny skutek. Sama etykieta nieudanej trajektorii jest niewystarczająca do oceny wczesnej diagnozy.

Źródło: https://arxiv.org/abs/2609.04277

## 4. Wstępna mapa luki — hipotezy do dalszej weryfikacji

| Element przecięcia | Stan wstępny | Co trzeba jeszcze sprawdzić |
|---|---|---|
| VLA single-agent latent failure detection | Istniejące (SAFE, VLA-Tug, FailureSpot) | Czy te metody testowano na correlated/common-cause conditions lub multi-robot teams w innych pracach? |
| Multi-robot social/peer diagnosis | Istniejące (survey, IJCAI 2007, AAMAS 2024, PLOS ONE 2025) | Czy istnieją metody diagnozy semantycznych błędów VLA, nie tylko kinematyki/komponentów/planowania? |
| Cooperative perception / exchange of evidence | Istniejące od dawna | Czy nowe prace analizują shared latent evidence i common-mode VLA failure? |
| Controlled correlation at matched marginal competence | Nieustalone | Szukać badań z kontrolowaną zależnością błędów i porównywalnym indywidualnym error rate |
| Diagnosability of shared semantic VLA errors | Nieustalone | Szukać formalnych modeli obserwowalności i identyfikowalności dla shared semantic failures |
| Value of team evidence beyond OR/majority/disagreement | Nieustalone | Szukać bezpośrednich porównań z prostymi agregatorami i niezależną weryfikacją |
| Safe reconfiguration under diagnosis uncertainty | Istniejące jako szeroka klasa problemów | Sprawdzić metody runtime assurance, fault-tolerant allocation i recovery przy niejednoznacznej diagnozie |

## 5. Wstępne pytanie o oryginalność — dokładna postać

Czy istniejące metody monitorowania pojedynczego VLA i diagnostyki wielorobotowej zapewniają wystarczającą detekcję oraz izolację **wspólnych błędów semantycznych** w zespole VLA, gdy zależność błędów jest jawnie manipulowana i mierzona przy kontrolowanej kompetencji marginalnej; a jeśli nie, jakie warunki diagnozowalności i jaka bezpieczna strategia reakcji pozwalają ograniczyć ryzyko lepiej niż indywidualne alarmy i proste agregatory?

To pytanie jest konkretnym planem dalszej weryfikacji. Nie jest jeszcze deklaracją, że literatura nie zawiera odpowiedzi.

## 6. Braki audytu przed deklaracją nowości

- Pełny systematyczny search w IEEE Xplore, ACM DL, Scopus/Web of Science i arXiv, z datą wyszukiwania, zapytaniami i kryteriami selekcji.
- Backward/forward citation chasing dla wszystkich prac w macierzy.
- Pełna analiza publikacji o multi-robot diagnosis, common-mode failures, correlated ensemble errors, cooperative perception, active diagnosis, runtime assurance i safe reconfiguration.
- Weryfikacja kodu/danych i replikowalności najbliższych prac.
- Dwóch niezależnych recenzentów screeningu lub jawne oznaczenie, że screening wykonał jeden autor.
- Rejestr wykluczeń i tabela różnic metodologicznych.
- Niezależna ocena promotora/specjalisty od FDD i robotyki wielorobotowej.

## 7. Decyzja

Utrzymać stały temat, cel i zadania wskazane w [karcie doktorskiej](doctoral-charter-fixed-v1.0.md). Nie deklarować jeszcze potwierdzonej luki ani nowego algorytmu. Kontynuować audyt i badania jako realizację tej samej rozprawy.