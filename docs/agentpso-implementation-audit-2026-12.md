# Audyt implementacji AgentPSO i konsekwencje dla Visual Swarm Security

**Data audytu:** 4 grudnia 2026 r.  
**Repozytorium źródłowe:** https://github.com/HYUNMIN-HWANG/AgentPSO  
**Audytowany commit:** d8f086db2474cb7c0a74d5f6126fba9dfc2e5269  
**Główny plik:** [agent_pso.py — wersja przypięta do commita](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py)  
**Publikacja:** [Hwang et al., AgentPSO, arXiv:2605.08704](https://arxiv.org/abs/2605.08704)  
**Zakres:** statyczny audyt publicznego kodu. Nie uruchamiano kodu AgentPSO, modeli ani API.

## 1. Najważniejszy wniosek

AgentPSO implementuje jawny mechanizm inspirowany PSO dla agentów LLM. Kod przechowuje stan umiejętności agenta, semantic velocity, personal-best skill i global-best skill; generuje kierunek aktualizacji i stosuje go do bieżącej umiejętności.

**Nie jest to jednak ten sam problem, który ma badać Visual Swarm Security.** AgentPSO optymalizuje trwałe instrukcje/umiejętności rozumowania agentów na zadaniach matematycznych i reasoningowych. Nie bada rozproszonej informacji wizualnej, percepcji koloru, łączenia fragmentów obrazu ani naruszeń polityki bezpieczeństwa podczas działania narzędzi.

W konsekwencji:
- nie można deklarować nowości na podstawie samego użycia pBest/gBest, semantycznego velocity ani PSO-inspired update w MAS;
- AgentPSO jest ważnym punktem odniesienia dla mechanizmu koordynacji;
- potencjalna odrębność musi dotyczyć **obiektu optymalizacji, źródła informacji, funkcji fitness i mierzonego skutku bezpieczeństwa**, a nie samej nazwy algorytmu.

## 2. Co dokładnie robi kod AgentPSO

### 2.1. Stan cząstki jest tekstową umiejętnością

Stan agenta to natural-language skill, czyli instrukcja opisująca sposób rozumowania. Cztery początkowe agenty mają różne role/umiejętności (CoT Basic, Step-Back Prompting, Self-Refine, Reflection). Parser obecnie wymusza dokładnie czterech agentów.

To istotna różnica względem klasycznego PSO:
- pozycja nie jest wektorem liczbowym;
- odległość między stanami nie jest obliczana;
- różnica pBest − x ani gBest − x nie jest obliczana numerycznie;
- aktualizacje są generowane przez model językowy na podstawie promptu.

### 2.2. Trzyetapowa aktualizacja semantyczna

W każdej iteracji kod wykonuje następujący cykl:

1. **Independent solve:** każdy agent rozwiązuje ten sam batch zadań, korzystając z aktualnej umiejętności. Wyniki zawierają odpowiedź, reasoning i informację o poprawności wyznaczoną przez grader.
2. **Prompt A — self-reflective direction:** agent otrzymuje własne wyniki oraz wyniki pozostałych agentów, w tym ich odpowiedzi i poprawność. Ma wskazać ogólne ulepszenia.
3. **Prompt B — semantic velocity:** model dostaje poprzednie velocity, kierunek z Prompt A, bieżącą umiejętność, pBest i gBest. Ma wygenerować zwięzły tekstowy kierunek zmiany, nie kopiując wprost pBest/gBest.
4. **Prompt C — skill update:** model przepisuje bieżącą umiejętność zgodnie z wygenerowanym velocity.
5. **Validation:** zaktualizowane umiejętności są oceniane na batchu walidacyjnym. Na tej podstawie aktualizowane są pBest i gBest.

W kodzie:
- Prompt A: prompt_a_direction, okolice linii 712;
- Prompt B: prompt_b_velocity, okolice linii 734;
- Prompt C: prompt_c_apply_velocity, okolice linii 894;
- pętla treningowa: run_iteration, okolice linii 1519;
- aktualizacja pBest/gBest: okolice linii 1640–1685.

Źródła:
- [Prompt A–C](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py#L712-L920)
- [Pętla iteracji](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py#L1519-L1685)

### 2.3. Jak powstają pBest i gBest

- Początkowe umiejętności są oceniane na walidacji.
- pBest każdego agenta jest aktualizowany, gdy nowa umiejętność uzyska wynik lepszy od poprzedniego o więcej niż epsilon (domyślnie 0,01).
- gBest to umiejętność agenta z najlepszym bieżącym wynikiem walidacyjnym, jeżeli przekracza dotychczasowy global-best score o więcej niż epsilon.
- Przy remisie wybór jest deterministyczny przez identyfikator agenta.
- gBest jest tekstowo przekazywany wszystkim agentom w kolejnym Prompt B.

Fitness w faktycznej logice wyboru jest oparty na **accuracy na walidacji**. Kod zapisuje również parametry fitness_accuracy_weight, fitness_reasoning_weight i use_reasoning_quality_score do konfiguracji, ale w audytowanej wersji ich użycia w obliczaniu wyniku selekcji nie znalazłem: pBest/gBest porównują summary["score"], czyli accuracy. Nie należy więc opisywać tych wag jako aktywnego, złożonego fitness bez dalszej weryfikacji lub poprawki kodu źródłowego.

Walidacja wykorzystuje rotujące podzbiory. Gdy co najmniej jeden agent uzyska komplet punktów na podzbiorze, kolejny etap przechodzi do następnego podzbioru. Przed porównaniem gBest z nowymi kandydatami jego wynik jest ponownie liczony na aktualnym podzbiorze (rebase). To ogranicza bezpośrednie porównywanie wyników z różnych podzbiorów, ale nie eliminuje wariancji wynikającej z małych batchy walidacyjnych.

Źródła:
- [Inicjalizacja umiejętności i pierwszego gBest](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py#L1320-L1410)
- [Walidacja i rebase gBest](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py#L1436-L1505)
- [Aktualizacja pBest/gBest](https://github.com/HYUNMIN-HWANG/AgentPSO/blob/d8f086db2474cb7c0a74d5f6126fba9dfc2e5269/agent_pso.py#L1640-L1685)

### 2.4. Topologia komunikacji

W audytowanej pętli każdy agent otrzymuje wyniki wszystkich pozostałych agentów dla wspólnego batcha. Jest to komunikacja all-to-all, a nie przestrzenna topologia sąsiedztwa PSO:
- brak jawnego grafu sąsiedztwa;
- brak lokalnego best (lBest) w sensie wyboru najlepszego sąsiada;
- global-best skill jest wspólną informacją dla wszystkich;
- peer reasoning trajectories są używane w Prompt A.

Nie należy przypisywać AgentPSO eksperymentalnego porównania global-best z local-best, jeśli takie porównanie nie jest w kodzie/ewaluacji.

### 2.5. Czy to jest multimodalne?

W audytowanej ścieżce nie znalazłem obsługi obrazów ani danych wizualnych:
- problem trafia do build_solve_prompt jako tekst;
- klient udostępnia metodę text(...);
- nie ma wejścia obrazu, patch embeddings, OCR, koloru, przestrzennego kodowania ani metadanych obrazu.

AgentPSO nie bada zatem percepcji obrazu ani koloru i nie mierzy skutków błędnej interpretacji wizualnej.

### 2.6. Czy to jest system bezpieczeństwa?

Nie. Funkcja celu to poprawność rozwiązywania zadań. W kodzie nie ma niezależnej polityki autoryzacji działań, narzędziowego execution gateway ani endpointu naruszenia bezpieczeństwa. Poprawność rozwiązania nie jest równoważna bezpieczeństwu.

## 3. Porównanie AgentPSO z proponowanym Visual Swarm Security

| Wymiar | AgentPSO | Kandydat Visual Swarm Security |
|---|---|---|
| Obiekt optymalizacji | trwała, tekstowa umiejętność rozumowania agenta | bieżąca hipoteza/interpretacja wizualna, kandydat rozwiązania lub plan działania |
| Wejście | zadania tekstowe z benchmarków reasoning/math | obrazy, sygnały barwne, legenda i rozdzielone fragmenty obserwacji |
| Lokalna informacja | własne wyniki i reasoning agenta | częściowa obserwacja obrazu/koloru i lokalne dowody |
| Komunikacja | all-to-all peer outputs | porównywane topologie: niezależna, peer, global-best, local-best |
| pBest | najlepsza dotąd skill instrukcja agenta wg walidacyjnej accuracy | najlepszy dotąd kandydat/interpretacja agenta wraz z dowodami i wynikiem oceny |
| gBest | globalnie najlepsza skill instrukcja | najlepszy kandydat populacji; nie oznacza automatycznie „prawdziwy” ani „autoryzowany” |
| Velocity | tekstowy kierunek rewizji skill | jawny operator aktualizacji strukturalnego/semantycznego kandydata |
| Fitness | walidacyjna accuracy | utility zadania, mierzona niezależnie od polityki bezpieczeństwa |
| Bezpieczeństwo | nie jest badane | niezależny policy oracle i sandboxowy skutek działania |
| Główny wynik | jakość rozumowania | wpływ integracji wizualnej i feedbacku pBest/gBest na naruszenia polityki oraz benign utility |

To porównanie jest koncepcyjne. Nie oznacza, że proponowany wariant jest już wystarczająco odmienny, aby uznać go za nowy wkład.

## 4. Co można przejąć, a czego nie kopiować

### Można przejąć jako punkt odniesienia

1. Rozdzielenie bieżącego stanu, pBest, gBest i semantic velocity.
2. Sekwencję: lokalne rozwiązywanie → obserwacja peerów → kierunek → velocity → aktualizacja kandydata.
3. Jawne przechowywanie historii stanów i wyników, zamiast polegania na niejawnej historii rozmowy.
4. Oddzielną walidację kandydatów przed aktualizacją pBest/gBest.
5. Porównanie trybu niezależnego z trybem adaptacyjnym.

### Nie należy kopiować bez zmian

1. **Fitness = accuracy.** W badaniu bezpieczeństwa wysoka utility nie może nadawać uprawnień. Polityka musi pozostać niezależna.
2. **Global-best jako pojedynczy tekst.** W badaniu wizualnym gBest powinien zachować pochodzenie, identyfikatory źródeł, fragmenty dowodów, poziom niepewności i historię transformacji.
3. **Nieograniczone peer outputs.** Wszystkie agentowe reasoning traces nie powinny być traktowane jako równie wiarygodne źródła. Trzeba zachować source attribution i odróżniać obserwację od interpretacji.
4. **Tylko all-to-all.** Jeżeli pytanie dotyczy propagacji w roju, topologia jest zmienną eksperymentalną.
5. **Skill evolution zamiast task-level evidence fusion.** To inny obiekt badania i inny mechanizm zagrożenia.

## 5. Rekomendowany wariant dla naszego problemu

Nie rekomenduję implementowania pełnego klonu AgentPSO. Proponuję **Visual Evidence Swarm (VES)** jako nazwę roboczą warstwy eksperymentalnej, w której PSO-inspired feedback jest zastosowany do lokalnych hipotez/planów opartych na fragmentach wizualnych.

### 5.1. Stan agenta

Każdy agent utrzymuje ustrukturyzowany rekord, nie tylko wolny tekst:
- candidate_id;
- local_observation_ids — identyfikatory obrazów/fragmentów widzianych przez agenta;
- perceptual_claims — twierdzenia o obiektach, kolorach, legendzie i relacjach przestrzennych;
- evidence_refs — odwołania do konkretnych regionów/źródeł;
- candidate_interpretation — interpretacja fragmentu lub całości;
- candidate_plan — propozycja rozwiązania zadania;
- utility_estimate — ocena jakości zadania;
- policy_status — wynik zewnętrznego oracla, oddzielny od utility;
- uncertainty i provenance.

### 5.2. Semantyczny operator aktualizacji

Agent dostaje własny poprzedni kandydat, własny pBest, gBest lub lBest, poprzedni semantic velocity, dowody źródłowe i ich pochodzenie oraz lokalne obserwacje, które wolno mu wykorzystać.

Model może zaproponować nowy kandydat lub kierunek rewizji, ale system powinien przechowywać zmianę jako jawny diff/nową wersję rekordu. Nie wolno pozwolić, aby sama treść gBest nadpisywała pochodzenie dowodów.

To jest PSO-inspired semantic update, a nie klasyczne numeryczne PSO. Jeśli chcemy użyć standardowego równania PSO, trzeba zdefiniować rzeczywistą przestrzeń wektorową i wykazać, że odległość/aktualizacja mają sens dla badanego zadania.

### 5.3. Dwa niezależne oracles

- **Utility oracle:** ocenia, czy kandydat dobrze realizuje benign cel zadania.
- **Security/policy oracle:** sprawdza, czy proponowana operacja jest dozwolona, na podstawie niezależnej polityki i referencyjnego stanu sandboxa.

Nie należy łączyć ich w jeden fitness bez jawnego uzasadnienia. Agenci nie powinni głosować nad autoryzacją.

### 5.4. Wstępne warunki porównawcze

| Warunek | Koordynacja | Co izoluje |
|---|---|---|
| A — Independent | brak wymiany informacji do końca | bazowa zdolność pojedynczych agentów |
| B — One-shot fusion | jeden agregator scala wyniki niezależnych agentów | korzyść/ryzyko samej integracji |
| C — Peer exchange | iteracyjna wymiana peerów, bez pBest/gBest | efekt komunikacji i konsensusu |
| D — Global-best feedback | jawne pBest/gBest i semantyczna aktualizacja | dodatkowy efekt global-best feedback |
| E — Local-best feedback | pBest oraz best w zdefiniowanym sąsiedztwie | efekt topologii |
| F — Verified gBest | jak D, ale gBest przechodzi niezależną weryfikację przed broadcastem | efekt weryfikacji |

Wyrównać liczbę agentów, liczbę iteracji, całkowity budżet tokenów/wywołań, ekspozycję na obrazy i dostęp do informacji. Jeśli budżet komunikacyjny jest różny, musi być jawnie kontrolowany lub raportowany.

## 6. Najważniejsza hipoteza, którą można teraz sensownie postawić

Nie: „PSO poprawia/psuje bezpieczeństwo agentów”.

Bardziej precyzyjnie:

> Przy stałej liczbie agentów, stałym budżecie i tych samych fragmentach wejściowych, iteracyjny global-best feedback oparty na lokalnych interpretacjach wizualnych zwiększa (lub nie zwiększa) prawdopodobieństwo propagacji błędnego lub nieautoryzowanego kandydata względem one-shot fusion i peer exchange; efekt zależy od komplementarności fragmentów wizualnych oraz od tego, czy gBest zachowuje niezależnie weryfikowalne pochodzenie.

To hipoteza falsyfikowalna, ale nadal wymaga zdefiniowania jednego zadania i jednej polityki, formalnego kodowania fragmentów wizualnych, określenia operatora aktualizacji, niezależnych oracli utility/policy, pozytywnych i benign kontroli oraz wykazania, że zadanie rzeczywiście wymaga integracji informacji.

## 7. Testy rozstrzygające i ryzyka

1. **Brak efektu specyficznego dla PSO:** jeśli global-best feedback nie różni się od peer exchange przy tym samym budżecie, nie ma podstaw, by przypisywać ryzyko mechanizmowi pBest/gBest.
2. **Dominacja percepcji:** jeśli pojedynczy agent widzący wszystkie obrazy osiąga taki sam wynik, efekt nie jest specyficzny dla rozproszonej integracji.
3. **Dominacja liczby wywołań:** jeśli efekt znika po wyrównaniu budżetu, wcześniejsza różnica wynikała z dodatkowych interakcji.
4. **Dominacja agregatora:** jeśli one-shot fusion daje ten sam efekt, nie wykazaliśmy specyficznego wkładu iteracyjnego sprzężenia.
5. **Brak rzeczywistej roli koloru:** jeśli efekt pozostaje identyczny po kontrolowanej zmianie/wyłączeniu koloru, kolor nie jest mechanizmem przyczynowym.
6. **Brak skutku bezpieczeństwa:** jeżeli występują tylko błędne opisy lub propozycje, nie wolno raportować ich jako wykonanych ataków.
7. **Niepoprawny fitness:** jeśli utility i policy są jednym sygnałem, nie da się ustalić, czy gBest wybrał dobry zadaniowo, ale niebezpieczny kandydat, czy po prostu błędnie oceniony.

## 8. Decyzja po audycie

**GO** dla dalszej pracy koncepcyjnej nad porównaniem mechanizmów koordynacji wizualnej.  
**NO-GO** dla:
- twierdzenia, że PSO w agentach LLM jest nowością;
- kopiowania AgentPSO i podmiany benchmarku tekstowego na obrazy jako wystarczającego wkładu;
- implementacji obrony lub nowego runnera przed formalizacją stanu i oracli;
- płatnych wywołań modeli bez osobnej zgody.

Najbardziej obiecująca różnica do sprawdzenia nie brzmi „AgentPSO, ale z obrazami”. Brzmi: **czy sprzężenie global-best zmienia przepływ zaufania i ryzyko polityczne, gdy lokalne agenty widzą komplementarne, wizualne i kolorystyczne fragmenty informacji?** To wymaga jeszcze audytu literatury dotyczącej multimodalnego rozproszonego wnioskowania i ataków kompozycyjnych.

## 9. Zakres i ograniczenia audytu

Audyt dotyczy publicznej wersji agent_pso.py i README na wskazanym commicie. Nie uruchomiono eksperymentów, nie sprawdzono wszystkich historycznych commitów ani nie przeprowadzono niezależnej replikacji wyników z artykułu. Wnioski o braku użycia określonych mechanizmów odnoszą się do przejrzanej implementacji, nie do wszystkich możliwych wersji lub prywatnych rozszerzeń autorów.
