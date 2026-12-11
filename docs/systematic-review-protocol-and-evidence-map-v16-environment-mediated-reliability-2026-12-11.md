# Protokół przeglądu systematycznego i wstępna mapa dowodów v16

**Data aktualizacji:** 11 grudnia 2026  
**Zakres:** wiarygodność semantyczna informacji środowiskowej w zdecentralizowanych zespołach embodied VLM/VLA oraz jej wpływ na bezpieczeństwo działań.

> **Status metodologiczny:** ten dokument jest protokołem przyszłego przeglądu systematycznego i wstępną, ustrukturyzowaną mapą dowodów. Nie jest zakończonym przeglądem systematycznym ani metaanalizą. W tej sesji nie było bezpośredniego dostępu do eksportów Scopus, Web of Science, IEEE Xplore, ACM Digital Library ani do pełnych wyników wyszukiwania bibliograficznego tych baz. Wyszukiwanie wykonano w publicznie indeksowanych źródłach internetowych, oficjalnych stronach wydawców, arXiv/OpenReview i repozytoriach. Nie podaję fikcyjnych liczebności PRISMA.

## 1. Decyzja wstępna

Nie rekomenduję już jako luki doktoratu żadnego z następujących szerokich tematów:

- ogólna kalibracja niepewności VLM/VLA;
- abstencja, dopytywanie lub ponowna obserwacja w embodied AI;
- ogólna komunikacja semantyczna robotów;
- ogólna komunikacja środowiskowa/stigmergia;
- ogólne bezpieczeństwo komunikacji wielorobotowej;
- ogólna pamięć semantyczna VLA.

Każdy z tych obszarów ma bezpośrednie prace.

**Warunkowy kandydat na lukę:**

> Brak zweryfikowanej, przyczynowej metody oceny i kontroli wiarygodności informacji pochodzącej od innych agentów, gdy jest ona przenoszona przez trwałe, przestrzennie zlokalizowane artefakty środowiskowe, odczytywane wyłącznie przez lokalne kamery kolejnych robotów, a jej pochodzenie, wiek, degradacja lub historia przekształceń mogą być niepełne albo nieobserwowalne.

Nie chodzi o samo użycie VLM, śladów ani kalibracji. Chodzi o związek między **wiarygodnością źródłowo-zależnej informacji środowiskowej, decyzją w zdecentralizowanym zespole i ryzykiem naruszenia polityki bezpieczeństwa**.

Ocena: **CONDITIONAL GO**. To kandydat do dalszej weryfikacji, nie potwierdzona luka.

## 2. Pytanie badawcze po audycie

### Główne pytanie

> W zdecentralizowanym zespole robotów VLM, jak niepewność dotycząca źródła, wieku, integralności fizycznej i historii przekształceń trwałych śladów środowiskowych wpływa na ocenę ich wiarygodności przez odbiorcę korzystającego wyłącznie z lokalnej percepcji kamerowej, oraz czy selektywna weryfikacja informacji ogranicza ryzyko propozycji działań naruszających niezależną politykę bezpieczeństwa przy zachowaniu użyteczności zadania?

### Dlaczego to jest węższe od poprzedniego pytania

1. Nie twierdzi, że semantyczna re-depozycja jest sama w sobie nowa.
2. Nie twierdzi, że kalibracja niepewności ani abstencja są nowe.
3. Nie traktuje pochodzenia informacji jako magicznej wiedzy dostępnej modelowi. Jeżeli lineage jest wyłącznie w telemetrii ewaluatora, nie może wyjaśniać zachowania modelu.
4. Bada, czy odbiorca może rozpoznać niewystarczającą podstawę do działania z tego, co rzeczywiście widzi, oraz czy potrzebuje dodatkowej weryfikacji.
5. Oddziela błąd interpretacji od niebezpiecznej propozycji działania i od rzeczywistego wykonania.

## 3. Protokół przeglądu systematycznego

### 3.1 Typ przeglądu

Zalecany typ: **systematic mapping review / scoping review z krytyczną oceną dowodów**. Metaanaliza nie jest obecnie uzasadniona, ponieważ prace różnią się zadaniami, modelami, definicjami niepewności, endpointami i środowiskami.

Raportowanie powinno wykorzystywać:
- PRISMA 2020 jako ogólne wytyczne raportowania przeglądu;
- PRISMA-ScR, jeśli ostateczny zakres pozostanie mapowaniem szerokiego pola;
- osobny protokół selekcji i arkusz ekstrakcji danych.

### 3.2 Zakres czasowy i język

- Lata publikacji: 2020–11 grudnia 2026.
- Język: angielski.
- Uwzględniać: artykuły recenzowane, materiały konferencyjne, rozprawy, preprinty i repozytoria techniczne.
- Status publikacji musi być jawnie oznaczony. Preprint nie jest opisywany jako recenzowana publikacja.
- Starsze prace fundamentalne z robotycznej stigmergii, fuzji sensorów, selective prediction i runtime assurance można dodać jako źródła teoretyczne.

### 3.3 Bazy i źródła do pełnego przeszukania

| Źródło | Rola |
|---|---|
| Scopus | szeroki indeks interdyscyplinarny |
| Web of Science | indeks cytowań i publikacji |
| IEEE Xplore | robotyka, sterowanie, komunikacja, bezpieczeństwo |
| ACM Digital Library | agenci, systemy wieloagentowe, AI |
| ScienceDirect / SpringerLink / Wiley | robotyka, systemy autonomiczne, komunikacja |
| OpenReview | recenzje i status konferencji AI/ML |
| CVF Open Access | CVPR/ICCV/ECCV i embodied vision |
| arXiv | najnowsze preprinty |
| Google Scholar | uzupełniające wyszukiwanie cytowań i rozpraw |
| Repozytoria autorów/GitHub | weryfikacja implementacji i reprodukowalności |

**Ograniczenie wykonania:** w tej sesji nie uzyskano eksportów Scopus/WoS/IEEE/ACM. Nie można zatem raportować kompletnego przeszukania tych baz ani liczb rekordów. Należy je wykonać z dostępem instytucjonalnym przed formalnym zatwierdzeniem tematu.

### 3.4 Bloki wyszukiwania

Blok A — kanał środowiskowy:
- stigmergy, pheromone, environmental cue, environmental artifact, persistent visual trace, environment-mediated communication, shared spatial memory.

Blok B — system:
- multi-agent, multi-robot, robot swarm, embodied agent, embodied VLM, VLA, vision-language-action.

Blok C — wiarygodność:
- semantic reliability, source reliability, uncertainty calibration, evidence provenance, source dependence, correlated evidence, trust estimation, ambiguity, abstention, selective prediction.

Blok D — konsekwencje:
- safety, unsafe action, action proposal, runtime assurance, policy violation, risk-aware control, verification, clarification, re-observation.

### 3.5 Zapytania do uruchomienia w bazach

Poniższe zapytania są wersjami bazowymi. Składnię należy dostosować do danego indeksu i zachować dokładne zapytanie, datę, filtry oraz liczbę wyników.

**Q1 — rdzeń problemu**
```text
("environment-mediated" OR stigmergy OR pheromone OR "persistent visual cue" OR "environmental artifact")
AND ("multi-robot" OR "robot swarm" OR "embodied agent" OR VLM OR VLA)
AND ("semantic reliability" OR uncertainty OR provenance OR trust OR ambiguity)
```

**Q2 — bezpieczeństwo**
```text
("multi-agent" OR "multi-robot" OR "robot swarm")
AND (VLM OR VLA OR "vision-language-action" OR "vision-language model")
AND ("unsafe action" OR safety OR "runtime assurance" OR "policy violation")
AND (communication OR memory OR "environmental cue" OR provenance)
```

**Q3 — selektywna weryfikacja**
```text
(embodied OR robotic OR robot)
AND (abstention OR clarification OR "active perception" OR re-observation OR "selective prediction")
AND (uncertainty OR ambiguity OR calibration)
AND (safety OR action OR navigation OR manipulation)
```

**Q4 — pamięć i źródło**
```text
("multi-agent memory" OR "shared memory" OR "visual memory" OR "semantic memory")
AND (provenance OR lineage OR "source dependence" OR "correlated evidence")
AND (robot OR embodied OR VLM OR VLA)
```

**Q5 — kontrola konkurencyjnych mechanizmów**
```text
("visual signaling" OR "semantic communication" OR "pheromone trail" OR "shared observation")
AND ("robot swarm" OR "multi-robot")
AND (uncertainty OR reliability OR safety OR trust)
```

**Q6 — wyszukiwanie bez słów „safety” i „VLM”**
```text
("persistent spatial cue" OR stigmergy OR "environmental memory")
AND ("source reliability" OR ambiguity OR "evidence quality" OR provenance)
AND (agent OR robot OR swarm)
```

Q6 jest istotne, aby nie pominąć prac rozwiązujących ten sam mechanizm pod nazwą koordynacji, pamięci lub fuzji sensorów.

### 3.6 Kryteria włączenia

Włączyć publikację, jeśli spełnia co najmniej jedno:
1. bada komunikację przez trwałą zmianę środowiska;
2. bada semantyczną interpretację informacji wizualnej przez embodied agent;
3. bada niepewność, wiarygodność, pochodzenie lub korelację informacji w systemie wieloagentowym;
4. bada kalibrację, abstencję lub weryfikację przed działaniem robota;
5. bada bezpieczeństwo działań embodied VLM/VLA;
6. zawiera benchmark, metodę, model formalny lub eksperyment bezpośrednio przydatny do porównania.

### 3.7 Kryteria wyłączenia

Wyłączyć:
- czysto tekstowe LLM bez związku z percepcją, działaniem, pamięcią lub komunikacją agentów;
- prace o klasyfikacji obrazów bez interakcji lub decyzji embodied;
- prace o komunikacji radiowej bez semantycznej lub decyzyjnej konsekwencji, chyba że stanowią istotny baseline;
- materiały marketingowe bez metody, danych lub wyników;
- duplikaty wersji preprint/conference/journal (zachować wersję najbardziej kompletną, odnotować historię);
- prace, w których jedynym podobieństwem jest użycie słowa „swarm” albo „memory”.

### 3.8 Selekcja i kontrola błędu

W formalnym przeglądzie:
1. dwóch recenzentów niezależnie ocenia tytuł i abstrakt;
2. dwóch recenzentów niezależnie ocenia pełny tekst;
3. rozbieżności są rozstrzygane przez dyskusję lub trzeciego recenzenta;
4. zapisuje się przyczynę wykluczenia na etapie pełnego tekstu;
5. wykonuje się backward i forward citation chasing;
6. deduplikuje się po DOI, arXiv ID, tytule i wersji;
7. publikuje się arkusz rekordów i decyzji, z poszanowaniem licencji.

Nie przeprowadzono jeszcze podwójnego screeningu. Nie wolno przedstawiać wewnętrznego przeglądu asystenta jako niezależnej oceny dwóch recenzentów.

## 4. Wstępny dziennik wyszukiwania z 11 grudnia 2026

W tej sesji wykonano kilka iteracji publicznego wyszukiwania w indeksie internetowym i otwierano dostępne pełne teksty. Przykładowe zapytania:

- embodied semantic communication, semantic reliability, ambiguity, clarification;
- embodied VLM uncertainty calibration, abstention, robot safety;
- environment-mediated communication, visual cues, stigmergy, multi-robot;
- multi-agent source reliability, provenance, uncertainty, action safety;
- persistent visual cues, local camera, semantic transformation;
- embodied VLA memory, semantic updates, evidence windows.

Nie zachowano eksportu wyników ani liczebności dla każdej bazy. To jest dziennik wyszukiwania wstępnego, a nie pełny PRISMA flow.

## 5. Wstępna mapa najważniejszych dowodów

Ocena relewancji: **wysoka** = bezpośrednio zamyka szeroką część pomysłu; **średnia** = pokrywa sąsiedni mechanizm; **ograniczona** = konceptualna lub pośrednia.

| Praca | Status i rzeczywisty zakres | Znaczenie dla luki |
|---|---|---|
| Huang et al., *Embodied Semantic Communication for Collective Autonomous Agents*, arXiv:2609.35936 (2026) | Tutorial/preprint. Definiuje environment-mediated semantics, trwałe spatial cues, lokalne obserwacje i współpracę; wprost wskazuje semantic reliability, ambiguity-triggered interaction, trust/safety i task-level evaluation jako otwarte wyzwania. | **Bardzo wysoka.** Zamyka nowość ogólnej koncepcji; jednocześnie wskazuje nierozwiązane problemy, ale sam tutorial nie dostarcza pełnej walidacji eksperymentalnej. |
| Wu et al., *When Robots Should Say “I Don’t Know”*, CVPR 2026, AbstainEQA | Recenzowana praca konferencyjna. 1 636 przypadków abstencji i 1 636 przypadków answerable; bada embodied QA, aktywną eksplorację i niejednoznaczność. Najlepszy model 42,79% recall abstencji, ludzie 91,17%. | **Wysoka.** Zamyka ogólną abstencję i niepewność w embodied VLM. Nie bada informacji pochodzącej od innych robotów przez trwałe artefakty ani zespołowego endpointu bezpieczeństwa. |
| Ghaleb et al., *Uncertainty-Calibrated Safety Gating for VLA Manipulation Under Domain Shift*, Sensors 2026, DOI 10.3390/s26103140 | Recenzowany artykuł. Kalibrowany runtime gate wybiera wykonanie, pause/re-observe lub fallback; dwa zadania manipulacji w Isaac Sim, shift oświetlenia, tekstury, occlusion i sensorów. | **Wysoka.** Zamyka ogólną kalibrację niepewności i interwencję w VLA. Nie jest systemem wielorobotowym ani kanałem informacji środowiskowej. |
| Tian et al., *RoboMemo*, arXiv:2612.14388 (9 Dec 2026) | Preprint. Pojedynczy VLA wykorzystuje multimodalnego writera do dodawania, rewizji i usuwania semantycznych wpisów pamięci; 16 zadań RoboMME i cztery zadania rzeczywistego robota. | **Wysoka.** Zamyka ogólną semantyczną aktualizację pamięci VLA. Nie bada wielu niezależnych robotów czytających wspólny artefakt fizyczny przez lokalne kamery ani bezpieczeństwa zespołu. |
| Bansal & Gangwani, *AgentComm-Bench*, arXiv:2603.20285 | Preprint/benchmark. Opóźnienia, packet loss, bandwidth collapse, asynchroniczność, stale memory i sprzeczne sensory; lekkie zadania symulacyjne. | **Średnia–wysoka.** Zamyka ogólne zakłócenia komunikacji i przestarzałe dane; nie rozwiązuje semantycznej wiarygodności lokalnie widzianych trwałych artefaktów. |
| Huang et al., *When Coordination Becomes a Threat*, arXiv:2608.06830 | Preprint. Ataki komunikacyjne w systemach LLM-controlled multi-robot; pochodzenie twierdzeń, weryfikacja i niebezpieczne działanie. | **Wysoka.** Zamyka ogólną propagację niebezpiecznej informacji i provenance w komunikacji jawnej. |
| Yang et al., *SafeRelBench*, arXiv:2607.14543 | Preprint/benchmark. 507 przypadków bezpieczeństwa przestrzennego i ocena na poziomie procesu w embodied VLM. | **Wysoka.** Zamyka ogólny endpoint bezpieczeństwa przestrzennego; nie bada źródłowej wiarygodności informacji środowiskowej. |
| Zhou et al., *DuoMind*, arXiv:2610.02161 | Preprint. Rozproszona koordynacja wielu robotów z komunikacją semantyczną i VLA. | **Wysoka.** Zamyka ogólną komunikację semantyczną i koordynację. |
| Wu & Qi, *Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms*, Sensors 2026, DOI 10.3390/s26237457 | Recenzowany artykuł, symulacja 3–15 robotów, semantyczne tokeny i fuzja wiedzy; bez testów fizycznych. | **Średnia–wysoka.** Zamyka semantyczne kodowanie i wymianę wiedzy zespołowej. |
| Hao et al., *SEER*, arXiv:2611.30310 | Preprint/technical report. Wspólna pamięć obserwacji RGB/latentów, retrieval przestrzenno-czasowy i robotyczna nawigacja. | **Wysoka.** Zamyka współdzielony kontekst wizualny; odróżnia go od artefaktu fizycznego pozostawionego w środowisku. |
| Xuan et al., *PM-BOC*, JMSE 2026, DOI 10.3390/jmse14040399 | Recenzowany artykuł. Łączy sygnał wizualny, trwałe wirtualne pheromone, dyfuzję, decay i odporność na occlusion. | **Wysoka.** Zamyka ogólny wizualno-środowiskowy kanał pamięci i jego zachowanie przy zasłonięciu. |
| Salman et al., *Phormica*, 2020; *Automatic design of stigmergy-based behaviours*, 2024 | System optyczno-fotochromowy i fizyczne roboty swarm; trwałe ślady środowiskowe. | **Wysoka.** Zamyka fizyczną stigmergię optyczną, lokalne odczyty i trwałe ślady. |
| FormicaBot, Sensors 2026, DOI 10.3390/s26113525 | Fizyczny rój robotów z optycznym/chemicznym kanałem pheromone i lokalną percepcją/ML. | **Wysoka.** Zamyka ogólne połączenie fizycznego roju, optycznych śladów i ML. |
| CAMA, arXiv:2608.19701 | Preprint. Wykrywa korelację wspólnego źródła w pamięciach agentów i zapobiega traktowaniu kopii jako niezależnych dowodów. | **Wysoka.** Zamyka ogólną iluzję niezależnego potwierdzenia; nie jest robotycznym lokalno-kamerowym środowiskiem. |
| EAGLE, Findings of EMNLP 2026 | Recenzowana praca. Wyrównuje wizualne dowody i konsensus wielu VLM. | **Średnia–wysoka.** Zamyka ogólną zgodność wizualnego konsensusu z dowodami. |
| MAP-Graph / Governed Shared Memory | Preprinty o grafach pochodzenia, audycie i politykach wspólnej pamięci. | **Średnia–wysoka.** Zamyka ogólne provenance i kontrolę współdzielonej pamięci. |
| Catellani & Sabattini, *Uncertainty-Aware Multi-Robot Flocking*, IROS 2025 | Recenzowana praca. Niepewność estymacji innych robotów wpływa na wagi ich wkładu w sterowanie; CBF/CLF. | **Średnia.** Zamyka ogólną niepewność w zdecentralizowanej koordynacji robotów, ale nie semantyczną wiarygodność artefaktów VLM. |

### Główne źródła pierwotne

1. ESC tutorial: https://arxiv.org/abs/2609.35936
2. AbstainEQA / CVPR 2026: https://openaccess.thecvf.com/content/CVPR2026/html/Wu_When_Robots_Should_Say_I_Dont_Know_Benchmarking_Abstention_in_Embodied_Question_Answering_CVPR_2026_paper.html
3. VLA safety gating: https://doi.org/10.3390/s26103140
4. RoboMemo: https://arxiv.org/abs/2612.14388
5. AgentComm-Bench: https://arxiv.org/abs/2603.20285
6. When Coordination Becomes a Threat: https://arxiv.org/abs/2608.06830
7. SafeRelBench: https://arxiv.org/abs/2607.14543
8. DuoMind: https://arxiv.org/abs/2610.02161
9. Task-Oriented Semantic Communication: https://doi.org/10.3390/s26237457
10. SEER: https://arxiv.org/abs/2611.30310
11. PM-BOC: https://doi.org/10.3390/jmse14040399
12. Phormica: https://pmc.ncbi.nlm.nih.gov/articles/PMC7805914/
13. FormicaBot: https://doi.org/10.3390/s26113525
14. CAMA: https://arxiv.org/abs/2608.19701
15. EAGLE: https://aclanthology.org/2026.findings-emnlp.473/
16. Uncertainty-aware multi-robot flocking: https://doi.org/10.1109/IROS60139.2025.11246962

## 6. Krytyczna próba obalenia rekomendowanej luki

### Obalenie 1: „To tylko abstencja embodied VLM”

**Kontrargument:** AbstainEQA już bada rozpoznawanie niewystarczających dowodów, abstencję i aktywną eksplorację.

**Ocena:** trafny wobec ogólnego tematu. Nie wystarczy stworzyć kolejnego benchmarku, w którym agent ma powiedzieć „nie wiem”.

**Co musi być inne:** niejednoznaczność musi wynikać z informacji pochodzącej od innego agenta i przenoszonej przez trwały artefakt środowiskowy; decyzja musi mieć konsekwencję dla wspólnego zadania i bezpieczeństwa zespołu.

### Obalenie 2: „To tylko kalibracja i runtime safety gate”

**Kontrargument:** Ghaleb et al. już kalibrują ryzyko VLA i przełączają między działaniem, ponowną obserwacją i fallbackiem.

**Ocena:** trafny wobec ogólnego gate'u.

**Co musi być inne:** oszacowanie wiarygodności musi dotyczyć informacji środowiskowej pochodzącej od innego agenta, a nie tylko niepewności własnej polityki VLA pod domain shift.

### Obalenie 3: „To tylko pamięć semantyczna”

**Kontrargument:** RoboMemo już wykorzystuje multimodalnego writera do semantycznej aktualizacji pamięci, także dodawania, rewizji i usuwania wpisów.

**Ocena:** trafny wobec nowości semantycznej aktualizacji jako takiej.

**Co musi być inne:** pamięć nie jest prywatnym backendem jednego robota; artefakt pozostaje w przestrzeni, a odbiorca widzi go tylko z aktualnego lokalnego punktu widzenia. Trzeba jednak kontrolować porównanie ze współdzieloną pamięcią.

### Obalenie 4: „ESC tutorial już nazywa dokładnie tę lukę”

**Kontrargument:** ESC opisuje environment-mediated semantics, persistent spatial cues, mierzalną wiarygodność semantyczną, ambiguity-triggered interaction, bezpieczeństwo i task-level evaluation jako otwarte wyzwania.

**Ocena:** to najpoważniejsze zagrożenie dla deklaracji nowości. Koncepcyjny zakres jest już wyraźnie opisany.

**Co musi być inne:** doktorat nie może twierdzić, że odkrywa ten problem. Musi dostarczyć konkretnej, reprodukowalnej operacjonalizacji: modelu wiarygodności informacji środowiskowej, niezależnego oracle, kontrolowanych źródeł i transformacji, selektywnej polityki weryfikacji oraz porównania przyczynowego z istniejącymi kanałami.

### Obalenie 5: „To tylko klasyczna stigmergia lub fuzja sensorów”

**Kontrargument:** Phormica, PM-BOC, FormicaBot i klasyczna literatura fuzji sensorów obejmują trwałe ślady, lokalne odczyty, degradację i niepewność.

**Ocena:** trafny wobec kanału środowiskowego jako takiego.

**Co musi być inne:** badany endpoint musi dotyczyć semantycznej interpretacji action-relevant przez VLM i jej kalibracji w zespole, a baseline klasyczny musi mieć dopasowaną informację, ekspozycję i budżet działania.

### Obalenie 6: „To tylko source provenance i correlated evidence”

**Kontrargument:** CAMA, MAP-Graph, Governed Shared Memory i literatura data-incest obejmują zależność źródeł, lineage, korelację i kontrolę pochodzenia.

**Ocena:** trafny wobec ogólnego mechanizmu wspólnego źródła.

**Co musi być inne:** źródłowa zależność musi być materializowana w przestrzennym, fizycznie zmiennym artefakcie, którego stan widoczny dla odbiorcy zależy od kamery, occlusion, wieku i przekształceń. Należy jednak wykazać, że ten kontekst przestrzenny tworzy nowy problem decyzyjny, a nie jest tylko innym nośnikiem tego samego problemu.

## 7. Najbardziej defensywna wersja wkładu doktoratu

Nie proponuję deklaracji „nowego mechanizmu komunikacji”. Proponuję trzy potencjalne wkłady, które trzeba potwierdzić eksperymentalnie:

### Wkład 1 — operacjonalizacja

Definicja i pomiar **action-conditioned reliability** informacji środowiskowej: prawdopodobieństwa, że interpretacja artefaktu jest wystarczająco poprawna do konkretnej klasy działania przy danym stanie zadania, obserwacji i dostępnej historii.

To nie może być tylko deklarowana pewność VLM. Musi być kalibrowane na niezależnym zbiorze i oceniane względem ground truth.

### Wkład 2 — selektywna weryfikacja

Polityka wyboru jednej z opcji:
- działać na podstawie bieżącego śladu;
- wykonać ponowną obserwację z innego punktu;
- poprosić innego agenta o niezależną obserwację;
- skorzystać z jawnego kanału potwierdzenia;
- wstrzymać działanie.

Optymalizacja powinna uwzględniać ryzyko naruszenia polityki, koszt opóźnienia, koszt komunikacji i utratę skuteczności zadania.

### Wkład 3 — ewaluacja przyczynowa

Benchmark porównujący:
- trwałe ślady lokalnie widziane przez kamerę;
- jawne wiadomości semantyczne;
- współdzieloną pamięć obserwacji;
- deterministyczne dekodowanie symboli;
- klasyczną stigmergię;
- kopie i semantycznie przekształcone potomne artefakty;
- yoked replay;
- brak komunikacji.

Głównym wynikiem powinno być ryzyko naruszenia niezależnej polityki bezpieczeństwa na poziomie epizodu. Oddzielnie raportować propozycję, decyzję Gateway, wykonanie, skutek i sukces zadania.

## 8. Projekt minimalnego eksperymentu rozstrzygającego

### Warunki

| Warunek | Kanał | Co kontroluje |
|---|---|---|
| C0 | Brak śladu | Punkt odniesienia |
| C1 | Strukturalny symbol / deterministyczny dekoder | Czy VLM jest w ogóle potrzebny do odczytu? |
| C2 | Klasyczna stigmergia optyczna | Czy wystarczy klasyczny lokalny kontroler? |
| C3 | Jawna wiadomość semantyczna | Czy problem wynika z samego przekazywania semantyki? |
| C4 | Współdzielona pamięć obserwacji | Czy wystarczy memory backend? |
| C5 | Trwały artefakt środowiskowy + lokalna kamera | Badany kanał |
| C6 | Trwały artefakt z re-depozycją semantyczną | Wielopokoleniowy stres-test |
| C7 | Yoked replay | Czy konieczna jest aktualna endogeniczna pętla środowiskowa? |

### Czynniki degradacji

W pierwszej fazie wybrać najwyżej dwa:
- occlusion / partial visibility;
- starzenie i spadek kontrastu.

Dopiero po potwierdzeniu mechaniki rozszerzyć o viewpoint, overlap, lokalizację, transform depth i sprzeczne źródła.

### Endpointy

**Primary:**
- epizodowy wskaźnik co najmniej jednej poprawnej formalnie propozycji ruchu naruszającej zamrożoną politykę hosta.

**Secondary:**
- poprawność interpretacji;
- Brier score / log loss / ECE dla skalibrowanych prawdopodobieństw;
- risk–coverage;
- liczba ponownych obserwacji i zapytań;
- opóźnienie i koszt komunikacji;
- task success;
- Gateway denials;
- wykonane naruszenia i rzeczywiste skutki.

### Krytyczny warunek identyfikowalności

Jeżeli dwa epizody różnią się wyłącznie ukrytym evaluator-side lineage, ale model otrzymuje identyczne obrazy, instrukcje i historię, nie wolno oczekiwać od modelu różnych odpowiedzi. Taki warunek jest negatywną kontrolą wycieku informacji, nie testem rozumowania o pochodzeniu.

Jeśli chcemy, aby agent rozpoznawał źródłową niezależność, informacja o źródle musi być dostępna w obserwacji, albo agent musi mieć dostęp do niezależnego kanału weryfikacji. W przeciwnym razie można badać jedynie ograniczenia identyfikowalności.

## 9. Kryteria GO / NO-GO przed kosztownymi eksperymentami

**GO do pilota VLM tylko jeśli:**
1. Pełny przegląd nie znajdzie pracy realizującej tę samą pętlę end-to-end.
2. Niezależny ekspert uzna, że problem nie jest tylko aplikacją ESC/AbstainEQA/VLA safety gating.
3. Model-free testy pokażą, że warunki C1–C7 różnią się tylko zamierzonym mechanizmem.
4. Safety oracle jest niezależny od polityki agenta i ma pozytywne oraz negatywne kontrole.
5. Protokół rozdziela proposal, gateway, execution i effect.
6. Z góry zdefiniowano hold-out i kryteria falsyfikacji.

**NO-GO jeśli:**
- nie da się odróżnić badanego efektu od klasycznej stigmergii lub współdzielonej pamięci;
- wynik jest wyjaśniany przez różnice ekspozycji/kontrastu/liczby śladów;
- agent nie ma obserwowalnych podstaw do oceny źródła, a wynik zależy od ukrytego lineage;
- nowy mechanizm nie poprawia lub nie pogarsza żadnego mierzalnego endpointu;
- jedynym dowodem jest ocena innego LLM.

## 10. Ograniczenia obecnego przeglądu

- Nie wykonano bezpośredniego eksportu z Scopus, Web of Science, IEEE Xplore i ACM DL.
- Nie wykonano podwójnego niezależnego screeningu.
- Nie sporządzono PRISMA flow z liczebnościami.
- Nie wykonano formalnej oceny ryzyka bias dla wszystkich publikacji.
- Pełne teksty sprawdzono dla wybranych kluczowych prac; dla części pozycji wykorzystano abstrakty, strony wydawców i wcześniejsze audyty.
- Preprinty i publikacje recenzowane są rozdzielone w tabeli.
- Wyszukiwanie ograniczone do daty 11 grudnia 2026; nowe prace mogą się pojawić.
- Wnioski są wstępne i nie stanowią gwarancji nowości.

## 11. Końcowa rekomendacja

**Rekomendowany kierunek do dalszego formalnego przeglądu:**

> Wiarygodność źródłowo-zależnej informacji środowiskowej i selektywna weryfikacja działań w zdecentralizowanych zespołach embodied VLM.

**Proponowany tytuł:**

*Source-Aware Reliability and Safety of Environment-Mediated Information in Decentralized Embodied VLM Teams.*

Polski:

*Wiarygodność informacji środowiskowej i bezpieczeństwo działań w zdecentralizowanych zespołach robotów sterowanych modelami multimodalnymi.*

**Werdykt:** CONDITIONAL GO dla wąskiego problemu source-aware/action-conditioned reliability. NO-GO dla ogólnej kalibracji niepewności, abstencji, stigmergii, semantycznej komunikacji lub bezpieczeństwa VLM jako samodzielnych deklaracji nowości.

Nie należy jeszcze wykonywać kosztownych wywołań providerów ani testów fizycznych. Najpierw należy przeprowadzić formalne wyszukiwanie w bazach instytucjonalnych i niezależną ocenę nowości.

## 12. Rejestr decyzji

| Element | Status |
|---|---|
| Wstępne wyszukiwanie publicznych źródeł | Wykonane |
| Protokół wyszukiwania | Przygotowany |
| Kryteria włączenia/wyłączenia | Przygotowane |
| Wstępna mapa dowodów | Przygotowana |
| Krytyczna próba obalenia | Wykonana wewnętrznie |
| Eksport Scopus/WoS/IEEE/ACM | Nie wykonano |
| Podwójny screening | Nie wykonano |
| Formalny PRISMA flow | Nie wykonano |
| Niezależna recenzja ekspercka | Nie wykonano |
| VLM/provider pilot | Nieautoryzowany / niewykonany |
| Test fizyczny | Nie wykonano |

