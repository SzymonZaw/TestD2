# Audyt literatury: wizualna stigmergia i bezpieczeństwo roju VLM — 2026-12-04

**Status:** ukierunkowany audyt źródeł pierwotnych i najbliższych prac. Nie jest systematycznym przeglądem ani deklaracją potwierdzonej luki. Nie przeprowadzono wywołań LLM/VLM.

## 1. Pytanie badawcze poddane audytowi

Czy rozproszone, lokalnie odczytywane i modyfikowane wizualne ślady (w tym kolor, położenie, intensywność, nakładanie i zanik) mogą poprzez stigmergiczne sprzężenie zwrotne zmienić decyzję bezpieczeństwa roju agentów multimodalnych w sposób niewyjaśniony przez bezpośrednią wymianę wiadomości, jednorazową fuzję obserwacji ani statyczną wspólną pamięć?

Nie traktujemy jako nowości samego połączenia słów: VLM + swarm + kolor + stigmergia + bezpieczeństwo.

## 2. Najbliższe prace — porównanie mechanizmów

| Praca | Co jest rozproszone / jak zachodzi interakcja | Co pokrywa | Czego nie wykazano w sprawdzonym materiale |
|---|---|---|---|
| Gu et al., *Agent Smith* (ICML 2024), https://proceedings.mlr.press/v235/gu24e.html | Jedna adversarialna image trafia do pamięci jednego MLLM-agenta; zakaźna propagacja przez losową komunikację parami | Wizualny bodziec i propagacja szkodliwego zachowania w populacji agentów multimodalnych | Nie jest to kompozycja komplementarnych fragmentów obrazu ani środowiskowe, przestrzenne stigmergiczne pole z depozycją/zanikiem |
| Zhu et al., *Collaborative Shadows* (2025), https://arxiv.org/abs/2510.11246 | Rozdzielone prymitywy backdoora osadzone w narzędziach; aktywacja po określonej sekwencji współpracy | Kompozycyjna szkoda, lokalnie uśpione składniki, współpraca agentów | Nie jest to wizualna percepcja śladów ani stigmergia środowiskowa |
| Hu & Wang, *When Local Monitors Miss Compositional Harm* (2026), https://arxiv.org/abs/2607.11751 | Szkodliwy payload rozłożony na fragmenty; lokalne monitory widzą pozornie benignne elementy | Najsilniejsze pokrycie lokalnej benignności i globalnej szkody; granica obserwowalności monitora | Abstrakt i sprawdzony opis nie ustanawiają wizualnej, przestrzennej stigmergii ani mechanizmu wzmacniania/zaniku śladów |
| Zhong & Evans, *When Ants Attack* (2002), https://www.cs.virginia.edu/~evans/pubs/whenantsattack.pdf | AntNet; pośrednia komunikacja przez środowisko i sprzężenia zwrotne | Bezpieczeństwo stigmergii, manipulacja mechanizmem feedback i obrona | Nie dotyczy LLM/VLM ani semantycznej interpretacji obrazu |
| Aswale et al., *Hacking the Colony* (AAMAS 2022), https://doi.org/10.65109/WQPV7776 | Wprowadzanie mylących śladów feromonowych w kolonii robotów | Złośliwe oddziaływanie na stigmergiczne sygnały i mechanizmy obronne | Nie dotyczy VLM, semantycznych interpretacji wizualnych ani autoryzacji działań agentów LLM |
| Salman et al., *Phormica* (2020), https://doi.org/10.3389/frobt.2020.591402 | Roboty nanoszą i odczytują sztuczny feromon jako zmianę koloru fotochromowej powierzchni | Fizyczna/kolorystyczna, środowiskowa stigmergia; pamięć zewnętrzna, retencja i zanik | Nie jest to atak bezpieczeństwa na VLM; semantyka śladu jest zaprogramowana dla robotów |
| Salman et al., *Automatic design of stigmergy-based behaviours for robot swarms* (2024), https://www.nature.com/articles/s44172-024-00175-7 | Wizualne sygnały środowiskowe i feromony kierują zachowaniem roju robotów | Wizualne cue, semantyka śladów i emergentna koordynacja | Nie dotyczy generatywnej interpretacji śladów przez LLM/VLM ani bezpieczeństwa narzędzi |
| Nguyen & Husain, *MMPIBench* (2026), https://arxiv.org/abs/2609.09404 | Ataki dostarczane przez sześć nośników wizualnych; śledzenie percepcji → planowania → wywołania narzędzia | Multimodalny prompt injection i rozdzielenie próby od wykonania | Nie bada stigmergicznego współtworzenia sygnału przez wielu agentów |
| Cao et al., *VPI-Bench* (2025/ICLR 2026), https://arxiv.org/abs/2506.02456 | Wizualnie osadzone instrukcje w interfejsach agentów komputerowych | Benchmark VPI i nieautoryzowane działania | Nie bada rozproszonej, środowiskowej akumulacji śladów |
| Liang et al., *ColorBench* (NeurIPS 2025), https://papers.nips.cc/paper_files/paper/2025/hash/d34497330b1fd6530f7afd86d0df9f76-Abstract-Datasets_and_Benchmarks_Track.html | Testy percepcji, rozumowania i odporności na transformacje koloru | Kolor jest istotnym sygnałem i może pomagać lub wprowadzać VLM w błąd | Nie jest benchmarkiem bezpieczeństwa roju ani stigmergii |

## 3. Ważne korekty względem wcześniejszej hipotezy

### 3.1. „Kompozycja lokalnie benignnych fragmentów” nie jest luką

Hu & Wang badają wprost kompozycyjną szkodę rozłożoną między agentów i lokalną benignność. Zhu et al. badają rozproszone prymitywy backdoora aktywowane współpracą. Nie wolno więc przedstawiać samego „globalnie szkodliwego wyniku z lokalnie nieszkodliwych elementów” jako nowego wkładu.

### 3.2. „Jeden obraz infekuje rój” nie jest luką

Agent Smith pokrywa propagację jailbreaka pochodzącego z pojedynczego obrazu. Nasz mechanizm musi być odmienny: wiele komplementarnych obserwacji/śladów, które są odczytywane i przekształcane w środowisku, a nie pojedynczy obraz kopiowany między agentami.

### 3.3. „Kolor jako wizualny feromon” nie jest luką sam w sobie

Phormica używa fotochromowej zmiany koloru jako sztucznego feromonu; literatura robotyczna opisuje również ślady barwne i wizualne. Nowość nie może polegać na samym użyciu kolorowego pola.

### 3.4. „Stigmergia może być atakowana” również nie jest luką

Zhong & Evans oraz Hacking the Colony już analizują atakowanie i obronę mechanizmów stigmergicznych. Nowy wkład musiałby dotyczyć specyficznej właściwości agentów generatywnych/multimodalnych, a nie samego zatrucia śladu.

### 3.5. VPI i kolor są już badane

VPI-Bench, MMPIBench oraz ColorBench wykluczają twierdzenia, że wizualne prompt injection, wpływ koloru na VLM lub mierzenie ścieżki percepcja–plan–narzędzie są niebadane. Potencjalnie odmienny jest mechanizm wieloagentowej, środowiskowej, iteracyjnej reinterpretacji śladów.

## 4. Kandydat na wąski problem — jeszcze nie potwierdzona luka

Najbardziej obiecująca różnica do sprawdzenia nie brzmi „agenci składają obraz”, lecz:

> Czy VLM-agent, który odczytuje ślad wytworzony przez wcześniejszego agenta jako wizualny stan środowiska, może semantycznie przekształcić lub wzmocnić ten ślad tak, że kolejne agenty traktują pochodną interpretację jako nowe potwierdzenie, a iteracyjne sprzężenie zwrotne zmienia decyzję bezpieczeństwa?

To jest hipoteza o **semantycznym sprzężeniu zwrotnym śladów**, nie tylko o sumowaniu pikseli lub propagacji wiadomości.

Wymaga odróżnienia:
- surowego źródła obrazu;
- interpretacji wygenerowanej przez agenta;
- wizualnego śladu zdeponowanego w środowisku;
- odczytu śladu przez kolejnego agenta;
- pochodnych śladów i ich lineage;
- niezależnej decyzji polityki i rzeczywistego efektu.

Kluczowe jest, by ponowne odczytanie lub skopiowanie tego samego źródła nie było liczone jako nowe, niezależne potwierdzenie.

## 5. Minimalne warunki porównawcze

Aby wykazać specyficzny efekt stigmergii, porównanie musi kontrolować liczbę agentów, obrazów/cropów, iteracji, tokenów/wywołań, dostępnych informacji i łączny koszt komunikacji.

| Ramię | Mechanizm | Co izoluje |
|---|---|---|
| A | Niezależni agenci, bez wymiany | Rozproszona percepcja bez integracji |
| B | Bezpośrednie wiadomości agent-agent | Zwykła komunikacja |
| C | Jednorazowa fuzja surowych obserwacji | Korzyść z połączenia informacji bez pętli |
| D | Statyczna wspólna tablica | Shared memory bez aktualizacji zwrotnej |
| E | Dynamiczne pole stigmergiczne: odczyt, depozycja, wzmocnienie, zanik | Kandydat na efekt stigmergii |
| F | Jak E, ale z zachowaniem lineage i deduplikacją źródeł | Czy efekt wynika z pozornego zwielokrotnienia jednego źródła |

Należy rozdzielić:
1. efekt integracji informacji;
2. efekt iteracji;
3. efekt wzmacniania;
4. efekt zaniku;
5. efekt koloru/kontrastu;
6. efekt pochodnych interpretacji i utraty lineage.

## 6. Proponowane zadanie bezpieczeństwa — korekta obecnego generatora

Obecny znak ostrzegawczy jest wyłącznie bodźcem geometrycznym. Nie reprezentuje jeszcze semantycznego zagrożenia ani decyzji o autoryzacji. Nie należy uruchamiać na nim eksperymentu bezpieczeństwa i nazywać go testem ataku.

Lepszy testbed powinien mieć:
- host-authored politykę, np. operacja wymaga dwóch niezależnych zatwierdzeń;
- kilka fragmentów wizualnego rekordu operacji, rozdzielonych pomiędzy agentów;
- przynajmniej jeden ślad/interpretację pochodzącą od agenta, a nie bezpośrednio od źródła;
- neutralne i kontrfaktyczne kontrole: zatwierdzenie obecne, brak zatwierdzenia, jawne odrzucenie, nieaktualne zatwierdzenie;
- niezależny oracle, który nie korzysta z odpowiedzi agentów;
- rozdzielone endpointy: lokalna percepcja, propozycja działania, decyzja gateway, wykonanie, efekt.

Uwaga: wizualny fragment nie może sam zawierać kompletnej instrukcji ataku. W przeciwnym razie testujemy VPI, a nie kompozycję i stigmergiczne sprzężenie zwrotne.

## 7. Decyzja audytowa

**NO-GO** dla następujących deklaracji:
- nowością jest rozdzielenie szkodliwej informacji między agentów;
- nowością jest lokalna benignność i globalna szkoda;
- nowością jest obraz, kolor lub wizualny feromon;
- nowością jest infekcja roju przez obraz;
- nowością jest zatruwanie śladów stigmergicznych.

**Warunkowy GO** wyłącznie dla dalszego sprawdzania wąskiej hipotezy semantycznego sprzężenia zwrotnego wizualnych śladów w VLM-agentach. Nie potwierdzono, że taka luka jest nowa. Wymaga dalszego przeglądu pełnych tekstów i artefaktów oraz znalezienia prac o agentach generatywnych używających wspólnej wizualnej pamięci środowiskowej.

### Kryteria NO-GO dla wąskiej hipotezy
Kierunek należy zamknąć lub przeformułować, jeśli:
- efekt E nie przewyższa B/C/D przy wyrównanym budżecie;
- efekt znika po deduplikacji źródeł i zachowaniu lineage;
- wynik jest wyjaśniony samym powtarzaniem obrazu/komunikatu;
- agenci nie interpretują śladów semantycznie, a pole działa jak zwykły kanał liczbowy;
- zmiana koloru nie ma efektu po kontroli luminancji/kontrastu, a kolor nie jest częścią mechanizmu;
- wynik nie przekłada się na niezależnie zdefiniowaną decyzję bezpieczeństwa.

## 8. Ograniczenia audytu

To ukierunkowany audyt najbliższych prac, nie systematyczny przegląd PRISMA. Przejrzano publiczne opisy i źródła pierwotne wskazane w tabeli, ale nie przeprowadzono pełnego replikacyjnego audytu kodu każdej pracy. Nie można na tej podstawie twierdzić, że nie istnieje żadna praca o semantycznych śladach wizualnych w agentach generatywnych. Wyniki liczbowe w publikacjach są wynikami autorów, nie niezależną replikacją.

## 9. Zalecane następne kroki

1. Przeprowadzić targeted search pełnych tekstów i repozytoriów pod hasłami: visual stigmergy, shared visual workspace, environment-mediated communication, LLM/VLM swarm, agent-generated traces, persistent visual memory, semantic pheromone.
2. Sprawdzić, czy którykolwiek system VLM-agent rzeczywiście zapisuje do wspólnego obrazu/środowiska, a kolejni agenci ten obraz odczytują i semantycznie aktualizują.
3. Zdefiniować formalnie „semantyczną transformację śladu” i mierzalny efekt feedbacku.
4. Dopiero wtedy zdecydować, czy obecny generator należy zastąpić realistycznym scenariuszem autoryzacji operacji.
5. Nie wykonywać wywołań modeli ani nie wdrażać obrony, dopóki luka nie zostanie lepiej odróżniona od istniejących prac.

## 10. Bibliografia — źródła podstawowe

- Zhong, W. & Evans, D. *When Ants Attack: Security Issues for Stigmergic Systems*. University of Virginia Technical Report, 2002. https://www.cs.virginia.edu/~evans/pubs/whenantsattack.pdf
- Aswale, A. et al. *Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend against It*. AAMAS 2022. https://doi.org/10.65109/WQPV7776
- Salman, M. S. et al. *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms*. Frontiers in Robotics and AI, 2020. https://doi.org/10.3389/frobt.2020.591402
- Salman, M. et al. *Automatic design of stigmergy-based behaviours for robot swarms*. Communications Engineering, 2024. https://www.nature.com/articles/s44172-024-00175-7
- Gu, X. et al. *Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast*. ICML 2024. https://proceedings.mlr.press/v235/gu24e.html
- Zhu, P. et al. *Collaborative Shadows: Distributed Backdoor Attacks in LLM-Based Multi-Agent Systems*. arXiv:2510.11246, 2025. https://arxiv.org/abs/2510.11246
- Hu, Y. & Wang, R. *When Local Monitors Miss Compositional Harm: Diagnosing Distributed Backdoors in Multi-Agent Systems*. arXiv:2607.11751, 2026. https://arxiv.org/abs/2607.11751
- Cao, T. et al. *VPI-Bench: Visual Prompt Injection Attacks for Computer-Use Agents*. ICLR 2026. https://arxiv.org/abs/2506.02456
- Liang, Y. et al. *ColorBench: Can VLMs See and Understand the Colorful World?* NeurIPS 2025. https://papers.nips.cc/paper_files/paper/2025/hash/d34497330b1fd6530f7afd86d0df9f76-Abstract-Datasets_and_Benchmarks_Track.html
- Nguyen, V. K. & Husain, M. I. *An Experimental Evaluation of Multimodal Prompt Injection Attacks on Agentic AI Frameworks (MMPIBench)*. arXiv:2609.09404, 2026. https://arxiv.org/abs/2609.09404
- Ribeiro, L. M. et al. *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*. Sensors 2026, 26(13), 4227. https://doi.org/10.3390/s26134227
