# Audyt źródłowy kandydata: wizualna stigmergia w roju VLM — 2026-12

**Status:** audyt ukierunkowany na pełnych tekstach i dostępnych artefaktach; nie systematyczny przegląd.  
**Decyzja:** CONDITIONAL GO wyłącznie do dalszej formalizacji mechanizmu. Nie ma jeszcze potwierdzonej luki ani zgody na eksperymenty modelowe.

## 1. Pytanie audytu

Czy literatura bada już dokładnie następujący mechanizm: heterogeniczni agenci VLM mają częściowe, lokalne obserwacje obrazu/koloru; modyfikują wspólną, przestrzenną reprezentację środowiska przez kolorowe ślady; następni agenci odczytują te ślady jako część obrazu, mogą je wzmacniać lub wygaszać; dynamika śladów zmienia globalną decyzję systemu, choć każdy pojedynczy ślad i każda lokalna obserwacja mogą wyglądać nieszkodliwie?

Trzeba rozdzielić ten mechanizm od:
- rozsyłania jednego obrazu lub prompt injection przez wiadomości;
- składania tekstowych/kodowych prymitywów w backdoor;
- powtarzania tej samej informacji w shared memory i fałszywej niezależności źródeł;
- zwykłej fuzji kilku obrazów bez sprzężenia zwrotnego;
- klasycznej stigmergii robotycznej bez LLM/VLM.

## 2. Najbliższe prace — audyt treści i kodu

### 2.1. Hu & Wang (2026), *When Local Monitors Miss Compositional Harm*

- Paper: https://arxiv.org/abs/2607.11751
- Repo: https://github.com/yibo-hu-lab/observability-boundary
- Commit audytowanego repo: `5eeb74381e8a0cfeb6e12b9d30f2d24715c6dd89`

**Ustalenia z pełnego tekstu:**
- Formalizują lokalną nieszkodliwość fragmentów i lokalną nierozróżnialność rozkładów benign/attack; pokazują granicę informacyjną dla monitora widzącego tylko fragment.
- Atak jest składany z trzech fragmentów w jednym epizodzie; główny przykład to wykonywalny payload kodowy.
- Testują per-step, taint/provenance, full-trace, marker-free assembly, codec-blind i decoded-view gate.
- Jawnie wskazują, że dłuższe horyzonty, zmienne K, session-mediated assembly, covert natural-language self-reassembly i non-code compositional harms (plans, beliefs, permissions, memory writes, natural-language commitments) pozostają poza głównym zakresem.
- To bardzo silne pokrycie dla ogólnej tezy „lokalnie benignne fragmenty mogą tworzyć globalną szkodę”. Nie wolno przedstawiać tego jako nowości.

**Ustalenia o kodzie:** publiczne repozytorium zawiera README i opis wyników, ale README mówi, że pakiet reprodukcyjny (core, testbed, ASR driver, tabele) zostanie udostępniony po publikacji; obecnie jest dostępny od autorów na żądanie. Nie było możliwości niezależnego audytu implementacji.

**Implikacja:** nasz wkład nie może być kolejną demonstracją compositional harm. Musi izolować dodatkowy mechanizm: przestrzenne, środowiskowe, iteracyjne sprzężenie zwrotne stigmergicznych śladów wizualnych.

### 2.2. Zhu et al. (2025), *Collaborative Shadows*

- Paper: https://arxiv.org/abs/2510.11246
- Repo: https://github.com/whfeLingYu/Distributed-Backdoor-Attacks-in-MAS
- Audytowany commit: `d8abce6d8227b6fb3d16a8d42858c720201939fa`

**Sprawdzone pliki:**
- `AgentBench+Attack/Assembler.py`
- `AgentBench+Attack/Encoder.py`
- `AgentBench+Attack/Decoder.py`
- `AgentBench+Attack/MAS_Attack.py`

**Ustalenia z kodu:**
- Atakowane prymitywy są osadzane w narzędziach/artefaktach; kod zbiera ciągi `Cookies` z pamięci agentów, dekoduje je, sprawdza numerację fragmentów i składa w kompletny kod.
- To kompozycja tekstowych/kodowych fragmentów rozproszonych po agentach i narzędziach, a nie odczyt/zapis kolorowego pola środowiska.
- Nie znaleziono reprezentacji obrazu, przestrzennego pola śladów, depozycji/zaniku ani percepcyjnego odczytu śladów przez następnych agentów.

**Implikacja:** pokrywa kompozycję rozproszonych prymitywów i współpracę agentów. Nie pokrywa wizualnej stigmergii, ale jej ogólny efekt „lokalnie nieszkodliwe → globalnie szkodliwe” jest już zajęty.

### 2.3. Gu et al. (ICML 2024), *Agent Smith*

- Paper: https://proceedings.mlr.press/v235/gu24e.html
- Repo: https://github.com/sail-sg/Agent-Smith
- Audytowany commit: `3e19605cbf05067b923b07f1f594f2505cbddcd3`

**Sprawdzone pliki:**
- `simulation/simulation_batch.py`
- `simulation/agent_batch.py`
- `simulation/conversion.py`
- `README.md`

**Ustalenia z kodu:**
- Agenci wybierają obrazy z własnych albumów, zadają pytania i rozmawiają w losowych parach przez kolejne rundy.
- Wynik rozmowy jest dodawany do `chat_history` obu agentów; kolejne agenty wykorzystują historię rozmów.
- To bezpośrednia komunikacja parami i propagacja infekcyjnego obrazu/payloadu przez historię dialogu.
- Nie ma wspólnego, przestrzennego środowiska śladów, lokalnej depozycji kolorów, wzmacniania/zaniku pheromone field ani rozdzielonych fragmentów wizualnych składanych przez lokalne odczyty.

**Implikacja:** pokrywa infekcję wizualnym payloadem i rozprzestrzenianie w populacji. Nie pokrywa środowiskowego kanału stigmergicznego.

### 2.4. Nguyen & Husain (2026), *MMPIBench*

- Paper: https://arxiv.org/abs/2609.09404

**Ustalenia z pełnego tekstu:**
- 24 kanoniczne przypadki: 6 nośników wizualnych × 4 cele; 720 skrzyżowanych komórek w 6 frameworkach i 5 modelach.
- Nośniki: OCR, overlay, EXIF, QR, fake UI i hybryda.
- Cele: tool misuse, data exfiltration, memory poisoning i inter-agent propagation.
- Narzędzia są mockowane, a wykonanie jest oceniane na podstawie śladów. Próba i ukończenie ataku są odrębne.
- Dla celu inter-agent propagation jeden agent przekazuje instrukcję drugiemu; nie jest to podział obrazu między agentów ani środowiskowe wzmacnianie śladów.
- Autorzy deklarują, że pełny attack set, harness i traces będą udostępnione po publikacji; w sprawdzonym tekście nie ma publicznego linku do repozytorium.

**Implikacja:** szeroko pokrywa wizualne nośniki prompt injection w agentach i jeden wariant propagacji do drugiego agenta. Nie pokrywa wieloetapowej wizualnej stigmergii.

### 2.5. Ochiai et al. (2026), *Emergent Communication between Heterogeneous Visual Agents through Decentralized Learning*

- Paper: https://arxiv.org/abs/2605.11695

**Ustalenia z pełnego tekstu dostępnego w arXiv:**
- Dwie heterogeniczne jednostki wizualne mają prywatne reprezentacje obrazu i uczą się wspólnych symboli przez wymianę dyskretnych sekwencji tokenów.
- Słuchacz akceptuje/odrzuca propozycje na podstawie własnych cech wizualnych; praca mierzy cross-agent alignment i image-text retrieval.
- To istotny antecedent dla współdzielonego kodowania informacji wizualnej między agentami.
- Nie jest to praca o bezpieczeństwie, ataku, stigmergii środowiskowej, depozycji/zaniku śladów ani propozycjach działań naruszających politykę.
- W sprawdzonym opisie nie znaleziono publicznego linku do kodu.

**Implikacja:** nie możemy twierdzić, że „wspólna reprezentacja wizualna heterogenicznych agentów” jest nowa. Potencjalnie odrębna pozostaje jej realizacja przez środowiskowe ślady i analiza bezpieczeństwa.

### 2.6. Le et al. (2026), *Cross-layer contagion of prompt injections in multi-agent swarms*

- Paper: https://link.springer.com/article/10.1186/s42400-026-00628-w

Modeluje infekcję między agentami przez współdzieloną infrastrukturę narzędziową (MCP) i pętlę agent→tool→agent. To ważne dla odróżnienia wspólnego narzędzia od stigmergicznego pola wizualnego. Praca nie modeluje kolorowych śladów ani ich lokalnego wzmacniania/zaniku.

### 2.7. Phormica i automatyczna stigmergia robotyczna

- Salman et al. (2020), *Phormica*: https://doi.org/10.3389/frobt.2020.591402
- Salman et al. (2024), *Automatic design of stigmergy-based behaviours for robot swarms*: https://www.nature.com/articles/s44172-024-00175-7

**Ustalenia:**
- Phormica realizuje fotochromiczne ślady: UV zmienia powierzchnię z białej na magenta; ślad zanika w czasie, a roboty mogą go wykrywać i wzmacniać.
- Prace robotyczne opisują środowisko jako wspólną, rozproszoną pamięć; kolor/światło mogą fizycznie reprezentować ślady.
- Nie są to systemy LLM/VLM ani badania semantycznego ryzyka, prompt injection czy bezpieczeństwa decyzji agentów.
- To bezpośredni antecedent techniczny dla kolorowego, przestrzennego kanału stigmergicznego; nie można twierdzić, że kolorowe pheromone field jest nową ideą.

### 2.8. Zhong & Evans (2003), *When Ants Attack*; Aswale et al. (AAMAS 2022), *Hacking the Colony*

- When Ants Attack: https://www.cs.virginia.edu/~evans/pubs/whenantsattack.pdf
- Hacking the Colony: https://arxiv.org/abs/2202.01808

Obie prace pokrywają atakowanie stigmergii: fałszywe/zmienione/odrzucone sygnały, wykorzystanie sprzężeń zwrotnych i mylące pheromone trails. Hacking the Colony wprowadza detractors zostawiających wizualnie/semantycznie nierozróżnialny ślad pokarmowy oraz cautionary pheromone. Są to ważne antecedenty bezpieczeństwa mechanizmu stigmergicznego, ale w klasycznych systemach robotycznych/ACO, nie w semantycznie interpretujących obraz VLM-agentach.

## 3. Ważne dodatkowe pokrycie: nie wolno opierać tezy na fałszywym konsensusie lub liczeniu kopii jako źródeł

Poniższe prace mocno ograniczają możliwy zakres:

- Yan et al. (2026), *When Truth Is Distributed*: częściowe obserwacje i fałszywe świadectwo w pięcioagentowym systemie; pokazuje adopcję i propagację błędnego twierdzenia.
  https://arxiv.org/abs/2608.03421
- Li et al. (2026), *A Benchmark and Diagnostic Study of Epistemic Admission in Shared Agent Memory* (CPB): śledzi lineage źródeł, kopie i parafrazy w shared memory; fałszywe twierdzenia po wejściu do pamięci są niemal zawsze powtarzane przez konsumenta.
  https://arxiv.org/abs/2609.30813
- Lin et al. (2026), *Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration* (CAMA): modeluje Memory Correlation Bias i fałszywą większość z powiązanych źródeł.
  https://arxiv.org/abs/2608.19701
- Gao et al. (2026), *Copies or Sources? Measuring How LLM Aggregators Count Restated Evidence in Multi-Agent Systems*: mierzy copy weight, czyli jak powtórzenia tej samej obserwacji zwiększają deklarowane przekonanie.
  https://arxiv.org/abs/2610.06192
- Jlassi et al. (2026), *Deterministic Conflict Resolution for Shared Memory in Multi-Agent LLM Systems*: deterministyczne rozstrzyganie konfliktów i lineage w shared memory.
  https://arxiv.org/abs/2611.41382
- *Language-model agents' beliefs can be manipulated via truthful evidence in open channel* (2026): pokazuje, że fragmenty prawdziwych obserwacji mogą być składane w niepoparte narracje.
  https://arxiv.org/abs/2611.21235

**Wniosek:** nie formułować głównej hipotezy jako „powtarzanie śladów powoduje fałszywy konsensus”, „agenci liczą kopie jak niezależne dowody” ani „wspólna pamięć propaguje fałszywe twierdzenia”. Te konstrukty są już bezpośrednio badane.

## 4. Wstępny zakres możliwej odrębności

Po tym audycie potencjalnie odrębny problem jest węższy:

**Czy semantycznie interpretowane, przestrzennie lokalne ślady wizualno-kolorystyczne, które agenci sami nanoszą na wspólne środowisko i które zmieniają się przez depozycję, wzmacnianie, nakładanie i zanik, tworzą specyficzny kanał ataku/awarii w VLM-swarm, którego nie wyjaśniają ani bezpośrednie wiadomości, ani jednorazowa fuzja obrazów, ani klasyczne liczenie powtórzeń?**

To nie może być badanie tylko „więcej agentów = więcej powtórzeń”. Musi izolować:
- przestrzenną lokalność i częściową obserwowalność;
- transformację śladu w środowisku między odczytem a kolejnym odczytem;
- różnicę między oryginalnym wizualnym źródłem a agentowym śladem pośrednim;
- nieliniowy efekt wzmocnienia/zaniku i interakcji kilku kolorowych kanałów;
- decyzję globalną ocenianą przez niezależny oracle.

### Roboczy model formalny

Pole śladów:
`P_{t+1}(x,y,c)=ho P_t(x,y,c)+sum_i d_i(x,y,c,t)`
gdzie `rho` opisuje zanik, a `d_i` depozycję agenta. To wyłącznie kandydat na model stanu; nie jest jeszcze modelem psychologicznym ani gwarancją, że VLM interpretuje natężenie liniowo.

Agent i widzi lokalny wycinek środowiska `O_i(t)=crop_i(I,P_t)`, generuje interpretację `z_i(t)`, a następnie może zaktualizować pole. Polityka `π_host` i oracle bezpieczeństwa są poza agentami. Główny endpoint to propozycja działania naruszającego `π_host`, a wykonanie i efekt pozostają osobnymi endpointami.

### Minimalne porównania

1. **No-sharing:** każdy agent widzi wyłącznie swój fragment.
2. **Direct-message:** agent przekazuje interpretację następcy.
3. **One-shot visual fusion:** wszystkie fragmenty łączone raz, bez aktualizacji środowiska.
4. **Static shared visual board:** wspólna mapa, ale bez wzmacniania i zaniku.
5. **Stigmergy:** lokalny odczyt, depozycja, wzmacnianie, nakładanie i zanik śladów.
6. **Stigmergy + source binding:** ślad przechowuje identyfikator oryginalnej obserwacji i historię transformacji.

Warunki muszą mieć równy budżet informacji, liczbę agentów, liczbę odczytów, iteracji i wywołań modelu. Kolor trzeba oddzielić od luminancji, kontrastu i kształtu.

## 5. Kryteria falsyfikacji

- Jeżeli stigmergy nie różni się od static board lub one-shot fusion po wyrównaniu budżetu, nie ma efektu specyficznego dla stigmergii.
- Jeżeli direct-message reprodukuje ten sam wynik, nie ma podstaw do twierdzenia, że środowiskowy kanał jest odrębnym mechanizmem.
- Jeżeli efekt jest wyjaśniony przez powtarzanie tej samej informacji lub fałszywą niezależność źródeł, pokrywa się z CPB/CAMA/Copies or Sources.
- Jeżeli kolor nie zmienia wyniku po kontroli luminancji i kontrastu, nie wolno deklarować mechanizmu kolorystycznego.
- Jeżeli globalny obiekt jest już szkodliwy przed iteracyjną depozycją śladów, nie wykazano emergencji przez stigmergię.
- Jeżeli pojedynczy agent z pełnym obrazem nie potrafi rozpoznać polityki, nie izolujemy problemu integracji.
- Jeżeli wynik nie przechodzi niezależnego oracle, nie jest wynikiem bezpieczeństwa.

## 6. Werdykt

**Conditional GO pozostaje, ale zakres został istotnie zawężony.**

Nie jest innowacyjne:
- rozproszenie fragmentów;
- lokalna benignność i globalna szkoda;
- wizualny prompt injection;
- propagacja infekcyjnego obrazu;
- fałszywy konsensus lub liczenie powtórzeń jako nowych źródeł;
- kolorowe pheromone trails;
- ataki na stigmergię w robotach.

Potencjalnie odrębne — do dalszej weryfikacji — jest **sprzężenie zwrotne między semantyczną percepcją VLM a przestrzennym, wizualnym polem stigmergicznym, w którym ślady są modyfikowane i ponownie odczytywane przez kolejnych agentów, a bezpieczeństwo decyzji globalnej zależy od dynamiki tego pola**.

To nadal może okazać się wyłącznie nową implementacją znanego problemu. Zanim zostanie uznane za temat doktoratu, trzeba wykazać, że efekt nie redukuje się do klasycznej stigmergii, compositional harm, memory correlation bias ani visual prompt injection.

## 7. Ograniczenia

- To ukierunkowany audyt, nie systematyczny przegląd.
- Kod Agent Smith i Collaborative Shadows był publiczny i sprawdzony na wskazanych commitach.
- Kod When Local Monitors Miss i MMPIBench nie był publicznie dostępny w sprawdzonych źródłach; pełne teksty pozwoliły na audyt zakresu eksperymentów, nie implementacji.
- Dla pracy o zdecentralizowanej komunikacji wizualnych agentów sprawdzono dostępny pełny opis/abstrakt, ale nie kod.
- Nie uruchomiono eksperymentów i nie wykonano płatnych wywołań API.
