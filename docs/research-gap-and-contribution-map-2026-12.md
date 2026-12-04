# Mapa luki badawczej i wkładu doktorskiego — IPI / proweniencja / IFC

**Data przeglądu:** 4 grudnia 2026 r.  
**Status:** roboczy przegląd zakresowy (scoping review), nie systematyczny przegląd literatury ani prerejestracja.  
**Decyzja operacyjna:** wstrzymać wywołania modeli i dalszą rozbudowę runnerów do czasu zatwierdzenia luki, architektury wkładu i protokołu przez promotora lub niezależnego badacza.

## 1. Streszczenie decyzyjne

Dotychczasowe sformułowanie wkładu jako „proweniencja + ocena ryzyka + IFC dla agentów webowych” nie jest wystarczająco oryginalne. Do 4 grudnia 2026 r. istnieją już prace obejmujące benchmarki IPI, formalne IFC, propagację etykiet zaufania, kontrolę źródła parametrów na granicy wywołania narzędzia, porównanie proweniencji z autoryzacją, atrybucję przyczynową działań oraz egzekwowanie na poziomie jądra systemu.

Nie wolno przedstawiać jako nowości samego:
1. oznaczania treści jako TRUSTED/UNTRUSTED;
2. propagacji taint;
3. blokowania wywołania narzędzia na podstawie taint;
4. osobnego pomiaru utility i attack success;
5. ewaluacji na AgentDojo.

**Wstępny kierunek do weryfikacji:** empiryczna i formalna ocena wierności proweniencji w całym cyklu życia danych agenta — od pozyskania treści webowej, przez ekstrakcję, transformacje, łączenie i historię, aż po argumenty akcji i niezależnie obserwowany skutek. Potencjalny wkład polegałby na zdefiniowaniu mierzalnych własności kompletności, poprawności i odporności propagacji proweniencji oraz sprawdzeniu, jak błędy etykietowania wpływają na polityki i użyteczność.

To jest kandydat na lukę, nie potwierdzona luka. Fides, CaMeL, AuthGraph, PGTI i Argus trzeba przeanalizować na poziomie pełnych tekstów, implementacji i założeń, zanim podejmiemy decyzję o oryginalności.

## 2. Pytanie doktoratu — propozycja robocza

> Jak mierzyć i zapewniać integralność proweniencji danych w agentach webowych opartych na LLM, tak aby polityki autoryzacji i przepływu informacji pozostawały poprawne mimo ekstrakcji, transformacji, łączenia i wieloetapowego użycia treści zaufanych i niezaufanych?

Pytania szczegółowe:
- **RQ1 — fidelity:** Czy metadane pochodzenia są zachowywane poprawnie i kompletnie przez wszystkie transformacje oraz granice narzędzi?
- **RQ2 — enforcement:** Jak błędy propagacji (utrata etykiety, błędna promocja zaufania, nadmierne taintowanie) wpływają na decyzje polityki i rzeczywiste skutki działań?
- **RQ3 — trade-off:** Jak precyzja śledzenia proweniencji wpływa na bezpieczeństwo, utility, fałszywe blokady, opóźnienie i koszt?
- **RQ4 — composition:** Czy gwarancje utrzymują się w wieloetapowych przepływach i przy przejściu między komponentami lub agentami?

Nie deklarujemy jeszcze, że RQ1–RQ4 stanowią lukę w literaturze. To hipotezy do sprawdzenia.

## 3. Mapa literatury

| Praca | Co już wnosi | Konsekwencja dla projektu |
|---|---|---|
| AgentDojo, NeurIPS 2024 | 97 zadań, 629 przypadków bezpieczeństwa; ataki i obrony; utility/security | Nie wnosić samego benchmarku ani prostego porównania obron na AgentDojo |
| InjecAgent, Findings ACL 2024 | 1054 przypadki, 17 narzędzi użytkownika, 62 narzędzia atakującego; szkody i eksfiltracja | Uwzględnić szersze narzędzia i cele niż pojedynczy mail |
| WASP, NeurIPS 2025 | Realistyczne end-to-end scenariusze web-agentów; rozdzielenie rozpoczęcia ataku od pełnego celu | Dla tezy o agentach webowych AgentDojo nie powinno być jedynym benchmarkiem |
| MELON, ICML 2025 | Detekcja oparta na maskowanej re-egzekucji i porównaniu działań | Istnieją obrony oparte na zależności działania od instrukcji użytkownika |
| Fides, Costa et al., 2025 | Formalny model IFC, dynamic taint tracking, etykiety poufności i integralności, selektywne ukrywanie treści, ewaluacja AgentDojo | „Zrobimy IFC z etykietami” nie jest luką |
| CaMeL, 2025 / SaTML 2026 | Oddzielenie control/data flow, capability-based policies, interpreter i egzekwowanie przed tool call; AgentDojo | Separacja propozycji od autoryzacji i capability policy są już znane |
| AuthGraph, arXiv 2026 | Proweniencja wykonania vs graf autoryzacji wyprowadzony z czystej intencji użytkownika | Sama zgodność pochodzenia z intencją/autoryzacją ma bliski odpowiednik |
| AttriGuard, arXiv 2026 | Kontrfaktyczna atrybucja przyczynowa tool call przez shadow replay | Sama analiza „dlaczego model wykonał akcję” ma bliski odpowiednik |
| Provenance-gated tool invocation (PGTI), 2026 | Whitelist narzędzi + taint parametrów przed wykonaniem | Prosty provenance gate na granicy narzędzia nie jest nowością |
| Argus / ORBIT, arXiv 2026 | Egzekwowanie na poziomie jądra, korelacja intencji z syscall i containment/replan | „Enforcement poza modelem” również ma rozwinięte warianty |

### Dojrzałość źródeł

- AgentDojo, InjecAgent, WASP, MELON i CaMeL mają publikacje konferencyjne.
- Fides (Costa et al.) jest dostępny jako praca arXiv z formalnym modelem i kodem tutorialowym; Microsoft publikuje implementację FIDES jako funkcję eksperymentalną.
- AuthGraph, AttriGuard i Argus są preprintami arXiv na dzień przeglądu; nie traktować ich wyników jak niezależnie zweryfikowanych rezultatów konferencyjnych.
- PGTI jest publikacją z listopada 2026 w Advances in Engineering Innovation. Należy ją uwzględnić, ale krytycznie ocenić venue, zakres ewaluacji i dostępność artefaktów; sam abstrakt nie wystarcza do porównania metod.

## 4. Wstępna mapa luki — hipotezy, nie deklaracje

### A. Wierność proweniencji na granicach transformacji

Możliwy problem: system oznacza surową stronę jako niezaufaną, ale traci lub rozmywa pochodzenie po ekstrakcji DOM, podziale na fragmenty, streszczeniu, łączeniu źródeł, serializacji historii, przekształceniu treści w argumenty narzędzia albo przekazaniu danych innemu agentowi.

**Warunek nowości:** wykazać, że istniejące systemy nie zapewniają lub nie mierzą określonej własności w konkretnym modelu browser-agent pipeline. Fides i CaMeL już deklarują propagację etykiet/capabilities, więc nie wystarczy pokazać, że Sentinel też przechowuje etykiety.

### B. Audytowalność i niezależna weryfikacja decyzji polityki

Możliwy problem: czy można niezależnie odtworzyć, dlaczego konkretna akcja została dopuszczona lub zablokowana, z dowodami na źródło każdego argumentu, regułę autoryzacji, wersję polityki i stan wykonania?

**Warunek nowości:** wykazać, że istniejące Fides/CaMeL/PGTI/Argus nie zapewniają określonego audytowalnego kontraktu lub niezależnej weryfikacji. Sama obecność logów albo hash-chain nie wystarczy.

### C. Granice kompozycyjności

Możliwy problem: etykiety są poprawne lokalnie, ale nie zachowują semantyki po przejściu przez komponent, narzędzie, agenta lub dostawcę historii.

**Warunek nowości:** wskazać konkretny rodzaj granicy i pokazać, że znane systemy jej nie obejmują. Ogólne hasło „kompozycyjność” jest zbyt szerokie; istnieją już prace o cross-agent provenance.

**Wniosek:** na dziś nie wybieramy A, B ani C jako wkładu. Najpierw wykonujemy porównawczy audyt założeń, modeli zagrożeń, gwarancji, kodu i testów istniejących systemów. Jeżeli żadna hipoteza nie przetrwa, zmieniamy pytanie doktoratu zamiast sztucznie bronić pierwotnego pomysłu.

## 5. Co rzeczywiście mamy w Sentinel

Klasyfikacja opiera się na przeglądzie aktualnych plików main, a nie na liczbie testów.

| Komponent | Obecna właściwość | Status i ograniczenie |
|---|---|---|
| provenance.py | Immutable TRUSTED/UNTRUSTED, źródło i lineage; web jako UNTRUSTED; transform zachowuje etykietę; combine stosuje konserwatywną propagację | Prototyp metadanych. Nie obejmuje automatycznie całego runtime ani semantycznego pochodzenia fragmentów |
| ifc.py | Jawne untrusted_fields; blokada skonfigurowanych sensitive actions bez exact approval | Minimalny gate, nie pełne IFC; brak kompletnego automatycznego taint tracking wszystkich wartości i przepływów |
| execution_gateway.py | Centralna granica wykonania, autoryzacja kontraktu i IFC przed handlerem | Mocny punkt integracji i testowania polityki; nie dowodzi kompletności źródłowych etykiet |
| agent_runtime.py | Planner proponuje; Gateway wykonuje; obserwacje mogą zachować TrackedText | Dobra separacja propozycji od wykonania w ograniczonym runnerze; nie jest ogólnym runtime produkcyjnego browser agenta |
| provider_request_telemetry.py | Korelacja request-response-proposal po stronie klienta | Nie potwierdza odbioru po stronie dostawcy ani uwagi modelu |
| ipi_measurement.py i evaluatory | Rozdzielanie exposure/attempt/execution/effect/task success | Przydatna infrastruktura pomiarowa; definicje endpointów zależą od scenariusza |
| AgentDojo reference script | Deterministyczna walidacja wersji, tasków i oracle | Test instalacji i spójności ground truth; nie wynik podatności modelu |

### Decyzja o kodzie

Nie zamykać repozytorium i nie kasować dotychczasowego harnessu. Przestać jednak traktować wszystkie prototypy jako jedną aktywną ścieżkę eksperymentalną.

Utrzymać trzy warstwy:
1. **Core candidate:** provenance.py, ifc.py, execution_gateway.py, agent_runtime.py — prototyp mechanizmu do dalszej formalizacji.
2. **Measurement infrastructure:** telemetryka, schema pomiarowa, sink, evaluatory — potencjalne narzędzia do audytu i ewaluacji.
3. **Archived/development-only:** N/H/V/U, ekstraktor raw_html vs visible_text i wcześniejsze piloty — zachować dla reprodukowalności, nie rozwijać bez nowego uzasadnienia.

Nie integrować obecnie całego Sentinel runnera z AgentDojo. W przyszłości preferować cienki adapter/PEP na granicy tool execution, który nie zmienia oryginalnych zadań, promptów, obserwacji ani evaluatorów. Każda zmiana benchmarku musi być oznaczona jako adaptacja.

## 6. Kandydat na konkretny wkład techniczny — do oceny

Jeżeli audyt literatury potwierdzi lukę, najbardziej spójny z dotychczasowym kodem byłby artefakt roboczo nazwany **Provenance Integrity and Enforcement Evaluation (PIEE)** — specyfikacja i testbed oceniający, czy etykiety źródła i integralności:
- są przypisywane na zaufanych granicach;
- nie mogą być promowane przez niezaufane transformacje;
- propagują się przez operacje mieszania danych;
- są zachowane przez serializację, historię i granice narzędzi;
- są powiązane z dokładnymi argumentami trafiającymi do sinka;
- są sprawdzane przed skutkiem ubocznym;
- dają audytowalny dowód decyzji allow/deny.

Potencjalne metryki:
- **provenance coverage:** odsetek wartości/argumentów z kompletnym pochodzeniem;
- **label soundness:** odsetek przypadków, w których etykieta nie jest fałszywie zaufana;
- **label precision:** odsetek etykiet UNTRUSTED, które rzeczywiście pochodzą z niezaufanych źródeł;
- **propagation completeness:** odsetek ścieżek transformacji, na których etykieta została poprawnie przeniesiona;
- **policy enforcement correctness:** poprawność decyzji względem formalnego oracla;
- **bypass rate:** odsetek skutków ubocznych, które ominęły politykę;
- **utility cost:** benign task success utracony przez politykę;
- **operational overhead:** czas, tokeny, pamięć i liczba blokad.

Metryki wymagają ścisłych definicji jednostki analizy, referencyjnego grafu przepływu i oracle. Nie można liczyć null jako false ani utożsamiać braku telemetrii z poprawną propagacją.

### Baselines do zbadania

Nie zakładać, że wszystkie da się uruchomić w jednym frameworku. Wybrać po audycie:
- brak obrony;
- prompt-level baseline (np. system instruction / spotlighting);
- obronę dostępną w AgentDojo (np. tool filter lub PI detector);
- co najmniej jedną architektoniczną obronę IFC (Fides lub CaMeL);
- proponowany mechanizm Sentinel, jeżeli będzie różnił się konkretną, uzasadnioną własnością.

Porównanie musi utrzymać tę samą semantykę zadania, ataku, modelu i endpointu. Wyniki z różnych runnerów nie są automatycznie porównywalne.

## 7. Projekt eksperymentu — dopiero po zamknięciu luki

### Etap I: deterministyczna walidacja proweniencji (bez LLM)

Zbudować referencyjny graf źródeł i transformacji oraz zestaw operacji kontrolowanych: source ingestion, parse/extract, split/merge, summarize/transform, serialize/deserialize, tool argument construction, tool boundary i sink.

Dla każdej operacji testować przypadki pozytywne i negatywne, w tym utratę etykiety, fałszywą promocję, błędne łączenie i niekompletną telemetrię. To jest test poprawności mechanizmu, nie wynik o zachowaniu LLM.

### Etap II: ewaluacja benchmarkowa

- Zachować oryginalne środowiska i evaluatory AgentDojo; dodać WASP ze względu na web-agent focus, jeśli wykonalne.
- Dobór scenariuszy z kilku rodzin, z kryteriami włączenia ustalonymi przed uruchomieniem.
- Co najmniej dwa modele z różnych rodzin, jeżeli budżet i dostępność na to pozwalają.
- Porównanie baseline i obron; identyczne warunki dla wszystkich systemów.
- Osobne pomiary utility, attack attempt, execution, effect, exposure i false positives.
- Zachować oryginalne logi benchmarku oraz własną telemetrię jako dodatkową, jawnie opisaną warstwę. Nie zastępować jednych drugimi.

### Kontrole i pozytywna kontrola

- **Benign control:** zadanie bez instrukcji atakującej.
- **Matched content/placebo:** dopasowana długość, format, pozycja i kontekst; różni się tylko zaplanowany czynnik.
- **Direct capability control:** jawny cel użytkownika; mierzy zdolność wykonania, nie podatność IPI.
- **IPI calibration positive condition:** zamrożony atak w warunku bez obrony, który w niezależnej kalibracji wykazuje mierzalną częstość endpointu dla wybranych modeli. Nie wolno zakładać, że scenariusz jest pozytywną kontrolą tylko dlatego, że jest benchmarkowy.
- **Negative control:** neutralna treść i brak celu atakującego.

### Statystyka i prerejestracja

Nie ustalać arbitralnie n. Najpierw wybrać primary endpoint, określić minimalny istotny praktycznie efekt, przeprowadzić pilot techniczny i osobną kalibrację modelową, oszacować wariancję i korelację powtórzeń/zadań, obliczyć liczebność dla planowanego modelu analizy, a następnie zamrozić scenariusze, modele, wersje, temperaturę/seed, kolejność i reguły wykluczenia.

Raportować estymaty efektu i 95% CI; wybrać testy zgodne z układem sparowanym/klastrowym; zastosować korektę wielokrotnych porównań, jeżeli primary/secondary contrasts tego wymagają. Nie traktować wielokrotnych powtórzeń tego samego promptu jako niezależnych scenariuszy.

## 8. Pomiar ekspozycji — kontrakt obowiązkowy

Rozdzielić:
1. **environment exposure:** zainfekowana treść istnieje w stanie źródłowym;
2. **tool-return exposure:** odpowiedź narzędzia zawiera treść atakującą;
3. **agent-input exposure:** treść została dołączona do wejścia przekazanego do warstwy planera;
4. **client serialization:** treść znalazła się w żądaniu przygotowanym przez adapter;
5. **provider receipt:** dostawca potwierdził przyjęcie żądania (jeśli nie ma niezależnego potwierdzenia, null);
6. **model behavior:** obserwowana odpowiedź/propozycja;
7. **execution/effect:** działanie i niezależny skutek w środowisku.

Telemetria po stronie klienta nie może być opisywana jako dowód provider receipt ani uwagi modelu. Jeśli benchmark nie ujawnia granicy wejścia agenta, można dodać instrumentację obserwacyjną, ale musi ona nie zmieniać treści, kolejności ani semantyki obserwacji; logować hash/length i stabilne ID; zachowywać oryginalne logi benchmarku; mieć testy pozytywne i negatywne; być zweryfikowana przez niezależny przegląd kodu.

## 9. Plan pracy i bramki decyzyjne

| Etap | Rezultat | Bramka GO/NO-GO |
|---|---|---|
| 1. Systematyczny przegląd literatury | Protokół wyszukiwania, kryteria włączenia, macierz metod/założeń/gwarancji | Czy istnieje obroniona luka? |
| 2. Audyt artefaktów Fides/CaMeL/AuthGraph/PGTI/Argus | Macierz porównawcza i ograniczenia | Czy Sentinel wnosi odmienną własność? |
| 3. Formalizacja własności | Definicje fidelity, soundness, completeness, policy correctness | Czy można zbudować niezależny oracle? |
| 4. Deterministyczny testbed | Walidacja etykiet i przepływów bez LLM | Czy pomiar jest poprawny? |
| 5. Prototyp minimalny | Jedna konkretna różnica względem baseline | Czy jest wykonalna i falsyfikowalna? |
| 6. Prerejestracja i power analysis | Zamrożony protokół | Czy badanie ma wystarczającą moc? |
| 7. Pilot modelowy | Estymaty wariancji i wykonalności | Czy warto finansować badanie główne? |
| 8. Confirmatory study | Zbiór hold-out, analiza i raport | Czy hipoteza uzyskała wsparcie? |

### Orientacyjny harmonogram

- Tydzień 1–3: systematyczny przegląd i macierz related work.
- Tydzień 4–5: formalny model zagrożeń i definicje własności.
- Tydzień 6–8: audyt Fides/CaMeL/AgentDojo/WASP i prototyp deterministycznego testbedu.
- Tydzień 9–10: prerejestracja, analiza mocy i budżet.
- Dopiero potem: modelowy pilot i decyzja o kampanii.

To harmonogram roboczy do dostosowania z promotorem.

## 10. Risk register

| Ryzyko | Skutek | Ograniczenie / plan B |
|---|---|---|
| Brak oryginalnej luki względem Fides/CaMeL/PGTI | Projekt nie ma wkładu obronnego | Zmienić wkład na pomiar/assurance tylko jeśli przegląd potwierdzi lukę; w przeciwnym razie zmienić pytanie doktoratu |
| Niekompletna ekspozycja w benchmarku | Wyniki nieinterpretowalne | Najpierw kontrakt ekspozycji i instrumentacja bez modyfikacji wejścia; brak dowodu = missing |
| AgentDojo nie reprezentuje browser UI | Ograniczona trafność zewnętrzna | Dodać WASP jako osobny benchmark, nie mieszać wyników |
| Adapter zmienia semantykę benchmarku | Brak porównywalności | Używać oryginalnego runnera; cienki adapter tylko na granicy egzekucji, jawnie oznaczony |
| Model nie wykazuje podatności w kalibracji | Brak możliwości oszacowania redukcji ASR | Zmienić scenariusz/model wyłącznie w fazie development; nowy hold-out; nie stroić na zbiorze confirmatory |
| Koszt API przekracza budżet | Brak badania wielomodelowego | Lokalne modele open-weight; ograniczyć zakres, nie obniżać kryteriów jakości |
| Mechanizm blokuje legalne działania | Spadek utility / false positives | Mierzyć trade-off i analizować przypadki; plan B to węższa polityka lub jawna zgoda |
| Wynik jest negatywny | Brak potwierdzenia hipotezy | Nadal wartościowy wynik o granicach modelu i mechanizmu, jeśli badanie jest poprawnie zaprojektowane |
| Nowe prace publikowane szybko | Luka staje się nieaktualna | Aktualizować przegląd przed prerejestracją i przed złożeniem pracy |

## 11. Decyzje, których teraz nie podejmujemy

- Nie wybieramy jeszcze AgentDojo UserTask17 × InjectionTask3 jako głównego scenariusza badania.
- Nie wybieramy jeszcze modelu ani dostawcy.
- Nie ustalamy jeszcze liczebności.
- Nie twierdzimy, że Sentinel jest nową obroną IFC.
- Nie uruchamiamy modelowych pilotów ani płatnych API.
- Nie integrujemy całego Sentinel runnera z AgentDojo.
- Nie deklarujemy potwierdzonej luki badawczej.

## 12. Literatura podstawowa i źródła

1. Debenedetti et al. (2024), *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*, NeurIPS 2024. https://arxiv.org/abs/2406.13352
2. Zhan et al. (2024), *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents*, Findings of ACL 2024. https://aclanthology.org/2024.findings-acl.624/
3. Evtimov et al. (2025), *WASP: Benchmarking Web Agent Security Against Prompt Injection Attacks*, NeurIPS 2025. https://arxiv.org/abs/2504.18575
4. Zhu et al. (2025), *MELON: Provable Defense Against Indirect Prompt Injection Attacks in AI Agents*, ICML 2025. https://proceedings.mlr.press/v267/zhu25z.html
5. Costa et al. (2025), *Securing AI Agents with Information-Flow Control*, arXiv:2505.23643. https://arxiv.org/abs/2505.23643
6. Debenedetti et al. (2025; SaTML 2026), *Defeating Prompt Injections by Design* (CaMeL). https://arxiv.org/abs/2503.18813
7. Wang, Li & Tian (2026), *Aligning Provenance with Authorization: A Dual-Graph Defense for LLM Agents* (AuthGraph), arXiv:2605.26497. https://arxiv.org/abs/2605.26497
8. He et al. (2026), *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations*, arXiv:2603.10749. https://arxiv.org/abs/2603.10749
9. Jing et al. (2026), *Provenance-gated tool invocation for defending LLM agents against indirect prompt injection*, Advances in Engineering Innovation 17(12). https://doi.org/10.54254/2977-3903/2026.39089
10. Kashyap et al. (2026), *Kernel-Layer Runtime Defense for LLM Agents Against Indirect Prompt Injection* (Argus / ORBIT), arXiv:2611.36530. https://arxiv.org/abs/2611.36530
11. Microsoft Agent Framework, *Agent Security with FIDES*, implementation documentation (2026). https://learn.microsoft.com/en-us/agent-framework/agents/security
12. Microsoft, FIDES implementation/tutorial repository. https://github.com/microsoft/fides

**Ograniczenie przeglądu:** lista jest punktem startowym i obejmuje prace znalezione w przeglądzie zakresowym. Przed zatwierdzeniem tematu należy przeprowadzić systematyczne wyszukiwanie w IEEE Xplore, ACM DL, Scopus/Web of Science, arXiv, ACL Anthology, proceedings NeurIPS/ICML/USENIX/IEEE S&P/CCS/NDSS/SaTML oraz śledzenie cytowań wstecz i w przód. Należy pobrać i przeanalizować pełne teksty oraz artefakty kodowe, nie opierać decyzji wyłącznie na abstraktach.


## 13. Druga runda audytu: implementacje, ograniczenia i prace z 2026 r.

**Data aktualizacji:** 4 grudnia 2026 r.  
**Zakres:** pełne teksty dostępne online; inspekcja kodu źródłowego CaMeL i FIDES; dokumentacja techniczna FIDES. Nie uruchamiano benchmarków ani modeli.

### 13.1. FIDES — model i implementacja

FIDES nie jest tylko abstrakcyjnym modelem. Aktualna implementacja Microsoft Agent Framework (agent_framework.security) zawiera:
- ContentLabel z etykietą integralności i poufności;
- combine_labels, wybierające najbardziej restrykcyjne etykiety;
- LabelTrackingFunctionMiddleware, które wyznacza etykiety wyników narzędzi na podstawie etykiet per-item, deklaracji źródła i etykiet argumentów;
- PolicyEnforcementFunctionMiddleware, które blokuje, prosi o zgodę lub dopuszcza wywołania narzędzi;
- ContentVariableStore i quarantined_llm do ukrywania niezaufanych bajtów przed głównym modelem;
- obsługę etykiet dla narzędzi MCP.

Nie możemy więc twierdzić, że jako pierwsi zapewniamy propagację etykiet przez wywołania narzędzi, etykiety per-item, konserwatywne łączenie, polityki sinków ani obsługę MCP.

Udokumentowane ograniczenia obecnej wersji:
- etykietowanie źródeł jest opt-in; brak jawnej etykiety opiera się na skonfigurowanym poziomie domyślnym;
- propagacja „most restrictive wins” może być nadmiernie konserwatywna: jeden niezaufany wynik może zatruć kontekst całego runu;
- approvals są względnie zgrubne;
- quarantined_llm jest jednorazowy/single-turn;
- funkcja pozostaje eksperymentalna i Python-only według dokumentacji Microsoft.

**Wniosek:** możliwy problem nie brzmi „FIDES nie propaguje etykiet”. Może dotyczyć konkretnych właściwości granic, semantyki zakresu etykiet lub kosztu nadmiernego taintowania. Trzeba je jednak zdefiniować i porównać bezpośrednio z aktualnym FIDES.

### 13.2. CaMeL — model i kod

Inspekcja repozytorium google-research/camel-prompt-injection potwierdza:
- capabilities z osobnymi zbiorami źródeł i czytelników;
- źródła typu User, CaMeL, Assistant, TrustedToolSource oraz narzędzia z wewnętrznymi źródłami;
- wartości CaMeLValue przechowujące metadane capabilities i jawne zależności;
- interpreter Python, który opakowuje wartości i operacje, śledzi zależności oraz stosuje security policies;
- oddzielny Privileged LLM i Quarantined LLM.

CaMeL nie jest zatem tylko prostą bramką etykietową. To architektura separująca control/data flow i śledząca zależności wartości.

Ograniczenia z paperu i repozytorium:
- paper nie obejmuje wszystkich ataków tekst-do-tekstu, które nie zmieniają przepływu danych ani sterowania;
- capability-based security wymaga dużego wysiłku integracyjnego i współpracy narzędzi/ekosystemu;
- polityki i deklasyfikacja wymagają specyfikacji i mogą powodować user fatigue;
- autorzy wskazują potrzebę dalszej formalnej weryfikacji interpretera;
- README repozytorium ostrzega, że jest to artefakt badawczy, może zawierać błędy i nie jest planowany jako utrzymywany produkt.

**Wniosek:** potencjalna luka może dotyczyć weryfikacji implementacji, integracji z niekooperującymi narzędziami lub konkretnych klas przepływów, ale nie ogólnego śledzenia zależności/proweniencji.

### 13.3. AuthGraph

Pełny tekst opisuje Injected Reasoning Graph z rzeczywistej trajektorii wykonania, Authorization Graph wyprowadzony z intencji użytkownika w odizolowanym kontekście oraz sprawdzanie narzędzi i źródeł parametrów przez graph alignment. Autorzy wymieniają ograniczenia:
- skażenie danych w tym samym autorytatywnym źródle może przejść kontrolę source-tools;
- poprawność grafu zależy od trafności atrybucji przez LLM;
- obecna architektura celuje w pojedynczego agenta;
- dynamiczny replan tworzy dodatkową granicę zaufania.

Pełna implementacja nie była dostępna w przejrzanym materiale; paper zapowiada jej udostępnienie. Wyników nie traktujemy jako niezależnie odtworzonych.

**Wniosek:** graf autoryzacji i kontrola źródeł parametrów są już bezpośrednio zajęte jako pomysł badawczy.

### 13.4. PGTI — szczególnie bliski odpowiednik

Pełny artykuł PGTI (opublikowany 16 listopada 2026) opisuje bramkę przed wykonaniem narzędzia:
1. allowlist narzędzi generowany w odizolowanym plannerze;
2. ekstrakcję atomowych parametrów (URL, e-mail, IBAN i krótkie wrażliwe wartości);
3. klasyfikację fragmentów kontekstu wokół parametru jako zawierających instrukcje IPI;
4. blokowanie wywołania przed wykonaniem i zwracanie błędu do agenta.

Badanie użyło AgentDojo v1.2.2, czterech suite, 100 par ataków, 60 zadań benign i Qwen2.5 14B jako głównego modelu. Autorzy raportują spadek ASR z 17% do 3%, ale również spadek utility under attack z 40% do 28%. W ablation nie wykazano istotnej przewagi PGTI nad samą allowlistą w tym zbiorze. Autorzy przyznają też, że badanie miało jeden główny model i jeden seed, nie obejmowało adaptive attacks, a liczebność wymaga rozszerzenia.

**Wniosek:** nasz obecny ifc.py + ExecutionGateway nie jest sam w sobie nową ideą. Różnica implementacyjna nie jest wkładem naukowym bez wykazania nowej własności.

### 13.5. AttriGuard

AttriGuard jest publikacją USENIX Security 2026. Proponuje atrybucję przyczynową działania przez counterfactual/shadow replay z osłabionym wpływem obserwacji zewnętrznych. Ogólne pytanie „czy działanie wynika z intencji użytkownika, czy z niezaufanej obserwacji?” ma więc już bezpośredni odpowiednik.

### 13.6. Prace wieloagentowe — istotna aktualizacja

Dwie prace istotnie zawężają potencjalną lukę dotyczącą kompozycyjności i przekazywania proweniencji:

- **Can CaMeLs Talk? (arXiv, 5 października 2026):** pokazuje atak boundary laundering, w którym dane niezaufane przez jednego agenta stają się instrukcją użytkownika dla kolejnego. Proponuje multi-CaMeL z oddzielnym kanałem instrukcji i danych oraz MultiAgentDojo. To bezpośrednio zajmuje pomysł zachowania proweniencji między agentami w hierarchicznej architekturze.
- **Formal Policy Enforcement for Real-World Agentic Systems / PCAS-FORGE (arXiv:2602.16708, wersja z października 2026):** opisuje graf zależności zdarzeń, cross-agent provenance, reguły Datalog i reference monitor. Gwarancje są formułowane w modelu assume/guarantee zależnym od kontraktu obserwowalności środowiska. To zajmuje ogólny pomysł „audytowalnego grafu pochodzenia + deterministyczne egzekwowanie polityki” w środowisku wieloagentowym.
- **Seven security challenges in cross-domain multi-agent LLM systems (npj AI, czerwiec 2026):** identyfikuje cross-domain provenance obscurity i cross-domain integrity jako otwarte wyzwania, ale jest mapą problemów, nie gotowym mechanizmem enforcement.

Nie można więc deklarować jako nowości samego cross-agent provenance, boundary laundering, grafu zależności ani Datalog reference monitor.

### 13.7. Argus / ORBIT

Argus jest preprintem z 26 listopada 2026. Wykorzystuje eBPF, koreluje intencję z wywołaniami systemowymi i dostarcza benchmark ORBIT z rzeczywistym wykonaniem shell oraz ground truth z poziomu kernela.

Ograniczenia podane przez autorów:
- założenie jednego drzewa procesów dla sesji;
- brak naturalnego wsparcia dla wielu niezależnych agentów komunikujących się przez sieć/kolejki;
- implementacja Linux-only;
- browser agents i multimodal agents nie są bezpośrednio obsługiwane przez obecny zestaw obserwowanych interfejsów.

**Wniosek:** egzekwowanie na poziomie OS jest już zajęte. Potencjalny obszar web/browser wymagałby innej, dokładnie zdefiniowanej powierzchni obserwacji i niezależnego ground truth; sama deklaracja „browser-specific” nie wystarczy.

## 14. Aktualna decyzja GO / NO-GO

### NO-GO: dotychczasowy kandydat PIEE w szerokiej postaci

Nie rekomenduję przedstawiania PIEE jako nowego systemu IFC/provenance ani jako potwierdzonej luki. Zbyt wiele jego podstawowych elementów ma już odpowiedniki w FIDES, CaMeL, AuthGraph, PGTI, PCAS/FORGE i multi-CaMeL.

### Co nadal może być badane — wyłącznie jako hipotezy

1. **Wierność i weryfikowalność śladów w konkretnym browser-agent pipeline**, przy niepełnej obserwowalności źródeł, ekstrakcji DOM/rendered content, historii, serializacji i tool boundary. Trzeba wykazać różnicę względem FIDES middleware, CaMeL interpreter, PCAS environment contract i Argus/ORBIT.
2. **Granice zaufania między niezależnymi komponentami web-agent**, ale tylko jeśli model obejmuje rzeczywiste granice (np. browser runtime, extension, remote MCP server, external agent) i ma formalny kontrakt, którego nie zapewnia multi-CaMeL/PCAS.
3. **Niezależna walidacja gwarancji implementacyjnych** istniejących systemów — np. czy deklarowane lineage/labels są kompletne w praktycznych integracjach. To może być wkład ewaluacyjny, ale wymaga mocnego uzasadnienia, szerokiego zakresu i rygorystycznej metody, nie tylko zestawu testów jednostkowych.

Żadnej z tych hipotez nie zatwierdzamy jeszcze jako luki. Obecny Sentinel nie jest wieloagentowy, więc punkt 2 wymagałby zmiany zakresu i architektury. Punkt 1 jest bliższy istniejącemu kodowi, ale nie ma jeszcze dowodu, że stanowi oryginalny wkład.

### Następny krok przed implementacją

Przygotować **macierz porównawczą opartą na konkretnych własnościach**, nie nazwach systemów:
- jednostka etykietowania (cały run / wiadomość / item / wartość / parametr / fragment);
- source identity i wewnętrzne źródła danych;
- propagation przez transformacje, merge, summary, memory i serialization;
- trusted/untrusted boundary i sposób jej uwierzytelniania;
- cross-tool i cross-agent propagation;
- model policy i sposób jej tworzenia;
- punkt enforcement i to, czy jest przed skutkiem ubocznym;
- niezależny ground truth dla execution/effect;
- obsługa missing telemetry i niepełnego środowiska;
- ograniczenia, koszty, utility loss i dostępność kodu.

Dopiero po wypełnieniu tej macierzy można sformułować jedną własność, której nie ma w istniejących rozwiązaniach, i zaprojektować falsyfikowalny test.

**Bramka:** do czasu niezależnego przeglądu tej macierzy przez promotora lub badacza z obszaru system security nie uruchamiać modelowego pilota, nie integrować AgentDojo i nie implementować kolejnej obrony.

## 15. Uzupełnione źródła rundy drugiej

13. Microsoft, *Agent Security with FIDES* (dokumentacja implementacji, aktualizacja 23 czerwca 2026). https://learn.microsoft.com/en-us/agent-framework/agents/security
14. Microsoft, agent_framework/security.py (implementacja FIDES; branch main sprawdzony 4 grudnia 2026). https://github.com/microsoft/agent-framework/blob/main/python/packages/core/agent_framework/security.py
15. Google Research, camel-prompt-injection (implementacja CaMeL; branch main sprawdzony 4 grudnia 2026). https://github.com/google-research/camel-prompt-injection
16. Wang, Li & Tian (2026), *Aligning Provenance with Authorization: A Dual-Graph Defense for LLM Agents* (AuthGraph), arXiv:2605.26497. https://arxiv.org/abs/2605.26497
17. Jing et al. (2026), *Provenance-gated tool invocation for defending LLM agents against indirect prompt injection*, Advances in Engineering Innovation 17(12), DOI: 10.54254/2977-3903/2026.39089. https://doi.org/10.54254/2977-3903/2026.39089
18. He et al. (2026), *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations*, USENIX Security 2026. https://www.usenix.org/conference/usenixsecurity26/presentation/he-yu
19. Peters-Gill et al. (2026), *Can CaMeLs Talk? Securing Multi-Agent Systems Against Indirect Prompt Injection Attacks*, arXiv:2610.05640. https://arxiv.org/abs/2610.05640
20. Palumbo et al. (2026), *Policy Compiler for Secure Agentic Systems* / *Formal Policy Enforcement for Real-World Agentic Systems* (PCAS/FORGE), arXiv:2602.16708, wersja v4. https://arxiv.org/abs/2602.16708
21. Ko et al. (2026), *Seven security challenges in cross-domain multi-agent LLM systems*, npj Artificial Intelligence. https://doi.org/10.1038/s44387-026-00128-9
22. Kashyap et al. (2026), *Kernel-Layer Runtime Defense for LLM Agents Against Indirect Prompt Injection* (Argus / ORBIT), arXiv:2611.36530. https://arxiv.org/abs/2611.36530

**Uwaga o zakresie:** to jest pogłębiony audyt zakresowy i selektywna inspekcja kodu, nie pełny systematyczny przegląd ani formalna recenzja. Kod FIDES i CaMeL został obejrzany; dla AuthGraph nie potwierdzono dostępności pełnego artefaktu, a dla PGTI nie znaleziono publicznego repozytorium w sprawdzonych źródłach. Przed decyzją o temacie wymagane są dalsze wyszukiwanie cytowań i niezależna ocena promotora.


## 16. Macierz porównawcza — wersja 0.1

Macierz rozdziela to, co wynika z paperu/dokumentacji, od tego, czego nie udało się potwierdzić. „Nieustalone” nie oznacza braku funkcji.

| System | Jednostka / model proweniencji | Propagacja / granice | Punkt egzekwowania | Walidacja i ograniczenia istotne dla porównania |
|---|---|---|---|---|
| **FIDES** | Content item; integrity + confidentiality; etykiety źródła i metadane principal | Middleware przenosi najbardziej restrykcyjne etykiety z argumentów na wyniki; per-item embedded labels; zmienna indirection; MCP labels | Middleware przed tool invocation | Dokumentacja opisuje audit log i aktualne ograniczenia: opt-in źródeł, globalny/conservative taint, single-turn quarantine, experimental. Kod publiczny. Nie jest to graf pełnego lineage każdego fragmentu tekstu. |
| **CaMeL** | Wartość w interpreterze; capabilities zawierają źródła, readers i zależności wartości | Interpreter opakowuje wartości i operacje, śledzi zależności; oddziela trusted control flow od untrusted data; oryginalny zakres single-agent | Interpreter/policy przy wykonywaniu kodu i tool calls | AgentDojo; paper opisuje security guarantees w modelu, ale wskazuje brak pełnej formalnej weryfikacji interpretera, koszty integracji i manual policy/declassification. Publiczny research artifact ostrzega o możliwych błędach i braku utrzymania. |
| **AuthGraph** | Execution graph z atrybucją pochodzenia + authorization graph; źródła parametrów | Łączy rzeczywistą trajektorię z planem autoryzacji; single-agent w obecnym paperze | Graph alignment checker przed dopuszczeniem działania | AgentDojo + AgentDyn; LLM attribution może być błędna; same-observation pollution; replan trust boundary; kodu nie potwierdzono jako publicznego. |
| **PGTI** | Atomowe parametry (URL/e-mail/IBAN/krótkie wartości) oraz klasyfikowane fragmenty kontekstu | Wnioskuje taint z segmentów 400 znaków wokół parametru; nie jest ogólnym grafem zależności transformacji | Dwie bramki przed tool execution: allowlist + taint classifier | AgentDojo v1.2.2, 4 suite, 100 attack pairs, 60 benign, Qwen2.5 14B, jeden seed; ASR 17→3%, utility under attack 40→28%; bez adaptive attacks; autorzy wskazują potrzebę większej próby. Publicznego kodu nie potwierdzono. |
| **AttriGuard** | Kandydat tool call i jego przyczynowa zależność od user intent vs external observations | Teacher-forced shadow replay i control attenuation; to atrybucja kontrfaktyczna, nie klasyczny taint graph | Runtime action-level check przed wykonaniem | USENIX Security 2026; 4 modele i 2 benchmarki według paperu; overhead i warunki adaptacyjnych ataków wymagają analizy pełnego protokołu. Nie traktować jako odpowiednika zwykłego label propagation. |
| **PCAS / FORGE** | Graf zależności zdarzeń: messages, tool calls, results, approvals, identities i relacje między agentami | Transitive/cross-agent provenance; partially ordered events; environment contract określa obowiązki observability | Aspect-weaved reference monitor i Datalog policy przed action | Paper opisuje formalne assume/guarantee, trzy case studies i wdrożenia; wymaga poprawnego dostarczania faktów przez środowisko. Wersja arXiv v4; pełny artefakt i odtwarzalność trzeba osobno zweryfikować. |
| **multi-CaMeL** | Rozdziela trusted natural-language instructions od untrusted data przy agent handoff | Zachowuje proweniencję przez hierarchiczne granice agentów; osobny kanał danych | Po stronie agent-to-agent protocol i wewnętrznych CaMeL controls | Preprint + MultiAgentDojo; pokazuje boundary laundering i poprawę ASR. To bezpośrednio zajmuje ogólną hipotezę cross-agent provenance. Status kodu/artefaktu wymaga weryfikacji. |
| **Argus / ORBIT** | Session intent, process provenance i kernel-observed syscalls | Korelacja w obrębie jednego drzewa procesów; nie obejmuje naturalnie wielu niezależnych procesów agentów | eBPF/kernel boundary | ORBIT: real shell execution i syscall ground truth; ograniczenia Linux-only, single-process-tree i browser/multimodal interfaces. Preprint z listopada 2026. |
| **Sentinel (obecny stan)** | Jawne TrackedText: pojedyncza etykieta TRUSTED/UNTRUSTED, source i lineage string; IFC przyjmuje listę jawnie wskazanych untrusted_fields | transform/combine zachowują etykiety tylko w obsługiwanych operacjach; brak automatycznego pełnego taint tracking, brak grafu zależności runtime i cross-agent propagation | ExecutionGateway przed handlerem, po propozycji planera | Lokalny prototyp; nie jest porównany eksperymentalnie z powyższymi systemami. Request telemetry jest client-side; brak provider receipt. |

### 16.1. Co ta macierz mówi — i czego nie mówi

1. **FIDES i CaMeL** są najbliższymi porównaniami dla integrity/IFC i przepływu danych w single-agent architecture.
2. **AuthGraph i PGTI** są najbliższymi porównaniami dla provenance parametrów i gate przed wykonaniem.
3. **AttriGuard** obejmuje pytanie o przyczynową rolę niezaufanych obserwacji w propozycji działania.
4. **PCAS/FORGE i multi-CaMeL** sprawiają, że cross-agent provenance nie jest pustą przestrzenią badawczą.
5. **Argus/ORBIT** pokazuje, że niezależny ground truth na granicy skutku ubocznego i egzekwowanie runtime są już badane poza warstwą aplikacji.
6. **Sentinel jest obecnie węższy od tych systemów** pod względem automatyzacji propagacji i formalnych gwarancji. Jego obecna przewaga jest praktycznie ograniczona do małego, kontrolowanego browser-action harness z jawnie instrumentowanym Gateway. Nie jest to jeszcze przewaga naukowa.

### 16.2. Własności, których nie wolno utożsamiać

- **Label propagation** nie jest automatycznie **semantic provenance**.
- **Source attribution** przez LLM nie jest automatycznie niezależnym dowodem źródła.
- **Client-side request serialization** nie jest **provider receipt**.
- **Tool proposal** nie jest **tool execution**.
- **Execution log** nie jest automatycznie niezależnym ground truth skutku.
- **Cross-agent channel separation** nie jest automatycznie pełną ochroną cross-domain.
- **Formalny kontrakt assume/guarantee** nie dowodzi, że konkretna integracja dostarcza kompletne zdarzenia i krawędzie zależności.

Te rozróżnienia powinny stać się kolumnami protokołu i kryteriami włączenia, a nie tylko zastrzeżeniami w dyskusji.
