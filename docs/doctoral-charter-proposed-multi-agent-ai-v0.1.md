# Proponowana karta doktorska — wieloagentowe systemy AI (wersja 0.1)

**Status: PROPOZYCJA ROBOCZA DO WERYFIKACJI Z PROMOTOREM.**  
**Nie jest to jeszcze formalnie zatwierdzony temat rozprawy.**

Niniejszy dokument opisuje proponowane odejście od robotyki. Zastępuje roboty i ich symulacje abstrakcyjnymi, programowymi agentami AI. Nie zakłada fizycznych robotów, symulatorów robotycznych, sensorów fizycznych, sterowania ruchem ani eksperymentów laboratoryjnych. Zachowuje dotychczasowy rdzeń problemowy: skorelowane błędy informacji, granice diagnozowalności i bezpieczną rekonfigurację.

Dotychczasowa karta `docs/doctoral-charter-fixed-v1.0.md` pozostaje zachowana jako zapis poprzedniej koncepcji. Jej oznaczenie „stała” nie jest automatycznie przenoszone na tę propozycję. Przed przyjęciem nowego zakresu trzeba uzyskać akceptację promotora i sprawdzić wymagania dyscypliny oraz szkoły doktorskiej.

## 1. Proponowany temat

### Tytuł angielski

**Diagnosability-Aware Safe Reconfiguration of Multi-Agent AI Systems under Correlated Information Failures**

### Tytuł polski

**Diagnozowalność i bezpieczna rekonfiguracja wieloagentowych systemów AI w warunkach skorelowanych błędów informacyjnych**

## 2. Problem naukowy

Wieloagentowe systemy AI mogą rozdzielać analizę, wyszukiwanie, weryfikację i syntezę informacji pomiędzy niezależne programowe agenty. Agenci mogą jednak korzystać ze wspólnych modeli, promptów, baz wiedzy, dokumentów, narzędzi, usług i kontekstu. Współdzielenie tych zasobów może powodować skorelowane błędy: kilka agentów może niezależnie wygenerować zgodne, lecz błędne wyniki, ponieważ wszystkie opierają się na tym samym wadliwym źródle lub założeniu.

Zgodność agentów nie jest zatem wystarczającym dowodem poprawności. Głosowanie większościowe, konsensus i prosta redundancja mogą wzmacniać wspólny błąd zamiast go wykrywać. Jednocześnie dostępne logi i wyniki mogą nie pozwalać na ustalenie, czy źródłem problemu był konkretny agent, wspólny zasób, narzędzie, dane wejściowe czy kilka współdziałających przyczyn.

Problem badawczy obejmuje:
1. wykrywanie niebezpiecznego lub niewiarygodnego stanu systemu;
2. rozróżnianie błędów lokalnych, wspólnych i stanów niejednoznacznych;
3. ustalanie granic identyfikowalności przy ograniczonych i zależnych obserwacjach;
4. dobór bezpiecznej reakcji bez przypisywania przyczyny silniej, niż pozwalają na to dowody;
5. rekonfigurację zadań, uprawnień, źródeł informacji i odpowiedzialności agentów.

## 3. Cel główny

**Opracowanie i empiryczna ocena metody diagnozowalnościowo świadomego monitorowania oraz bezpiecznej rekonfiguracji wieloagentowych systemów AI, która uwzględnia skorelowane błędy informacyjne, jawnie rozpoznaje granice identyfikowalności przyczyn i dobiera reakcję proporcjonalną do jakości dostępnych dowodów.**

Celem nie jest samo zbudowanie kolejnego frameworka agentowego. Wkład musi dotyczyć mierzalnych własności diagnozowalności, odporności na wspólne błędy i bezpieczeństwa rekonfiguracji oraz być porównany z prostymi i aktualnymi metodami bazowymi.

## 4. Zakres i granice

### W zakresie

- programowe agenty AI wykonujące zadania informacyjne i analityczne;
- przepływy zadań obejmujące wyszukiwanie, ekstrakcję, analizę, weryfikację i syntezę;
- współdzielone i niezależne modele, prompty, konteksty, zbiory dokumentów, retrievery, narzędzia i usługi;
- lokalne błędy agenta, błędy wspólnego zasobu, błędne dane, niedostępność narzędzi, opóźnienia i sprzeczne wyniki;
- zależność błędów, niepewność, nieidentyfikowalność i brak obserwacji;
- bezpieczne wstrzymanie, ponowna weryfikacja, ograniczenie uprawnień, odseparowanie źródła, przekazanie zadania i kontrolowany powrót do pracy;
- benchmarki programowe, dane publiczne, kontrolowane fault injection i powtarzalne eksperymenty obliczeniowe.

### Poza zakresem

- roboty fizyczne i symulowane;
- symulatory robotyczne, dynamika, ruch, manipulacja, sensory fizyczne i sterowanie;
- modele VLA jako centralny przedmiot pracy;
- twierdzenia o bezpieczeństwie fizycznym;
- ogólne twierdzenia o wszystkich agentach AI bez ograniczenia do jawnie zdefiniowanych klas systemów, zadań i awarii.

W tej koncepcji VLA nie jest wymaganym komponentem. Nie należy przenosić do nowego zakresu założeń o robotach ani nazywać agentów programowych robotami.

## 5. Pytanie główne i pytania badawcze

**GQ:** W jaki sposób zależności pomiędzy źródłami informacji, modelami i narzędziami wpływają na diagnozowalność błędów w wieloagentowych systemach AI oraz jak wykorzystać dostępne dowody do bezpiecznej rekonfiguracji systemu?

- **RQ1:** Jak wspólne modele, prompty, konteksty, korpusy wiedzy i narzędzia wpływają na współwystępowanie błędów agentów przy porównywalnej kompetencji marginalnej?
- **RQ2:** Jak skuteczność, kalibracja i czasowość detektorów lokalnych zmieniają się przy rosnącej zależności błędów?
- **RQ3:** Jakie warunki obserwowalności i niezależności dowodów pozwalają rozróżnić błąd lokalny, wspólny i stan nominalny, a kiedy przyczyna pozostaje nieidentyfikowalna?
- **RQ4:** Czy diagnoza zespołowa oparta na pochodzeniu informacji i strukturze zależności przewyższa OR alarmów, głosowanie, konsensus i prostą weryfikację niezależnym źródłem?
- **RQ5:** Jaką reakcję — wstrzymanie, ponowną weryfikację, ograniczenie uprawnień, izolację źródła lub przekazanie zadania — należy wybrać przy diagnozie pewnej, niepewnej albo nieidentyfikowalnej, aby ograniczyć ryzyko przy akceptowalnym koszcie?

## 6. Zadania badawcze Z1–Z8

### Z1. Przegląd literatury
Przeprowadzić reprodukowalny przegląd diagnostyki systemów wieloagentowych, correlated/common-mode failures, niezawodności systemów AI, provenance, uncertainty estimation, fault isolation, runtime assurance, agent orchestration i bezpiecznej rekonfiguracji. Zidentyfikować bliskie rozwiązania i nie deklarować luki przed zakończeniem porównania.

### Z2. Formalny model systemu i awarii
Zdefiniować agenta, zadanie, zależności danych i narzędzi, źródło dowodu, obserwację, alarm, hipotezę awarii, stan systemu oraz dozwolone reakcje. Rozdzielić błąd danych wejściowych, błędne wnioskowanie, błąd narzędzia, błąd komunikacji i błąd koordynacji.

### Z3. Modelowanie i pomiar korelacji błędów
Opracować kontrolowane scenariusze błędów lokalnych, wspólnych i częściowo zależnych. Mierzyć marginalne częstości błędów, współwystępowanie, zależność warunkową i częstość wspólnego błędu. Porównania prowadzić przy dopasowanej kompetencji marginalnej i jawnie kontrolowanej trudności zadań.

### Z4. Ocena metod bazowych
Porównać indywidualne monitory, OR alarmów, majority vote, konsensus, disagreement, niezależną weryfikację oraz metody uwzględniające pochodzenie i zależność dowodów. Rozdzielić porównania na wspólnych wejściach od porównań kompletnych pipeline'ów.

### Z5. Granice diagnozowalności
Ustalić, kiedy obserwacje pozwalają odróżnić awarię agenta od wspólnego błędu zasobu, danych lub narzędzia, a kiedy hipotezy są obserwacyjnie równoważne. Jawnie reprezentować IDENTIFIED, AMBIGUOUS i UNKNOWN oraz oceniać fałszywą atrybucję.

### Z6. Bezpieczna rekonfiguracja
Opracować politykę reakcji zależną od diagnozy, niepewności, pochodzenia dowodów i uprawnień. Dopuszczalne reakcje obejmują HOLD, niezależną weryfikację, ograniczenie uprawnień, izolację zasobu, przekazanie zadania innemu agentowi, degradację funkcjonalności i kontrolowany powrót. Nie przypisywać winy agentowi, gdy przyczyna nie jest identyfikowalna.

### Z7. Walidacja eksperymentalna
Przeprowadzić powtarzalne eksperymenty na jawnie określonych zadaniach programowych i danych publicznych. Stosować rozłączne splity, paired seeds, zamrożone progi, kontrolowane fault injection, ablations i bootstrap na właściwym poziomie niezależności. Ground truth awarii musi być dostępny wyłącznie w ewaluacji offline, nie w decyzji online.

### Z8. Ocena i warunki stosowalności
Ocenić diagnozę, fałszywą atrybucję, pominięte błędy, kalibrację, opóźnienie, koszt obliczeniowy i komunikacyjny, skuteczność zadania, częstość HOLD, poprawność rekonfiguracji oraz ryzyko kontynuowania pracy na błędnych informacjach. Sformułować ograniczenia i warunki, w których metoda jest użyteczna.

## 7. Metryki i kryteria oceny

| Obszar | Przykładowe metryki |
|---|---|
| Detekcja | precision, recall, F1, FPR, czas wykrycia |
| Diagnoza | candidate-set coverage, false attribution, identified/ambiguous/unknown rate |
| Zależność | marginal error rate, joint error rate, conditional error, phi / odds ratio |
| Kalibracja | Brier score, log loss, ECE — jeśli wyjście ma interpretację probabilistyczną |
| Rekonfiguracja | poprawność izolacji, skuteczność przekazania zadania, recovery |
| Bezpieczeństwo | unsafe continuation, nieuzasadnione wznowienie, naruszenie polityki uprawnień |
| Koszt | latencja, tokeny, wywołania narzędzi, komunikacja, koszt obliczeniowy |
| Użyteczność | jakość i ukończenie zadania, degradacja jakości, częstość HOLD |

Metryki dobierać do rzeczywistej semantyki zadania. Nie przedstawiać zgodności odpowiedzi agentów jako dowodu prawdziwości.

## 8. Zasady metodologiczne

1. **Dopasowanie kompetencji marginalnej:** korelację porównywać przy porównywalnej jakości indywidualnych agentów.
2. **Pomiar zamiast proxy:** wspólny model lub prompt nie dowodzi korelacji; zależność mierzyć na zweryfikowanych etykietach.
3. **Pochodzenie dowodów:** zapisywać, z jakiego dokumentu, narzędzia, retrievera, modelu i kontekstu pochodzi informacja.
4. **Brak przecieku:** etykiety ground truth nie mogą wpływać na decyzję online; splity wykonywać na poziomie dokumentów, zadań lub źródeł, zależnie od ryzyka przecieku.
5. **Niezależność weryfikacji:** ponowne zapytanie tego samego modelu na tym samym kontekście nie jest automatycznie niezależnym potwierdzeniem.
6. **Diagnoza ≠ detekcja:** system może wykryć niewiarygodny wynik, nie znając jego przyczyny.
7. **Proste baseline'y obowiązkowe:** złożona metoda musi być porównana z OR, voting, disagreement, hold i niezależną weryfikacją.
8. **Bezpieczna niepewność:** UNKNOWN i AMBIGUOUS nie mogą być po cichu mapowane na stan nominalny.
9. **Brak sztucznej innowacji:** nie dodawać złożoności, jeżeli baseline'y wystarczają w zbadanym zakresie.
10. **Ograniczone wnioski:** wyniki odnoszą się do testowanych klas agentów, zadań, źródeł i awarii; nie dowodzą bezpieczeństwa wszystkich systemów AI.

## 9. Plan przejścia z dotychczasowego repozytorium

Dotychczasowe repozytorium zawiera znaczną ilość kodu robotycznego i symulacyjnego. Nie należy go przedstawiać jako implementacji nowego tematu. Zalecana migracja:

1. Zachować istniejące pliki i wyniki jako archiwum poprzedniej koncepcji.
2. Wydzielić niezależne, backend-neutralne komponenty diagnostyki, modelowania zależności, śladów, benchmarków i polityk reakcji — dopiero po audycie ich abstrakcji.
3. Zbudować nowy pakiet, np. `multiagent_ai/`, z neutralnymi kontraktami agentów, zadań, dowodów, zależności i rekonfiguracji.
4. Przygotować co najmniej dwa konkretne typy zadań informacyjnych oraz jawny benchmark błędów wspólnych źródeł.
5. Przenieść testy wyłącznie wtedy, gdy sprawdzają ogólne własności, a nie semantykę robotów.
6. Nie usuwać dotychczasowego `vla_team/` ani dokumentów historycznych przed wykazaniem równoważności i zachowaniem reprodukowalnych wyników.

## 10. Decyzje wymagające potwierdzenia promotora

- Czy temat mieści się w dyscyplinie i profilu szkoły doktorskiej?
- Czy wystarczająca będzie walidacja programowa na publicznych danych i benchmarkach?
- Jakie klasy agentów i zadań będą naukowo reprezentatywne?
- Czy zakres powinien obejmować agentów LLM, systemy RAG i narzędzia, czy węższą klasę?
- Jakie wymagania dotyczą formalnej analizy bezpieczeństwa i publikacji?

**Status końcowy:** propozycja nowego kierunku badawczego. Luka naukowa, oryginalność metody i akceptowalność zakresu wymagają potwierdzenia przez przegląd literatury oraz promotora.
