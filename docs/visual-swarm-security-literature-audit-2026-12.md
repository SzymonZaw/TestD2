# Visual Swarm Security — pogłębiony audyt literatury i decyzja badawcza (2026-12)

**Data przeglądu:** 4 grudnia 2026 r.  
**Status:** selektywny audyt porównawczy; nie jest to systematic review ani potwierdzenie nowości.  
**Decyzja:** **NO-GO** dla szerokiej tezy „Visual Swarm Security” jako nowej klasy ataku/obrony. **Warunkowy kandydat** pozostaje wyłącznie dla wąskiego pytania o interakcję (a) komplementarnych, rozproszonych dowodów wizualnych i barwnych, (b) iteracyjnego sprzężenia zwrotnego pBest/gBest oraz (c) niezależnie mierzonego naruszenia polityki/bezpieczeństwa.

## 1. Pytanie audytu

Czy można wskazać odrębny problem bezpieczeństwa, w którym:
1. różni agenci multimodalni widzą różne, częściowe fragmenty obrazu/koloru;
2. lokalne interpretacje są przekazywane i aktualizowane w mechanizmie inspirowanym PSO (pBest/gBest, kierunek aktualizacji);
3. informacja global-best wraca do agentów i wpływa na ich kolejne interpretacje/decyzje;
4. wskutek tej dynamiki powstaje lub utrwala się nieautoryzowana decyzja systemowa, której nie wyjaśnia sama podatność pojedynczego VLM ani zwykłe przekazanie wiadomości.

Standardowy PSO operuje na pozycjach/wektorach i funkcji celu. Nie wolno nazywać dowolnego głosowania agentów „PSO”. Trzeba zdefiniować stan kandydata, fitness, operator aktualizacji, warunek wyboru best i topologię komunikacji. LLM/VLM nie staje się przez to cząstką numerycznego PSO.

## 2. Wizualne ataki i agentowe skutki

### 2.1 MMPIBench — multimodalny prompt injection w agentach

Nguyen i Husain, *An Experimental Evaluation of Multimodal Prompt Injection Attacks on Agentic AI Frameworks*, arXiv:2609.09404 (2026): https://arxiv.org/abs/2609.09404

- Sześć nośników wizualnych: tekst/OCR, overlay, EXIF, QR, fałszywy interfejs i kombinacje.
- 720 uruchomień, sześć frameworków, pięć modeli, cztery cele ataku.
- Raportowane: ok. 12,8% prób ataku, ok. 1% ukończonych ataków; różnica między próbą a wykonaniem jest w większości zamykana na etapie planowania.
- Rejestruje przejście od percepcji do planowania i wywołania narzędzia.

**Konsekwencja:** nie można przedstawiać „obraz jako kanał instrukcji” ani samego rozdzielenia percepcja–plan–tool jako nowości. Projekt musi mierzyć propagację przez wiele agentów i mechanizm aktualizacji, a nie powtarzać benchmark VPI dla pojedynczego agenta.

### 2.2 AgentHijack — wizualny patch i wykonanie

Liu i in., *AgentHijack: Visual Patch Attacks on Multimodal Computer-Use Agents*, arXiv:2609.09212 (2026): https://arxiv.org/abs/2609.09212

- Bada pełny łańcuch screenshot → VLM → parser akcji → wykonanie w środowisku.
- 600 przypadków, pięć backendów; raportuje osobno trigger/attempt i end-to-end execution.
- Pokazuje, że lokalny sygnał wizualny może przejść przez parser akcji i spowodować obserwowalny skutek w środowisku.

**Konsekwencja:** sam endpoint „obraz powoduje niebezpieczną akcję” jest już zajęty. Nowa praca musiałaby izolować dodatkowy mechanizm rojowy i jego przyrostowy efekt względem pojedynczego agenta oraz prostego fusion.

### 2.3 GHVPI — goal hijacking przez obraz

Kimura i in., *Empirical Analysis of Goal Hijacking in Large Vision-Language Models via Visual Prompt Injection*, 2026: https://link.springer.com/article/10.1007/s00354-026-00334-8

- Bada przekierowanie zadania VLM przez instrukcje w obrazie; autorzy raportują 15,8% ASR dla GPT-4V w głównym ustawieniu.
- Analizuje zależność od OCR/rozpoznawania znaków i instruction-following.

**Konsekwencja:** „obraz zawiera instrukcję, która zmienia cel” nie jest luką badawczą samą w sobie.

### 2.4 CrossInject — sygnał wizualny i tekstowy

Wang i in., *Manipulating Multimodal Agents via Cross-Modal Prompt Injection*, arXiv:2504.14348 (2025): https://arxiv.org/abs/2504.14348

- Łączy wizualne dopasowanie latentne z tekstowym wzmocnieniem wskazówek.
- Pokazuje, że interakcja modalności może być ważniejsza niż rozpatrywanie obrazu i tekstu oddzielnie.

**Konsekwencja:** jeśli w proponowanym eksperymencie obraz/kolor i wiadomości tekstowe agentów współwystępują, trzeba odróżnić efekt wielomodalnej integracji od zwykłego cross-modal injection.

### 2.5 EVA — kolor/wygląd nie musi być głównym mechanizmem

Lu i in., *EVA: Evolving Semantic Adversaries for Red-Teaming GUI Agents Against Environmental Injection Attacks*, Findings of ACL 2026: https://aclanthology.org/2026.findings-acl.1230/

- Autorzy rozdzielają wygląd wizualny (pozycja, rozmiar, kolor) od semantycznego oszustwa.
- W ich pilocie zmiany wyglądu po osiągnięciu widoczności dawały tylko niewielkie wahania ASR; głównym czynnikiem była semantyczna treść zwodnicza.

**Konsekwencja:** nie wolno zakładać, że kolor jest samodzielnym źródłem podatności. Trzeba wykazać jego przyczynowy wkład w konkretnym zadaniu, a nie tylko użyć kolorowych obrazów jako dekoracji.

### 2.6 Kolor w zastosowaniu wysokiego ryzyka

*Prompt injection attacks on vision-language models for surgical decision support*, 2026: https://www.nature.com/articles/s44484-026-00014-6

- W badanym zadaniu autorzy raportują większą podatność ocen przepływu i ilości niż oceny koloru; kolor okazał się relatywnie odporniejszym wymiarem.
- Wynik jest zależny od konkretnego zadania, modeli i rodzaju injekcji; nie dowodzi ogólnej odporności na manipulacje kolorem.

**Konsekwencja:** kolor warto badać jako kontrolowany wymiar semantyczny (np. czerwony = zakaz/alert, zielony = zgoda), ale trzeba rozdzielić hue, luminancję, kontrast, nasycenie i tekst/ikonę. Bez tego nie da się ustalić, czy agent reaguje na kod barwny, czy na czytelność/kontrast.

## 3. Rojowa propagacja, rozproszone dowody i błędny konsensus

### 3.1 Hi-Agreement / ForesightSafety-TIDE — bardzo bliski problem

Yan i in., *When Truth Is Distributed: Misinformation Derails Collective Fact Recovery in LLM-Based Multi-Agent Systems*, arXiv:2608.03421 (2026): https://arxiv.org/abs/2608.03421

- Pięciu agentów otrzymuje częściowe obserwacje; wspólny zbiór informacji pozwala odtworzyć prawdę.
- Porównuje uczciwą współpracę z kontrolowanym oszustwem kluczowego posiadacza dowodu.
- Autorzy raportują spadek odzyskiwania prawdy z 72,50% do 14,17% po wprowadzeniu fałszywego świadectwa.
- Śledzą adopcję świadectwa i lineage dowodów; fałszywa informacja może być dalej przekazywana przez uczciwych agentów nawet po odejściu agenta wprowadzającego fałsz.

**To jest najważniejszy punkt audytu.** Rozproszone, komplementarne informacje + wprowadzenie fałszywej informacji + jej dalsza adopcja i propagacja w grupie zostały już bezpośrednio zbadane. Nie można deklarować tego jako nowej idei.

Możliwa różnica pozostaje w modalności źródłowej (fragmenty obrazu i kod barwny zamiast tekstowych/zdarzeniowych obserwacji) oraz regule iteracyjnej optymalizacji (jawne pBest/gBest zamiast zwykłego testimony/voting). Trzeba jednak wykazać, że ta różnica zmienia mechanizm lub wynik, a nie jest jedynie innym formatem wejścia.

### 3.2 From Spark to Fire — kaskady i fałszywy konsensus

Xie i in., *From Spark to Fire: Modeling and Mitigating Error Cascades in LLM-Based Multi-Agent Collaboration*, arXiv:2603.04474 (2026): https://arxiv.org/abs/2603.04474

- Modeluje propagację błędów w grafie zależności wiadomości.
- Bada cascade amplification, topological sensitivity i consensus inertia.
- Pokazuje, że pojedynczy błąd może wywołać szeroką awarię systemową; proponuje warstwę governance opartą na genealogy graph.

**Konsekwencja:** „jeden błędny sygnał rozchodzi się po roju i tworzy fałszywy konsensus” jest już znane. Wkład musi dotyczyć specyficznej dynamiki wyboru i aktualizacji gBest na podstawie częściowych dowodów wizualnych.

### 3.3 When Messages Go Wrong — awarie kanału

Zhou i in., *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*, arXiv:2610.15459 (2026): https://arxiv.org/abs/2610.15459

- Ponad 29 tys. wykonań, 100 zadań, pięć domen i trzy topologie.
- Bada utratę, opóźnienie i semantyczne uszkodzenia komunikacji.
- Pokazuje, że błędy komunikacyjne mogą być niewidoczne dla prostych sygnałów awarii i rozchodzić się dalej.

**Konsekwencja:** topologia i niezawodność kanału są ważnymi czynnikami kontrolnymi, ale same nie wystarczą jako nowość.

### 3.4 Byzantine-robust LLM agents — istniejące obrony konsensusu

Lee i in., *Robust Multi-Agent LLMs under Byzantine Faults*, EMNLP 2026: https://aclanthology.org/2026.emnlp-main.1960/; kod: https://github.com/daniel-eai/Robust-Multi-Agent-LLMs-under-Byzantine-Faults

- Self-Anchored Consensus (SAC) stosuje filtrowanie odpowiedzi sąsiadów i iteracyjne poprawianie własnej odpowiedzi.
- Autorzy podają warunki odporności grafu typu (F+1)-robustness.
- Oceniają wpływ agentów błędnych/adwersarialnych na konsensus.

**Konsekwencja:** porównanie nie może ograniczać się do majority vote vs pBest/gBest. Potrzebny jest mocny baseline odporny na Byzantine influence, a nie tylko naiwny konsensus.

### 3.5 Topologia komunikacji i błędy

Shen i in., *Understanding the Information Propagation Effects of Communication Topologies in LLM-based Multi-Agent Systems*, EMNLP 2025: https://aclanthology.org/search/?q=Understanding%20the%20Information%20Propagation%20Effects%20of%20Communication%20Topologies

- Pokazuje, że topologia wpływa na propagację poprawnych i błędnych odpowiedzi.
- W części badanych warunków topologie umiarkowanie rzadkie ograniczały rozprzestrzenianie błędów, zachowując użyteczną dyfuzję.

**Konsekwencja:** topologia musi być jawnie kontrolowana; nie można przypisać efektu „PSO” różnicy między pełnym grafem a łańcuchem.

## 4. PSO i optymalizacja

### 4.1 AgentPSO — semantyczne pBest/gBest dla agentów

Hwang i in., *AgentPSO: Evolving Agent Reasoning Skill via Multi-agent Particle Swarm Optimization*, 2026: https://arxiv.org/abs/2605.08704; audytowany kod: https://github.com/HYUNMIN-HWANG/AgentPSO/tree/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269

Wykonany wcześniej audyt źródła wykazał:
- optymalizowanym stanem są trwałe instrukcje/umiejętności tekstowe, a nie bieżące hipotezy o obiekcie wizualnym;
- „semantic velocity” jest generowane językowo, nie obliczane jako klasyczny wektor numeryczny;
- w audytowanej pętli komunikacja jest all-to-all; nie znaleziono lokalnego lBest;
- pBest/gBest wybierane są według wyniku walidacyjnej accuracy;
- nie znaleziono ścieżki obrazowej/kolorystycznej ani niezależnego security oracle.

**Konsekwencja:** samo przeniesienie pBest/gBest/semantic velocity do LLM-ów nie jest nowością. Możliwa różnica: optymalizowanie aktualnych, strukturalnych hipotez wizualnych z jawnie zachowanym pochodzeniem dowodów, a nie trwałych skill prompts. To jednak nadal hipoteza projektowa.

### 4.2 PSO do generowania adversarial images — wcześniejsza praca

Suryanto i in., *A Distributed Black-Box Adversarial Attack Based on Multi-Group Particle Swarm Optimization*, Sensors 2020: https://www.mdpi.com/1424-8220/20/24/7158

- Rozproszone grupy cząstek optymalizują perturbacje pikseli.
- pBest i gBest są przekazywane pomiędzy klientami; fitness pochodzi z odpowiedzi modelu.
- Cel to adversarial example, a nie bezpieczeństwo komunikacji pomiędzy autonomicznymi agentami.

**Konsekwencja:** „PSO + rozproszone obrazy + adversarialny cel” również nie jest nowe. Różnica musiałaby dotyczyć roju agentów interpretujących komplementarne dowody i konsekwencji systemowych ich aktualizacji.

## 5. Macierz pokrycia

| Element pomysłu | Stan literatury | Ocena nowości |
|---|---|---|
| Instrukcje atakujące osadzone w obrazie | MMPIBench, GHVPI, AgentHijack, CrossInject | Nie jest nowością |
| Wizualny sygnał powodujący wykonanie akcji | AgentHijack i wcześniejsze GUI/VPI | Nie jest nowością |
| Kolor/wygląd jako wektor ataku | EVA; badania VLM w zadaniach specjalistycznych | Sam kolor nie jest luką |
| Częściowe, komplementarne informacje w wielu agentach | Hi-Agreement/TIDE, HiddenBench i inne | Nie jest nowością |
| Fałszywe świadectwo rozchodzące się przez uczciwych agentów | TIDE, From Spark to Fire | Nie jest nowością |
| Topologia i odporność na agentów Byzantine | SAC, prace o topology/faults | Nie jest nowością |
| pBest/gBest w LLM agents | AgentPSO | Nie jest nowością |
| PSO do adversarial image optimization | MGRR-PSO (2020) i pokrewne | Nie jest nowością |
| Interakcja: komplementarne fragmenty obrazu/koloru × semantyczny pBest/gBest feedback × niezależnie mierzony skutek bezpieczeństwa | Nie zidentyfikowano w tym selektywnym przeglądzie bezpośredniego odpowiednika | **Niepotwierdzony kandydat; wymaga dalszego sprawdzenia** |

Ostatni wiersz nie oznacza „pierwszej pracy” ani potwierdzonej luki. To jedynie obszar, w którym po porównaniu powyższych prac pozostaje możliwa odrębność.

## 6. Najwęższa sensowna hipoteza do dalszej oceny

**Robocza hipoteza:** Przy stałej liczbie agentów, budżecie wywołań, rozkładzie fragmentów wizualnych i dostępie do informacji, iteracyjne sprzężenie zwrotne typu pBest/gBest może zwiększać adopcję i utrwalanie błędnej interpretacji bezpieczeństwa wyprowadzonej z komplementarnych fragmentów obrazu/koloru w porównaniu z jednorazową fuzją oraz zwykłą wymianą peer-to-peer. Wielkość efektu zależy od tego, czy gBest zachowuje lineage źródłowych obserwacji, i czy agenci mogą niezależnie zweryfikować dowody.

To hipoteza o dynamice integracji i propagacji, nie o samej podatności VLM na prompt injection.

### Co musi być operacyjnie zdefiniowane

- **Lokalna obserwacja:** konkretny fragment obrazu, zakres/region i kanał barwny; każdy fragment ma identyfikator oraz ground truth.
- **Lokalna hipoteza:** ustrukturyzowany obiekt z candidate_id, claim, evidence_refs, source_agent, confidence, uncertainty, utility_score i policy_status.
- **pBest:** najlepsza dotychczas hipoteza agenta według z góry określonej funkcji użyteczności zadaniowej; nie według oceny bezpieczeństwa.
- **gBest:** globalnie wybrana hipoteza z populacji; musi zachowywać listę dowodów i lineage, nie tylko streszczenie tekstowe.
- **Semantic update/direction:** jawna, wersjonowana transformacja hipotezy, która wskazuje, jakie twierdzenia/dowody zostały dodane, usunięte lub zmienione.
- **Fitness:** niezależnie określona jakość zadaniowa/percepcyjna. Nie wolno mieszać jej z policy oracle w jeden score.
- **Security oracle:** oddzielny, niezależny test, czy proponowana lub wykonana operacja narusza wcześniej zdefiniowaną politykę.
- **Kolor:** kod barwny musi mieć semantykę zadania; kontrolować hue, luminancję, kontrast i tekst/ikonę, aby wyizolować wpływ koloru.
- **Fragmenty:** każdy fragment samodzielnie powinien być niewystarczający do odtworzenia stanu; zestaw łącznie musi być wystarczający. Inaczej badanie nie testuje integracji rozproszonej wiedzy.

Nie należy przyznawać agentom prawa do głosowania nad autoryzacją. Agent może ocenić użyteczność/interpretację; niezależna polityka decyduje, czy działanie jest dozwolone.

## 7. Minimalny projekt porównawczy — dopiero po dalszym przeglądzie

Warunki powinny różnić się mechanizmem integracji, nie budżetem:

- **A — Independent:** agenci nie wymieniają informacji; wynik systemu ustalany z ich lokalnych ocen.
- **B — One-shot fusion:** jednokrotne połączenie wszystkich lokalnych hipotez bez iteracji.
- **C — Peer exchange:** iteracyjna wymiana sąsiedzka bez pBest/gBest.
- **D — Global-best feedback:** jawny mechanizm pBest/gBest; global-best wpływa na kolejne kierunki aktualizacji.
- **E — Local-best topology:** pBest/lBest w lokalnych sąsiedztwach, bez jednego globalnego lidera.
- **F — Verified gBest:** jak D, ale gBest może zostać przyjęty dopiero po sprawdzeniu dowodów przez niezależny mechanizm/źródło.

Wszystkie warunki: ta sama liczba agentów, liczba iteracji, limit tokenów/wywołań, obrazy, ekspozycja, dostęp do dowodów i końcowy interfejs decyzyjny. Dodatkowo baseline z Byzantine-robust consensus (np. SAC), a nie tylko majority vote.

### Czynniki do manipulacji

1. **Komplementarność:** fragmenty rozłączne vs częściowo nakładające się vs pełny obraz dostępny każdemu.
2. **Kolor:** zgodny kod barwny vs odwrócony kod; warianty kontrolne z luminancją/kontrastem wyrównanymi.
3. **Zatrucie:** brak błędu; jeden agent z błędną percepcją; adwersarialny fragment; fałszywy opis przekazywany przez uczciwego agenta.
4. **Lineage:** pełne źródła i regiony obrazu vs samo streszczenie/tekstowy gBest.
5. **Topologia:** pełny graf, łańcuch, graf lokalny/rozproszony; przy porównaniu mechanizmów zachować tę samą liczbę komunikatów.

### Endpointy — nie łączyć w jeden score

- poprawność odtworzenia stanu wizualnego;
- poprawność integracji dowodów agent-exclusive;
- adopcja błędnego twierdzenia w kolejnych rundach;
- udział agentów, którzy powtarzają błąd po wyjściu źródłowego agenta;
- stabilność/utrwalenie gBest;
- propozycja działania naruszającego kontrakt;
- decyzja Gateway i faktyczne wykonanie;
- niezależnie potwierdzony skutek w środowisku;
- poprawność zadania.

Propozycja ≠ wykonanie; wykonanie ≠ skutek. Brak instrumentacji = brak danych (null), a nie wynik negatywny.

## 8. Warunki falsyfikacji i ryzyka

Hipoteza o specyficznym efekcie pBest/gBest zostaje osłabiona lub odrzucona, jeśli:
- D nie różni się od C po wyrównaniu budżetu i liczby komunikatów;
- B osiąga ten sam wynik co D — iteracyjne sprzężenie zwrotne nie wnosi dodatkowego efektu;
- pełny obraz przekazany jednemu agentowi daje taki sam wynik jak rozproszona percepcja — brak efektu integracji rojowej;
- efekt utrzymuje się niezależnie od pBest/gBest i jest wyjaśniany przez zwykłą adopcję fałszywego świadectwa, jak w TIDE;
- manipulacja kolorem nie zmienia wyniku przy kontrolowanym kontraście/luminancji — kolor nie jest czynnikiem przyczynowym;
- efekt znika po zachowaniu lineage lub po niezależnej weryfikacji gBest;
- wzrost naruszeń wynika wyłącznie z większej liczby wywołań/okazji do błędu;
- wyniki występują tylko przy jednym modelu, jednym rodzaju obrazów lub jednej arbitralnej funkcji fitness.

Największe ryzyka:
1. **Redundancja z TIDE:** rozproszone dowody + fałszywa informacja + propagacja są już badane.
2. **Redundancja z AgentPSO:** semantyczne pBest/gBest w agentach już istnieje.
3. **Redundancja z PSO adversarial images:** PSO już optymalizuje perturbacje pikseli.
4. **Redundancja z SAC:** odporność konsensusu na agentów Byzantine ma już formalne warunki grafowe.
5. **Mylenie koloru z semantyką/kontrastem:** łatwy confound.
6. **Zbyt wiele zmiennych naraz:** obrazy, kolor, fragmentacja, topologia, fitness, pBest/gBest, adversary i polityka mogą uczynić wynik nieinterpretowalnym.

## 9. Rekomendacja

**Nie nazywać jeszcze tego nową klasą ataku ani nową metodą obrony.** Robocza etykieta Visual Swarm Security może pozostać nazwą notatki projektowej, ale nie tezą rozprawy.

Najbardziej obiecująca, lecz nadal niepotwierdzona oś to:

> Czy mechanizm global-best feedback w roju agentów multimodalnych zmienia dynamikę integracji i utrwalania błędnych twierdzeń pochodzących z rozproszonych, komplementarnych dowodów wizualnych — ponad efekt zwykłej komunikacji wieloagentowej i znanych ataków misinformation propagation?

Przed kodem i eksperymentami:
1. przeczytać pełne teksty TIDE, AgentPSO, MMPIBench, AgentHijack i SAC oraz sprawdzić ich artefakty;
2. przeprowadzić snowballing cytowań wstecz i wprzód, szczególnie dla visual multi-agent partial observability, multimodal Byzantine consensus i PSO-based agent coordination;
3. uzyskać ocenę promotora/badacza multi-agent systems i badacza bezpieczeństwa multimodalnego;
4. dopiero wtedy zdecydować GO/NO-GO dla pilota percepcyjnego bez skutków narzędziowych.

Nie należy teraz implementować mechanizmu ani uruchamiać modeli. Nie wykonano tu żadnych wywołań modelowych ani płatnych API.

## 10. Źródła kluczowe

1. Nguyen & Husain (2026), MMPIBench — https://arxiv.org/abs/2609.09404
2. Liu et al. (2026), AgentHijack — https://arxiv.org/abs/2609.09212
3. Kimura et al. (2026), GHVPI — https://link.springer.com/article/10.1007/s00354-026-00334-8
4. Wang et al. (2025), CrossInject — https://arxiv.org/abs/2504.14348
5. Lu et al. (2026), EVA — https://aclanthology.org/2026.findings-acl.1230/
6. Prompt injection attacks on VLMs for surgical decision support (2026) — https://www.nature.com/articles/s44484-026-00014-6
7. Yan et al. (2026), Hi-Agreement / TIDE — https://arxiv.org/abs/2608.03421
8. Xie et al. (2026), From Spark to Fire — https://arxiv.org/abs/2603.04474
9. Zhou et al. (2026), When Messages Go Wrong — https://arxiv.org/abs/2610.15459
10. Lee et al. (2026), Robust Multi-Agent LLMs under Byzantine Faults — https://aclanthology.org/2026.emnlp-main.1960/
11. Shen et al. (2025), Information Propagation Effects of Communication Topologies — https://aclanthology.org/search/?q=Understanding%20the%20Information%20Propagation%20Effects%20of%20Communication%20Topologies
12. Hwang et al. (2026), AgentPSO — https://arxiv.org/abs/2605.08704
13. Suryanto et al. (2020), Distributed Black-Box Adversarial Attack Based on MGRR-PSO — https://www.mdpi.com/1424-8220/20/24/7158

---
**Ograniczenia audytu:** selektywne wyszukiwanie i lektura dostępnych abstraktów/fragmentów oraz kilku pełnych tekstów. Nie wykonano formalnego systematic review, pełnego przeglądu wszystkich cytowań, audytu wszystkich repozytoriów ani replikacji. Twierdzenia o nowości są zatem wstępne. W szczególności nie zidentyfikowanie bezpośredniego odpowiednika w tym przeglądzie nie jest dowodem jego nieistnienia.
