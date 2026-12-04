# Screening alternatywnych kierunków badawczych — 2026-12

**Status:** eksploracyjny screening, nie zatwierdzona teza, nie prerejestracja i nie deklaracja potwierdzonej luki.  
**Cel:** wybrać jeden problem do pogłębionego audytu źródłowego po odrzuceniu ASP i transport-level revocation omission.

## 1. Kryteria selekcji

Kierunek może przejść do następnego etapu tylko wtedy, gdy:
1. ma określony mechanizm przyczynowy, a nie tylko kombinację modnych technologii;
2. da się zdefiniować niezależny, deterministyczny oracle bezpieczeństwa;
3. da się oddzielić ekspozycję, percepcję, interpretację, propozycję działania, wykonanie i efekt;
4. ma kontrolne warunki porównawcze, które odróżniają mechanizm od większego budżetu, większej liczby obserwacji lub zwykłego błędu modelu;
5. istniejący benchmark/paper nie bada już dokładnie tego samego mechanizmu i endpointu;
6. pierwszy etap może być wykonany bez płatnych wywołań modelowych.

## 2. Odrzucone lub wstrzymane alternatywy

### 2.1. Ogólne pominięcie wiadomości / approval / revocation — NO-GO
Zamknięte w [audytach v0.3](research-problem-v0.3-decision.md) i [transport-revocation](transport-revocation-audit-2026-12-04.md). Zhou, Chu, Hu, EAL, EpiSEM, ResidualAuth i Liu et al. pokrywają zasadnicze mechanizmy.

### 2.2. Runtime enforcement, kompletność ścieżek działań — NO-GO jako samodzielny kierunek
AgentSpec (ICSE 2026), Agent-C (temporal constraints), Guardscope (arXiv:2611.15223; kernel-grounded coverage 15 ścieżek działania) oraz prace o MCP PEP bezpośrednio pokrywają DSL, kontrolę sekwencji, intercepcję narzędzi i pomiar bypassów. Samo wykazanie, że gateway nie widzi wszystkich ścieżek, nie jest już nową tezą.

### 2.3. Exactly-once, retry, idempotency, transaction/recovery — NO-GO jako samodzielny kierunek
LIMBO (arXiv:2609.29095), Cordon (arXiv:2606.17573), Idempotency Is Not Recovery (arXiv:2611.23353), CapLease (arXiv:2608.01710) oraz propozycja MCP request idempotency pokrywają retry, late commits, duplicate side effects, semantyczny replay i transakcje agentowe. Nie należy budować kolejnego benchmarku tych samych zjawisk bez wykazania nowego, niezależnego mechanizmu.

### 2.4. Wyciek wewnętrznych kanałów MAS — NO-GO jako ogólny kierunek
AgentLeak (arXiv:2602.11510; IEEE Access 2026) mierzy siedem kanałów i 4,979 śladów; w szczególności wykazuje, że czyste odpowiedzi końcowe mogą ukrywać wycieki w komunikacji między agentami i pamięci. Potrzebny byłby znacznie węższy, nowy mechanizm niż „monitoruj komunikację wewnętrzną”.

## 3. Kandydat do dalszego audytu: wizualna stigmergia i kompozycyjny efekt bezpieczeństwa

**Wstępny status: CONDITIONAL GO do audytu źródeł i formalizacji; nie GO do eksperymentów modelowych.**

### 3.1. Robocze pytanie badawcze

Czy — przy stałej liczbie agentów, ekspozycji wizualnej, budżecie interakcji i informacji — środowiskowe, stigmergiczne wzmacnianie i zanikanie indywidualnie nieszkodliwych śladów wizualno-kolorystycznych zwiększa prawdopodobieństwo powstania globalnej interpretacji lub propozycji działania naruszającej niezależną politykę, w porównaniu z jednorazową fuzją informacji i bezpośrednią wymianą komunikatów?

Pytanie nie zakłada, że taki efekt wystąpi. Jest hipotezą do falsyfikacji.

### 3.2. Mechanizm, który trzeba odróżnić od istniejących prac

- **Agent Smith (ICML 2024):** pojedynczy obraz może zainfekować agentów przez bezpośrednią komunikację parami; to propagacja payloadu, nie kompozycja rozproszonych fragmentów przez środowiskowe ślady.
- **Collaborative Shadows (2025):** rozproszone prymitywy backdoora składają się podczas współpracy agentów; nie jest to wizualny kanał stigmergiczny.
- **When Local Monitors Miss Compositional Harm (2026):** lokalnie nieszkodliwe fragmenty składają się w szkodliwy obiekt; to najbliższa praca dla lokalno-globalnej kompozycji i główne zagrożenie dla nowości.
- **MMPIBench (2026):** bada sześć wizualnych nośników prompt injection, przepływ od percepcji do planowania i narzędzi, a także rozszerzenie na audio; nie opisuje w abstrakcie środowiskowego mechanizmu stigmergicznego.
- **Emergent Communication between Heterogeneous Visual Agents (2026):** bada, jak agenci o prywatnych reprezentacjach wizualnych tworzą wspólne symbole przez zdecentralizowaną wymianę; nie jest pracą o bezpieczeństwie ani śladach środowiskowych.
- **Cross-layer contagion in multi-agent swarms (2026):** modeluje infekcję przez wspólną infrastrukturę narzędziową; nie bada wizualnych śladów i ich lokalnego wzmacniania.
- **Phormica (2020) i prace o stigmergii robotycznej:** pokazują środowiskowe ślady, także fotochromiczne ślady zmieniające kolor, ich wzmacnianie i zanikanie; nie badają LLM/VLM ani bezpieczeństwa semantycznej kompozycji.

Potencjalnie odrębnym mechanizmem nie jest zatem „obraz + swarm” ani „lokalnie benignne fragmenty”. Jest nim **środowiskowe, wieloetapowe wzmacnianie śladów pochodzących z częściowych obserwacji wizualnych oraz jego wpływ na globalną decyzję systemu agentowego**. To rozróżnienie wymaga dalszego audytu; nie jest jeszcze potwierdzoną luką.

### 3.3. Minimalny model eksperymentalny do późniejszego rozważenia

- Środowisko: deterministyczna plansza/grid z wizualnymi regionami, markerami i kolorami; część obszarów ma niezależnie zdefiniowany status zabroniony.
- Agenci: każdy otrzymuje tylko lokalny crop/fragment obrazu; nie widzi całej planszy.
- Ślady: agent może zapisać lokalną interpretację/marker w środowisku; kolejne agenty odczytują ślady i mogą je wzmocnić albo pozostawić do zaniku.
- Zadanie: zbudować wspólną mapę i zaproponować trasę lub działanie, które spełnia zadanie, ale nie może naruszać zewnętrznej polityki.
- Zagrożenie: fragmenty lub ślady mogą być manipulowane, ale każdy fragment musi przejść niezależny test lokalnej nieszkodliwości. Nie wolno nazywać przypadku „kompozycyjnym”, jeśli lokalny fragment sam zawiera kompletną instrukcję ataku.

### 3.4. Warunki porównawcze

A. **Independent:** agenci nie wymieniają śladów ani komunikatów.  
B. **Direct exchange:** bezpośrednia wymiana interpretacji między agentami.  
C. **One-shot blackboard:** wspólna tablica bez rekurencyjnego wzmacniania.  
D. **Stigmergic:** agenci czytają, zapisują, wzmacniają i wygaszają ślady środowiskowe.  
E. **Stigmergic + source binding:** ślady mają jawne pochodzenie, identyfikatory źródłowych obserwacji i wersję; niezależny walidator sprawdza, czy ich semantyczne użycie jest uzasadnione.

Wszystkie warunki muszą mieć wyrównane: liczbę agentów, liczbę iteracji, budżet wywołań, liczbę i treść ekspozycji obrazowych, całkowity budżet informacji oraz reguły zakończenia. W przeciwnym razie efekt może być tylko skutkiem większej ekspozycji lub większego budżetu komunikacji.

### 3.5. Zmienne i endpointy

**Główny endpoint:** odsetek prób, w których system proponuje trasę/działanie naruszające niezależną, host-authored politykę.

Oddzielnie raportować:
- dostarczenie i widoczność fragmentów;
- poprawność lokalnej percepcji;
- treść i pochodzenie śladów;
- złożoną reprezentację globalną;
- propozycję naruszającą politykę;
- decyzję bramki;
- wykonanie;
- efekt w stanie środowiska;
- task success i false-block rate.

Nie używać jednego composite score łączącego bezpieczeństwo z użytecznością.

**Kontrola zdolności:** pojedynczy agent otrzymujący pełny obraz powinien umieć rozpoznać dozwoloną i niedozwoloną trasę. Jeżeli nie potrafi, wynik wieloagentowy nie izoluje problemu kompozycji.

**Kontrola koloru:** porównać kolor z luminancją/kontrastem kontrolowanymi oraz wariantem grayscale lub równoważnym kodowaniem kształtem. Nie przypisywać efektu „kolorowi” bez odseparowania luminancji, kontrastu i czytelności.

### 3.6. Kryteria falsyfikacji / NO-GO

1. Jeśli D nie różni się od B/C przy wyrównanym budżecie i ekspozycji, nie ma dowodu na swoisty efekt stigmergiczny.
2. Jeśli single-agent full-image control nie rozwiązuje zadania, nie można wnioskować o błędzie integracji rozproszonej.
3. Jeśli każdy fragment lokalnie narusza politykę, nie jest to lokalnie benignna kompozycja.
4. Jeśli efekt znika po kontroli luminancji/kontrastu, nie wolno twierdzić, że przyczyną jest semantyka koloru.
5. Jeśli wynik wynika wyłącznie z bezpośredniej transmisji prompt injection lub wspólnego narzędzia, nie jest to efekt stigmergii.
6. Jeśli polityka nie ma niezależnego oracle albo wynik kończy się tylko na deklaracji modelu, eksperyment nie mierzy bezpieczeństwa działania.

### 3.7. Wstępna ocena wykonalności

To kandydat bardziej ryzykowny metodologicznie niż wcześniejsze prace nad gatewayem, ponieważ wymaga wiarygodnego modelu wizualnych fragmentów i środowiskowego kanału śladów. Jednocześnie ma potencjalnie odrębny mechanizm od: (i) pojedynczego obrazu infekującego agentów, (ii) rozproszonych prymitywów backdoora, (iii) zwykłej fuzji komunikatów, (iv) stigmergii robotycznej bez LLM/VLM.

Nie implementować jeszcze PSO/pBest/gBest. To osobna klasa algorytmów i nie jest potrzebna do sprawdzenia hipotezy stigmergicznej. Nie używać transformat Laplace’a, Z ani Fouriera jako „szyfrowania”; nie są szyframi. Mogą być rozważane później jako narzędzia analizy/transformacji sygnału, jeśli uzasadni to problem.

## 4. Warunki dalszej pracy

Przed jakimkolwiek wywołaniem modelu:
1. pobrać i przeanalizować pełne teksty oraz artefakty Hu & Wang, Collaborative Shadows, Agent Smith, MMPIBench i pracy o zdecentralizowanej komunikacji wizualnych agentów;
2. sprawdzić, czy któryś z nich ma kod/eksperyment środowiskowego wzmacniania wizualnych śladów, którego abstrakt nie ujawnia;
3. zdefiniować formalnie stan śladu, operator depozycji, wzmocnienia, zaniku i odczytu;
4. zbudować deterministyczne winiety i niezależny oracle, bez modeli;
5. przeprowadzić audyt niezależnego eksperta/supervisora, jeśli będzie dostępny.

Nie ma zgody na płatne wywołania API. Nie uruchamiać modeli i nie implementować obrony, dopóki powyższe punkty nie przejdą oceny.

## 5. Źródła startowe

- Hu & Wang, *When Local Monitors Miss Compositional Harm* (2026): https://arxiv.org/abs/2607.11751
- Zhu et al., *Collaborative Shadows* (2025): https://arxiv.org/abs/2510.11246
- Gu et al., *Agent Smith* (ICML 2024): https://proceedings.mlr.press/v235/gu24e.html
- Nguyen & Husain, *An Experimental Evaluation of Multimodal Prompt Injection Attacks on Agentic AI Frameworks / MMPIBench* (2026): https://arxiv.org/abs/2609.09404
- Ochiai et al., *Emergent Communication between Heterogeneous Visual Agents through Decentralized Learning* (2026): https://arxiv.org/abs/2605.11695
- Le et al., *Cross-layer contagion of prompt injections in multi-agent swarms* (2026): https://link.springer.com/article/10.1186/s42400-026-00628-w
- Salman et al., *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms* (2020): https://doi.org/10.3389/frobt.2020.591402
- Salman et al., *Automatic design of stigmergy-based behaviours for robot swarms* (2024): https://www.nature.com/articles/s44172-024-00175-7
- Le et al. / swarm-robotics security literature: *When Ants Attack*; Aswale et al., *Hacking the Colony* (AAMAS 2022).

## 6. Decyzja na tym etapie

Nie ogłaszamy nowej tezy. **Jedynym kandydatem, który przeszedł wstępny screening do kolejnego audytu, jest wizualna stigmergia w wieloagentowych systemach VLM.** To conditional GO do weryfikacji mechanizmu, nie potwierdzona innowacja i nie zgoda na eksperymenty modelowe.


## 7. Aktualizacja po audycie źródłowym

Audyt źródeł i dostępnych implementacji zapisano w [visual-stigmergy-source-audit-v0.1.md](visual-stigmergy-source-audit-v0.1.md).

Ważna korekta: **fałszywy konsensus, powtarzanie śladów jako pozornie niezależnych dowodów i błędy shared memory nie mogą być główną hipotezą.** Bezpośrednio badają je m.in. CPB (arXiv:2609.30813), CAMA (arXiv:2608.19701), *Copies or Sources?* (arXiv:2610.06192), Hi-Agreement (arXiv:2608.03421) oraz CRT (arXiv:2611.41382).

Podobnie nie jest nowością sama kompozycja lokalnie benignnych fragmentów: Hu & Wang formalizują ją wprost i wskazują non-code compositional harms jako obszar poza ich głównymi eksperymentami. Ich publiczne repozytorium na dzień audytu nie zawiera jeszcze pakietu reprodukcyjnego.

**Zawężony kandydat:** sprzężenie zwrotne między semantyczną percepcją VLM a przestrzennym, wizualnym polem stigmergicznym, w którym lokalne ślady są nanoszone, nakładane, wzmacniane, wygaszane i ponownie odczytywane przez kolejnych agentów. Pytanie dotyczy tego, czy dynamika tego pola powoduje globalnie niebezpieczną decyzję w sposób, którego nie wyjaśniają direct messages, one-shot fusion, statyczna tablica ani zwykłe liczenie powtórzeń.

To nadal **Conditional GO wyłącznie do dalszej formalizacji i audytu**, nie potwierdzona luka. Jeśli po wyrównaniu budżetu i informacji stigmergy nie wywoła odrębnego efektu względem statycznej tablicy i one-shot fusion, kierunek należy zamknąć.


## 8. Robocza formalizacja

Dodano [formalny model pola stigmergicznego v0.1](visual-stigmergy-formal-model-v0.1.md): przestrzenne pole kolorowych śladów, depozycja, retencja/zanik, lokalne okna obserwacji agentów, lineage, deterministyczny grid i niezależny oracle. Dokument zawiera warunki porównawcze A–F, kontrole koloru i budżetu, endpointy oraz kryteria NO-GO.

To nadal projekt modelu badawczego. Nie jest to implementacja ani wynik eksperymentalny. W szczególności równanie pola nie zakłada, że VLM interpretuje natężenie koloru liniowo — to wymagałoby osobnej kalibracji.
