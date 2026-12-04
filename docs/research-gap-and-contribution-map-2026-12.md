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
