# Skorelowane błędy percepcji VLA w zespołach robotów — operacjonalizacja tematu doktorskiego

> **NADRZĘDNY DOKUMENT:** [Karta doktorska — stały temat, cel i zadania v1.0](doctoral-charter-fixed-v1.0.md). Temat, cel główny i zadania Z1–Z8 są stałą ramą rozprawy. Ten dokument rozwija jeden z etapów badawczych; nie może zmieniać ani zastępować karty. Wyniki mogą falsyfikować hipotezy i metody, nie zmieniają automatycznie tematu.

**Uzupełniający przegląd prior art:** [Porównanie najbliższych publikacji v0.1](literature-comparison-correlated-vla-failures-v0.1.md).


**Status:** dokument roboczy rozwijający i operacjonalizujący stały temat doktoratu; nie potwierdza samodzielnie luki literaturowej i nie jest prerejestracją.  
**Data:** 12 grudnia 2026 r.  
**Zakres:** zdecentralizowane zespoły robotów wykorzystujących modele Vision-Language-Action (VLA).  
**Granica zakresu:** dokument rozwija aktualny temat VLA z karty doktorskiej. Nie obejmuje dawnych linii Sentinel/IPI ani odrębnego projektu VLA-Tug; nie ustanawia równoległego tematu rozprawy.

> **Uwaga o hierarchii dokumentów (aktualizacja zgodności):** jedynym obowiązującym tytułem, celem i zestawem zadań pozostaje karta doktorska v1.0. Wszystkie poniższe hipotezy i etapy są podrzędnym planem operacyjnym. W szczególności bezpieczna rekonfiguracja nie jest opcjonalnym dodatkiem: należy do stałego celu i Z6–Z8, choć jej implementacja następuje po analizie baseline'ów i diagnozowalności. Klasyfikacja wzorców alarmów w aktualnym pakiecie kodu nie jest jeszcze formalną diagnozą przyczyny.

## 1. Uzasadnienie kierunku i granice wkładu

Temat skorelowanych błędów percepcji VLA pozostaje częścią stałej ramy rozprawy. Istnienie prac o detekcji awarii pojedynczych modeli, diagnostyce zespołów robotów, redundancji sensorów lub rekonfiguracji wymaga precyzyjnego określenia wkładu, a nie zmiany tematu. Te obszary są bliskie i muszą wejść do audytu, ale samo ich istnienie nie odpowiada jeszcze na węższe pytanie:

> Czy detektory awarii trenowane i oceniane na poziomie pojedynczego VLA zachowują zdolność wykrywania błędów, gdy błędy semantyczne wielu robotów stają się zależne, a jeśli nie — czy informacja o rozbieżnościach i zależnościach między robotami pozwala wykryć niebezpieczny stan lepiej niż indywidualne alarmy, OR alarmów i głosowanie?

**Kandydat na lukę:** brak dostatecznie ugruntowanej, kontrolowanej ewaluacji odporności detekcji awarii VLA na zależność błędów między agentami, przy jednoczesnym wyrównaniu marginalnej kompetencji agentów i budżetu fałszywych alarmów, oraz brak rozstrzygającego porównania, czy informacja zespołowa wnosi wartość ponad proste agregowanie detektorów indywidualnych.

To sformułowanie jest hipotezą luki. Nie twierdzimy, że nikt nie badał correlated failures, common-mode failures, robot fault diagnosis ani multi-robot safety. Przegląd systematyczny musi ustalić, czy istnieje praca, która już łączy dokładnie: (i) kontrolowaną zależność błędów semantycznych VLA, (ii) porównywalną skuteczność marginalną robotów, (iii) detektory awarii VLA, (iv) pomiar zespołowego ryzyka działania i (v) wartość dodatkowej informacji zespołowej.

## 2. Tytuł zgodny z nadrzędną kartą doktorską

**Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**

Wersja polska:

**Diagnozowalność i bezpieczna rekonfiguracja zespołów robotów VLA w warunkach skorelowanych błędów percepcji.**

Bezpieczna rekonfiguracja jest stałą częścią celu głównego oraz zadań Z6–Z8 karty doktorskiej. Jej implementacja i walidacja są etapowane: najpierw badamy korelację błędów, detektory i granice diagnozowalności; nie wolno jednak usuwać rekonfiguracji z zakresu rozprawy.

## 3. Główne pytanie badawcze

Jak zależność błędów percepcji w zdecentralizowanym zespole VLA wpływa na diagnozowalność i bezpieczeństwo działań zespołu oraz jak wykorzystać dostępne informacje do bezpiecznej rekonfiguracji?

### Pytania szczegółowe

- **RQ1 — zależność błędów:** Jak wspólne czynniki obserwacji, podobieństwo modeli i współdzielone informacje wpływają na zależność semantycznych błędów przy porównywalnej kompetencji marginalnej?
- **RQ2 — detektory indywidualne:** Jak zmieniają się skuteczność, kalibracja i czasowość detektorów pojedynczego VLA przy rosnącej zależności błędów?
- **RQ3 — diagnozowalność:** Jakie warunki obserwowalności i różnorodności informacji pozwalają rozróżnić awarię lokalną, wspólną i nominalną, a kiedy diagnoza przyczyny jest niemożliwa?
- **RQ4 — wartość informacji zespołowej:** Czy diagnoza zespołowa przewyższa indywidualne monitory, OR alarmów, majority vote i proste miary disagreement?
- **RQ5 — bezpieczna rekonfiguracja:** Jaką reakcję i rekonfigurację wybrać przy diagnozie pewnej, niepewnej lub nieidentyfikowalnej, nie przypisując przyczyny ponad to, co wynika z danych?

## 4. Hipotezy do falsyfikacji

- **H1 — common-mode risk:** Przy podobnym marginalnym prawdopodobieństwie błędu wzrost zależności błędów zwiększa prawdopodobieństwo jednoczesnego błędu zespołu i błędnego konsensusu.
- **H2 — detector degradation:** Przy ustalonym progu fałszywych alarmów skuteczność wybranych detektorów indywidualnych pogarsza się w części warunków wspólnych błędów, mimo że marginalna kompetencja robotów pozostaje porównywalna.
- **H3 — simple aggregation limit:** OR alarmów, majority vote i proste reguły rozbieżności nie rozwiązują wszystkich przypadków wspólnego błędu, zwłaszcza gdy roboty są zgodne, ale błędne.
- **H4 — team evidence value:** W określonych warunkach niezależna informacja z innych robotów poprawia wykrywanie niebezpiecznego stanu ponad indywidualne alarmy i proste agregatory.
- **H5 — safe fallback:** Gdy diagnoza przyczyny jest nieidentyfikowalna, polityka ograniczenia działania/żądania niezależnej obserwacji może obniżyć liczbę niebezpiecznych propozycji kosztem mierzalnego spadku wydajności zadania.

H1–H3 mogą zostać obalone bez budowania nowej architektury. H4 jest kluczowym warunkiem uzasadniającym wkład diagnostyki zespołowej. H5 jest dalszym krokiem i nie może być wyciągnięta wyłącznie z wyników offline.

## 5. Dlaczego to może być luka — i czego jeszcze nie dowiedziono

### Wstępny rekonesans prior art — istotne ograniczenie nowości

Pierwsze wyszukiwanie potwierdza, że kilka szerokich wersji pomysłu byłoby powtórzeniem znanej pracy:

- **Fault Detection and Diagnosis in Multi-Robot Systems: A Survey (2019)** omawia diagnozowanie błędów planowania i koordynacji, globalne i lokalne przekonania, social diagnosis, redundancję robotów i wykorzystanie różnych metod FDD. Samo „diagnozowanie zespołu na podstawie zachowania robotów” nie jest nowością. https://www.mdpi.com/1424-8220/19/18/4019
- **Dealing with Perception Errors in Multi-Robot System Coordination (IJCAI 2007)** wykorzystuje informacje o cechach środowiska zebrane przez inne roboty, by ponownie oceniać decyzje rozpoczęcia wspólnej aktywności. Sama idea użycia obserwacji innych robotów do korekty niepewności percepcji jest znana. https://ijcai.org/proceedings/2007/337
- **Federated fault diagnosis method for collaborative self-diagnosis and cross-robot peer diagnosis (2025)** łączy lokalną diagnozę z wzajemną diagnozą robotów. W pełnym tekście mechanizm grupowy opiera się przede wszystkim na spójności prędkości i kierunku w formacji, a eksperymenty wstrzykują odchylenia prędkości/kierunku. To nie jest bezpośrednio semantyczna awaria VLA, ale jest bliskim odpowiednikiem dla szerokiej tezy o peer diagnosis i wykrywaniu anomalii grupowych. https://pmc.ncbi.nlm.nih.gov/articles/PMC12286325/
- **A Distributed Approach for Fault Detection in Swarms of Robots (AAMAS 2024)** bada rozproszoną detekcję usterek, w której roboty wykrywają błędy własne i innych robotów. Samo rozproszenie detekcji nie jest nowością. https://ifmas.csc.liverpool.ac.uk/Proceedings/aamas2024/pdfs/p253.pdf
- **SAFE (NeurIPS 2025)** jest detektorem awarii VLA opartym na wewnętrznych cechach i kalibracji conformal; bada generalizację do niewidzianych zadań, w tym OpenVLA, π0 i π0-FAST. https://proceedings.neurips.cc/paper_files/paper/2025/hash/392d0d05e2f514063e6ce6f8b370834c-Abstract-Conference.html
- **VLA-Tug (arXiv:2611.08425, 2026)** bada wczesną detekcję, kalibrację i klasyfikację trybów awarii na podstawie latentnych cech VLA. To bezpośredni baseline dla monitoringu pojedynczego VLA, ale nie należy zakładać, że jego wyniki obejmują wielorobotowe zależności błędów. https://arxiv.org/abs/2611.08425

Wstępny wniosek: nie ma podstaw, by twierdzić, że literatura nie zna cross-robot diagnosis, cooperative perception, social diagnosis lub rozproszonych detektorów. Węższy kandydat do dalszej weryfikacji dotyczy **specyficznie semantycznych błędów polityk VLA i zachowania współczesnych detektorów latentnych VLA przy kontrolowanej zależności błędów między robotami**, z porównaniem przy wyrównanej kompetencji marginalnej i ustalonym budżecie fałszywych alarmów. Nawet ten kandydat pozostaje niepotwierdzony: powyższe prace trzeba przeczytać w całości, a nie tylko na podstawie abstraktów.

Nie deklarujemy nowości żadnego z pojęć: fault diagnosis, social diagnosis, cooperative perception, common-mode failure, consensus, conformal detection, SAFE ani latent probing. Potencjalny wkład musi wynikać z wykazanego braku konkretnego eksperymentu/protokołu albo z nowego wyniku o ograniczeniach detekcji VLA w warunkach zależności — nie z samego połączenia znanych nazw.

Przed deklaracją nowości wymagany jest audyt pełnych tekstów i artefaktów, w szczególności:
1. czy prace multi-robot FDD manipulują zależnością błędów percepcji, czy diagnozują inne klasy awarii (komponentowe, koordynacyjne, komunikacyjne);
2. czy badają semantyczne błędy modeli foundation/VLA, czy klasyczne sensory, dynamikę i zachowanie;
3. czy porównują metody przy wyrównanym marginalnym prawdopodobieństwie błędu;
4. czy raportują kalibrację i FPR na poziomie epizodu, a nie tylko accuracy diagnozy;
5. czy testują wspólny błąd, gdy roboty zgodnie podejmują błędną decyzję;
6. czy oceniają wartość informacji zespołowej ponad proste OR/majority/disagreement baselines.

Audyt ma zawierać kryteria wyszukiwania, zakres dat, bazy (IEEE Xplore, ACM DL, Scopus/Web of Science, arXiv i bibliografie prac), kryteria włączenia/wyłączenia, tabelę porównawczą oraz jawny rejestr prac najbliższych. Nie wystarczy wyszukiwanie abstraktów.

## 6. Program eksperymentalny — etapy, których nie wolno mieszać

### Etap A — offline paired-trajectory study

Cel: ustalić, czy detektory pojedynczego VLA zachowują skuteczność, gdy wejścia/etykiety błędów są zestawiane w kontrolowane konfiguracje zależności.

- Wykorzystać istniejące trajektorie/cechy wyłącznie w granicach ich rzeczywistego pochodzenia i etykiet.
- Budować jawne parowania epizodów i raportować je jako eksperyment offline na zestawionych trajektoriach, a nie jako rzeczywiste działanie zespołu.
- Rozdzielić naturalnie występującą zależność od zależności narzuconej przez parowanie oraz od zależności wywołanej wspólnymi zakłóceniami.
- Mierzyć indywidualne błędy, wspólne błędy, korelację/wskaźniki współwystępowania i skuteczność detektorów.
- Nie wnioskować o sprzężeniu zwrotnym, propagacji awarii ani bezpieczeństwie fizycznego zespołu.

### Etap B — controlled common-cause study

Cel: manipulować wspólnym czynnikiem obserwacji, zachowując możliwie porównywalne marginalne prawdopodobieństwo błędu.

Potencjalne czynniki:
- wspólny vs niezależny szum/zakłócenie obrazu;
- nakładanie się pól widzenia i wspólne zasłonięcia;
- niejednoznaczność instrukcji lub obiektu;
- wspólny vs różny model/checkpoint;
- wspólne vs różne sensory albo punkty widzenia.

Nie należy zakładać, że zmiana podobieństwa modeli automatycznie ustawia korelację błędów. Korelację mierzymy na rzeczywistych wynikach błędów, nie wyprowadzamy jej z samej architektury.

### Etap C — closed-loop multi-robot simulation

Cel: zbadać sprzężenie percepcji, decyzji i dynamiki zespołu.

Dopiero tutaj decyzja robota A może zmienić stan środowiska, obserwacje robota B i kolejne działania zespołu. Porównujemy:
- indywidualne detektory;
- majority vote;
- OR alarmów;
- niezależną weryfikację;
- prosty detektor rozbieżności obserwacji;
- metodę zespołową, jeśli Etapy A–B uzasadnią jej projekt.

### Etap D — diagnosability-aware safe response

Dopiero po wykazaniu wartości informacji zespołowej rozważamy:
- ograniczenie uprawnień lub prędkości;
- zmianę ról;
- żądanie nowej obserwacji z innego punktu widzenia/sensora;
- odseparowanie robota lub źródła informacji;
- bezpieczny tryb, gdy przyczyna pozostaje nieidentyfikowalna.

Nie zakładać, że system zawsze potrafi wskazać winny sensor/model. Należy odróżnić wykrycie niebezpiecznego stanu od diagnozy jego przyczyny.

## 7. Krytyczne warunki metodologiczne

### 7.1. Marginal competence matching

Porównanie przy podobnym indywidualnym prawdopodobieństwie błędu jest warunkiem interpretacji, a nie opcjonalnym dodatkiem. Jeżeli warunki o wysokiej korelacji mają też gorszą skuteczność pojedynczych robotów, nie da się przypisać pogorszenia detekcji samej zależności.

Raportować dla każdego ramienia:
- marginal error rate każdego robota;
- wspólne prawdopodobieństwo błędu;
- miary zależności z przedziałami niepewności;
- różnice w trudności scenariuszy i ekspozycji;
- sposób uzyskania zależności (naturalna, wspólny bodziec, parowanie).

Nie dobierać wyłącznie „ładnych” par po obejrzeniu wyników testowych. Reguły parowania i kalibracji muszą być ustalone na danych treningowych/walidacyjnych.

### 7.2. Kalibracja progów

- Progi detektorów ustalać na oddzielnym zbiorze kalibracyjnym/walidacyjnym.
- Ustalić z góry budżet fałszywych alarmów, np. FPR 5%, ale uzasadnić go operacyjnie.
- Nie dostrajać osobnego progu na każdym poziomie korelacji w analizie głównej.
- Raportować FPR na poziomie kroku i prawdopodobieństwo co najmniej jednego fałszywego alarmu w epizodzie.
- Raportować precision/recall, PR-AUC, kalibrację i opóźnienie wykrycia; nie opierać wniosków na jednej metryce.

### 7.3. Wspólne cechy a kompletne pipeline'y

Porównanie SAFE i VLA-Tug wymaga dwóch odrębnych analiz:
1. **wspólne wejście cechowe**, jeśli adaptacja zachowuje istotę każdej metody i jest technicznie poprawna;
2. **porównanie kompletnych pipeline'ów**, w którym każda metoda używa własnej ekstrakcji cech.

Nie wolno mieszać tych wyników. Ten sam checkpoint, obserwacje, znaczniki czasu, podział danych i definicja awarii są konieczne do kontrolowanego porównania. Jeżeli SAFE nie może uczciwie użyć cech przygotowanych dla VLA-Tug, nie należy przedstawiać adaptera jako replikacji oryginalnego SAFE.

### 7.4. Poziomy dowodu

- offline paired trajectories ≠ rzeczywisty zespół robotów;
- skorelowane etykiety błędu ≠ dowód skorelowanych reprezentacji;
- podobieństwo reprezentacji ≠ dowód korelacji decyzji;
- zgodność głosowania ≠ poprawność;
- alarm ≠ zatrzymanie niebezpiecznej akcji;
- odrzucona propozycja ≠ wykonana niebezpieczna akcja;
- symulacja grid-world ≠ certyfikacja bezpieczeństwa fizycznego.

## 8. Baselines i porównania minimalne

1. brak detektora / decyzja bez monitoringu;
2. indywidualny detektor SAFE;
3. indywidualny detektor VLA-Tug;
4. OR alarmów indywidualnych;
5. majority vote na decyzjach;
6. niezależna weryfikacja (jeśli dostępna i jasno zdefiniowana);
7. prosty detektor rozbieżności obserwacji/wyników;
8. proponowany detektor zespołowy — dopiero po uzasadnieniu.

Czujnik fizyczny lub CBF może być kontrolą dla zagrożeń geometrycznych/dynamicznych, ale nie jest automatycznym rozwiązaniem błędów semantycznych, np. pomylenia obiektu lub instrukcji. Zakres wniosków musi odpowiadać klasie zagrożenia.

## 9. Wyniki, które zmienią decyzję

| Wynik | Uzasadniony wniosek | Decyzja |
|---|---|---|
| Detektory zachowują skuteczność przy wysokiej zależności i kontrolowanym FPR | W badanym zakresie nie wykazano luki detekcji indywidualnej | Nie uzasadniać nowej diagnostyki na tych danych; rozszerzyć tylko jeśli istnieje niezbadana klasa zagrożeń |
| Detektory zawodzą, ale OR/niezależna weryfikacja rozwiązuje problem | Problem nie wymaga złożonej diagnostyki zespołowej | NO-GO dla nowej architektury |
| Detektory i proste agregatory zawodzą, ale metoda zespołowa poprawia wynik na niezależnym teście | Istnieje dowód na wartość dodatkowej informacji zespołowej | GO do formalizacji i closed-loop |
| Nie da się rozpoznać przyczyny, ale wykrycie ryzyka pozwala bezpiecznie ograniczyć działanie | Diagnostyka przyczynowa może nie być konieczna; istotny jest bezpieczny fallback | Zawęzić wkład do risk-aware safe response |
| Wynik zależy od gorszej kompetencji marginalnej lub artefaktu parowania | Eksperyment nie izoluje korelacji | Przeprojektować; bez twierdzenia o luce |
| Efekt występuje tylko w offline pairing | Wykazano ograniczenie detektorów na zestawionych trajektoriach | Nie uogólniać na współpracujące roboty; wymagany closed-loop |

## 10. SAFE i VLA-Tug — rola w doktoracie

SAFE i VLA-Tug są punktami odniesienia dla detekcji awarii VLA, nie gotowymi rozwiązaniami diagnostyki zespołowej. Porównanie ma sens tylko wtedy, gdy:
- używa tych samych epizodów i etykiet w porównaniu wspólnych cech;
- jawnie rozdziela oryginalne metody od adaptacji;
- oddziela trening, walidację, kalibrację i test;
- ustala progi przed oceną warunków korelacji;
- raportuje ograniczenia zbioru danych i podziałów zadań.

Wyniki uzyskane na pojedynczym benchmarku lub jednym backbone nie uzasadniają twierdzenia o wszystkich VLA. Wyniki walidacyjne nie są dowodem generalizacji ani przewagi.

Kod lokalnego VLA-Tug/adapterów SAFE pozostaje w odrębnym projekcie. Ten dokument zapisuje kierunek naukowy i kontrakt interpretacji, a nie twierdzi, że te implementacje znajdują się w tym repozytorium.

## 11. Warunki GO przed nową architekturą

1. Ukończyć audyt literatury i porównać najbliższe prace na poziomie założeń, metod, metryk, danych i kodu.
2. Zdefiniować operacyjnie błąd semantyczny, błąd akcji i wspólny błąd zespołu.
3. Wykazać, że można manipulować zależnością błędów przy porównywalnych marginesach.
4. Zamknąć kontrakt cech, etykiet, podziałów i progów dla SAFE/VLA-Tug.
5. Uruchomić prosty baseline agregacji przed projektowaniem nowej architektury.
6. Z góry zdefiniować endpointy i analizę; zachować oddzielne wyniki offline i closed-loop.
7. Uzyskać niezależny przegląd protokołu.

**Nie uruchamiać płatnych wywołań modelowych ani fizycznej robotyki bez osobnej zgody.** Nie budować jeszcze rekonfiguracji, CBF ani nowej architektury diagnostycznej, zanim Etapy A–B nie pokażą, że istnieje problem, którego nie rozwiązują baseline'y.

## 12. Najbliższe zadania

- [ ] Zbudować tabelę najbliższych prac: correlated/common-mode failures, multi-robot diagnosability, VLA failure detection, ensemble diversity, consensus failure i safe reconfiguration.
- [ ] Dla każdej pracy zapisać: model/robot, typ awarii, czy zależność jest manipulowana czy tylko obserwowana, czy marginesy są wyrównane, detektor, próg/FPR, jednostka analizy, closed-loop/online, dostępny kod.
- [ ] Zweryfikować dokładne protokoły i ograniczenia SAFE oraz VLA-Tug.
- [ ] Zamrozić definicje błędu i endpointów dla eksperymentu offline.
- [ ] Zaprojektować generator wspólnych i niezależnych zakłóceń oraz test, czy zachowuje marginalną kompetencję.
- [ ] Porównać indywidualne detektory z OR, majority vote i prostym disagreement baseline.

## 13. Granica twierdzeń

Na obecnym etapie można powiedzieć:
- problem wspólnych błędów w systemach redundantnych jest ważny i znany w szerszej robotyce;
- istnieją detektory awarii pojedynczych VLA oraz metody diagnostyki i bezpieczeństwa zespołów;
- wartościowe pytanie dotyczy ich zachowania przy kontrolowanej zależności semantycznych błędów i wartości informacji zespołowej.

Nie można jeszcze powiedzieć:
- że SAFE i VLA-Tug zawodzą przy skorelowanych błędach;
- że istniejąca literatura nie rozwiązuje tego problemu;
- że nowa architektura diagnostyczna jest konieczna;
- że eksperyment offline dowodzi ryzyka w rzeczywistym zespole robotów;
- że zaproponowany temat ma już potwierdzoną oryginalność.

**Decyzja:** utrzymać ten kierunek jako aktywnego kandydata na doktorat i prowadzić go przez powyższe bramki. Nie zastępować go innym tematem bez jawnego porównania dowodów i decyzji użytkownika/promotora.
