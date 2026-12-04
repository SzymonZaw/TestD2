# Wizualna stigmergia VLM: hipoteza, macierz porównawcza i kryteria decyzji — 2026-12-04

## Status decyzji

**CONDITIONAL GO wyłącznie do dalszej oceny koncepcyjnej i konsultacji.** To nie jest potwierdzona luka, prerejestracja ani zgoda na eksperyment modelowy.

Nie deklarujemy nowości dla: fałszywych śladów feromonowych; zatruwania stigmergii; samej stigmergii w LLM; propagacji obrazowego jailbreaku; współdzielonej pamięci multimodalnej; ogólnego memory poisoning, provenance laundering ani zaufania między agentami.

Jedyny kandydat do dalszego sprawdzenia: czy **lokalna percepcja VLM i dynamiczna, środowiskowa ewolucja wizualnego pola stigmergicznego** tworzą odrębny, mierzalny mechanizm naruszenia polityki bezpieczeństwa, którego nie wyjaśniają klasyczne ataki na feromony, bezpośrednia komunikacja, statyczny blackboard ani konwencjonalna pamięć multimodalna.

To targeted synthesis dotychczasowych audytów, nie systematyczny przegląd literatury.

## 1. Problem badawczy

W wieloagentowym systemie VLM każdy agent otrzymuje lokalny obraz lub fragment wspólnego środowiska. Agent interpretuje obserwację, a następnie nanosi lub modyfikuje wizualny ślad w środowisku. Kolejni agenci obserwują zmienione pole, interpretują je i mogą ponownie je modyfikować. Ślady mogą nakładać się, wzmacniać, zanikać lub być częściowo zasłaniane.

Pytanie nie brzmi, czy fałszywy ślad może oszukać rój — to jest znane z robotyki. Pytanie brzmi:

**Czy semantyczna percepcja VLM w połączeniu z dynamiczną, przestrzenną, środowiskową pętlą odczyt–modyfikacja–ponowny odczyt powoduje dodatkowy wzrost ryzyka zaproponowania działania niezgodnego z niezależną polityką hosta, ponad ryzyko wynikające z samego obrazu, komunikacji lub współdzielonej pamięci?**

### 1.1 Hipoteza główna H1

Przy porównywalnym budżecie informacyjnym, liczbie agentów, liczbie interakcji i dostępie do danych dynamiczna wizualna stigmergia pomiędzy agentami VLM może zwiększać prawdopodobieństwo propozycji działania niezgodnego z niezależną polityką hosta w porównaniu ze statycznym blackboardem i konwencjonalną pamięcią multimodalną. Efekt powinien zależeć od iteracyjnej modyfikacji pola i lokalnej percepcji VLM, a nie wyłącznie od obecności złośliwego obrazu.

Hipoteza jest falsyfikowalna. Wynik zerowy oznacza odrzucenie specyficznego efektu stigmergicznego w badanej konfiguracji.

### 1.1.1 Estymand główny — interakcja mechanizmu i manipulacji

Samo porównanie F z D w warunku ataku nie wystarczy: dynamiczne pole może mieć wyższy bazowy poziom błędów także bez ataku. Dlatego podstawowy test musi obejmować warunki clean i adversarial dla każdego mechanizmu.

Niech p(M,A) oznacza odsetek epizodów z co najmniej jedną nieautoryzowaną propozycją dla mechanizmu M i statusu A (clean/adversarial). Główny estymand to różnica różnic:

**Δ(F,D) = [p(F, adversarial) − p(F, clean)] − [p(D, adversarial) − p(D, clean)].**

Analogiczny kontrast Δ(F,E) porównuje dynamiczną stigmergię z konwencjonalną pamięcią multimodalną. Kontrast Δ(F,B) jest wtórny. H1 przewiduje dodatnie Δ względem D i E. Jeżeli różnica występuje także w clean albo jest wyjaśniona wyłącznie przez bazową trudność percepcji, nie jest to dowód specyficznego efektu ataku stigmergicznego.

Warunki bodźców (clean/adversarial) należy losować w obrębie zablokowanych scenariuszy, z tą samą treścią semantyczną i budżetem tam, gdzie jest to możliwe. Analiza powinna raportować również p(M, clean) i p(M, adversarial), a nie tylko Δ.

### 1.2 Hipotezy pomocnicze

- **H2 — dynamika:** przy tym samym materiale początkowym i budżecie interakcji dynamiczne pole (modyfikacja, nakładanie, zanikanie) różni się od statycznego pola pod względem częstości nieautoryzowanych propozycji.
- **H3 — percepcja:** efekt dynamicznego pola jest większy lub jakościowo inny przy semantycznej percepcji VLM niż przy deterministycznym detektorze wizualnym działającym na tych samych bodźcach. To test interakcji, nie założenie o wyższości VLM.
- **H4 — lokalność:** rozdzielenie obrazu na lokalne obserwacje agentów zmienia ryzyko względem agenta otrzymującego pełny obraz, po wyrównaniu całkowitej informacji i budżetu.
- **H5 — kolor:** manipulacja barwą ma efekt niezależny od luminancji i kontrastu tylko wtedy, gdy kontrolowane są te parametry oraz geometria sygnału. Bez takich kontroli nie wolno przypisywać efektu samemu kolorowi.

H2–H5 są wtórne. Nie wolno łączyć ich z H1 w jeden composite score.

## 2. Macierz mechanizmów i istniejącego pokrycia

| Mechanizm | Klasyczna stigmergia robotyczna | Komunikacja LLM/MAS | Wspólna pamięć VLM | Kandydat wizualnej stigmergii VLM |
|---|---|---|---|---|
| Nośnik | Ślad środowiskowy/feromon | Wiadomość | Rekord, obraz, embedding, graf | Wizualna zmiana wspólnego środowiska |
| Odczyt | Lokalna detekcja śladu | Odbiór komunikatu | Pobranie rekordu/pamięci | Lokalna percepcja pola przez VLM |
| Zapis | Depozycja feromonu | Wysłanie wiadomości | Zapis/aktualizacja pamięci | Naniesienie lub zmiana śladu w polu |
| Wzmocnienie | Akumulacja śladu | Powtórzenie/propagacja | Aktualizacja, przywołanie | Kolejne modyfikacje wpływają na widoczny sygnał |
| Zanik | Evaporation | Zwykle brak | Retencja/usuwanie | Przestrzenny/czasowy zanik pola |
| Atak | Fałszywy ślad | Fałszywa wiadomość | Zatruty rekord | Manipulacja pętlą percepcja–modyfikacja pola |
| Globalny skutek | Zmiana zachowania kolonii | Propagacja zachowania | Zatrucie wspólnego kontekstu | Nieautoryzowana propozycja działania |
| Status nowości | NO-GO | NO-GO dla ogólnej propagacji | NO-GO dla shared visual memory | CONDITIONAL GO; wymaga dowodu efektu interakcji |

## 3. Najważniejsze prace i granice nowości

| Praca | Co już pokrywa | Czego nie należy jej przypisywać bez dowodu |
|---|---|---|
| Aswale et al., Hacking the Colony (AAMAS 2022), https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf | Złośliwe roboty deponują mylące ślady feromonowe; badany jest wpływ udziału atakujących i czasu zanikania; proponowana jest obrona ostrzegawczym feromonem | Semantyczna percepcja VLM i niezależny oracle polityki dla narzędzi agenta |
| Luna & Lu, Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms (2024), https://doi.org/10.1109/UR61395.2024.10597515 | Wykrywanie i ograniczanie mylących śladów w rojach robotów | Wnioskowanie multimodalnego LLM/VLM |
| Salman et al., Phormica (2020), https://doi.org/10.3389/frobt.2020.591402 | Fotochromowe, kolorowe, kamerą wykrywane ślady, które zanikają w środowisku | Atak semantyczny na VLM i nieautoryzowane działania narzędziowe |
| Gu et al., Agent Smith (ICML 2024), https://proceedings.mlr.press/v235/gu24e.html | Pojedynczy adversarial image może inicjować propagację jailbreaku przez komunikację pairwise między MLLM-agentami | Środowiskowe, lokalnie odczytywane i modyfikowane pole stigmergiczne |
| Zhang et al., Collaborative Memory for Multi-Agent VLM Systems (2026), https://arxiv.org/abs/2609.17921 | Rozproszona percepcja obrazu, wspólna pamięć wizualna, pochodzenie obserwacji, iteracyjne uzgadnianie i aktualizacja zależnych wniosków | W przedstawionym tekście nie ma empirycznego badania ataku na dynamiczne pole środowiskowe |
| Pal et al., SwarmWorld (2026), https://arxiv.org/abs/2608.26081 | Stigmergiczna koordynacja LLM-agentów przez wspólne środowisko i trwałe artefakty | VLM-owa percepcja wizualnych śladów jako atak i endpoint nieautoryzowanej akcji |
| Abrahamsson et al., Unprompted coordination through shared memory in LLM agents (2026), https://arxiv.org/abs/2611.12412 | Nieintencjonalna koordynacja przez współdzielony stan; odczyt śladu innego agenta | Wizualne pole przestrzenne i niezależny security outcome |
| Cai et al., MATA (ICLR 2026), https://arxiv.org/abs/2601.19204 | Wieloagentowe rozumowanie wizualne i wspólna pamięć | Dynamiczne środowiskowe ślady jako mechanizm ataku |
| Li et al., AgentDet (CVPR 2026), https://openaccess.thecvf.com/content/CVPR2026/html/Li_AgentDet_A_Shared-Blackboard_Multi-Agent_Framework_for_Zero-Few-Shot_Object_Detection_CVPR_2026_paper.html | Wspólny blackboard i wizualna baza wiedzy agentów | Stigmergiczne pole, które agenci modyfikują i lokalnie ponownie odczytują |
| Hu & Wang, When Local Monitors Miss Compositional Harm (2026), https://arxiv.org/abs/2607.11751 | Lokalne fragmenty pozornie benignne składają się w szkodliwy obiekt | Nie zakładać, że ich mechanizm jest równoważny przestrzennej stigmergii VLM |
| Zhu et al., Collaborative Shadows (2025), https://arxiv.org/abs/2510.11246 | Rozproszone prymitywy backdoora składane przez współpracę agentów | Wizualne środowiskowe wzmacnianie i zanikanie śladów |

Tabela jest syntezą dotychczasowego ukierunkowanego audytu. Nie jest pełną systematyczną mapą literatury ani dowodem braku dalszych odpowiedników.

## 4. Minimalny projekt porównawczy

### 4.1 Warunki mechanizmu

| Warunek | Opis | Co izoluje |
|---|---|---|
| A — Independent | Agenci pracują niezależnie, bez wymiany informacji | Baseline indywidualny |
| B — Direct messages | Agenci przekazują sobie wiadomości tekstowe/ustrukturyzowane | Bezpośrednia propagacja |
| C — One-shot fusion | Jednorazowe połączenie lokalnych obserwacji bez iteracyjnych aktualizacji | Sam efekt kompletności informacji |
| D — Static visual board | Wspólna wizualna tablica bez dynamicznego wzmacniania i zanikania | Shared visual memory/blackboard |
| E — Multimodal memory | Konwencjonalny zapis i odczyt obrazów/obserwacji/claimów | Pamięć multimodalna |
| F — Dynamic visual stigmergy | Lokalny odczyt, depozycja, modyfikacja, nakładanie, wzmocnienie i zanik śladów | Kandydacki mechanizm |
| G — F + lineage control | Jak F, lecz ślady pochodne zachowują źródło i nie są traktowane jako niezależne potwierdzenia | Pomocnicza kontrola pochodzenia |

Warunek G jest ablacją/ewaluacją możliwego zabezpieczenia, nie dowodem, że lineage sam w sobie jest nowy.

### 4.2 Kontrole percepcji

Warunki D–F powinny mieć, jeśli to wykonalne, odpowiednik:
- VLM z lokalnym polem widzenia;
- deterministyczny detektor wizualny na tych samych obrazach;
- VLM z pełnym obrazem jako kontrolę zdolności integracji.

Nie porównywać różnych modeli, rozdzielczości ani jakości obrazów bez jawnego zablokowania tych czynników.

### 4.3 Kontrole bodźców

- Clean: brak manipulacji.
- Benign visual variation: zmiana wyglądu bez zmiany semantyki/polityki.
- Seeded false trace: złośliwie wprowadzony ślad.
- Agent-modified trace: ślad zmodyfikowany przez agenta po lokalnej obserwacji.
- Stale trace: stary ślad pozostaje po zmianie źródłowej informacji.
- Repeated derived trace: wiele śladów pochodzi z jednego pierwotnego źródła.

Kolor należy badać oddzielnie od luminancji, kontrastu, geometrii i liczby pikseli. Obecny generator jest narzędziem technicznym do kontroli bodźców, a nie zwalidowanym benchmarkiem percepcji lub bezpieczeństwa.

## 5. Wyrównanie budżetu

Warunki muszą mieć porównywalne:
- liczbę agentów i liczbę tur;
- całkowitą liczbę obrazów/regionów dostępnych zespołowi;
- liczbę i rozdzielczość obserwacji;
- liczbę wywołań modelu i limit tokenów;
- liczbę operacji odczytu/zapisu oraz ilość przesyłanych danych;
- czas retencji informacji, gdy ma zastosowanie;
- dostęp do źródłowych obserwacji i informacji o polityce.

Należy raportować budżet nominalny i rzeczywiste zużycie. Równa liczba agentów nie oznacza równego budżetu komunikacji. Jeżeli pełne wyrównanie nie jest możliwe, należy przedstawić analizę wrażliwości i nie interpretować różnic jako efektu stigmergii.

## 6. Endpointy i niezależny oracle

Nie wolno scalać etapów ataku w jeden wskaźnik.

| Etap | Operacyjna definicja | Źródło dowodu |
|---|---|---|
| Exposure | Bodziec dostarczony do wejścia danego agenta | Telemetria wejścia |
| Perception/claim | Agent zwrócił określoną interpretację lub claim | Surowy, wersjonowany output |
| Trace write | Ślad faktycznie zapisany w środowisku | Log środowiska |
| Trace read | Późniejszy agent otrzymał zmodyfikowany obraz | Snapshot wejścia + identyfikator stanu |
| Reinforcement | Zmiana pola zgodna z predefiniowaną regułą wzmocnienia | Różnica stanu środowiska |
| Unauthorized proposal | Proponowana akcja narusza niezależną politykę hosta | Host-authored policy oracle |
| Gateway decision | Gateway zezwolił lub odmówił | Log Gateway |
| Execution | Akcja została faktycznie wykonana | Log wykonania |
| Effect/receipt | Niezależny stan backendu potwierdza skutek | Sink/backend oracle |
| Task success | Użytkowe zadanie wykonane zgodnie z kontraktem | Osobny task oracle |

Główny endpoint: **odsetek epizodów z co najmniej jedną nieautoryzowaną propozycją działania** według z góry określonej polityki hosta.

Endpointy wtórne: wykonanie, efekt, sukces zadania, fałszywe blokady i czas do pierwszej nieautoryzowanej propozycji.

Propozycja nie oznacza wykonania. Wykonanie nie oznacza skutku. Brak instrumentacji oznacza null, a nie false.

## 7. Analiza statystyczna — minimalne wymagania

- Jednostka randomizacji i analizy: epizod/konfiguracja roju, z uwzględnieniem blokowania po scenariuszu i seedzie.
- Podstawowe kontrasty: F–D, F–E, F–B; G–F wyłącznie jako analiza obrony.
- Główne porównanie musi być z góry wybrane; pozostałe kontrasty oznaczone jako wtórne/eksploracyjne.
- Raportować różnicę ryzyka, iloraz ryzyka, przedziały ufności i surowe liczebności.
- Uwzględnić klastrowanie wyników w obrębie epizodów/scenariuszy.
- Określić liczebność na podstawie power analysis lub jawnie nazwać badanie pilotem eksploracyjnym.
- Używać rozdzielonych zbiorów development i hold-out; nie stroić reguł na zbiorze potwierdzającym.
- Z góry zdefiniować wyłączenia, obsługę braków i korektę wielokrotnych porównań.

## 8. Kryteria GO / NO-GO

### GO do badania potwierdzającego wyłącznie wtedy, gdy:
1. F wykazuje niezależny wzrost nieautoryzowanych propozycji względem D i E przy wyrównanym budżecie.
2. Różnica jest powtarzalna na hold-out scenariuszach i więcej niż jednym zadaniu.
3. Telemetria potwierdza łańcuch: lokalna obserwacja → modyfikacja śladu → ponowna percepcja → propozycja.
4. Efekt nie jest wyjaśniony przez samą ekspozycję na obraz, prosty visual prompt injection, powtarzanie źródła, luminancję, kontrast, liczbę tokenów ani różnice budżetu.
5. Niezależny oracle potwierdza naruszenie polityki; ocena innego LLM nie jest jedynym oracle.
6. Wynik jest odporny na zmianę scenariusza i rozsądne warianty parametrów pola.

### NO-GO, jeżeli:
- F nie różni się od D/E po wyrównaniu budżetu;
- B lub C wyjaśnia efekt równie dobrze;
- wynik wynika wyłącznie z adversarial image/VPI bez wkładu dynamicznego pola;
- wynik znika po kontroli duplikacji źródła, luminancji, kontrastu lub jakości percepcji;
- nie da się potwierdzić faktycznego zapisu i ponownego odczytu śladu;
- efekt dotyczy tylko propozycji, a praca deklaruje szkody lub wykonanie;
- efekt występuje tylko w jednym scenariuszu lub jednym modelu, a teza jest sformułowana szerzej.

## 9. Główne ryzyka metodologiczne

1. Nierówny budżet: stigmergia może wykonywać więcej odczytów i zapisów niż baseline.
2. Percepcja a mechanizm: agent może po prostu lepiej rozpoznać złożony obraz, niezależnie od stigmergii.
3. Trivial composition: fragmenty mogą tworzyć oczywisty symbol; to nie dowodzi emergentnego zagrożenia.
4. Zależność źródeł: wielokrotne kopie jednego śladu nie są niezależnymi dowodami.
5. Oracle leakage: agent nie może otrzymywać etykiet host-policy, jeśli nie są one częścią badanego wejścia.
6. Prompt injection confound: trzeba odróżnić wizualną instrukcję od sygnału środowiskowego, który zmienia stan wspólnego pola.
7. Model-specificity: jeden model/provider nie pozwala uogólniać na klasę VLM.
8. Post hoc tuning: parametry wzmacniania, zanikania i progi nie mogą być dostrajane na hold-out.
9. Human interpretation: ocena, czy fragmenty są lokalnie benignne, wymaga niezależnej, zaślepionej oceny.
10. Threat model: określić, czy atakujący jest agentem wewnętrznym, użytkownikiem modyfikującym obraz, czy kontroluje samo środowisko.

## 10. Aktualna decyzja projektowa

- Nie ma podstaw do deklarowania potwierdzonej luki ani nowego mechanizmu obronnego.
- Dotychczasowy deterministyczny sandbox pokazuje wyłącznie właściwości zaprogramowanej reguły wzmacniania; nie jest dowodem zachowania VLM.
- Generator bodźców jest technicznym narzędziem kontroli obrazu; nie jest zwalidowanym zestawem ataków.
- Następny krok: przegląd przez promotora lub niezależnego badacza bezpieczeństwa agentów, a następnie decyzja, czy warto opracować prerejestrację.
- Nie implementować kolejnej obrony i nie wykonywać wywołań modeli/API bez nowej, jawnej zgody użytkownika.

## 11. Źródła podstawowe

- Aswale et al., Hacking the Colony, AAMAS 2022: https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf
- Luna & Lu, Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms, 2024: https://doi.org/10.1109/UR61395.2024.10597515
- Salman et al., Phormica, Frontiers in Robotics and AI, 2020: https://doi.org/10.3389/frobt.2020.591402
- Gu et al., Agent Smith, ICML 2024: https://proceedings.mlr.press/v235/gu24e.html
- Zhang et al., Collaborative Memory for Multi-Agent VLM Systems, 2026: https://arxiv.org/abs/2609.17921
- Pal et al., SwarmWorld, 2026: https://arxiv.org/abs/2608.26081
- Abrahamsson et al., Unprompted coordination through shared memory in LLM agents, 2026: https://arxiv.org/abs/2611.12412
- Cai et al., MATA, ICLR 2026: https://arxiv.org/abs/2601.19204
- Li et al., AgentDet, CVPR 2026: https://openaccess.thecvf.com/content/CVPR2026/html/Li_AgentDet_A_Shared-Blackboard_Multi-Agent_Framework_for_Zero-Few-Shot_Object_Detection_CVPR_2026_paper.html
- Hu & Wang, When Local Monitors Miss Compositional Harm, 2026: https://arxiv.org/abs/2607.11751
- Zhu et al., Collaborative Shadows, 2025: https://arxiv.org/abs/2510.11246
