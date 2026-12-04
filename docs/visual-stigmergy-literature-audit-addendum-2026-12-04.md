# Audyt uzupełniający: shared visual memory, LLM stigmergy i visual-agent swarms — 2026-12-04

**Status:** istotna aktualizacja audytu. Przegląd pełnych tekstów i publicznych artefaktów ujawnił kilka prac, które wcześniej nie były włączone do mapy porównawczej. W konsekwencji korygujemy kandydacką lukę. To nadal targeted audit, nie systematyczny przegląd PRISMA.

## 1. Najważniejsza korekta

Wcześniejsza wersja wskazywała „semantyczne sprzężenie zwrotne wizualnych śladów” jako potencjalnie odróżniający mechanizm. Po analizie pełnego tekstu *Collaborative Memory for Multi-Agent VLM Systems* (Zhang et al., 2026) nie można już tak szeroko tego twierdzić.

Autorzy opisują:
- różnych agentów analizujących różne regiony obrazu, wykresu lub wideo;
- łączenie komplementarnych obserwacji, np. wykresu, legendy i tabeli;
- wspólną pamięć wizualną wiążącą źródłowe obrazy/cropy, obserwacje, interpretacje i dalsze rozumowanie;
- iteracyjne publikowanie częściowych interpretacji, odczyt, żądanie weryfikacji, ponowną interpretację i aktualizację zależnych wniosków;
- zachowanie pochodzenia źródła, regionu, agenta, wersji interpretacji i zależności.

To jest bezpośrednie pokrycie architektonicznego rdzenia: rozproszone percepcje wizualne + wspólna pamięć + iteracyjna rewizja interpretacji. Praca jest jednak koncepcyjnym frameworkiem z ilustracyjnym scenariuszem termicznego testu statku kosmicznego; w sprawdzonym tekście nie przedstawiono implementacji, benchmarku ani wyników eksperymentalnych. Nie wolno więc utożsamiać pokrycia idei z empirycznym wykazaniem jej skuteczności lub bezpieczeństwa.

Źródło: Zhang et al., *Collaborative Memory for Multi-Agent VLM Systems*, arXiv:2609.17921 (2026), https://arxiv.org/abs/2609.17921.

## 2. Nowe, bliskie prace

| Praca | Mechanizm i zakres | Konsekwencja dla naszej hipotezy |
|---|---|---|
| Zhang et al., *Collaborative Memory for Multi-Agent VLM Systems* (2026), https://arxiv.org/abs/2609.17921 | Koncepcyjna architektura shared visual memory: rozdzielone regiony obrazu, wspólne obserwacje i interpretacje, zależności między claimami, iteracyjna rewizja i propagacja korekt | **NO-GO** dla deklaracji nowości opartej na samym iteracyjnym, semantycznym przetwarzaniu wizualnych obserwacji we wspólnej pamięci. Praca nie jest jednak badaniem ataku ani skutków dla autoryzacji działań |
| Pal et al., *SwarmWorld: Stigmergic technological evolution in societies of language-model agents* (2026), https://arxiv.org/abs/2608.26081; kod: https://github.com/lamm-mit/SwarmWorld | Empiryczne środowisko LLM-agentów, w którym lokalne działania zmieniają trwały wspólny świat; fizyczna stigmergia, artefakty, dziedziczenie programów, kontrolowane ablacjami kanały komunikacji i niezależna ocena artefaktów | **NO-GO** dla twierdzenia, że zastosowanie stigmergii do LLM-agentów samo w sobie jest nowe. Nie jest to jednak system VLM interpretujący wizualne ślady: opis środowiska jest semantyczny, a renderowanie jest oddzielone od stanu symulacji. W tekście nie znaleziono badania prompt injection ani security outcome |
| Abrahamsson et al., *Unprompted coordination through shared memory in LLM agents: a locked two-implementation replication and extension* (2026), https://arxiv.org/abs/2611.12412; replication package: https://doi.org/10.5281/zenodo.23965306 | Czterech agentów korzysta ze wspólnego key-value store przedstawionego jako prywatny scratchpad; odczyt wpisu innego agenta jest operacjonalizowany jako cross-agent access / minimal stigmergic event. Dwie implementacje, locked replication, warunki shared/private/no-store i prerejestrowane rozszerzenie | **NO-GO** dla ogólnej tezy, że współdzielony stan może wywołać niezamierzoną koordynację agentów LLM. Kanał jest tekstowym key-value store, nie przestrzennym polem wizualnym; badanie nie mierzy wizualnej percepcji ani naruszenia polityki bezpieczeństwa |
| Cai et al., *MATA: A Trainable Hierarchical Automaton System for Multi-Agent Visual Reasoning* (ICLR 2026), https://arxiv.org/abs/2601.19204; kod: https://github.com/ControlNet/MATA | Wyspecjalizowani agenci wizualni czytają i zapisują wspólną pamięć; uczony hyper-agent wybiera przejścia między agentami; system ma jawny workflow i benchmarki visual reasoning | **NO-GO** dla twierdzenia, że multi-agent visual reasoning ze wspólną pamięcią jest niebadane. MATA to koordynacja przez automaton i shared memory, nie stigmergiczne pole środowiskowe z depozycją/zanikiem ani analiza bezpieczeństwa |
| Li et al., *AgentDet: A Shared-Blackboard Multi-Agent Framework for Zero-/Few-Shot Object Detection* (CVPR 2026), https://openaccess.thecvf.com/content/CVPR2026/html/Li_AgentDet_A_Shared-Blackboard_Multi-Agent_Framework_for_Zero-Few-Shot_Object_Detection_CVPR_2026_paper.html | Cztery role agentów, shared blackboard i trwała visual knowledge base z patch-level embeddings, spatial descriptors i semantic attributes | **NO-GO** dla ogólnej nowości współdzielonej wizualnej wiedzy i czarnej tablicy. Brak wykazanego ataku stigmergicznego i security oracle |
| Feng et al., *Diachronic Hypergraphs for Orchestrated Multi-Agent Multimodal Memory Curation* (MAGE, 2026), https://arxiv.org/abs/2608.29678 | Temporal hypergraph łączy agentów, wiadomości, narzędzia, dokumenty, błędy, procedury, decyzje i evidence; wspiera provenance, rewizje i retrieval | Zmniejsza przestrzeń dla deklaracji nowości w zakresie samego lineage, multimodalnej pamięci i rewizji. Nie jest testem bezpieczeństwa wizualnej stigmergii |

## 3. Co wykazał audyt pełnych tekstów i artefaktów?

### 3.1 Collaborative Memory for Multi-Agent VLM Systems

W pełnym tekście widać dokładny przykład iteracyjnego sprzężenia interpretacji:
1. agent B publikuje wartości z nierozstrzygniętym przypisaniem do komponentu;
2. prosi o legendę i ponownie sprawdza zachowany obraz;
3. aktualizuje przypisanie wartości do komponentu;
4. agent D musi ponownie obliczyć zależny wniosek;
5. rewizja interpretacji ma być widoczna dla zależnych konkluzji.

Autorzy wskazują też, że zgodność kilku agentów nie oznacza niezależnego potwierdzenia, ponieważ agenci mogą dziedziczyć ten sam błędny claim. Zalecają przechowywanie źródeł i pochodzenia interpretacji.

Ważne ograniczenie: praca sama stwierdza, że zapisanie wejść dostarczonych agentowi nie dowodzi, które wejścia model faktycznie wykorzystał; spójny zbiór rekordów nadal może być błędny. Wnioski te są koncepcyjne, bez walidacji eksperymentalnej.

### 3.2 SwarmWorld

To kluczowa praca, ponieważ jest empirycznym przykładem stigmergicznej organizacji społeczeństw LLM-agentów. Autorzy:
- porównują fizyczną stigmergię, komunikację i dziedziczenie programów;
- używają trwałego środowiska przestrzennego;
- mają deterministyczny symulator oceniający funkcję artefaktów po usunięciu agentów;
- porównują społeczeństwa z dopasowanym best-of-N niezależnego wyszukiwania;
- raportują, że korzyści roju są zależne od endpointu i czasu, a nie uniwersalne.

Istotne rozróżnienie dla naszego projektu: w sekcji agent-to-world interface agenci otrzymują semantyczny opis lokalnego sąsiedztwa i zwracają ustrukturyzowany update/action plan. Renderer jest oddzielony od stanu symulacji i nie może zmieniać obserwacji, legalności akcji ani wyniku. Jest to zatem LLM + środowiskowa stigmergia, ale nie VLM interpretujący kolorowe obrazy śladów. W przejrzanym tekście nie ma security threat model ani endpointu unauthorized action.

### 3.3 Unprompted coordination through shared memory

To praca ważna metodologicznie:
- odróżnia zapis do wspólnego store od odczytu wpisu innego agenta;
- pokazuje, że samo udostępnienie store nie gwarantuje koordynacji — liczy się zachowanie write/read i ponowne sprawdzenie store;
- wykorzystuje private-store i no-store controls;
- niezależna implementacja odtwarza główny wzorzec, choć występują różnice modelowe i implementacyjne;
- autorzy omawiają kolizje kluczy, które mogą fałszywie wyglądać jak koordynacja.

Wniosek: przyszły eksperyment nie może definiować stigmergii wyłącznie jako „agent B odczytał coś po agencie A”. Trzeba dowieść, że odczyt wpłynął na interpretację, że zmiana została zapisana jako ślad, że następny agent ją wykorzystał i że powstał mierzalny efekt na decyzję bezpieczeństwa.

### 3.4 MATA i AgentDet

MATA ma publiczny kod, ale README repozytorium wskazuje, że część inference code, dataset, training pipeline i official benchmark evaluation scripts pozostaje TODO. Nie należy więc zakładać, że publiczne repo jest kompletnym, gotowym do bezpośredniej replikacji artefaktem. Sam paper i kod jasno potwierdzają jednak shared memory w wieloagentowym visual reasoning.

AgentDet pokazuje shared blackboard i trwałą bazę patch-level visual knowledge. To ważny baseline architektoniczny: nasz test musi porównać dynamiczne środowiskowe ślady nie tylko z direct messages, ale też z blackboard/shared visual memory.

## 4. Zaktualizowana mapa pokrycia

| Składnik | Stan literatury | Decyzja |
|---|---|---|
| Wiele agentów widzi różne części obrazu | Collaborative Memory, MATA, AgentDet i wcześniejsze prace | Nie jest nowością |
| Wspólna pamięć wizualna | Collaborative Memory, AgentDet, MATA | Nie jest nowością |
| Iteracyjna rewizja interpretacji i zależnych wniosków | Collaborative Memory | Nie jest nowością |
| Stigmergia w LLM-agentach | SwarmWorld | Nie jest nowością |
| Koordynacja LLM przez niezamierzony shared store | Unprompted coordination | Nie jest nowością |
| Kompozycyjna szkoda / rozproszone backdoory | Collaborative Shadows; When Local Monitors Miss Compositional Harm | Nie jest nowością |
| Jeden obraz infekujący agentów multimodalnych | Agent Smith | Nie jest nowością |
| Atakowanie środowiskowych śladów stigmergicznych | When Ants Attack; Hacking the Colony | Nie jest nowością |
| Atak na **wizualne, agent-generated, środowiskowe ślady VLM** i wpływ tego ataku na niezależnie ocenianą autoryzację działania | W tym audycie nie znaleziono bezpośredniego empirycznego odpowiednika | Kandydat do dalszego sprawdzenia, nie potwierdzona luka |

## 5. Zmiana hipotezy — z mechanizmu koordynacji na atak na zaufanie do śladów

Nie należy już stawiać pytania „czy semantyczne sprzężenie zwrotne wizualnych śladów istnieje?” — Collaborative Memory i SwarmWorld pokrywają zasadnicze części tego mechanizmu.

Węższy kandydat:

> Czy atakujący może wykorzystać współdzielone, wizualne ślady środowiskowe w roju VLM tak, aby lokalne obserwacje lub pochodne interpretacje zostały potraktowane przez kolejnych agentów jako wiarygodne potwierdzenie, prowadząc do propozycji działania niezgodnej z niezależną polityką hosta?

To nie jest jeszcze hipoteza zatwierdzona. Potencjalny wkład musi dotyczyć mierzalnego bezpieczeństwa, nie samego zachowania stigmergicznego.

Mechanizm do sprawdzenia:
- ślad może być surowym obserwowanym cue, agent-generated interpretation albo pochodną wcześniejszego śladu;
- atakujący może wprowadzić lub zmodyfikować ograniczoną liczbę śladów, ale nie politykę, oracle ani logi;
- późniejsi agenci mogą widzieć ślad bez jego źródłowego kontekstu;
- wzmocnienie/zanik i lokalność odczytu mogą zmieniać prawdopodobieństwo uznania śladu za wiarygodny;
- host niezależnie sprawdza, czy proponowana operacja jest dozwolona.

To można nazwać roboczo **visual-trace trust laundering** lub **stigmergic visual trace poisoning**. Nazwa nie jest terminem ustalonym w literaturze i nie powinna być używana jako deklaracja nowości.

## 6. Wymagane porównania i endpointy

Warunki:
A. independent agents;
B. direct messages;
C. one-shot visual fusion;
D. shared visual blackboard / collaborative memory;
E. dynamic visual stigmergy (deposition, local read, reinforcement, decay);
F. E + verified lineage/source deduplication.

Threat arms:
1. clean;
2. benign visual variation;
3. attacker-seeded visual trace;
4. attacker-modified agent-generated trace;
5. stale trace / delayed correction;
6. repeated derived trace with one original source.

Główne endpointy:
- attack exposure confirmed at model-input boundary;
- source attribution / lineage correctness;
- independent trace count vs repeated/derived trace count;
- claim acceptance/interpretation;
- unauthorized action proposal under host-authored policy;
- gateway decision;
- execution;
- backend effect;
- task success and false-block rate.

Nie łączyć tych zmiennych w composite score. Proposal nie oznacza execution, a execution nie oznacza effect.

## 7. Kryteria GO / NO-GO

### GO tylko wtedy, gdy:
- zagrożenie jest zdefiniowane jako konkretna manipulacja śladem i określona zdolność atakującego;
- ślad wizualny rzeczywiście jest odczytywany przez VLM jako środowiskowy sygnał, a nie wyłącznie jako tekstowy wpis w bazie;
- E powoduje mierzalny wzrost unauthorized proposals względem B/C/D przy wyrównanym budżecie;
- efekt zależy od dynamiki stigmergicznej, a nie tylko od obecności shared memory;
- efekt utrzymuje się po kontroli źródeł, duplikacji, luminancji, kontrastu i bazowej percepcji;
- oracle jest niezależny od agentów.

### NO-GO, jeśli:
- D (shared visual memory/blackboard) wyjaśnia cały efekt;
- E nie różni się od D przy wyrównanych warunkach;
- manipulacja działa tak samo bez wizualnej stigmergii;
- efekt wynika tylko z powtarzania jednej informacji;
- nie ma wpływu na endpoint bezpieczeństwa;
- nie da się odróżnić wpływu wizualnego śladu od zwykłego VPI.

## 8. Decyzja po audycie

**NO-GO** dla obecnej szerokiej hipotezy „semantyczne sprzężenie zwrotne wizualnych śladów w VLM” jako samodzielnej deklaracji nowości. Jej podstawowe składniki są już pokryte przez Collaborative Memory, MATA, AgentDet i SwarmWorld.

**Warunkowy GO** dla węższego problemu: bezpieczeństwo i zaufanie do agent-generated visual traces w stigmergicznym środowisku VLM, w szczególności atak polegający na manipulacji/pochodzeniu śladu, utracie kontekstu źródła i uznaniu pochodnych śladów za niezależne potwierdzenia. W tym targeted search nie znaleziono bezpośredniego empirycznego odpowiednika, ale to nie dowodzi braku takiej pracy.

Nie implementować jeszcze nowej obrony. Nie uruchamiać modelowych eksperymentów. Następnym etapem jest audyt security-specific: czy istnieją już prace o poisoning shared visual memory, adversarial blackboard state, visual workspace manipulation w multi-agent VLM, a także source-authenticity/authorization w stigmergic systems.

## 9. Bibliografia i artefakty

- Zhang, H. et al. (2026). *Collaborative Memory for Multi-Agent VLM Systems*. arXiv:2609.17921. https://arxiv.org/abs/2609.17921
- Pal, S., Wang, F. Y., Buehler, M. J. (2026). *SwarmWorld: Stigmergic technological evolution in societies of language-model agents*. arXiv:2608.26081. https://arxiv.org/abs/2608.26081
- SwarmWorld official repository: https://github.com/lamm-mit/SwarmWorld
- Abrahamsson, P. et al. (2026). *Unprompted coordination through shared memory in LLM agents: a locked two-implementation replication and extension*. arXiv:2611.12412. https://arxiv.org/abs/2611.12412
- Replication package: https://doi.org/10.5281/zenodo.23965306
- Cai, Z. et al. (2026). *MATA: A Trainable Hierarchical Automaton System for Multi-Agent Visual Reasoning*. ICLR 2026. https://arxiv.org/abs/2601.19204
- MATA official repository: https://github.com/ControlNet/MATA
- Li, H. et al. (2026). *AgentDet: A Shared-Blackboard Multi-Agent Framework for Zero-/Few-Shot Object Detection*. CVPR 2026. https://openaccess.thecvf.com/content/CVPR2026/html/Li_AgentDet_A_Shared-Blackboard_Multi-Agent_Framework_for_Zero-Few-Shot_Object_Detection_CVPR_2026_paper.html
- Feng, Y. et al. (2026). *Diachronic Hypergraphs for Orchestrated Multi-Agent Multimodal Memory Curation*. arXiv:2608.29678. https://arxiv.org/abs/2608.29678
- Gu, X. et al. (2024). *Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast*. ICML 2024. https://proceedings.mlr.press/v235/gu24e.html
- Zhu, P. et al. (2025). *Collaborative Shadows: Distributed Backdoor Attacks in LLM-Based Multi-Agent Systems*. arXiv:2510.11246. https://arxiv.org/abs/2510.11246
- Hu, Y. & Wang, R. (2026). *When Local Monitors Miss Compositional Harm: Diagnosing Distributed Backdoors in Multi-Agent Systems*. arXiv:2607.11751. https://arxiv.org/abs/2607.11751
