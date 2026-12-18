# Porównanie DeFA i TraceElephant z kierunkiem rozprawy — audyt v0.1

**Data audytu:** 18.12.2026  
**Status:** analiza pełnych tekstów i oficjalnego artefaktu TraceElephant; nie jest to systematyczny przegląd literatury ani reprodukcja eksperymentów.

## 1. DeFA — metoda najbliższa pod względem mechanizmu

Deng i współautorzy, *DeFA: Dependency-Guided Failure Attribution for LLM Agents*, arXiv:2610.01256 (1.10.2026), definiują zadanie jako wskazanie decydującego kroku: najwcześniejszego błędnego kroku, którego poprawienie pozwoliłoby zakończyć zadanie sukcesem. Metoda ma cztery główne etapy:

1. normalizuje trajektorię i rekonstruuje relacje protokołu, np. delegację i wywołanie narzędzia;
2. model LLM odzyskuje zależności semantyczne między krokami, np. użycie wcześniej pobranej wartości;
3. model identyfikuje podejrzane zdarzenia, a następnie rekonstruuje upstream sources i downstream effects w grafie propagacji awarii;
4. LLM adjudicator porównuje kandydatów, uwzględniając możliwość poprawienia wcześniejszego kroku i wpływ tej poprawki na wynik.

Dla długich trajektorii DeFA segmentuje ślad, zachowując szczegółową treść bieżącego segmentu i streszczenia pozostałych. To ważne: DeFA nie jest prostym lokalizatorem pierwszego błędnego komunikatu, lecz metodą grafowo wspomaganej atrybucji z analizą propagacji i oceną kontrfaktyczną.

### Wyniki opublikowane przez autorów

- Who&When: 184 anotowane trajektorie awarii. DeFA raportuje exact-step accuracy 52,7%, 48,9% i 50,0% dla trzech ocenianych backbone'ów; odpowiednio wyprzedza najlepszy baseline o 7,6–9,8 punktu procentowego.
- Who&When Pro: wybrany podzbiór 300 trajektorii tekstowych z ośmiu frameworków. Exact-step accuracy DeFA wynosi 80,3%, 76,3% i 77,7% dla trzech backbone'ów.
- Ablacja: na Who&When z GLM-5.2 usunięcie grafu propagacji obniża exact-step accuracy z 52,7% do 40,8%; usunięcie samych krawędzi propagacji przy zachowaniu zbioru kandydatów obniża wynik do 40,2%.
- DeFA raportuje również wyniki dla 100 trajektorii multimodalnych i poprawę test accuracy o 6–15 punktów procentowych po użyciu diagnozy do ewolucji umiejętności Trace2Skill.

Wyniki są raportami autorów na ich danych, modelach i protokole. Nie są porównywalne bezpośrednio z wynikami naszego syntetycznego generatora.

### Co pokrywa DeFA względem rozprawy

| Element | Ocena na podstawie pełnego tekstu |
|---|---|
| Zależności między krokami | Centralny wkład |
| Upstream source i downstream propagation | Centralny wkład |
| Semantyczne użycie informacji | Centralny wkład |
| Wskazanie decydującego błędu i agenta | Centralny wkład |
| Analiza kontrfaktyczna poprawy kroku | Tak, w adjudication |
| Jawne zbiory pierwotnych korzeni źródeł dla każdego dowodu | Nie znaleziono formalnej definicji takiego modelu w przeanalizowanym tekście |
| Kryterium niezależności dowodów oparte na rozłączności korzeni | Nie znaleziono |
| Formalna diagnosability przy obserwacyjnie równoważnych przyczynach | Nie jest sformułowana jako główna własność |
| Trójwartościowy status IDENTIFIED / AMBIGUOUS / UNKNOWN z kontrolą abstencji | Nie jest głównym kontraktem wyjściowym |
| Polityka bezpiecznej rekonfiguracji zależna od statusu diagnozy | Nie jest głównym celem; diagnoza wspiera późniejszą poprawę umiejętności |

**Ważne zastrzeżenie:** DeFA jawnie używa języka provenance i źródeł w opisie odzyskiwania zależności. Nie można zatem twierdzić, że „DeFA nie uwzględnia pochodzenia informacji”. Precyzyjniejsza różnica dotyczy braku jawnego formalnego warunku rozłączności pierwotnych korzeni i braku sformalizowanego statusu epistemicznego/bezpiecznej rekonfiguracji w przeanalizowanym opisie. Pełny przegląd innych metod może tę różnicę zawęzić lub unieważnić.

## 2. TraceElephant — benchmark pełnej obserwowalności

Chen i współautorzy, *Seeing the Whole Elephant: A Benchmark for Failure Attribution in LLM-based Multi-Agent Systems*, ACL 2026, DOI 10.18653/v1/2026.acl-long.912, definiują atrybucję jako wskazanie odpowiedzialnego agenta i decydującego kroku. Autorzy zwracają uwagę, że benchmarki oparte tylko na wyjściach agentów pomijają wejścia i kontekst potrzebne do debugowania.

Publikowany zbiór obejmuje 380 wykonań, w tym 220 trajektorii zakończonych awarią i anotowanych przez ekspertów. Obejmuje Captain-Agent, Magentic-One i SWE-Agent oraz zadania z GAIA, AssistantBench i SWE-Bench. Ślad obejmuje m.in. wejścia agentów, wyjścia, wiadomości, wywołania narzędzi i metadane architektury. Autorzy udostępniają także wykonywalne środowiska do odtwarzania trajektorii i interwencji.

Wyniki autorów wskazują, że pełne ślady mogą poprawiać atrybucję do 76,5% względem wariantu z częściową obserwacją. Benchmark udostępnia procedury All-at-Once, Step-by-Step i Binary Search.

### Znaczenie dla naszej pracy

TraceElephant jest właściwym zewnętrznym benchmarkiem do sprawdzenia, czy metoda działa na naturalnych, długich śladach, a nie tylko na ręcznie skonstruowanych przypadkach. Nie jest jednak bezpośrednim benchmarkiem hipotezy o niezależności źródeł: opublikowany schemat anotacji koncentruje się na agencie i kroku, a adapter w tym repozytorium nie znajduje jawnego, atestowanego DAG pierwotnych źródeł. Nie wolno dopowiadać lineage na podstawie samych identyfikatorów agentów lub kolejności wiadomości.

Dane TraceElephant są udostępnione na Hugging Face z metadanymi licencji CC BY 4.0. Licencje zewnętrznych zadań źródłowych pozostają odrębnymi warunkami i trzeba je respektować.

## 3. Porównanie zakresów

| Wymiar | DeFA | TraceElephant | Proponowany model |
|---|---|---|---|
| Główny cel | Decydujący krok, agent, typ błędu | Benchmark atrybucji agenta i kroku | Status diagnozy oraz bezpieczna decyzja |
| Wejście | Pełna trajektoria + rekonstruowany graf semantyczny/protokołu | Pełny trace i wykonywalne środowisko | Trace + jawny provenance DAG |
| Zależności | Graf zdarzeń i propagacji | Surowe interakcje i kontekst; nie gotowy formalny DAG źródeł | Transformacje, wspólne korzenie i lineage |
| Niejednoznaczność | Adjudication wybiera decydujący krok | Gold label dla agenta/kroku | Jawne IDENTIFIED / AMBIGUOUS / UNKNOWN |
| Abstencja | Nie jest główną osią oceny | Nie jest głównym celem benchmarku | Mierzalny element metody |
| Bezpieczeństwo | Diagnoza wspiera skill evolution | Benchmark debugowania | HOLD/refetch/reassignment/rollback według statusu |
| Walidacja | Who&When, Who&When Pro | 220 failed traces | Najpierw test syntetyczny, potem zewnętrzny TraceElephant i własne RAG |

## 4. Decyzje metodologiczne

1. **Nie implementować „DeFA” przez prosty first-failure heuristic.** To byłoby nieuczciwe względem metody, która rekonstruuje zależności semantyczne, segmentuje trajektorie i używa LLM adjudicatora.
2. W kodzie można mieć jawny, deterministyczny *dependency-graph proxy* do testowania operatora grafowego, ale zawsze oznaczać go jako proxy, a nie reprodukcję DeFA.
3. Dodać adapter TraceElephant, który oddziela dane wejściowe od etykiet gold. Adapter nie tworzy syntetycznego provenance.
4. Najpierw wykonać test mechanizmu na kontrolowanych przypadkach: wspólny korzeń, rozłączne korzenie, wspólny transform, brak lineage, niezaufany korzeń, równoważne hipotezy.
5. Następnie uruchomić baseline'y TraceElephant na tym samym zbiorze i modelach, a dopiero później porównać z implementacją DeFA, jeśli uzyskamy dostęp do odtwarzalnego kodu/konfiguracji i danych.
6. Wyniki DeFA opublikowane w artykule raportować jako kontekst literaturowy, nie jako bezpośrednią linię bazową naszego eksperymentu.

## 5. Co może obalić hipotezę luki

Hipoteza zostanie osłabiona lub odrzucona, jeżeli:
- formalna analiza DeFA lub innej pracy ujawni równoważne modelowanie wspólnych pierwotnych korzeni i zależności dowodów;
- lineage-aware nie zmieni zbioru dopuszczalnych diagnoz względem pełnego grafu zależności;
- zmniejszenie false attribution będzie okupione nieakceptowalnym spadkiem coverage bez korzyści w unsafe continuation;
- wyniki z kontrolowanych danych nie przeniosą się na naturalne trace'y albo dokumentowe RAG.

## 6. Status implementacji w repozytorium

Dodano:
- `multiagent_ai/trace_comparison.py`: siedem kontrolowanych scenariuszy i trzy porównywane warianty: diagnoza bez lineage, deterministyczny dependency-graph proxy oraz diagnoza z lineage;
- `multiagent_ai/traceelephant.py`: adapter wyodrębnionego zbioru TraceElephant, oddzielający gold labels od trace'u widocznego dla metody;
- testy rozdzielenia etykiet gold, współdzielonego korzenia, niezależnych korzeni, niekompletnego lineage, niezaufanego korzenia i równoważności obserwacyjnej.

**Czego jeszcze nie wykonano:** nie pobrano 597 MB archiwum danych TraceElephant, nie przeprowadzono ewaluacji na jego 220 anotowanych awariach, nie uruchomiono DeFA ani nie wykonano porównania z rzeczywistymi modelami LLM. Sam adapter i syntetyczny benchmark nie są takim wynikiem.
