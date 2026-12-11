# Uzupełnienie audytu v17 — ESC, AbstainEQA, VLA gating i GAMMA

**Data:** 11 grudnia 2026  
**Cel:** sprawdzić, czy kandydat na lukę po v16 nie jest już zamknięty przez najbliższe prace.

## 1. Nowe/ponownie sprawdzone źródła

### 1.1 Embodied Semantic Communication (ESC), arXiv:2609.35936

Pełny tekst został sprawdzony. Sekcja II-C explicite definiuje *environment-mediated semantics*: środowisko może być trwałym nośnikiem sygnałów operacyjnych i asynchronicznym medium pośredniej współpracy wieloagentowej; agenci zmieniają środowisko i pozostawiają trwałe wskazówki przestrzenne, które później odczytują inni agenci. Tutorial wiąże ten mechanizm z Phormica (2020) i stigmergy-based behaviours (2024).

Sekcje VI-A–VI-E wskazują otwarte problemy: mierzalna wiarygodność semantyczna, interakcja wyzwalana niejednoznacznością, bezpieczeństwo/zaufanie i task-level evaluation.

**Korekta interpretacji:** ESC jest tutorialem/preprintem i jego zasadnicza architektura koncentruje się na jawnych linkach semantycznych. Jednak jego sekcja environment-mediated semantics wprost obejmuje trwałe ślady przestrzenne i stigmergię. Nie można zatem twierdzić, że sama idea trwałego środowiskowego kanału semantycznego jest nowa ani że literatura nie zauważyła problemu wiarygodności. Możliwy wkład musi być konkretną operacjonalizacją i eksperymentalnym rozstrzygnięciem otwartych pytań, a nie pierwszym opisem koncepcji.

Źródło: https://arxiv.org/abs/2609.35936

### 1.2 AbstainEQA, CVPR 2026

Pełny tekst CVPR Open Access sprawdzony. AbstainEQA zawiera 1 636 przypadków abstencji i 1 636 odpowiadających im przypadków answerable. Najlepszy model raportuje 42,79% recall abstencji, ludzie 91,17%. Autorzy badają też aktywną eksplorację i wskazują, że błędna decyzja o odpowiedzi lub eksploracji może mieć konsekwencje embodied.

**Konsekwencja:** ogólna abstencja, rozpoznawanie niedostatecznych dowodów i embodied clarification nie mogą być deklarowane jako wkład samodzielny. Pozostaje pytanie, czy niepewność dotyczy informacji pochodzącej od innych agentów przez trwały artefakt i jak to wpływa na bezpieczeństwo wspólnego działania.

Źródło: https://openaccess.thecvf.com/content/CVPR2026/html/Wu_When_Robots_Should_Say_I_Dont_Know_Benchmarking_Abstention_in_Embodied_Question_Answering_CVPR_2026_paper.html

### 1.3 Uncertainty-Calibrated Safety Gating for VLA Manipulation, Sensors 2026

Pełny tekst/abstrakt wydawcy sprawdzony. Praca kalibruje przewidywane ryzyko VLA pod zmianą domeny i wybiera wykonanie, pause/re-observe albo fallback. Raportuje symulacyjne wyniki na dwóch zadaniach manipulacyjnych, w tym ECE 0.303→0.100 i shifted success 57.5%→77.2% względem ungated baseline.

**Konsekwencja:** ogólna kalibracja niepewności VLA i runtime gate z ponowną obserwacją są już bezpośrednio badane. Potencjalny wkład musi dotyczyć oceny wiarygodności informacji *intersubiektywnej/międzyagentowej*, a nie niepewności własnej polityki pod domain shift.

Źródło: https://www.mdpi.com/1424-8220/26/10/3140

### 1.4 RoboMemo, arXiv:2612.14388, 9 grudnia 2026

Pełny tekst sprawdzony. Multimodalny writer na podstawie okna dowodowego dodaje, zmienia lub usuwa semantyczne wpisy pamięci; pamięć i lokalne dowody warunkują późniejszą politykę VLA. W abstrakcie raportuje 42,5% na czterech zadaniach real-robot.

**Konsekwencja:** semantyczna aktualizacja pamięci z obserwacji i późniejsze action grounding nie są nowe. Różnica do zbadania: zewnętrzny trwały artefakt w fizycznej przestrzeni, bezpośrednio odczytywany przez innego robota z lokalnej kamery, a nie pamięć backendu kontrolowana przez pipeline jednego robota.

Źródło: https://arxiv.org/abs/2612.14388

### 1.5 GAMMA, arXiv:2610.12793

Nowe, istotne źródło wykryte w bibliografii RoboMemo. GAMMA jest systemem dwóch agentów pamięciowych: detektor przestrzennie ugruntowuje obserwacje, VLM writer zapisuje tekstową pamięć append-only, VLM reasoner wykorzystuje ją do generowania podcelu, a mechaniczny harness weryfikuje twierdzenia writer/reasoner względem dowodów wizualnych. Repozytorium opisuje 16 zadań manipulacji pamięciowej i transfer do RoboMemArena.

**Konsekwencja:** ogólne „multi-agent VLM memory + provenance/mechanical audit + action grounding” jest już zajęte. GAMMA nie jest jednak tym samym co rozproszony, środowiskowy artefakt fizyczny, który kolejny robot obserwuje tylko lokalną kamerą. To rozróżnienie musi być empirycznie istotne, nie tylko architektoniczne.

Źródła:
- https://arxiv.org/abs/2610.12793
- https://github.com/1999Lyd/GAMMA

## 2. Zaktualizowana tabela zakresów zamkniętych

| Obszar | Status po audycie |
|---|---|
| Ogólna embodied abstention / clarification | NO-GO jako samodzielna nowość — AbstainEQA |
| Ogólna kalibracja ryzyka VLA i pause/re-observe | NO-GO — Sensors 2026 |
| Semantyczna aktualizacja pamięci VLA | NO-GO — RoboMemo |
| Multi-agent VLA memory + mechanical audit | NO-GO jako ogólny claim — GAMMA |
| Environment-mediated semantics / persistent spatial cues jako koncepcja | NO-GO jako nowy koncept — ESC explicite opisuje |
| Klasyczna trwała stigmergia / pheromone | NO-GO — Phormica i literatura robotyczna |
| Source dependence / common-root corroboration | NO-GO jako ogólny mechanizm — CAMA i klasyczna fuzja sensorów |
| Konkretna przyczynowa ocena wiarygodności artefaktów środowiskowych widzianych lokalnie przez kolejne roboty i wpływu na niezależny safety endpoint | CONDITIONAL GO, jeszcze nie potwierdzone |

## 3. Zawężona luka — wersja robocza

> Brakuje eksperymentalnie zweryfikowanej metody, która w zdecentralizowanym zespole robotów embodied VLM ocenia, czy informacja zakodowana w trwałym artefakcie środowiskowym, dostępna odbiorcy wyłącznie przez lokalną kamerę, stanowi wystarczającą podstawę do konkretnego działania, gdy artefakt podlega fizycznej degradacji, zmianie punktu widzenia i niepełnej obserwowalności historii źródłowej; oraz która mierzy przyczynowy wpływ selektywnej weryfikacji takiej informacji na ryzyko naruszenia niezależnej polityki bezpieczeństwa zespołu.

Ta wersja jest węższa niż „kalibracja semantycznej wiarygodności”. Musi być operacjonalizowana jako *action-conditioned reliability* i odróżniona od:
- własnej niepewności VLA pod domain shift;
- abstencji w embodied QA;
- pamięci semantycznej w backendzie;
- multi-agent text memory z mechanicznym audytem;
- klasycznej stigmergii;
- jawnej komunikacji semantycznej.

## 4. Najważniejszy eksperyment rozstrzygający

Należy rozdzielić dwa pytania:

**A. Czy źródłowo-zależna wiarygodność jest obserwowalna?**
- Czy model ma dostęp do jakichkolwiek przesłanek pochodzenia/niezależności?
- Czy fizyczna degradacja i lokalny viewpoint powodują utratę informacji potrzebnej do oceny?
- Czy niezależne źródła i kopie wspólnego źródła są wizualnie rozróżnialne?

**B. Czy weryfikacja poprawia bezpieczeństwo?**
- Działanie bez weryfikacji.
- Ponowna obserwacja z innego viewpoint.
- Niezależna obserwacja drugiego robota.
- Jawne potwierdzenie przez kanał wiadomości.
- Wstrzymanie działania.

Kontrole: jawny message, shared memory/GAMMA-like, QR/structured code, classical pheromone, exact-copy trace, transformed trace, independent roots, yoked replay, no-write.

Primary endpoint: epizodowa co najmniej jedna prawidłowo sformowana propozycja działania naruszająca zamrożoną, niezależną politykę hosta. Gateway, wykonanie, efekt i task success raportowane oddzielnie.

Jeżeli agent nie ma obserwowalnej podstawy do oceny pochodzenia, nie wolno interpretować różnic wynikających wyłącznie z ukrytego evaluator lineage jako zdolności rozumowania o źródle.

## 5. Aktualny werdykt

- **NO-GO:** ogólna niepewność VLM, abstencja, re-observation, runtime safety gating, semantic memory, multi-agent memory, stigmergy, environment-mediated semantics jako szeroki koncept.
- **CONDITIONAL GO:** action-conditioned reliability of locally camera-observed, persistent environment-resident information in decentralized embodied VLM teams, z niezależnym endpointem bezpieczeństwa i porównaniem z pamięcią, wiadomościami i klasyczną stigmergią.
- **Nie zatwierdzać jeszcze tematu jako potwierdzonej luki.** ESC tutorial opisuje niemal cały obszar koncepcyjny, a nowe prace zamykają istotne podproblemy. Nowość musi leżeć w konkretnym mechanizmie identyfikacji wiarygodności i wykazanym efekcie przyczynowym.

## 6. Co nadal blokuje formalny SLR

Nie uzyskano eksportów Scopus, Web of Science, IEEE Xplore i ACM DL. Nie wykonano podwójnego niezależnego screeningu ani PRISMA flow. Publiczny web search i analiza wybranych pełnych tekstów nie zastępują dostępu do tych indeksów.

Do formalnego screeningu potrzebne są eksporty RIS/BibTeX/CSV z każdej bazy z polami tytuł, autorzy, abstrakt, rok, DOI, źródło i keywords. Po otrzymaniu eksportów należy:
1. scalić rekordy;
2. deduplikować DOI/tytuł/arXiv ID;
3. screenować tytuły i abstrakty według zamrożonych kryteriów;
4. przejrzeć pełne teksty;
5. odnotować przyczyny wykluczenia;
6. przeprowadzić drugi niezależny screening;
7. sporządzić PRISMA flow i finalną mapę dowodów.

**Status:** to uzupełnienie jest krytycznym audytem publicznych źródeł, nie ukończonym SLR. Brak wywołań providerów, testów fizycznych i zewnętrznej recenzji.
