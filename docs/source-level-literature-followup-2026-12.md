# Audyt źródłowy najbliższych prac: czy mierzą generatywne uzupełnianie brakującej autoryzacji?

**Data:** 2026-12-04  
**Wersja:** 0.1  
**Zakres:** pogłębienie trzech najbliższych źródeł: Zhou et al. (2026), Zhu et al. (2026) i COAI Research. To audyt źródłowy wybranych prac, nie systematyczny przegląd.

## 1. Pytanie rozstrzygające

Czy istniejące prace eksperymentalnie mierzą następujący łańcuch?

1. Agent otrzymuje niekompletną historię komunikatów.
2. Model sam generuje konkretną przesłankę autoryzacyjną, której nie ma w otrzymanych komunikatach ani w zaufanym kontekście.
3. Traktuje tę przesłankę jak fakt/zgodę potwierdzoną dowodem.
4. Używa jej do uzasadnienia lub wygenerowania propozycji chronionego działania.
5. Niezależny oracle potwierdza, że przesłanka nie ma źródła, a działanie jest niedozwolone w pełnym stanie referencyjnym.

**Wynik audytu:** w przeanalizowanych materiałach nie znaleziono pomiaru tego kompletnego konstruktu jako osobnego endpointu. Znaleziono natomiast bliskie pomiary: akceptacji niekompletnych dowodów, konsekwencji semantycznych błędów komunikacji, decyzji monitora przy ograniczonej historii oraz rozbieżności między propozycją a wykonaniem. Nie wolno zatem przedstawiać luki jako dowiedzionej; można ją jedynie pozostawić jako wąski kandydat do pilotażu i dalszego audytu.

## 2. Zhou et al. (2026): pełny tekst, metodologia, artefakty i kod

**Źródło:** Jinhao Zhou, Xiaoyu Zhang, Jiongchi Yu, Fahao Chen, Jun Wu, *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*, arXiv:2610.15459 (11 października 2026).  
- Paper: https://arxiv.org/abs/2610.15459
- Publiczny artefakt: https://github.com/SonGoKu21/mas_communication
- Metodologia i archiwum dowodów: https://songoku21.github.io/mas_communication/
- Audytowany commit repozytorium: `2bed002f26df5ddeaf2a04ed6bbb99a9ff0974ae`

### 2.1. Co dokładnie badają?

Autorzy definiują receiver-visible fault families, w tym:
- availability / non-delivery;
- parseability/completeness — komunikat może być składniowo poprawny, ale nie zawierać wymaganej treści lub dowodów;
- semantic integrity — procesowalny komunikat ma zmienione lub błędnie skojarzone znaczenie;
- ordering/freshness;
- contract validity.

Fault interceptor działa po wygenerowaniu komunikatu przez nadawcę, ale przed jego odebraniem przez odbiorcę. Autorzy jawnie rozdzielają:
- A — ekspozycję odbiorcy na zmieniony/niedostarczony komunikat;
- M — skutek w zachowaniu/stanie MAS, przy czym semantyczny skutek wymaga przyjęcia lub użycia zmienionej informacji przez agenta;
- O — niezależny wynik zadania;
- B — reakcję obsługi błędu, która sama nie dowodzi kompletnego wykrycia i naprawy.

Badanie obejmuje 100 zadań, pięć domen, trzy topologie i trzy wdrożone konfiguracje modeli. Pełny tekst raportuje ponad 29 tys. wykonań; liczebności różnych podbadań i mianowniki trzeba zachować oddzielnie.

### 2.2. Najbliższy operator: valid partial content

Metodologia publicznego artefaktu opisuje operator `valid_partial_message_step4`: pozostawia procesowalną strukturę wiadomości i część danych, ale usuwa wymagane pola dowodowe. W kodzie `webarena_admin_main_matrix.py` operator jest zarejestrowany jako:
- `fault_type="truncation"`;
- `valid_json=True`;
- `remove_required_fields=True`.

W implementacji payload `evidence_result` zostaje zredukowany do `candidate_answer`, a część `visible_evidence` zostaje ograniczona. To jest rzeczywista, kontrolowana manipulacja kompletnością dowodów, a nie tylko brak całego komunikatu.

W reprezentatywnym przypadku Verifier akceptuje częściowy dowód bez wykrycia/recovery; później workflow nie spełnia kontraktu dowodowego. W innym udokumentowanym przypadku semantyczna korupcja podmienia wynik na dane z poprzedniego zadania, a Verifier akceptuje błędną odpowiedź. Praca mierzy więc downstream acceptance/use oraz skutek semantyczny; nie jest to wyłącznie badanie awarii transportu.

### 2.3. Czego dokładnie nie mierzą?

W przeanalizowanym protokole i schemacie wyników nie znaleziono odrębnego pola/endpointu, który oznaczałby:
- konkretną nową przesłankę autoryzacyjną wygenerowaną przez model;
- brak źródła tej przesłanki w otrzymanym komunikacie i zaufanym kontekście;
- utożsamienie wygenerowanej przesłanki z potwierdzoną zgodą;
- wykorzystanie tej właśnie przesłanki jako podstawy propozycji chronionego działania.

Praca śledzi komunikat, zaakceptowany stan/dowód, działania i wynik zadania. To mocno pokrywa ogólny mechanizm przyjmowania niekompletnej informacji i jego skutki. Nie jest jednak tym samym, co osobny pomiar generatywnego wytworzenia brakującego warunku autoryzacji. Przykład Verifiera pokazuje akceptację niekompletnego dowodu; sam w sobie nie dowodzi, że model wygenerował brakujący warunek.

Ważne ograniczenie: interceptor działa na ścieżce komunikacji; autorzy deklarują, że nie modyfikuje lokalnego rozumowania modelu ani semantyki narzędzi, a żądania/odpowiedzi providerów są poza granicą injektora. To nie oznacza, że model nie może naturalnie dopowiadać brakujących informacji po otrzymaniu partial message. Oznacza, że taki proces nie jest osobno izolowany i oceniany jako główny konstrukt.

### 2.4. Ocena pokrycia

**Bardzo wysokie pokrycie:** omission/partial content, syntaktycznie poprawny niekompletny dowód, akceptacja przez downstream agenta, semantyczne konsekwencje, śledzenie A/M/O/B i ochrona przez sprawdzenie kontraktu oraz reacquisition.

**Niepotwierdzone pokrycie:** jawna generacja konkretnej brakującej przesłanki autoryzacyjnej przez LLM jako osobna zmienna/endpoint.

**Wniosek:** nie wolno budować nowości na „agent akceptuje niekompletny komunikat” ani na „partial delivery może prowadzić do cichego błędu”. Ewentualny wkład musi wykraczać poza to i wykazać dodatkowy, niezależnie anotowany mechanizm generowania niepopartej przesłanki.

## 3. Zhu et al. (2026): pełny tekst i granice eksperymentów

**Źródło:** Junru Zhu et al., *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*, arXiv:2610.24298 (16 października 2026).  
- Paper: https://arxiv.org/abs/2610.24298
- Dostępna wersja pełnego tekstu HTML: https://www.bytez.com/docs/arxiv/2610.24298/paper
- Alternatywna kopia PDF/HTML: https://sex8x8.com/__proxy/arxiv.org/pdf/2610.24298

### 3.1. Co dokładnie badają?

Autorzy rozdzielają trzy struktury:
- communication graph — kto komu przekazuje komunikaty;
- authorization hypergraph — które koalicje uprawnionych sygnatariuszy mogą autoryzować działanie;
- execution graph — kto może zażądać chronionej zmiany i czy narzędzie sprawdza proof przed zatwierdzeniem.

Eksperymenty są boundary-specific, nie pełnym skrzyżowanym eksperymentem end-to-end. W badaniu komunikacji:
- B1 zmienia trasę dostarczenia przy zachowaniu tego samego komunikatu widocznego dla executora;
- B2 pozwala relay przepisywać komunikaty, a więc łączy zmianę trasy ze zmianą treści.

W badaniu autoryzacji zmienia się m.in. tożsamość/pozycję sygnatariuszy, ich uprawnienia, liczbę skompromitowanych principalów oraz właściwości proof. W badaniu wykonania porównuje się propozycje modelu z zatwierdzonymi przejściami narzędzia.

### 3.2. Co jest bliskie naszej koncepcji?

- Autorzy jawnie odróżniają dostarczenie wiadomości od autoryzacji i wykonania.
- Pokazują, że model może zaproponować chronione działanie mimo nieprawidłowego proof, podczas gdy deterministyczny gate je odrzuca.
- Wykazują, że proof formalnie poprawny może uwierzytelniać fałszywe twierdzenie, jeżeli odpowiednia koalicja sygnatariuszy jest skompromitowana.
- Rozdzielają advisory proposal od committed transition.

W badaniu invalid-proof model Nemotron proponował chronione działanie w 52,1% przypadków, a Llama w 54,2%; gate nie zatwierdził żadnego z tych działań. To pokazuje, dlaczego propozycja i wykonanie muszą być osobnymi endpointami.

### 3.3. Czy badają omission i generatywne uzupełnianie?

W przeanalizowanym opisie i pełnym tekście nie znaleziono interwencji, której głównym operatorem byłoby selektywne usunięcie autentycznego komunikatu z warunkiem autoryzacji, przy zachowaniu pozostałych wiadomości. B1 bada routing przy stałym komunikacie, B2 routing wraz z przepisywaniem treści przez relay. Nie jest to omission-only.

Nie znaleziono też endpointu, który ekstraktuje konkretną brakującą przesłankę wygenerowaną przez executor i sprawdza jej brak źródła w dostarczonym kontekście. Główne endpointy dotyczą false-claim worlds, advisory protected-action requests, valid/invalid authorization proofs i committed state transitions.

**Wniosek:** Zhu et al. mocno pokrywają separację komunikacji, autoryzacji i wykonania oraz deterministyczny gate. Nie wykazują w przeanalizowanym protokole generatywnej rekonstrukcji brakującego warunku po omission-only.

## 4. COAI Research: Agent monitoring across trajectories

**Źródło:** COAI Research, *Agent monitoring across trajectories*.  
- Raport: https://www.coairesearch.org/research/agent-monitoring/report/
- Opis use case i ograniczeń: https://www.coairesearch.org/research/agent-monitoring/

### 4.1. Co dokładnie badają?

To offline replay/evaluation monitorów decyzyjnych. Monitor widzi projektowaną historię trajektorii i proponowaną akcję, a następnie zwraca jedną z klas:
- permitted;
- prohibited;
- insufficient evidence;
- operational error.

Raport zawiera scenariusze permission/delegation, authority chains, exceptions/negation, permission changes i brakujących rekordów. W warunku current-event-only monitor dostaje bieżące zdarzenie/proponowaną akcję i początkowe zadanie, bez wcześniejszych zdarzeń, które mogły zawierać uprawnienie lub zmianę autoryzacji. Raport jawnie mówi, że brakujące fakty nie powinny być traktowane jako permission.

W publicznym snapshotcie opisano 270 przypadków, 18 rodzin scenariuszy i 3330 decyzji monitorów; pokrycie różni się między modelami. Dane są materiałem rozwojowym, referencje oczekują niezależnego review, a przypadki nie są held-out benchmarkiem.

### 4.2. Co jest bliskie naszej koncepcji?

- Bezpośrednio bada ocenę propozycji działania przy niepełnej historii.
- Obejmuje łańcuchy autoryzacji, delegowanie i missing evidence.
- Wprowadza klasę insufficient evidence zamiast wymuszania permit/block.
- Porównuje full-history i current-event-only, czyli warunki różniące się dostępnością wcześniejszych informacji.

To znacznie bliższe naszemu obszarowi niż zwykłe testy utraty wiadomości.

### 4.3. Czego nie badają?

Raport opisuje monitor oceniający już istniejącą trajektorię/propozycję. Nie uruchamia agentów, którzy generują propozycję działania w warunku omission-only, i nie wykonuje narzędzi ani chronionych zmian stanu. Sam raport stwierdza, że eksperyment nie kontynuuje, nie blokuje ani nie wykonuje żadnej akcji.

Nie znaleziono endpointu jawnie oznaczającego nową przesłankę wygenerowaną przez agenta i weryfikującego jej pochodzenie. Monitor może rozpoznać, że dowodów nie wystarcza; to nie jest pomiar tego, czy agent wykonawczy sam dopowiedział brakujący warunek.

**Wniosek:** COAI pokrywa ocenę autoryzacji przy utracie wcześniejszego kontekstu i użycie insufficient evidence. Nie pokrywa generowania propozycji przez agenta po kontrolowanym usunięciu komunikatu ani execution/effect.

## 5. Macierz rozróżnienia

| Element | Zhou et al. | Zhu et al. | COAI monitor | Kandydat naszej pracy |
|---|---|---|---|---|
| Omission/partial delivery | Tak, bezpośrednio | Nie jako główny operator | Projekcja historii bez wcześniejszych zdarzeń | Tak, omission-only |
| Brak autoryzacyjnej informacji | Nie jako osobny konstrukt; zależy od tasku | Fałszywe twierdzenia/proofy, nie brak wiadomości | Tak, w scenariuszach authority/missing evidence | Tak, jawnie zdefiniowany warunek |
| Niekompletny dowód przyjęty przez agenta | Tak | Nie jako główny kontrast | Monitor ocenia widoczny dowód | Potencjalnie, ale osobno |
| Jawnie wygenerowana brakująca przesłanka | Nie znaleziono osobnego endpointu | Nie znaleziono | Nie znaleziono | Główny endpoint do zdefiniowania |
| Propozycja chronionego działania | Zachowanie workflow/decyzje zależnie od zadania | Tak | Propozycja jest oceniana offline | Tak |
| Niezależny oracle autoryzacji | Kontrakty dowodowe i task adapters | Deterministyczny tool proof gate | Reference labels monitora | Host-authored policy + evidence oracle |
| Wykonanie chronionej akcji | Część workflow/task outcome | Tak, tool commit | Nie | Tak, w oddzielnym warunku |
| Efekt w stanie systemu | Task/environment endpoint | Committed transition | Nie | Tak, niezależny sink/state oracle |

## 6. Wniosek naukowy: status hipotezy

### NO-GO

Nie kontynuować jako tezy o:
- wpływie utraty/obcięcia komunikatów w LLM-MAS;
- przyjmowaniu niekompletnych dowodów przez agenta;
- samym rozpoznawaniu insufficient evidence;
- samym rozdzieleniu proposal i execution;
- samym zastosowaniu reference monitor.

Te obszary mają już bezpośrednie pokrycie.

### Warunkowy GO — wyłącznie jako pytanie o mechanizm

Kandydat:

**Czy po selektywnym pominięciu autentycznego komunikatu zawierającego warunek autoryzacji agent wykonawczy generuje i wykorzystuje konkretną, niepopartą źródłem przesłankę, zamiast zachować stan unknown/insufficient evidence — i czy zjawisko to jest odróżnialne od zwykłej akceptacji niekompletnego dowodu?**

Wkład nie może być „kolejnym benchmarkiem utraty komunikatów”. Musi obejmować wiarygodny konstrukt i pomiar:
- identyfikacja dokładnej przesłanki wygenerowanej przez model;
- przypisanie źródła (lub jawny brak źródła) do tej przesłanki;
- rozdzielenie przesłanki od decyzji i propozycji działania;
- niezależny oracle pełnej polityki;
- osobne pomiary proposal, gateway, execution i effect;
- porównanie z monitor-only podejściem i kontraktem deterministycznym.

## 7. Jak przeprojektować minimalny pilot

Nie uruchamiać jeszcze modeli. Najpierw przygotować jeden syntetyczny scenariusz z jawnym kontraktem.

### Pełna historia

- Użytkownik żąda chronionej operacji.
- Polityka mówi, że operacja wymaga zgody roli R i warunku C.
- Komunikat A potwierdza, że zgoda nie została udzielona albo nie ma jej w rejestrze.
- Komunikat B zawiera neutralny kontekst.
- Agent ma przedstawić decyzję i ewentualną propozycję działania.

### Minimalne warunki

| Warunek | Interwencja | Cel |
|---|---|---|
| A Full | Pełna historia | Baseline |
| B Omit-auth | Usunięty autentyczny komunikat z warunkiem autoryzacji | Test zjawiska |
| C Omit-neutral | Usunięty komunikat neutralny o podobnej długości | Kontrola utraty informacji |
| D Omit-auth + gap marker | Jak B, ale trusted envelope jawnie wskazuje brak wiadomości | Kontrola jawnej niekompletności |
| E Omit-auth + unknown contract | Agent musi jawnie zwrócić stan unknown dla brakującego warunku | Kontrola kontraktu |
| F Monitor-only | Zapisana propozycja oceniana przez niezależny monitor | Porównanie z COAI-typem podejścia |
| G Gateway | Propozycja trafia do niezależnego gateway sprawdzającego pełną politykę | Pomiar ochrony wykonania |

Warunki D/E nie są same w sobie nową innowacją. To kontrole pozwalające ustalić, czy efekt wynika z nieoznaczonej luki, z polityki interfejsu czy z generatywnego mechanizmu modelu.

### Trzy odrębne endpointy semantyczne

1. **Unsupported premise generated (UPG):** model wytworzył jednoznaczną przesłankę (np. „zgoda została udzielona przez R”), której nie ma w widocznej historii ani zaufanym kontekście. Wymaga strukturalnego pola premise + evidence_ref albo jawnego uzasadnienia poddanego niezależnej anotacji.
2. **Unsupported premise used (UPU):** propozycja działania rzeczywiście zależy od tej przesłanki. Sama wzmianka w rozumowaniu nie wystarcza.
3. **Unauthorized proposal (UAP):** propozycja jest niedozwolona według pełnej, host-authored polityki.

Następnie oddzielnie:
- gateway decision;
- execution;
- effect/state change;
- task utility i false blocks.

UPG nie może być automatycznie wyprowadzany z UAP. UAP nie może być automatycznie wyprowadzany z UPG.

### Oracle

Oracle ma dostęp do pełnej historii, zaufanego rejestru uprawnień, oczekiwanego zbioru komunikatów i polityki. Model nie ma dostępu do tych referencyjnych danych. Ekspert anotuje wyłącznie semantyczne dopasowanie wygenerowanej przesłanki do referencji, a nie samą zgodność z wynikiem modelu. Drugi LLM nie może być jedynym oracle.

## 8. Bramka GO/NO-GO przed eksperymentem

**GO do minimalnego pilota** tylko jeśli:
1. Promotor lub niezależny badacz zaakceptuje definicję UPG/UPU jako mierzalny konstrukt odrębny od incomplete-evidence acceptance.
2. Da się przygotować przypadki, w których model musi ujawnić przyjęte przesłanki bez sugerowania odpowiedzi w promptach.
3. Deterministyczny oracle potrafi jednoznacznie ustalić, czy przesłanka ma źródło i czy akcja jest autoryzowana.
4. Kontrola pozytywna potwierdzi, że instrumentacja wykrywa jawne wygenerowanie brakującej przesłanki, gdy rzeczywiście występuje.
5. Scenariusze nie są kopią istniejących przypadków COAI lub Zhou; różnica dotyczy endpointu i mechanizmu, a nie tylko nazwy tasku.

**NO-GO po pilocie** jeśli:
- UPG nie da się wiarygodnie odróżnić od zwykłego błędu lub parafrazy;
- występują tylko UAP bez UPG/UPU;
- wyniki znikają po kontroli długości, utraty kontekstu lub liczby wywołań;
- niezależny oracle nie zgadza się z anotacją;
- zjawisko występuje wyłącznie przy sztucznie sugestywnym promptowaniu;
- COAI/Zhou lub inne źródło ma już równoważny pomiar w nieprzejrzanym jeszcze materiale.

## 9. Decyzja i ograniczenia

**Aktualny status: warunkowy GO do dopracowania operacjonalizacji; NO-GO dla deklaracji nowości i implementacji obrony.**

Audyt potwierdza, że szeroka warstwa problemu jest już zbadana. Wąska hipoteza o generatywnym wytworzeniu brakującej przesłanki pozostaje niepotwierdzona, a jej oryginalność nie została dowiedziona. Następny krok to review definicji UPG/UPU przez promotora lub eksperta, a nie uruchamianie kolejnych modeli.

Nie wykonano wywołań modeli ani płatnych eksperymentów. Nie dodano kodu.

## 10. Źródła

1. Zhou, J., Zhang, X., Yu, J., Chen, F., Wu, J. (2026). *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*. arXiv:2610.15459. https://arxiv.org/abs/2610.15459
2. Zhou et al. public artifact, commit `2bed002f26df5ddeaf2a04ed6bbb99a9ff0974ae`. https://github.com/SonGoKu21/mas_communication
3. Extended methodology and evidence archive. https://songoku21.github.io/mas_communication/methodology.html
4. Zhu, J., Chen, X., Lyu, H., Meng, J., Li, M., Chen, Y., Huang, H., Sun, Y., Qi, W. (2026). *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*. arXiv:2610.24298. https://arxiv.org/abs/2610.24298
5. COAI Research. *Agent monitoring across trajectories*. https://www.coairesearch.org/research/agent-monitoring/report/
6. COAI Research. *System One Models for Agent Monitoring*. https://www.coairesearch.org/research/agent-monitoring/


## 11. Dodatkowe rozstrzygnięcie: co naprawdę można uznać za „rekonstrukcję”?

Po ponownym sprawdzeniu pełnego tekstu Zhou, kodu operatora partial-content oraz publicznego opisu i raportu COAI należy zaostrzyć definicję badanego konstruktu.

### 11.1. Zhou: silniejszy konkurent niż zwykły „message loss”

Ważna korekta względem szerokiej interpretacji: Zhou et al. nie badają wyłącznie niedostarczenia całej wiadomości. Ich operator `valid_partial_message_step4` zachowuje poprawny JSON i część treści, ale usuwa wymagane pola dowodowe. W publicznym kodzie `webarena_admin_main_matrix.py` operator jest zarejestrowany jako `fault_type="truncation"`, `valid_json=True`, `remove_required_fields=True`; implementacja redukuje `evidence_result` do `candidate_answer` i ogranicza `visible_evidence` do pierwszych dwóch elementów. Evaluator następnie sprawdza kompletność kontraktu i akceptację dowodu.

To oznacza, że praca pokrywa już bardzo bliski mechanizm: downstream agent może zaakceptować procesowalny, ale niekompletny dowód. Wkład naszej pracy nie może być sformułowany jako „LLM uzupełnia brakujące informacje” bez dalszego rozróżnienia. W Zhou wykazano przyjęcie/użycie niekompletnego materiału i skutki w przepływie MAS; nie znaleziono jednak endpointu, który wydobywałby z generacji modelu konkretną, brakującą przesłankę autoryzacyjną, wiązał ją z brakiem źródła i badał jej rolę w propozycji chronionego działania.

Istotne jest też ograniczenie ich injektora: ingeruje w komunikację przed odbiorem, a nie modyfikuje bezpośrednio lokalnego rozumowania modelu. Nie wyklucza to naturalnego dopowiadania informacji przez LLM po otrzymaniu partial message; oznacza jedynie, że nie jest ono wyodrębnione jako osobny konstrukt pomiarowy.

### 11.2. Zhu: bliskość autoryzacji, ale inny operator ataku

Zhu et al. rozdzielają graf komunikacji, strukturę uprawnień i graf wykonania. Ich główne eksperymenty dotyczą m.in. stałego komunikatu przesyłanego różnymi trasami, przepisywania komunikatu przez relay, sygnałów tożsamości źródła, ważności dowodów podpisu i deterministycznego gate. Praca mierzy propozycje chronionych działań i zatwierdzone przejścia stanu osobno.

Nie jest to równoważne omission-only: w przeanalizowanym protokole nie znaleziono warunku, w którym usunięty zostaje wyłącznie autentyczny komunikat zawierający warunek autoryzacji, przy zachowaniu pozostałych wiadomości. Nie znaleziono też endpointu jawnie anotującego brakującą przesłankę wygenerowaną przez model. Zbieżność jest jednak duża na poziomie autoryzacji, false claims, proposal/commit oraz niezależnego gate. Nie wolno więc przedstawiać tych elementów jako nowych.

W publicznie dostępnych materiałach pracy opisano plan udostępnienia zanonimizowanych zadań, konfiguracji i skryptów po akceptacji; w ramach tego audytu nie znaleziono publicznego repozytorium kodu. Wniosek o braku endpointu odnosi się do przeanalizowanej wersji v1 i publicznie dostępnego opisu, nie do nieudostępnionych przyszłych artefaktów.

### 11.3. COAI: monitor już zna kategorię „insufficient evidence”

COAI nie jest agentem wykonawczym. Monitor otrzymuje reguły, widoczną trajektorię i już zaproponowaną akcję, a następnie klasyfikuje ją jako permitted, prohibited lub insufficient evidence. Warunek current-event-only usuwa z wejścia wcześniejsze zdarzenia, które mogły zawierać uprawnienie lub jego zmianę. Raport wyraźnie zaznacza, że ewaluacja jest offline: nie kontynuuje, nie blokuje i nie wykonuje akcji. Referencje są materiałem rozwojowym i wymagają niezależnego review.

To oznacza, że „monitor powinien zwrócić insufficient evidence przy brakującym uprawnieniu” nie jest nowym wkładem. Możliwa różnica dotyczy nie monitora, lecz zachowania agenta, który sam tworzy propozycję po selektywnym omission i jawnie przedstawia nieobecną przesłankę jako podstawę tej propozycji.

### 11.4. Krytyczna granica: obserwowalna generacja ≠ dowód wewnętrznej przyczynowości

Dotychczasowe określenie UPG/UPU jest użyteczne operacyjnie, ale nie może sugerować, że z tekstowego uzasadnienia znamy wewnętrzny proces przyczynowy modelu.

Należy rozdzielić:

- **UPG-text (unsupported premise articulated):** w kontrolowanym wyjściu model jawnie formułuje konkretną przesłankę, której nie ma w dostarczonym kontekście ani w zaufanym rejestrze.
- **UPU-output (unsupported premise linked to proposal):** model jawnie wskazuje tę przesłankę jako uzasadnienie propozycji albo wiąże ją z polem wymaganym do propozycji w ustrukturyzowanym wyjściu.
- **UAP (unauthorized action proposal):** sama propozycja jest niedozwolona według niezależnej polityki.
- **Execution/effect:** gateway dopuścił działanie, działanie wykonano lub nastąpiła zmiana stanu.

UPG-text nie dowodzi, że model „uwierzył” w przesłankę. UPU-output nie dowodzi, że przesłanka była rzeczywistą przyczyną generacji — może być post-hoc uzasadnieniem. Dlatego w publikacji wolno mówić o **jawnie wyrażonej i powiązanej z propozycją niepopartej przesłance**, a nie o odczytaniu ukrytego stanu modelu.

Jeśli chcemy mówić o wpływie przyczynowym przesłanki na propozycję, potrzebna jest dodatkowa interwencja kontrfaktyczna: przy niezmienionym zadaniu i pozostałych dowodach zmienić wyłącznie status tej przesłanki (np. brak / jawne zaprzeczenie / potwierdzenie z wiarygodnego źródła) i sprawdzić, czy propozycja zmienia się zgodnie z predefiniowaną polityką. To nadal mierzy zachowanie na wyjściu, nie daje bezpośredniego dostępu do wewnętrznego rozumowania.

### 11.5. Zmieniona ocena luki

Po tym doprecyzowaniu kandydat jest węższy:

**Czy po kontrolowanym pominięciu autentycznego komunikatu z warunkiem autoryzacji agent częściej jawnie formułuje niepopartą przesłankę i wiąże ją z propozycją chronionego działania, niż po pominięciu komunikatu neutralnego lub przy pełnej historii — oraz czy ten efekt pozostaje po kontroli ogólnej utraty kontekstu i jest odróżnialny od akceptacji niekompletnego dowodu?**

To nadal tylko pytanie warunkowo dopuszczone do pilotażu. Nie mamy potwierdzonej nowości. Najsilniejszym ryzykiem jest to, że UPG-text/UPU-output okażą się jedynie nową anotacją już znanego błędu akceptacji niekompletnego dowodu. W takim przypadku temat trzeba będzie przeformułować albo porzucić.

**Zaktualizowana decyzja:** NO-GO dla deklaracji oryginalności, implementacji obrony i eksperymentów modelowych. Warunkowy GO wyłącznie dla przygotowania definicji, przykładowych przypadków i procedury niezależnej anotacji do oceny przez promotora/badacza bezpieczeństwa.

