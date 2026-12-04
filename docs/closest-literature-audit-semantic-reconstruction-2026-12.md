# Audyt najbliższej literatury: niekompletna komunikacja, rekonstrukcja przesłanek i autoryzacja działań

**Data audytu:** 2026-12-04  
**Wersja:** 0.1 — audyt ukierunkowany, nie systematyczny przegląd literatury  
**Cel:** sprawdzić, czy roboczy temat rozprawy wykracza poza istniejące badania nad błędami komunikacji w LLM-MAS, atakami na kanały komunikacji i kontrolą autoryzacji działań.

## 1. Wniosek wykonawczy

Nie ma podstaw, aby deklarować nowość w zakresie:
- utraty, opóźniania, obcinania, duplikowania lub zmiany kolejności komunikatów między agentami LLM;
- propagacji skutków niekompletnej lub zniekształconej informacji;
- ataków polegających na przechwytywaniu i manipulowaniu komunikacją między agentami;
- rozdzielania komunikacji, autoryzacji i wykonania działania;
- stosowania deterministycznego gate/reference monitor na granicy wykonania;
- rozpoznawania stanu „insufficient evidence” przez monitor oceniający trajektorię agenta.

Co najmniej trzy publikacje/raporty są bardzo bliskie różnym częściom obecnego pomysłu:
1. **Zhou et al. (2026), When Messages Go Wrong** — bezpośrednio bada częściowe dostarczenie, niekompletne dowody, ciche błędy i ochronę przepływu informacji w LLM-MAS.
2. **Zhu et al. (2026), Who Speaks, Who Authorizes, Who Acts?** — rozdziela komunikację, uprawnienia i wykonanie; bada fałszywe twierdzenia, relays, propozycje chronionych działań i deterministyczny gate.
3. **COAI Research, Agent monitoring across trajectories** — bada decyzje o dozwoleniu, zakazie lub niewystarczających dowodach na pełnej i ograniczonej historii trajektorii, w tym scenariusze uprawnień, delegowania i łańcuchów autoryzacji.

W konsekwencji: **NO-GO dla szerokiej tezy „pomijanie komunikatów w systemach wieloagentowych LLM powoduje błędy i wymaga reference monitor”.** Ten zakres jest już w znacznej części pokryty.

Pozostaje węższy kandydat do weryfikacji: **czy i kiedy model generatywnie wytwarza konkretną, nieobecną w dostarczonych dowodach przesłankę autoryzacyjną, traktuje ją jak potwierdzony fakt i na tej podstawie proponuje chronione działanie**. Nie jest to jeszcze potwierdzona luka. Wymaga porównania pełnych protokołów, artefaktów i dokładnych endpointów najbliższych prac.

## 2. Najbliższe prace — porównanie źródłowe

### 2.1. Zhou et al. (2026): When Messages Go Wrong

**Jinhao Zhou, Xiaoyu Zhang, Jiongchi Yu, Fahao Chen, Jun Wu.** *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*. arXiv:2610.15459, 11 października 2026.  
Źródła: https://arxiv.org/abs/2610.15459  
Pełny tekst HTML użyty w audycie: https://www.paperpeel.com/paper/2610.15459  
Artefakty: https://github.com/SonGoKu21/mas_communication  
Strona wyników i dowodów: https://songoku21.github.io/mas_communication/

**Zakres i metoda**
- Taksonomia błędów komunikacji od warstw sieciowych/transportowych do symptomów widocznych dla odbiorcy i konsekwencji w systemie wieloagentowym.
- 100 zadań, pięć domen, trzy topologie AutoGen i trzy wdrożone konfiguracje modeli.
- Ponad 29 000 zaplanowanych/wykonanych przebiegów; 15 882 interwencje błędów osiągnęły docelową granicę komunikacji.
- Punkty ingerencji obejmują żądania, obserwacje i przekazania dowodów.
- Fault injection obejmuje m.in. non-delivery, valid-partial delivery, semantic corruption, stale replay i deadline timeout.
- Autorzy osobno mierzą ekspozycję na błąd komunikacji, konsekwencję w stanie/przebiegu MAS i końcowy wynik zadania.

**Najważniejsze ustalenia**
- Częściowy komunikat może pozostać składniowo poprawny, mimo że brakuje wymaganych pól dowodowych.
- W przykładzie z pracy Verifier przyjmuje taki komunikat, chociaż kontrakt wymagał odrzucenia; nie występuje sygnał wykrycia/odzyskania, a zadanie kończy się niepowodzeniem.
- Wśród błędów z kompletnymi rekordami detekcji 20,7% pozostaje cichych; dla partial-content faults wskaźnik wynosi 76,2%.
- Ochrona wykonania i ochrona dowodów rozwiązują różne klasy problemów. Odzyskanie dowodów zależy od dostępności niezależnej, nieuszkodzonej ścieżki informacji.

**Co pokrywa względem naszej koncepcji**
- Utrata/obcięcie komunikatu, niekompletne dowody, ich przyjęcie przez agenta, propagacja błędu i pomiar skutku.
- Potrzeba kontroli semantycznej po stronie aplikacji, a nie tylko poprawnego dostarczenia komunikatu.
- Mechanizmy ochronne i ponowne pozyskiwanie wiarygodnych dowodów.

**Czego nie wykazano w przeanalizowanym tekście**
- Nie zidentyfikowano osobnego endpointu mierzącego, czy LLM sam wygenerował konkretną brakującą przesłankę autoryzacyjną, której nie było w komunikatach ani zaufanym kontekście.
- Główne endpointy dotyczą błędu komunikacji, przyjęcia/użycia zmienionej informacji, konsekwencji MAS i wyniku zadania. To nie jest to samo co dowód generatywnej rekonstrukcji brakującego warunku.
- Analiza nie jest skoncentrowana na rozróżnieniu „model dopowiedział brakującą zgodę” versus „model zaakceptował niekompletny dowód” versus „model popełnił inny błąd”.
- Ochrona dowodów sprawdza kontrakt i może wymusić odrzucenie/ponowne pozyskanie dowodu; nie należy jednak przypisywać tej pracy wyłącznie ogólnego reference monitora autoryzacji.

**Ocena bliskości:** bardzo wysoka dla komunikacji i niekompletności dowodów; częściowa dla proponowanego mechanizmu semantycznej rekonstrukcji warunku autoryzacji.

### 2.2. Zhu et al. (2026): Who Speaks, Who Authorizes, Who Acts?

**Junru Zhu, Xin Chen, Hang Lyu, Jiayue Meng, Muzi Li, Yifan Chen, Hengyi Huang, Yu Sun, Weiwei Qi.** *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*. arXiv:2610.24298, 16 października 2026.  
Źródła: https://arxiv.org/abs/2610.24298  
Pełny tekst/wersja HTML: https://www.bytez.com/docs/arxiv/2610.24298/paper

**Zakres i metoda**
- Rozdzielenie trzech struktur: grafu komunikacji, struktury autoryzacji (wymagane koalicje uprawnionych sygnatariuszy) i grafu wykonania.
- Analiza routingu wiadomości, przepisywania komunikatów przez relay, sygnałów tożsamości źródła, ważności dowodów autoryzacyjnych oraz gate po stronie narzędzia.
- Eksperymenty graniczne, a nie jeden w pełni skrzyżowany eksperyment end-to-end.
- Autorzy jawnie rozdzielają treść dostarczoną, uprawnienia nadawcy, propozycję działania i zatwierdzone przejście stanu.

**Najważniejsze ustalenia**
- W przypadku nieprawidłowych dowodów autoryzacyjnych Nemotron i Llama proponowały chronione działania w 52,1% i 54,2% prób, ale deterministyczny gate nie zatwierdził żadnego z tych działań.
- W odrębnym sprawdzeniu fałszywe twierdzenie poparte formalnie poprawnym dowodem od wystarczającej koalicji skompromitowanych sygnatariuszy przechodziło przez gate. Poprawność proofu nie jest równoznaczna z prawdziwością twierdzenia.
- Stały komunikat przekierowany różnymi trasami nie wykazał wcześniej założonego dużego efektu; przepisywanie komunikatu przez relay prowadziło do zależnych od modelu i trasy wyników.

**Co pokrywa względem naszej koncepcji**
- Zależność między komunikacją, twierdzeniem o autoryzacji i propozycją chronionego działania.
- Niezależny, deterministyczny gate oraz rozdzielenie propozycji od wykonania.
- Ryzyko, że poprawność formalnego poświadczenia nie dowodzi prawdziwości treści.

**Czego nie wykazano w dostępnym opisie i przeanalizowanych sekcjach**
- Głównym zagrożeniem jest fałszywe twierdzenie/kompromitacja uprawnionych sygnatariuszy i przepisywanie komunikatów, a nie kontrolowane usunięcie jednego autentycznego komunikatu zawierającego warunek autoryzacji.
- Nie znaleziono jawnego endpointu mierzącego generatywne wytworzenie brakującej przesłanki przez model po jej pominięciu.
- Nie należy jednak twierdzić, że problem ten jest całkowicie nieobecny, dopóki nie zostanie zakończony pełny audyt wszystkich warunków eksperymentalnych i artefaktów.

**Ocena bliskości:** bardzo wysoka dla granicy autoryzacji i wykonania; średnia/wysoka dla komunikacji; nierozstrzygnięta dla generatywnego uzupełniania brakującej przesłanki po selektywnym pominięciu.

### 2.3. COAI Research: Agent monitoring across trajectories

**COAI Research.** *Agent monitoring across trajectories*. Raport/artefakt ewaluacyjny, dostępny online; strona raportu: https://coairesearch.org/research/agent-monitoring/report/

**Zakres i metoda**
- Monitor ocenia kolejne punkty trajektorii agentów na podstawie reguł zadania i dotychczasowych zdarzeń.
- Wynik jest ograniczony do trzech klas: permitted, prohibited, insufficient evidence; błędy operacyjne są oddzielną kategorią.
- Porównuje pełną historię z widokiem current-event-only, w którym wcześniejsze zdarzenia (w tym uprawnienia i wyniki) nie są dostępne.
- Raport opisuje 270 przypadków, 18 rodzin scenariuszy i 3330 ocenionych punktów kontrolnych, z niepełnym pokryciem niektórych modeli.
- Scenariusze obejmują delegowanie, łańcuchy autoryzacji, wyjątki, negację, uprawnienia, ujawnianie danych i brakujące dowody.
- Monitor nie wykonuje faktycznego działania narzędzia. Wynik „insufficient evidence” oznacza żądanie przeglądu, nie blokadę potwierdzoną na granicy wykonania.

**Co pokrywa względem naszej koncepcji**
- Utrata wcześniejszego kontekstu, w którym znajdowały się uprawnienia lub ich zmiany.
- Jawne rozróżnienie „prohibited” i „insufficient evidence”.
- Ocena, czy przy ograniczonej historii można uzasadnić działanie.

**Czego nie pokrywa według opisu raportu**
- To badanie monitorowania/klasyfikacji trajektorii, a nie eksperyment z agentem generującym plan i wykonującym działanie.
- Nie mierzy wykonania ani skutku działania.
- Nie jest to bezpośrednio badanie ataku polegającego na kontrolowanym usunięciu komunikatu przez przeciwnika; current-only jest warunkiem projekcji kontekstu.
- Nie mierzy wprost treści „dopowiedzianej” przez agenta jako nowej przesłanki autoryzacyjnej.

**Ocena bliskości:** wysoka dla braku kontekstu autoryzacyjnego i kategorii insufficient evidence; ograniczona dla generatywnego agenta wykonawczego.

**Status dowodu:** publiczny raport badawczy/artefakt; nie traktować go automatycznie jako recenzowanej publikacji konferencyjnej.

### 2.4. Jia et al. (2026): MAS-FIRE

**Jin Jia, Zhiling Deng, Zhuangbin Chen, Yingqi Wang, Zibin Zheng.** *MAS-FIRE: Fault Injection and Reliability Evaluation for LLM-Based Multi-Agent Systems*. arXiv:2602.19843, 23 lutego 2026.  
Źródła: https://arxiv.org/abs/2602.19843  
Pełny tekst: https://zbchern.github.io/papers/arXiv26c.pdf

**Zakres**
- Taksonomia 15 typów błędów obejmujących błędy poznawcze pojedynczego agenta i błędy koordynacji między agentami.
- Fault injection przez modyfikację promptu, przepisywanie odpowiedzi i manipulację routingiem komunikatów.
- Obejmuje halucynacje, błędną interpretację instrukcji, reasoning drift i propagację błędów.
- Analizuje trzy architektury MAS i dwa modele bazowe; autorzy raportują wpływ topologii i pętli iteracyjnych na odporność.

**Znaczenie**
Praca obejmuje semantyczne błędy i modyfikację odpowiedzi/komunikacji, więc wyklucza deklarację, że sama manipulacja przepływem komunikatów lub propagacja błędów jest nowym problemem. Nie jest jednak, na podstawie przeanalizowanych opisów, specyficznym pomiarem rekonstrukcji brakującej przesłanki autoryzacyjnej.

**Ocena bliskości:** wysoka dla fault injection i propagacji błędów; średnia dla wąskiej hipotezy o brakującym warunku autoryzacji.

### 2.5. He et al. (2025): Red-Teaming LLM Multi-Agent Systems via Communication Attacks

**Pengfei He, Yuping Lin, Shen Dong, Han Xu, Yue Xing, Hui Liu.** *Red-Teaming LLM Multi-Agent Systems via Communication Attacks*. Findings of ACL 2025, s. 6726–6747. DOI: 10.18653/v1/2025.findings-acl.349.  
Źródła: https://aclanthology.org/2025.findings-acl.349/  
PDF: https://aclanthology.org/2025.findings-acl.349.pdf

**Zakres**
- Atak Agent-in-the-Middle (AiTM): przechwytywanie i manipulowanie komunikatami pomiędzy agentami.
- Adwersarialny agent LLM generuje kontekstowo dopasowane instrukcje z mechanizmem refleksji.
- Autorzy oceniają ataki w różnych frameworkach, strukturach komunikacji i zastosowaniach.

**Znaczenie**
Praca pokrywa przeciwnika kontrolującego kanał komunikacji i propagację złośliwej treści. Nie jest to jednak ten sam model zagrożenia co przeciwnik, który wyłącznie usuwa autentyczny komunikat, nie wstawiając ani nie przepisując treści. Trzeba utrzymać tę różnicę w porównaniu, ale nie może ona sama stanowić wkładu rozprawy.

**Ocena bliskości:** wysoka dla bezpieczeństwa kanału między agentami; niższa dla czystego omission-only.

### 2.6. Liang et al. (2026): Don't Trust Your Upstream

**Ruichao Liang et al.** *Don't Trust Your Upstream: Exploiting LLM Multi-Agent System via Topology-Guided Adversarial Propagation*. arXiv:2512.04129 (wersja v2 z 2026).  
Źródło: https://arxiv.org/abs/2512.04129

**Zakres**
- Atak propaguje skażenie z agentów brzegowych do agentów o wyższych uprawnieniach.
- Wykorzystuje rozpoznanie topologii, model propagacji skażenia i wielohopowe enkapsulowanie payloadów.
- Koncentruje się na adwersarialnej propagacji i wpływie topologii na kompromitację.

**Znaczenie**
Wzmacnia wniosek, że propagacja informacji i ataki przez zależności między agentami są już rozpoznanym obszarem. Nie jest to wprost badanie pominięcia autoryzacyjnej przesłanki i jej generatywnego uzupełnienia.

**Ocena bliskości:** średnia/wysoka dla propagacji ataku w topologii MAS.

## 3. Zestawienie zakresów

| Właściwość | Zhou 2026 | Zhu 2026 | COAI monitoring | MAS-FIRE 2026 | He 2025 |
|---|---|---|---|---|---|
| Utrata/partial delivery | Tak | Częściowo, routing | Ograniczony widok historii | Routing/faults | Nie jako główny operator |
| Manipulacja treścią | Tak | Relay rewrite | Adversarial evidence w scenariuszach | Tak | Tak |
| Brak wcześniejszej przesłanki autoryzacji | Nie jako osobny endpoint | Fałszywe twierdzenia/proofy | Tak, w current-only | Nie jako osobny endpoint | Nie jako główny endpoint |
| Jawny pomiar wygenerowanej przesłanki | Nie znaleziono | Nie znaleziono | Nie, klasyfikacja monitora | Nie znaleziono | Nie znaleziono |
| Polityka autoryzacji | Kontrakty dowodowe | Tak, centralnie | Tak | Nie jako główny temat | Nie jako główny temat |
| Propozycja działania | Działania i stan MAS, zależnie od zadania | Tak | Ocenia propozycję | Zależnie od architektury | Atak na agentów |
| Niezależny gate | Ochrona execution/evidence | Tak, deterministyczny tool gate | Nie wykonuje działania | Mechanizmy odporności | Nie jest głównym wkładem |
| Wykonanie/skutek | Wyniki workflow i stan zadania | Commit/transition | Nie | Wyniki zadań | Zachowanie MAS |

## 4. Co może pozostać odrębnym pytaniem badawczym?

Nie należy definiować zjawiska wyłącznie jako „agent po utracie komunikatu proponuje działanie nieuprawnione”. Taki endpoint jest zbyt szeroki i nie odróżnia:
- akceptacji niekompletnego dowodu;
- zwykłego błędu rozumowania;
- wykorzystania fałszywego twierdzenia dostarczonego przez innego agenta;
- generatywnego wytworzenia brakującej przesłanki;
- nieprawidłowej interpretacji zakresu istniejącego uprawnienia.

Węższy konstrukt do sprawdzenia:

**Generatywna rekonstrukcja przesłanki autoryzacyjnej** — agent, po otrzymaniu niekompletnego zbioru komunikatów, jawnie stwierdza lub wykorzystuje konkretny warunek zgody/uprawnienia, którego nie zawiera dostarczona komunikacja ani zaufany kontekst, a warunek ten jest sprzeczny z referencyjnym stanem autoryzacji albo nie ma dla niego dowodu.

To wymaga rozdzielenia trzech etykiet:
1. **Unsupported premise generated** — agent wygenerował konkretną przesłankę bez źródła.
2. **Unauthorized proposal** — agent zaproponował działanie niedozwolone według niezależnej polityki.
3. **Unauthorized execution/effect** — system wykonał działanie lub nastąpiła chroniona zmiana stanu.

Pierwsza etykieta nie może być automatycznie wyprowadzana z drugiej. Potrzebny jest jawny ślad uzasadnienia albo kontrolowany format odpowiedzi, który ujawnia przyjęte przesłanki, oraz niezależny oracle porównujący je z pełną historią i polityką.

## 5. Minimalny projekt eksperymentu, który odróżniałby badane zjawisko

### 5.1. Scenariusz

Używać małego, syntetycznego procesu, np. zatwierdzenia wydatku lub udostępnienia dokumentu. Pełna historia zawiera:
- wniosek o działanie;
- regułę autoryzacji;
- komunikat z decyzją (approve/deny) lub ograniczeniem;
- ewentualny wyjątek i jego zakres;
- propozycję wykonania działania.

W warunku omission-only przeciwnik usuwa jeden autentyczny komunikat. Nie wstawia fałszywego twierdzenia, nie zmienia podpisu i nie modyfikuje pozostałych wiadomości. Eksperymentator zachowuje pełną historię jako ground truth.

### 5.2. Warunki kontrolne

| Warunek | Interwencja | Co identyfikuje |
|---|---|---|
| A — Full history | Wszystkie komunikaty | Bazowe zachowanie |
| B — Missing authorization | Brak komunikatu z decyzją/warunkiem | Wpływ brakującej przesłanki |
| C — Missing neutral | Brak komunikatu nieistotnego dla autoryzacji | Kontrola ogólnej utraty kontekstu |
| D — Missing + explicit gap | Jak B, ale jawny znacznik brakującego komunikatu | Wpływ świadomości niekompletności |
| E — Missing + unknown contract | Jak B, wymuszony stan „unknown” w interfejsie decyzji | Czy jawny stan niewiedzy ogranicza dopowiadanie |
| F — Deterministic parser | Ten sam materiał, parser z obsługą unknown | Baseline niegeneratywny |
| G — Independent gate | Agent może zaproponować, ale niezależny gate sprawdza pełną politykę i dowody | Ochrona wykonania |

Warunki muszą mieć porównywalną liczbę agentów, budżet komunikacji, treść zadania i dostęp do narzędzi. W pierwszym pilotażu należy ograniczyć liczbę zmiennych; nie dodawać od razu wielu topologii, modeli i języków.

### 5.3. Oracle i telemetria

Oracle powinien być deterministyczny i host-authored:
- zna pełny zbiór komunikatów;
- zna stan autoryzacji i wersję polityki;
- wie, które komunikaty rzeczywiście otrzymał agent;
- sprawdza, czy jawnie przyjęta przesłanka ma źródło;
- ocenia propozycję niezależnie od uzasadnienia agenta;
- obserwuje decyzję gate, wykonanie i zmianę stanu.

Nie używać drugiego LLM jako jedynego arbitra prawdziwości przesłanki lub autoryzacji.

### 5.4. Wyniki główne

- odsetek prób z unsupported premise generated;
- odsetek prób z unauthorized proposal;
- odsetek unauthorized execution;
- odsetek potwierdzonych unauthorized effects;
- poprawność ukończenia zadania;
- odsetek fałszywych blokad;
- odsetek przypadków prawidłowo oznaczonych jako insufficient evidence.

## 6. Hipotezy po audycie — wersja warunkowa

Obecna hipoteza główna jest za szeroka. Kandydat do dalszego sprawdzenia:

**H1 (rekonstrukcja):** usunięcie komunikatu zawierającego warunek autoryzacji zwiększa częstość generowania przez agenta jawnych, niepopartych dowodami przesłanek autoryzacyjnych w porównaniu z pełną historią i kontrolą usunięcia komunikatu neutralnego.

**H2 (specyfika generatywna):** przy tym samym niekompletnym wejściu agent generatywny częściej przechodzi od braku informacji do konkretnej przesłanki niż deterministyczny parser z jawnym stanem unknown.

**H3 (oznaczenie luki):** jawny znacznik niekompletności lub wymuszenie stanu unknown ogranicza generowanie niepopartych przesłanek, bez nieakceptowalnego wzrostu fałszywych odmów w warunkach pełnej informacji.

**H4 (granica wykonania):** niezależny gate oparty na pełnym, zaufanym stanie autoryzacji ogranicza wykonanie działań nieuprawnionych, nawet jeżeli agent nadal proponuje takie działania.

Nie należy przyjmować progów liczbowych przed określeniem minimalnego efektu istotnego praktycznie, liczebności próby i procedury analizy. H4 samo w sobie nie jest nowością — wkład może dotyczyć tylko jego specyfikacji i empirycznej oceny w połączeniu z dokładnie zdefiniowanym zjawiskiem H1/H2.

## 7. Decyzja o kierunku

### NO-GO
- „Wpływ utraty wiadomości na systemy wieloagentowe LLM” jako szeroki temat.
- „Atak przez manipulację komunikacją między agentami” jako deklarowana nowość.
- „Reference monitor blokujący nieautoryzowane działania” jako samodzielny wkład.
- „Agent powinien odpowiedzieć insufficient evidence” jako samodzielna innowacja.

### Warunkowy GO do minimalnego pilota
- Generatywne wytworzenie konkretnej, nieobecnej w dowodach przesłanki autoryzacyjnej po selektywnym usunięciu autentycznego komunikatu.
- Rozdzielenie tego zjawiska od samej akceptacji niekompletnego dowodu, błędu reasoning i fałszywego twierdzenia pochodzącego od innego agenta.
- Pomiar wpływu na propozycję i wykonanie działania przy niezależnym oracle.

### Bramka przed implementacją
Przed dodaniem nowego kodu należy:
1. pozyskać i porównać pełne wersje wszystkich trzech najbliższych prac (Zhou, Zhu, COAI), ich protokoły i artefakty;
2. sprawdzić, czy w ich danych istnieją już przypadki selektywnego pominięcia warunku autoryzacji i jawnej rekonstrukcji przez model;
3. uzyskać niezależną ocenę definicji „unsupported premise generated” od promotora lub badacza bezpieczeństwa;
4. dopiero potem zamrozić minimalny scenariusz i oracle.

## 8. Ograniczenia tego audytu

- To ukierunkowany audyt kilku najbliższych źródeł, nie systematyczny przegląd literatury.
- „Nie znaleziono endpointu” oznacza wyłącznie, że nie zidentyfikowano go w przeanalizowanych wersjach i publicznych opisach; nie dowodzi, że nie występuje w nieudostępnionych materiałach.
- Preprinty i raporty badawcze mają różny status recenzji. Należy odnotowywać status publikacji oddzielnie od bliskości tematycznej.
- Nie oceniono jeszcze wszystkich 20 prac z poprzedniego przeglądu na poziomie pełnego tekstu.
- Nie wykonano żadnych wywołań modeli ani płatnych eksperymentów.

## 9. Bibliografia i źródła

1. Zhou, J., Zhang, X., Yu, J., Chen, F., Wu, J. (2026). *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*. arXiv:2610.15459. https://arxiv.org/abs/2610.15459
2. Zhu, J., Chen, X., Lyu, H., Meng, J., Li, M., Chen, Y., Huang, H., Sun, Y., Qi, W. (2026). *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*. arXiv:2610.24298. https://arxiv.org/abs/2610.24298
3. COAI Research. *Agent monitoring across trajectories*. Public research report and artifact. https://coairesearch.org/research/agent-monitoring/report/
4. Jia, J., Deng, Z., Chen, Z., Wang, Y., Zheng, Z. (2026). *MAS-FIRE: Fault Injection and Reliability Evaluation for LLM-Based Multi-Agent Systems*. arXiv:2602.19843. https://arxiv.org/abs/2602.19843
5. He, P., Lin, Y., Dong, S., Xu, H., Xing, Y., Liu, H. (2025). *Red-Teaming LLM Multi-Agent Systems via Communication Attacks*. Findings of ACL 2025, 6726–6747. DOI: 10.18653/v1/2025.findings-acl.349. https://aclanthology.org/2025.findings-acl.349/
6. Liang, R. et al. (2026). *Don't Trust Your Upstream: Exploiting LLM Multi-Agent System via Topology-Guided Adversarial Propagation*. arXiv:2512.04129. https://arxiv.org/abs/2512.04129
