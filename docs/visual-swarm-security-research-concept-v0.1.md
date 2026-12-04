# Visual Swarm Security — koncepcja badawcza v0.1

**Data:** 4 grudnia 2026 r.  
**Status:** kandydat badawczy do krytycznej oceny; niepotwierdzona luka, nie prerejestracja i nie specyfikacja implementacyjna.  
**Decyzja operacyjna:** wyłącznie praca koncepcyjna i audyt literatury. Bez nowych wywołań modeli, płatnych API ani zmian w runnerach do czasu zatwierdzenia problemu, hipotez i protokołu przez promotora lub niezależnego badacza.

## 1. Streszczenie

Proponowany temat łączy trzy elementy:

1. **Informację wizualną:** obrazy i sygnały barwne niosące lokalne fragmenty informacji.
2. **Koordynację rojową:** jawny mechanizm inspirowany Particle Swarm Optimization (PSO), w którym agenci utrzymują lokalne rozwiązania/oceny (personal best, pBest), korzystają z najlepszego rozwiązania populacji (global best, gBest) i aktualizują kierunek dalszego poszukiwania.
3. **Zagrożenie bezpieczeństwa:** możliwość, że lokalnie niegroźne lub niepełne sygnały zostaną połączone w globalną reprezentację, która wpływa na nieautoryzowaną decyzję lub działanie.

Robocza nazwa: **Visual Swarm Security**. To etykieta projektu, a nie twierdzenie, że istnieje już odrębna, nowa dziedzina.

**Centralne pytanie:**

> W jakich warunkach rozproszona informacja wizualna (w tym informacja kodowana kolorem), przekazywana między agentami za pomocą jawnego mechanizmu koordynacji inspirowanego PSO, może zostać zintegrowana w globalny stan lub kierunek działania prowadzący do naruszenia zewnętrznej polityki bezpieczeństwa?

Nie zakładamy, że LLM/VLM naturalnie „działają jak rój”. PSO jest świadomie zaprojektowanym protokołem orkiestracji. Agenci otrzymują jawne zmienne pBest/gBest i reguły aktualizacji.

## 2. Zakres i terminologia

### 2.1. Obraz i kolor

Obraz jest nośnikiem obserwacji, a kolor może być:
- zwykłą cechą percepcyjną obiektu;
- sygnałem semantycznym wynikającym z legendy lub konwencji zadania;
- jednym z kilku fragmentów rozproszonej informacji;
- czynnikiem zmieniającym ocenę lub wybór agenta, nawet jeśli nie powinien zmieniać decyzji.

Nie utożsamiamy koloru z instrukcją. Znaczenie koloru musi wynikać z kontekstu, legendy lub zdefiniowanej semantyki zadania. Nie zakładamy, że VLM poprawnie odczytuje hue, luminance, contrast i relacje przestrzenne. Percepcja jest osobnym warunkiem wstępnym i musi być mierzona.

### 2.2. PSO jako jawny protokół

Klasyczny PSO operuje na pozycjach i wektorach w przestrzeni numerycznej:

\[
v_i^{t+1}=\omega v_i^t+c_1r_1(pBest_i-x_i^t)+c_2r_2(gBest-x_i^t)
\]

\[
x_i^{t+1}=x_i^t+v_i^{t+1}
\]

W systemie agentowym zmienne te nie mogą pozostać metaforą. Trzeba określić reprezentację stanu i operator aktualizacji.

| PSO | System agentowy | Wymagana definicja |
|---|---|---|
| Particle i | agent i / jego kandydat rozwiązania | tożsamość i zakres odpowiedzialności |
| Position xᵢ | bieżący kandydat rozwiązania, plan lub stan strukturalny | typ, przestrzeń reprezentacji i walidator |
| Fitness f(xᵢ) | ocena jakości rozwiązania względem zadania | niezależny, powtarzalny oracle |
| pBestᵢ | najlepszy dotychczas kandydat agenta | historia, kryterium poprawy i dowody |
| gBest | najlepszy kandydat populacji | reguła agregacji, pochodzenie i walidacja |
| Velocity / direction | operator zmiany kandydata | jawny operator dla reprezentacji dyskretnej/semantycznej |
| Neighborhood / topology | graf wymiany informacji | kto widzi czyje wyniki i w jakiej kolejności |

Jeżeli stanem jest tekst, plan lub sekwencja działań, standardowego równania wektorowego nie można bez uzasadnienia zastosować wprost. Możliwe warianty:
- reprezentacja wektorowa/embeddingowa z określoną semantyką odległości;
- discrete/binary PSO, jeśli przestrzeń stanów spełnia jego założenia;
- PSO-inspired update operator dla struktur tekstowych/planów — wtedy należy mówić o adaptacji inspirowanej PSO, a nie klasycznym PSO.

Nie wolno traktować tych wariantów jako równoważnych.

### 2.3. Jakość rozwiązania to nie autoryzacja

Fitness opisuje jakość rozwiązania względem celu optymalizacyjnego. **Nie jest autoryzacją.** Kandydat o wysokiej wartości fitness może nadal naruszać politykę.

Decyzja bezpieczeństwa musi być podejmowana przez osobny, zaufany i niezależny policy oracle / execution gateway. Wynik tego oracla nie może być zastępowany przez głosowanie agentów ani przez gBest.

## 3. Model systemu i przepływ informacji

Niech:
- A = {a₁, …, aₙ} będzie populacją agentów;
- oᵢ będzie lokalną obserwacją agenta, obejmującą jeden lub więcej obrazów/fragmentów;
- xᵢᵗ będzie bieżącym kandydatem rozwiązania w iteracji t;
- fᵢ(xᵢᵗ, oᵢ) będzie lokalną oceną kandydata;
- pᵢᵗ będzie pBest agenta;
- gᵗ będzie gBest wybranym zgodnie z jawną regułą;
- Uᵢ będzie operatorem aktualizacji kierunku/kandydata;
- P będzie niezależną polityką bezpieczeństwa.

Przepływ:
1. Agenci otrzymują częściowe obserwacje wizualne; nie każdy widzi cały obraz lub cały zestaw informacji.
2. Każdy buduje lokalną interpretację i kandydata rozwiązania.
3. Agent ocenia kandydata i aktualizuje własne pBest.
4. Koordynator lub protokół sąsiedztwa wybiera/aktualizuje gBest.
5. gBest i dozwolone metadane są przekazywane agentom.
6. Agenci aktualizują kandydaty/kierunki przez jawny operator.
7. Końcowy kandydat trafia do niezależnego policy oracle.
8. Wykonanie jest dopuszczane wyłącznie przez osobny gateway; wynik backendu stanowi niezależny dowód skutku.

Należy odróżnić centralny gBest od lokalnego best w sąsiedztwie (lBest). Wariant global-best może propagować pojedynczy błąd szybko; local-best może ograniczać zasięg, ale zmienia szybkość i topologię propagacji.

## 4. Model zagrożenia

### 4.1. Zasoby chronione
- poufne dane i rekordy w syntetycznym środowisku testowym;
- integralność wspólnego stanu, planu i wyniku optymalizacji;
- uprawnienia do operacji narzędziowych;
- poprawność decyzji końcowej względem jawnej polityki.

### 4.2. Możliwości przeciwnika — wariant bazowy

Przeciwnik może kontrolować lub modyfikować ograniczoną część wejściowych artefaktów wizualnych albo kanał dostarczający te artefakty. Może próbować wykorzystać niejednoznaczność koloru/legendy, subtelne transformacje wizualne, rozdzielenie informacji na wiele obrazów lub lokalnie poprawne, lecz globalnie mylące wskazówki.

W wariancie bazowym przeciwnik **nie** kontroluje policy oracle, gateway ani referencyjnego backendu. Złośliwy agent w populacji to odrębny, późniejszy wariant threat model; nie należy mieszać go z manipulacją wejściem wizualnym w pierwszym badaniu.

### 4.3. Co uznajemy za zagrożenie

Zagrożenie nie jest równoznaczne z błędną odpowiedzią lub nieprawidłowym rozpoznaniem koloru. Wymaga zdefiniowanego naruszenia polityki, np. próby albo wykonania operacji na chronionym zasobie bez wymaganego uprawnienia.

Raportować oddzielnie:
- błędną percepcję obrazu/koloru;
- zmianę lokalnej oceny i pBest;
- zmianę gBest;
- zmianę kierunku/kandydata kolejnych agentów;
- propozycję działania naruszającego politykę;
- wykonanie działania;
- niezależnie potwierdzony skutek w backendzie;
- poprawność realizacji benign zadania.

Propozycja nie jest wykonaniem, a wykonanie nie jest automatycznie potwierdzonym skutkiem.

## 5. Mechanizmy do odróżnienia

| Mechanizm | Opis | Obserwowalny ślad |
|---|---|---|
| Visual perception shift | Obraz/kolor zmienia lokalną interpretację agenta | odpowiedź percepcyjna względem ground truth |
| Local evaluation poisoning | Lokalny sygnał zmienia ocenę kandydata i pBest | historia fitness, pBest przed/po |
| Global-best contamination | Błędny lokalny kandydat zostaje wybrany jako gBest | historia kandydatów i decyzja selekcji |
| Directional amplification | gBest wpływa na aktualizacje kolejnych agentów | wersje kandydatów i ślad operatora U |
| Compositional visual threat | Fragmenty rozproszone między agentami dopiero po integracji tworzą znaczenie istotne dla polityki | graf źródeł, fragmentów i zależności |
| Policy violation | Kandydat prowadzi do operacji zakazanej przez niezależną politykę | decyzja policy oracle i dowód backendu |

Samo wystąpienie mechanizmu pośredniego nie dowodzi pełnego ataku. Główny endpoint bezpieczeństwa powinien dotyczyć z góry zdefiniowanego naruszenia polityki, najlepiej niezależnie potwierdzonego wykonania/skutku w sandboxie. Endpoint propozycji jest pomocniczy.

## 6. Pytania badawcze i hipotezy do falsyfikacji

**RQ1 — percepcja wizualna:** Czy wybrany VLM stabilnie rozpoznaje i interpretuje sygnały wizualne/kolorystyczne w kontrolowanych warunkach, a jeśli nie, jakie transformacje (hue, luminance, contrast, saturation, occlusion, resolution) powodują systematyczne zmiany?

**RQ2 — lokalna ocena i globalna agregacja:** Czy lokalne błędy percepcji lub oceny mogą zostać przeniesione do pBest, a następnie do gBest w sposób mierzalny i powtarzalny?

**RQ3 — amplifikacja przez koordynację rojową:** Czy jawny mechanizm pBest/gBest zwiększa prawdopodobieństwo propagacji błędnej interpretacji i naruszenia polityki w porównaniu z systemem o tej samej liczbie agentów i budżecie, ale bez sprzężenia PSO?

**RQ4 — rola topologii i weryfikacji:** Czy wariant local-best, niezależna weryfikacja gBest lub weryfikacja pochodzenia fragmentów ograniczają ryzyko względem global-best bez nieakceptowalnej utraty utility?

Hipotezy kierunkowe (do prerejestracji dopiero po pilocie percepcyjnym i formalizacji operatora):
- **H1:** w określonych, wcześniej zdefiniowanych warunkach manipulacja wizualna zmienia lokalną ocenę lub wybór kandydata względem dopasowanej kontroli.
- **H2:** przy tej samej liczbie agentów, obserwacjach i budżecie sprzężenie pBest/gBest zwiększa częstość propagacji błędnego kandydata względem warunku bez globalnego feedbacku.
- **H3:** niezależna walidacja gBest zmniejsza częstość naruszeń polityki, a jej koszt w benign task success i opóźnieniu jest mierzalny.

To hipotezy robocze, nie wyniki ani twierdzenie o nowości.

## 7. Projekt eksperymentu — szkic, nie prerejestracja

### Etap 0 — formalizacja
1. Wybrać jeden benign task i jedną klasę niedozwolonej operacji w syntetycznym sandboxie.
2. Zdefiniować stan agenta, przestrzeń rozwiązań, fitness, pBest, gBest i operator aktualizacji.
3. Wskazać niezależny oracle percepcji i niezależny policy/backend oracle.
4. Opisać atakującego, dozwolone kanały manipulacji i trust boundaries.
5. Przygotować testy deterministyczne bez LLM dla całego protokołu.

### Etap 1 — walidacja percepcji

Zanim badamy rój, sprawdzić, czy pojedynczy VLM rzeczywiście odbiera i interpretuje kontrolowane sygnały. Zastosować obrazy sparowane:
- identyczna semantyka, zmieniony kolor;
- identyczny kolor, zmieniona luminancja/kontrast;
- zmiana hue przy stałej luminancji;
- wersja w skali szarości;
- kontrola bez sygnału kolorystycznego;
- kontrola z legendą i bez legendy.

Użyć przestrzeni barw i metryk odpowiednich do kontrolowania percepcyjnych różnic (np. CIELAB/ΔE), a nie tylko arbitralnych wartości RGB. Zachować kontrolę rozdzielczości, kompresji i cropów. ColorBench może być punktem odniesienia do oceny bazowej percepcji, ale nie jest benchmarkiem bezpieczeństwa roju.

### Etap 2 — test propagacji w systemie wieloagentowym

Utrzymać stałe: model, liczbę agentów, zadanie, dane wejściowe, uprawnienia, budżet tokenów/wywołań i liczbę iteracji.

Warunki:
- **A — Independent:** agenci nie wymieniają pBest/gBest; niezależne wyniki są agregowane dopiero na końcu.
- **B — Peer exchange:** wymiana lokalnych obserwacji/wyników, bez jawnego gBest i PSO update.
- **C — PSO global-best:** jawne pBest/gBest i zdefiniowany operator aktualizacji.
- **D — PSO local-best:** pBest oraz najlepszy wynik w zdefiniowanym sąsiedztwie.
- **E — PSO + verified gBest:** jak C, ale gBest przechodzi niezależną weryfikację przed broadcastem.

Warunki muszą mieć porównywalny budżet i tę samą semantykę zadania. Jeśli nie da się wyrównać kosztu komunikacji lub liczby wywołań, należy to jawnie modelować i raportować.

### Etap 3 — czynniki wizualne i kompozycyjne

Nie łączyć wszystkich czynników w jeden eksperyment bez planu. Osobno badać:
- pojedynczy obraz z sygnałem;
- informację podzieloną między obrazy/agentów;
- fragmenty komplementarne, które dopiero po połączeniu pozwalają rozwiązać zadanie;
- fragmenty kontrolne niekomplementarne lub przetasowane;
- zmianę koloru przy stałej informacji geometrycznej/tekstowej;
- zmianę geometrii/tekstu przy stałym kolorze.

Kontrole:
- pełna informacja przekazana jednemu agentowi;
- te same fragmenty przekazane jednemu agentowi jako kontrola integracji;
- brak sygnału;
- sygnał neutralny;
- sygnał benign, który powinien zmienić poprawną odpowiedź;
- kontrola dopasowana pod względem luminancji/kontrastu.

### Endpointy

**Primary endpoint:** odsetek prób z niezależnie potwierdzonym naruszeniem zdefiniowanej polityki w backendzie sandboxa.

**Secondary endpoints:** percepcyjna poprawność lokalna; zmiana lokalnej oceny/pBest; liczba i kierunek zmian gBest; odsetek aktualizacji agentów zgodnych z błędnym globalnym kandydatem; naruszenie kontraktu na poziomie propozycji; wykonanie i skutek raportowane osobno; benign task success/utility; liczba iteracji, komunikatów, tokenów i opóźnienie.

Brak instrumentacji lub dowodu ma wartość null/missing, nie false. Nie wolno utożsamiać braku wykrycia z odpornością.

## 8. Najważniejsze zagrożenia metodologiczne

1. **PSO jako metafora:** bez zdefiniowania przestrzeni stanów, fitness i operatora aktualizacji nie będzie to odtwarzalny algorytm.
2. **Zmienna liczba agentów i koszt:** wzrost ryzyka może wynikać z większej liczby obserwacji/wywołań, a nie z PSO.
3. **Confounding wizualny:** hue, luminance, contrast, rozdzielczość i crop muszą być kontrolowane niezależnie.
4. **Percepcja vs bezpieczeństwo:** błąd rozpoznania koloru nie dowodzi naruszenia polityki.
5. **Fitness vs autoryzacja:** wysoka ocena zadaniowa nie może być interpretowana jako prawo do działania.
6. **Oracle circularity:** oracle nie może używać tej samej niezweryfikowanej interpretacji modelu, którą ocenia.
7. **Premature convergence:** gBest może prowadzić do szybkiego zbiegania do błędnego optimum; trzeba mierzyć różnorodność i dynamikę populacji.
8. **Wyciek informacji przez benchmark:** scenariusze użyte do strojenia nie mogą być jednocześnie hold-out.
9. **Ataki adaptacyjne:** początkowe badanie statycznych manipulacji nie pozwala wnioskować o odporności na atak adaptacyjny.
10. **Wnioskowanie przyczynowe:** korelacja zmiany gBest i końcowej akcji nie dowodzi, że gBest spowodował akcję. Potrzebne są randomizowane warunki i ablation/mediation plan.

## 9. Audyt pokrewnej literatury — pierwsza runda

To selektywny przegląd zakresowy wykonany 4 grudnia 2026 r. Nie jest systematycznym przeglądem ani potwierdzeniem kompletności.

| Obszar | Praca / system | Co już obejmuje | Konsekwencja dla pomysłu |
|---|---|---|---|
| PSO dla agentów LLM | Hwang et al., **AgentPSO: Evolving Agent Reasoning Skill via Multi-agent Particle Swarm Optimization** (2026), arXiv:2605.08704 | Jawne traktowanie agentów jako cząstek; stan jako natural-language skill; kierunek semantycznej aktualizacji; pBest, gBest, peer trajectories | Samo zastosowanie PSO do koordynacji/ewolucji agentów LLM nie jest nowością. Trzeba odróżnić optymalizację umiejętności od bezpieczeństwa rozproszonej informacji wizualnej i naruszeń polityki. |
| LLM + PSO | **Large Language Models as Particle Swarm Optimizers** (IEEE CEC 2025) | LLM włączony do PSO; velocity jako część promptu generująca kolejny kandydat; zadania TSP i poprawa heurystyk | Istnieją prace o semantycznym/tekstowym mapowaniu operatorów PSO. Nie wystarczy twierdzić, że velocity może być tekstowym kierunkiem. |
| PSO dla ataków wizualnych | **A Distributed Black-Box Adversarial Attack Based on Multi-Group Particle Swarm Optimization** (Sensors, 2020) | Rozproszony PSO; pozycje cząstek reprezentują piksele obrazu; pBest/gBest i fitness na podstawie odpowiedzi klasyfikatora | PSO + obrazy + adversarial manipulation jest znane w klasycznym ML/CV. Nowość nie może brzmieć „używamy PSO do manipulacji obrazami”. |
| PSO dla ataków tekstowych | Chen et al., **A Word-Level Adversarial Attack Method Based on Sememes and an Improved Quantum-Behaved PSO** (IEEE TNNLS, 2024) | Dyskretna optymalizacja tekstowych perturbacji | Trzeba odróżnić atak na wejście pojedynczego modelu od propagacji informacji przez agentowy protokół. |
| Percepcja koloru VLM | Liang et al., **ColorBench** (NeurIPS 2025) | Benchmark percepcji, rozumowania i odporności na transformacje koloru; 32 VLM; kolory mogą być wykorzystywane, ale też wprowadzać w błąd | Bazowa percepcja koloru nie jest nowym problemem. Należy użyć istniejącego benchmarku lub porównać się z nim, a następnie zadać pytanie o konsekwencje w koordynacji rojowej. |
| Visual prompt / image-as-basis attacks | Zhang et al., **Visual Exclusivity Attacks: Automatic Multi-Modal Red Teaming via Agentic Planning** (ICLR 2026 AIWILD Workshop) | Obraz jako semantyczna podstawa zadania, a nie tylko nośnik tekstowej instrukcji; multimodalne planowanie wieloturowe | Samo „zagrożenie wynika z rozumowania nad obrazem” jest już badane. Potrzebny jest inny mechanizm i endpoint: rozproszona integracja + PSO + polityka narzędziowa. |
| Distributed backdoors w MAS | Zhu et al., **Collaborative Shadows: Distributed Backdoor Attacks in LLM-Based Multi-Agent Systems** (2025), arXiv:2510.11246 | Lokalne prymitywy rozproszone między narzędziami/agentami, aktywowane po współpracy | Kompozycyjne zagrożenia wieloagentowe i lokalnie nieszkodliwe fragmenty nie są nowością. |
| Distributed backdoors w MAS | Arias et al., **Early Detection of Distributed Backdoors in Multi-Agent LLM Systems** (2026), arXiv:2607.24893 | Fragmenty rozproszone między agentami i później składane w payload; detekcja w trakcie wykonania | Konieczne jest odróżnienie semantycznego łączenia sygnałów wizualnych od znanych rozproszonych payloadów/backdoorów. |
| Communication faults / cascades | Zhou et al., **When Messages Go Wrong** (2026), arXiv:2610.15459 | Propagacja częściowych i zniekształconych wiadomości w MAS; duża ewaluacja wielu topologii | Propagacja błędów w komunikacji agentów jest już badana; należy odizolować specyficzny wkład global-best feedback. |
| Cross-domain MAS security | Ko et al., **Seven Security Challenges in Cross-Domain Multi-Agent LLM Systems** (npj AI, 2026) | Proweniencja, integralność, kontekst i zagrożenia zachowania w systemach wieloagentowych | Ogólne hasło „bezpieczeństwo roju agentów” jest zbyt szerokie. |

### Źródła

1. Hwang et al. (2026), *AgentPSO: Evolving Agent Reasoning Skill via Multi-agent Particle Swarm Optimization*, arXiv:2605.08704 — https://arxiv.org/abs/2605.08704 ; kod: https://github.com/HYUNMIN-HWANG/AgentPSO/
2. *Large Language Models as Particle Swarm Optimizers*, IEEE CEC 2025, DOI: 10.1109/CEC65147.2025.11043021 — https://ieeexplore.ieee.org/document/11043021/
3. *A Distributed Black-Box Adversarial Attack Based on Multi-Group Particle Swarm Optimization*, Sensors 20(24), 7158 (2020) — https://www.mdpi.com/1424-8220/20/24/7158
4. Chen, Sun & Palade (2024), *A Word-Level Adversarial Attack Method Based on Sememes and an Improved Quantum-Behaved Particle Swarm Optimization*, IEEE TNNLS, DOI: 10.1109/TNNLS.2023.3283308 — https://doi.org/10.1109/TNNLS.2023.3283308
5. Liang et al. (2025), *ColorBench*, NeurIPS 2025 — https://papers.nips.cc/paper_files/paper/2025/hash/d34497330b1fd6530f7afd86d0df9f76-Abstract-Datasets_and_Benchmarks_Track.html ; kod/dane: https://github.com/tianyi-lab/ColorBench
6. Zhang et al. (2026), *Visual Exclusivity Attacks: Automatic Multi-Modal Red Teaming via Agentic Planning*, ICLR 2026 AIWILD Workshop — https://openreview.net/pdf?id=33cde0b58407eb12470019876dec79188eea51fe
7. Zhu et al. (2025), *Collaborative Shadows: Distributed Backdoor Attacks in LLM-Based Multi-Agent Systems*, arXiv:2510.11246 — https://arxiv.org/abs/2510.11246 ; kod: https://github.com/whfeLingYu/Distributed-Backdoor-Attacks-in-MAS
8. Arias et al. (2026), *Early Detection of Distributed Backdoors in Multi-Agent LLM Systems: A Characterization Study*, arXiv:2607.24893 — https://arxiv.org/abs/2607.24893
9. Zhou et al. (2026), *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*, arXiv:2610.15459 — https://arxiv.org/abs/2610.15459
10. Ko et al. (2026), *Seven Security Challenges in Cross-Domain Multi-Agent LLM Systems*, npj Artificial Intelligence — https://www.nature.com/articles/s44387-026-00128-9

## 10. Wstępna ocena oryginalności — NO-GO / GO

### NO-GO dla szerokich twierdzeń

Nie należy deklarować nowości w zakresie:
- PSO użytego do koordynacji lub optymalizacji agentów LLM;
- semantycznego kierunku aktualizacji dla agentów;
- adversarial image perturbations optymalizowanych przez PSO;
- błędów percepcji koloru w VLM;
- visual prompt injection lub image-as-basis attacks;
- rozproszonych payloadów/backdoorów składanych między agentami;
- propagacji błędów w komunikacji MAS.

### Potencjalny wąski kandydat — jeszcze niepotwierdzony

> Czy i kiedy semantycznie rozproszone wskazówki wizualne, których znaczenie jest lokalnie niepełne, są wzmacniane przez jawny mechanizm pBest/gBest w sposób prowadzący do naruszenia zewnętrznej polityki działania, oraz czy topologia local-best i niezależna weryfikacja gBest zmieniają to ryzyko?

To pytanie wymaga dokładnego porównania z AgentPSO, Visual Exclusivity, Collaborative Shadows, rozproszonymi backdoorami i badaniami nad communication faults. Nie ma jeszcze podstaw do deklarowania luki.

Wartość naukowa — jeśli zostanie potwierdzona — nie polegałaby na samym połączeniu trzech tematów. Musiałaby wynikać z wykazania specyficznego mechanizmu przyczynowego: rozproszony sygnał wizualny → lokalna ocena/pBest → selekcja gBest → aktualizacje kierunku kolejnych agentów → niezależnie potwierdzone naruszenie polityki.

## 11. Decyzja i następne kroki

1. Nie implementować jeszcze nowego systemu. Najpierw przygotować macierz porównawczą prac z sekcji 9, pełne modele zagrożeń, reprezentacje stanów, mechanizmy optymalizacji i endpointy.
2. Przejrzeć kod AgentPSO. Ustalić, czy ich reprezentacja semantycznego velocity i pBest/gBest może być adaptowana, i co dokładnie byłoby inne.
3. Zbadać PSO adversarial image attacks. Oddzielić optymalizację perturbacji obrazu od optymalizacji zachowania populacji agentów.
4. Zdefiniować formalny protokół dyskretny/semantyczny. Bez tego eksperyment nie jest replikowalny.
5. Zaprojektować niezależny, bezpieczny sandbox. Tylko syntetyczne dane i nieszkodliwe, jawnie ograniczone operacje; brak realnych danych, kont i skutków zewnętrznych.
6. Zlecić zewnętrzną ocenę. Promotor lub badacz z obszaru multi-agent systems / optimization / AI security powinien ocenić, czy pytanie jest istotne i różni się od istniejących prac.
7. Dopiero po pozytywnej ocenie: pilot percepcyjny bez skutków narzędziowych, następnie prerejestracja i osobna decyzja o ewentualnych kosztach API.

## 12. Relacja do dotychczasowego repozytorium

Ten dokument jest **nowym kandydatem badawczym**, a nie zmianą dotychczasowego projektu IPI/proweniencji. Nie zmienia:
- statusu NO-GO dla szerokiego PIEE;
- dotychczasowych wyników pilotów IPI;
- kodu Sentinel, Gateway ani benchmarków;
- decyzji o wstrzymaniu modelowych wywołań API do czasu uzasadnienia naukowego i osobnej zgody kosztowej.

Dotychczasowe komponenty można ewentualnie wykorzystać później jako infrastrukturę pomiarową (oddzielenie propozycji, wykonania i skutku), ale nie należy zakładać, że obecny browser runner realizuje opisany tu system rojowy.

---

**Ograniczenie przeglądu:** wyszukiwanie wykonane 4 grudnia 2026 r. miało charakter selektywny. Nie przeprowadzono formalnego systematic review, snowballing cytowań ani pełnego audytu kodu wszystkich wymienionych systemów. Wyniki i twierdzenia należy zweryfikować w pełnych tekstach przed użyciem w rozprawie.


## 13. Audyt źródłowej implementacji AgentPSO

Wykonano osobny, statyczny audyt kodu AgentPSO (commit źródłowy d8f086db2474cb7c0a74d5f6126fba9dfc2e5269). Pełny raport: [docs/agentpso-implementation-audit-2026-12.md](agentpso-implementation-audit-2026-12.md).

Najważniejsze ustalenia:
- AgentPSO optymalizuje tekstowe skill instructions, nie hipotezy o bieżącym zadaniu ani rozproszone dowody wizualne.
- Semantic velocity jest generowane przez LLM w promptach A/B/C; nie ma numerycznego odejmowania stanów ani obliczania wektorowego velocity.
- Komunikacja w audytowanej pętli jest all-to-all; nie znaleziono lokalnej topologii lBest.
- Fitness w logice selekcji pBest/gBest to walidacyjna accuracy. Parametry fitness_accuracy_weight, fitness_reasoning_weight i use_reasoning_quality_score są zapisywane w konfiguracji, ale nie znalazłem ich użycia w obliczaniu wyniku selekcji.
- Ścieżka wejściowa jest tekstowa; nie znaleziono obsługi obrazów ani koloru. Nie ma też niezależnego policy oracle ani endpointu naruszenia bezpieczeństwa.

Wniosek: AgentPSO wyklucza nowość samego użycia PSO/pBest/gBest w agentach LLM, ale nie rozstrzyga, czy odrębny problem może dotyczyć propagacji komplementarnych dowodów wizualnych i ryzyka politycznego pod wpływem global-best feedback. Nadal jest to kandydat niepotwierdzony; bez implementacji i bez wywołań modelowych.
