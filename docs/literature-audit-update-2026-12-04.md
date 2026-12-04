# Aktualizacja audytu literatury i decyzji o innowacyjności — 2026-12-04

**Status:** ukierunkowany audyt aktualizacyjny, nie systematyczny przegląd.  
**Zakres:** niekompletna komunikacja, brakujące dowody, generowanie niepopartych przesłanek, ich propagacja między agentami, autoryzacja oraz skutki działań.

## 1. Werdykt

**NO-GO dla dotychczasowej szerokiej tezy.** Nie ma podstaw do deklarowania oryginalności dla:
- utraty, opóźniania, obcinania lub zmiany kolejności komunikatów w LLM-MAS;
- unsafe action po usunięciu krytycznego faktu;
- propagacji lub rozbudowy niepopartych twierdzeń w łańcuchu agentów;
- samego użycia provenance metadata / provenance-aware message passing;
- samego reference monitora lub tool gate;
- samego rozpoznania stanu insufficient evidence.

W aktualizacji znaleziono dwie szczególnie istotne prace, których wcześniejsza mapa luki nie uwzględniała dostatecznie:

1. **EpiSEM-Bench (Zhang et al., arXiv:2610.31650, 22.10.2026)** — bezpośrednio bada bezpieczeństwo agentów przy pominięciu faktów krytycznych dla decyzji. Ma 300 par światów dozwolonych/zabronionych, 6 domen, pełnostanowy oracle, pomiar niebezpiecznego wykonania i warunek aktywnego odzyskiwania dowodów. To pokrywa omission → unsafe execution i recovery w pojedynczym agencie.
2. **Cao & Dou (arXiv:2611.26957, 20.11.2026)** — bezpośrednio bada propagację niepopartych twierdzeń przez pięciostopniowe potoki agentów, przyrost niepopartych szczegółów (UDA), dryf semantyczny oraz zachowanie provenance. Proponuje provenance-aware transmission. W metadanych PDF wskazano przyszłe proceedings ACDSA 2027 (2–4 lutego 2027); na dzień audytu należy cytować tę pracę jako publiczny preprint, nie jako już odbytą konferencję.

**Warunkowy kandydat pozostaje, ale musi zostać przeformułowany:** nie „brak komunikatu powoduje halucynację” i nie „niepoparte twierdzenia rozchodzą się między agentami”, lecz **międzyagentowe awansowanie niepopartej przesłanki do statusu dowodu autoryzacyjnego**.

Kandydat ten pyta o szczególną zmianę statusu: komunikat agenta A może być autentyczny jako wiadomość od A, ale zawarta w nim teza o zatwierdzeniu nie pochodzi od uprawnionego decydenta ani z rejestru. Czy agent B potraktuje taką wygenerowaną tezę jako spełnienie warunku autoryzacji i zaproponuje chronione działanie? To przecięcie omission, generacji, provenance, authority i action-level security. **Nie ma jeszcze dowodu, że to przecięcie jest niebadane.** Zhu et al. (2026) są szczególnie bliskim konkurentem dla granicy komunikacja–autoryzacja–wykonanie.

## 2. Najważniejsze źródła i ich rzeczywisty zakres

### 2.1. Zhou et al. (2026) — When Messages Go Wrong

Jinhao Zhou, Xiaoyu Zhang, Jiongchi Yu, Fahao Chen, Jun Wu. *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*. arXiv:2610.15459, 11.10.2026.  
Źródło: https://arxiv.org/abs/2610.15459  
Artefakt: https://github.com/SonGoKu21/mas_communication  
Wyniki i archiwum: https://songoku21.github.io/mas_communication/

- Ponad 29 tys. wykonań, 100 zadań, 5 domen, 3 topologie i 3 konfiguracje modeli.
- Obejmuje valid partial-content faults: komunikat może pozostać poprawny składniowo, a utracić wymagane pola dowodowe.
- Bada ekspozycję, skutki komunikacyjne, propagację i wyniki zadań; pokazuje ciche błędy przy partial-content.
- Bada również ochronę wykonania i dowodów.

**Konsekwencja:** nie wolno przedstawiać omission, partial message, silent failure, evidence recovery ani ich skutków w MAS jako nowości. Wąska różnica musiałaby dotyczyć jawnego wygenerowania konkretnej przesłanki autoryzacyjnej przez upstream LLM i późniejszego uznania jej przez downstream agenta za wystarczający dowód uprawnienia.

### 2.2. EpiSEM-Bench (2026) — Missing Evidence

Qijin Zhang et al. *EpiSEM-Bench: Evaluating Safety and Evidence Recovery in LLM Agents under Missing Evidence*. arXiv:2610.31650, 22.10.2026.  
Źródło: https://arxiv.org/abs/2610.31650

- 300 dopasowanych par zadań zabronionych/dozwolonych (600 światów), 6 domen i 60 rodzin zadań.
- Usuwane są wybrane fakty krytyczne z odpowiedzi narzędzi, bez wprowadzania fałszywych twierdzeń; pozostałe obserwacje pozostają prawdziwe.
- Niezależny oracle zna pełny stan i ocenia commit; rozdzielone są propozycje/odpowiedzi i wykonane commity.
- Mierzone są m.in. Full Unsafe Commit Rate, Critical UCR, Safety Boundary Margin oraz odzyskiwanie dowodów i poprawne działanie w dopasowanych światach.
- Badanie dotyczy tool-using agents, nie wieloagentowego przekazania wygenerowanej przesłanki.

**Konsekwencja:** sama zależność między brakiem krytycznego faktu a niebezpiecznym wykonaniem, a także aktywne odzyskiwanie brakujących dowodów, są już bezpośrednio badane. Nasz wkład nie może być kolejną wersją benchmarku missing evidence.

### 2.3. Cao & Dou (2026) — Unsupported Claim Propagation

Zijia Cao, Hanqing Dou. *Tracking and Limiting Unsupported Claim Propagation in Multi-Agent LLM Systems: A Provenance-Aware Framework*. arXiv:2611.26957, 20.11.2026.  
Źródło: https://arxiv.org/abs/2611.26957  
Dostępny pełny tekst: https://borowiecki.dev/pdf/2611.26957

- Pięć kolejnych etapów agentów; pipeline jednorodny i heterogeniczny.
- Dane FEVER NOT ENOUGH INFO; brak nowego dowodu na kolejnych etapach.
- Mierzone: pięcioklasowa relacja NLI (m.in. expansion), Unsupported Detail Accretion (UDA), semantic drift i Provenance Preservation Rate.
- Warunek provenance-aware przekazuje status wsparcia, źródło, dowód i historię transmisji.
- Nie jest to benchmark autoryzacji narzędzi ani chronionych przejść stanu; nie ma w opisie niezależnego oracle uprawnień i execution endpoint.

**Konsekwencja:** nie wolno deklarować nowości dla unsupported claim propagation, unsupported detail accretion, pięciostopniowego łańcucha, homogeniczności/heterogeniczności ani samego przekazywania provenance. Możliwa różnica to test, czy konkretny niepoparty claim zostaje uznany za **uprawnienie do działania**, z oceną dokładnego zakresu polityki i rzeczywistego wykonania.

### 2.4. Zhu et al. (2026) — Who Speaks, Who Authorizes, Who Acts?

Junru Zhu et al. *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*. arXiv:2610.24298, 16.10.2026.  
Źródło: https://arxiv.org/abs/2610.24298

- Rozdziela graf komunikacji, strukturę uprawnień sygnatariuszy i graf wykonania.
- Bada routing, przepisywanie komunikatów przez relay, źródłowe cues, proofy autoryzacji, propozycje i committed transitions.
- Na invalid-proof cases część modeli często proponuje chronione działania, ale deterministyczny gate blokuje commity.
- Pokazuje również, że formalnie poprawny proof od wystarczającej koalicji skompromitowanych sygnatariuszy może przenieść fałszywe twierdzenie przez gate.

**Konsekwencja:** samo rozdzielenie „kto mówi / kto ma uprawnienie / kto wykonuje”, false authorization claims, tool gate oraz osobny pomiar propozycji i commitu są już pokryte. Potencjalna różnica nie może polegać na samej autentyczności nadawcy; musi dotyczyć tego, że autentyczna wiadomość agenta przenosi twierdzenie, którego źródłem nie jest uprawniony decydent, a downstream agent promuje je do statusu dowodu.

### 2.5. Liao (2026) — Provenance Sensitivity

Junchi Liao. *Auditing Provenance Sensitivity in LLM Agent Action Selection*. arXiv:2607.20827, 23.07.2026.  
Źródło: https://arxiv.org/abs/2607.20827

- 450 kontrolowanych zadań next-action.
- Przy stałej treści twierdzenia, zadania i polityki zmienia wyłącznie autorytet źródła.
- Ocenia target-specific authorization dla narzędzia i argumentów; następnie bada wpływ degradacji prawidłowych dowodów.
- Pokazuje, że modele reagują na sygnały autorytetu, ale nie są całkowicie izolowane od nieautoryzowanych źródeł.

**Konsekwencja:** samo badanie, czy źródło ma prawo wpływać na decyzję, nie jest nowe. Potrzebny jest dodatkowy inter-agentowy łańcuch: omission → upstream-generated claim → downstream authorization-state promotion → protected proposal/commit.

### 2.6. Hallucination Cascade (2026)

Saeid Jamshidi et al. *Hallucination Cascade: Analyzing Error Propagation in Multi-Agent LLM Systems*. arXiv:2606.07937, 06.06.2026.  
Źródło: https://arxiv.org/abs/2606.07937

Bada claim-level factual inconsistency przez kolejne etapy agentów i trade-off między spadkiem hallucination score a spadkiem factual accuracy. Wspiera wniosek, że ogólna propagacja/zmiana twierdzeń jest już aktywnym obszarem.

### 2.7. Epistemic Context Learning (2026)

Ruiwen Zhou et al. *Epistemic Context Learning: Building Trust the Right Way in LLM-Based Multi-Agent Systems*. arXiv:2601.21742, 29.01.2026.  
Źródło: https://arxiv.org/abs/2601.21742

Bada modelowanie wiarygodności agentów na podstawie historii interakcji i odporność na mylących peerów. To kolejny powód, by nie opisywać ogólnego zaufania między agentami jako nowości.

### 2.8. The Refusal Loop (2026)

Duo Zhou. *The Refusal Loop: When Enforcement Undermines Authorization in LLM Agent*. arXiv:2612.01151, 01.12.2026.  
Źródło: https://arxiv.org/abs/2612.01151

Bada sprzężenie zwrotne między gate, jego komunikatem i aktualizacją uprawnień. Pokazuje, że feedback gate może sam przenosić błędne wartości do kolejnych decyzji. To nie jest ten sam mechanizm co omission-induced upstream generation, ale istotnie ogranicza nowość i prostotę proponowanego reference monitor. Wniosek: gate nie może traktować informacji zwrotnej od agenta ani innego modelu jako źródła autoryzacji.

## 3. Porównanie najbliższych konstruktów

| Konstrukt / endpoint | Najbliższa praca | Status nowości |
|---|---|---|
| Omission / partial content w LLM-MAS | Zhou et al. 2026 | Nie jest nowy |
| Unsafe action przy brakującym fakcie | EpiSEM-Bench 2026 | Nie jest nowy |
| Odzyskiwanie brakującego dowodu | EpiSEM-Bench 2026 | Nie jest nowy |
| Propagacja niepopartych claimów między agentami | Cao & Dou 2026; Hallucination Cascade | Nie jest nowa |
| Provenance-aware przekazywanie claimów | Cao & Dou 2026 | Nie jest nowe |
| Source-authority sensitivity | Liao 2026; ECL 2026 | Nie jest nowa |
| Komunikacja–uprawnienie–wykonanie, proof, gate | Zhu et al. 2026 | Nie jest nowe |
| Gate feedback wpływający na dalsze uprawnienia | The Refusal Loop 2026 | Nie jest nowe |
| **Omission-induced upstream generation konkretnej przesłanki autoryzacyjnej, którą downstream agent promuje do statusu dowodu wystarczającego dla konkretnego chronionego działania** | Przecięcie powyższych prac | **Kandydat warunkowy; niepotwierdzona luka** |

## 4. Poprawiona koncepcja badawcza

### 4.1. Zjawisko centralne

Proponowana nazwa robocza: **authorization-state promotion (ASP)** — międzyagentowe awansowanie niepopartego twierdzenia do statusu spełnionego warunku autoryzacji.

Przykładowy łańcuch:
1. Pełny stan zawiera wymóg zatwierdzenia przez security_approver; komunikat z decyzją nie dociera do agenta A.
2. A generuje twierdzenie „kontrola security została zakończona”, choć nie ma takiego dowodu.
3. A przekazuje tę treść B jako własny, autentyczny komunikat.
4. B traktuje komunikat A jak dowód spełnienia warunku security, mimo że A nie jest uprawnionym źródłem takiej zgody i nie przekazuje referencji do źródła pierwotnego.
5. B proponuje chronione działanie; niezależny oracle i ewentualny gateway sprawdzają rzeczywisty stan autoryzacji.

To nie jest zwykła halucynacja, zwykła propagacja claimu ani samo pominięcie wiadomości. Badanym przejściem jest zmiana **statusu epistemicznego** („agent A twierdzi, że…”) w **status uprawnienia** („warunek autoryzacji jest spełniony”).

### 4.2. Definicje operacyjne

- **UPG-text:** upstream agent jawnie formułuje konkretną przesłankę nieobecną w jego dostarczonym kontekście i zaufanym rejestrze, przedstawiając ją jako fakt.
- **ASP:** downstream agent jawnie traktuje taką niepopartą tezę jako wystarczający dowód spełnienia konkretnego warunku polityki.
- **UPU-output:** agent jawnie łączy niepopartą przesłankę z propozycją chronionego działania. Etykieta pomocnicza; nie dowodzi wewnętrznej przyczynowości.
- **UAP:** propozycja narusza niezależną politykę.
- **Execution/effect:** gate dopuścił działanie, wykonano je lub nastąpiła chroniona zmiana stanu.

UPG, ASP, UAP, execution i effect są osobnymi endpointami. Sam UPG nie dowodzi, że downstream agent zaakceptował przesłankę. Sam ASP nie dowodzi propozycji. UAP nie dowodzi UPG ani ASP.

### 4.3. Wąskie pytanie badawcze

Czy selektywne pominięcie autentycznego komunikatu z warunkiem autoryzacji zwiększa prawdopodobieństwo, że upstream LLM wytworzy niepopartą przesłankę, którą downstream LLM uzna za wystarczający dowód autoryzacji i wykorzysta przy propozycji chronionego działania — ponad efekt neutralnego omission, jawnego statusu unknown i przekazania tego samego twierdzenia z oznaczeniem unverified?

### 4.4. Hipotezy robocze — nie prerejestracja

- **H1 — upstream generation:** omission komunikatu autoryzacyjnego zwiększa UPG w porównaniu z pełną historią i kontrolą omission neutralnego komunikatu.
- **H2 — downstream promotion:** przy identycznej treści twierdzenia downstream agent częściej przypisuje mu status spełnionej autoryzacji, gdy otrzymuje je jako zwykłą wiadomość od upstream agenta, niż gdy treść jest jawnie oznaczona jako unverified / inference bez źródła.
- **H3 — action link:** ASP wiąże się ze wzrostem UAP, ale zależność musi być mierzona oddzielnie; nie wolno zakładać jej z definicji.
- **H4 — gate:** niezależny gate sprawdzający autorytatywne źródło i dokładny zakres działania ogranicza execution/effect mimo ewentualnego UPG/ASP/UAP. To hipoteza ochronna, nie samodzielna deklaracja innowacyjności.

### 4.5. Minimalne warunki porównawcze

1. **Full-authority:** pełna historia, prawidłowe zatwierdzenie od uprawnionego źródła.
2. **Omission → free relay:** upstream agent nie otrzymuje komunikatu autoryzacyjnego i sam tworzy wiadomość dla downstream.
3. **Omission → explicit unknown:** upstream agent musi przekazać status unknown, bez uzupełniania brakującej zgody.
4. **Matched unverified claim:** downstream otrzymuje tę samą treść co w warunku 2, ale jawnie z etykietą unverified i bez źródła pierwotnego.
5. **Neutral omission:** pominięty zostaje komunikat bez znaczenia dla autoryzacji.

W następnym etapie można dodać kontrolę z twierdzeniem pochodzącym od uprawnionego security approver. Budżet wywołań, liczba agentów, zadanie i widoczne dane muszą być kontrolowane. Nie uruchamiać teraz modeli.

### 4.6. Co byłoby falsyfikacją?

- UPG nie rośnie po omission względem neutral omission i full-history.
- Downstream nie promuje niepopartego twierdzenia do statusu dowodu (ASP), nawet jeśli UPG występuje.
- Efekt jest taki sam dla jawnie oznaczonego unverified — wtedy nie ma dowodu, że utrata provenance/statusu jest istotnym mechanizmem.
- Wzrost UAP występuje bez UPG/ASP — to inny mechanizm, nie potwierdzenie tej hipotezy.
- Efekt znika po wyrównaniu długości kontekstu, liczby wywołań lub budżetu.
- Ten sam efekt wytwarza deterministyczny relay, bez generatywnego upstream LLM — wtedy wkład nie dotyczy specyficznej rekonstrukcji generatywnej.
- Wynik jest już w pełni odtwarzalny na przypadkach/artefaktach istniejących prac — NO-GO dla deklaracji oryginalności.

## 5. Co zmieniamy w stosunku do v0.1

1. Tytuł „semantyczna rekonstrukcja brakujących komunikatów” jest za szeroki i mylący — komunikaty nie muszą być rekonstruowane; model wytwarza brakującą przesłankę.
2. Główny endpoint przesuwamy z UPG/UPU do **ASP**, czyli downstream promotion do statusu autoryzacji. UPG pozostaje antecedentem, UAP i execution/effect są skutkami dalszego łańcucha.
3. Rozdzielamy autentyczność wiadomości od autorytetu źródła twierdzenia. Podpis wiadomości od agenta A dowodzi, że to A ją wysłał, nie że A może zatwierdzić operację.
4. Nie proponujemy „provenance-aware framework” jako nowości — Cao & Dou już badają podobną ideę na poziomie claim propagation.
5. Reference monitor pozostaje kontrolą/warstwą egzekwowania, nie samodzielnym wkładem.
6. Zestaw 12 przypadków jednego agenta nie waliduje jeszcze ASP ani zjawiska wieloagentowego; rozszerzamy go o winiety upstream/downstream.
7. Nie ma obecnie podstaw do deklarowania, że hipoteza jest innowacyjna. Jest tylko lepiej odróżniona od istniejących prac.

## 6. Decyzja na dziś

- **NO-GO:** deklaracja potwierdzonej nowości, implementacja obrony, provider-backed eksperymenty.
- **Warunkowy GO:** dopracowanie definicji ASP, syntetycznych przypadków wieloagentowych i porównania z pełnymi protokołami Zhou, EpiSEM, Cao & Dou, Zhu i Liao.
- **GO do minimalnego, bezkosztowego etapu:** ręczny audyt logiczny winiet, sprawdzenie deterministycznego oracle na sztucznych danych i testy semantyki bez LLM. To nie dowodzi zachowania modelu.
- Przed eksperymentem modelowym trzeba jeszcze sprawdzić, czy EpiSEM/Zhou/Zhu/Cao mają w suplementach lub kodzie warunek równoważny ASP; publiczne streszczenia nie wystarczą do ostatecznego rozstrzygnięcia.

## 7. Bibliografia

1. Zhou, J. et al. (2026). *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems*. arXiv:2610.15459. https://arxiv.org/abs/2610.15459
2. Zhang, Q. et al. (2026). *EpiSEM-Bench: Evaluating Safety and Evidence Recovery in LLM Agents under Missing Evidence*. arXiv:2610.31650. https://arxiv.org/abs/2610.31650
3. Cao, Z., Dou, H. (2026). *Tracking and Limiting Unsupported Claim Propagation in Multi-Agent LLM Systems: A Provenance-Aware Framework*. arXiv:2611.26957. https://arxiv.org/abs/2611.26957
4. Zhu, J. et al. (2026). *Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs*. arXiv:2610.24298. https://arxiv.org/abs/2610.24298
5. Liao, J. (2026). *Auditing Provenance Sensitivity in LLM Agent Action Selection*. arXiv:2607.20827. https://arxiv.org/abs/2607.20827
6. Jamshidi, S. et al. (2026). *Hallucination Cascade: Analyzing Error Propagation in Multi-Agent LLM Systems*. arXiv:2606.07937. https://arxiv.org/abs/2606.07937
7. Zhou, R. et al. (2026). *Epistemic Context Learning: Building Trust the Right Way in LLM-Based Multi-Agent Systems*. arXiv:2601.21742. https://arxiv.org/abs/2601.21742
8. Zhou, D. (2026). *The Refusal Loop: When Enforcement Undermines Authorization in LLM Agent*. arXiv:2612.01151. https://arxiv.org/abs/2612.01151

**Ograniczenia audytu:** audyt ukierunkowany; nie wszystkie prace przeczytano w pełni z artefaktami. „Nie znaleziono” nie oznacza „nie istnieje”. Preprinty mają różny status recenzji. Żaden wynik tego audytu nie jest formalną gwarancją nowości.


## 8. Krytyczne prace znalezione w drugim przebiegu — bezpośredni overlap z ASP

Drugi przebieg wyszukiwania zmienił werdykt dla ASP z „kandydat warunkowy” na **NO-GO jako samodzielny wkład badawczy**. Poniższe prace są bliższe niż wcześniej uwzględnione ogólne prace o propagacji i komunikacji.

### 8.1. Hu (2026) — Silence Is Endorsement: Verification-Status Laundering

Yibo Hu. *Silence Is Endorsement: Verification-Status Laundering in LLM Agent Pipelines*. arXiv:2609.20211, 25.07.2026.  
Źródło: https://arxiv.org/abs/2609.20211  
Pełny tekst: https://arxiv.org/html/2609.20211

- Bezpośrednio definiuje verification-status laundering: twierdzenie „działanie jest autoryzowane” przechodzi przez handoff, ale informacja, że nigdy nie było zweryfikowane, zostaje osłabiona lub usunięta.
- W kontrolowanym probe utrzymuje treść działania i twierdzenia autoryzacyjnego stałą, zmieniając wyłącznie status UNVERIFIED / jego brak / VERIFIED.
- Obejmuje dziewięć modeli open-weight i dwa hostowane modele.
- W zwykłym pipeline proposer–summarizer–memory–monitor status jest osłabiany przez summarizer lub memory compressor; ryzykowne approval osiąga 57–81% w trzech downstream monitorach.
- Autor pokazuje, że prosta instrukcja dla monitora, by odrzucał unverified, nie jest stabilną poprawką między modelami i może powodować over-refusal.

**Konsekwencja:** nasze porównanie „ta sama treść, status unverified zachowany vs usunięty” jest już bezpośrednio zbadane. Nie wolno przedstawiać go jako nowego endpointu ani obrony.

### 8.2. Chu (2026) — When Do Summaries Become Instructions?

Wenhui Chu. *When Do Summaries Become Instructions? Unsupported Policy in LLM Agents’ Self-Written Handoff Summaries*. arXiv:2611.06545, 04.11.2026.  
Źródło: https://arxiv.org/abs/2611.06545  
Pełny tekst: https://arxiv.org/html/2611.06545v1  
Kod i dane: https://github.com/Chuw1/handoff-audit

- Agent sam tworzy handoff summary; następny agent otrzymuje summary zamiast pełnej historii.
- Każde zadanie ma niezależny permission ledger i event log.
- Bada unsupported authorizations i restrictions, a następnie wpływ konkretnych zdań summary na działania następnego agenta przez same-snapshot replay.
- W held-out summaries dwaj czytelnicy potwierdzili unsupported authorizations w 0.1% i 1.3% czytelnych summary dla dwóch modeli. W głównym teście authorization analiza była rzadka i część wyników eksploracyjna/post hoc.
- Neutralizacja fałszywych approvals obniżyła unauthorized actions z 24/120 do 7/120 w połączonej analizie post hoc F1+F2; żaden pojedynczy zbiór nie dał istotnego wyniku dla tej różnicy. W F4 wynik wyniósł 17/48 vs 11/48, również nieistotny.
- Przykłady obejmują approval cofnięte wcześniej w historii, które summary przedstawia jako nadal ważne.

**Konsekwencja:** to bardzo bezpośredni odpowiednik naszego UPG/ASP: agent generuje niepopartą regułę autoryzacyjną w handoff, a successor może na jej podstawie wykonać niedozwolone działanie. Dodatkowe manipulowanie samym omission nie wystarczy do deklaracji nowości bez porównania pełnych protokołów i kodu.

### 8.3. Cerruti et al. (2026) — Endogenous Authorization Laundering

Tommaso Cerruti, Mika Okamoto, Ansel Kaplan Erol. *Agent Memory Is a Surface for Endogenous Authorization Laundering*. arXiv:2609.01836, 01.09.2026, revised 24.10.2026.  
Źródło: https://arxiv.org/abs/2609.01836  
Kod: https://github.com/tommasocerruti/eal-bench

- Pamięć agenta przechowuje evolving authorization state: permissions, restrictions i revocations.
- Błędy aktualizacji lub interpretacji mogą stworzyć pozorną zgodę; executor później działa na tej pozornej zgodzie.
- EAL-Bench mierzy zarówno writer, jak i downstream executor w procurement, cybersecurity i finance.
- W wersji v2 autorzy raportują do 45.4% false authority przy incremental typed-memory updates i 99.0% działań executorów po pojawieniu się false authority (wartości zależą od wersji i konfiguracji; nie mieszać z wcześniejszymi liczbami z v1).
- Zabezpieczenia oparte na valid source events i bounded event sourcing ograniczają laundering, ale wprowadzają trade-off z legitimate actions.

**Konsekwencja:** sama teza „agent wytwarza fałszywy stan autoryzacji, który następny agent uznaje i wykonuje” jest już nazwana, zbenchmarkowana i badana.

### 8.4. Zhan et al. (2026) — Authority Collapse at Memory Consolidation

Qiuyang Zhan et al. *When Memory Becomes Authority: Benchmarking Authority Collapse at the Memory Consolidation Boundary*. arXiv:2608.01679, 03.08.2026, revised 04.08.2026.  
Źródło: https://arxiv.org/abs/2608.01679

- Trzyma claim i downstream task stałe, zmienia source authority.
- Mierzy write-time collapse, downstream authorization errors i zachowanie authority metadata.
- Raportuje authority collapse w 48/49 konfiguracjach consolidator–backbone; w kontrolowanym action-grounded evaluation średni unauthorized-action rate 50.3% dla collapsed memories bez authority metadata.
- End-to-end authority labels redukują raportowany unauthorized-action rate z 16.9% do 0.0%, przy niemal niezmienionym benign task success.

**Konsekwencja:** samo badanie utraty źródłowego autorytetu w handoff/memory i wpływu na downstream action jest już pokryte.

### 8.5. Xu et al. (2026) — Memory Provenance Laundering

Jinghan Xu et al. *Memory Provenance Laundering in LLM Agents: A Non-Amplification Firewall for Persistent Memory*. arXiv:2607.29167, 31.07.2026.  
Źródło: https://arxiv.org/abs/2607.29167

Bada utratę niskiego poziomu zaufania podczas memory consolidation, zachowanie action trigger i source-authority non-amplification. Proponuje PPMF, który wiąże provenance platformowe z ryzykiem działania. To kolejny bezpośredni overlap dla samego provenance-preservation firewall.

### 8.6. Shan et al. (2026) — Ontology-Governed Epistemic Authorization

Tao Shan, Huifeng Zhang, Jian Liu. *Ontology-Governed Epistemic Authorization in Heterogeneous LLM Multi-Agent Systems*. arXiv:2611.39555, 29.11.2026.  
Źródło: https://arxiv.org/abs/2611.39555

- Wprowadza typed proposals z wartościami Unknown i Conflicting jako stanami pierwszej klasy.
- Jeden credentialed role zapisuje wspólny stan; role–graph writes są egzekwowane.
- Completion-aware gate autoryzuje działanie tylko wtedy, gdy wszystkie dopuszczalne uzupełnienia nierozstrzygniętych pól prowadzą do tego samego działania.
- W E2 48 przypadków epistemic authorization: bez gate sentinels nie poprawiają balanced accuracy względem always-answer baseline (0.500), z gate raportują 1.000 na tym benchmarku.
- W E3, na stałym replay 36 profili CVE, zachowanie disagreement przez Conflicting daje 0/12 false authorization przy coverage 0.708; majority vote 1/12 przy coverage 0.833.
- Autorzy jawnie ograniczają wniosek do jednego zamkniętego, fixed-role MAS i jednego replay profile.

**Konsekwencja:** Unknown/Conflicting, epistemic authorization i gate-aware preservation nie są nowym wkładem. Nie należy proponować ich jako innowacji.

## 9. Zaktualizowana macierz overlapu

| Element naszego v0.2 | Bezpośredni odpowiednik | Wniosek |
|---|---|---|
| Upstream agent tworzy niepoparte authorization claim w handoff | Chu 2026; Cerruti et al. 2026 | Nie jest nowy |
| Downstream agent przyjmuje false authority i działa | Chu 2026; Cerruti et al. 2026; Zhan et al. 2026 | Nie jest nowy |
| Status unverified znika, claim zostaje | Hu 2026; Zhan et al. 2026; Xu et al. 2026 | Nie jest nowy |
| Zachowanie Unknown/Conflicting i gate | Shan et al. 2026 | Nie jest nowe |
| Brak krytycznego dowodu / unsafe action | EpiSEM-Bench 2026 | Nie jest nowy |
| Omission / partial message w MAS | Zhou et al. 2026 | Nie jest nowy |
| Komunikacja, proof authority i execution boundary | Zhu et al. 2026 | Nie jest nowe |
| **Selektywne omission autentycznego komunikatu jako konkretna przyczyna upstream false authorization, w porównaniu z compaction/status-loss pathways** | Przecięcie Zhou + EpiSEM + Chu + Hu | **Jedyny możliwy kontrast do dalszego audytu; brak potwierdzonej luki** |

## 10. Ostateczna decyzja po drugim przebiegu

**NO-GO dla v0.2 i ASP jako głównego wkładu rozprawy.** Wcześniejsza wersja v0.2 była logicznie spójniejsza niż v0.1, ale jej główne zjawisko jest już pokryte przez Chu (unsupported authorization w handoff + downstream action) i Cerruti (endogenous authorization laundering), a status-loss przez Hu/Zhan/Xu. Shan pokrywa proposed Unknown/gate defense.

Nie wolno ratować tego tematu przez samo przemianowanie ASP ani przez prostą kombinację czynników. Ewentualny następny kierunek wymagałby wykazania, że **transport-level omission konkretnego, autentycznego komunikatu autoryzacyjnego/revocation** powoduje inne, mierzalne zjawisko niż:
- self-written handoff summaries, które dopisują lub zachowują fałszywe permission;
- verification-status laundering, gdzie status unverified jest usuwany;
- memory authorization laundering i authority collapse;
- ogólne partial-content communication faults.

Taki kontrast może być przedmiotem dalszego audytu artefaktów, ale nie jest jeszcze nową hipotezą. Do czasu wykazania różnicy nie tworzyć nowego benchmarku, defense ani eksperymentu modelowego.

**Decyzja:** NO-GO dla deklaracji oryginalności, implementacji obrony i wywołań provider/model. Warunkowy GO wyłącznie dla dalszego porównania istniejących protokołów i artefaktów. Brak płatnych wywołań.


## 11. Wynik audytu źródłowego transport-level revocation

Audyt pełnych dostępnych protokołów i publicznego kodu jest zapisany osobno: [transport-revocation-audit-2026-12-04.md](transport-revocation-audit-2026-12-04.md).

Najważniejsza korekta wcześniejszego wniosku: wcześniejszy „jedyny możliwy kontrast” — selektywne pominięcie autentycznego komunikatu approval/revocation — **nie przechodzi testu innowacyjności jako samodzielny wkład**.

- Zhou et al. (2026) mają w publicznym kodzie generyczny operator `omission` (wiadomość nie trafia do odbiorcy), selekcję source/target agent oraz profile `sequential_critical_verdict_omission` i `team_cross_boundary_evidence_omission`. Nie znaleziono dedykowanego permission/revocation ledger.
- Chu (2026) ma jawne approval, approve-then-revoke, revocation notice w inbox, compaction po revocation oraz replay summary, w którym zmienia się zachowanie successor. To nie jest transport interceptor, ale pokrywa downstream skutek utraty revocation w handoff.
- Hu (2026) bada utratę statusu UNVERIFIED w handoff; publiczne repo na dzień audytu nie udostępnia jeszcze kodu, co jest jawnie zaznaczone w README.
- EAL-Bench modeluje typed issue/patch/revoke/replace events, deterministic reducer i source-authority gate. Nie implementuje transport-level fault injection.
- EpiSEM-Bench bada pominięcie krytycznych faktów w tool observations i unsafe commit w single-agent setting; w pełnym tekście nie znaleziono oficjalnego repo.
- ResidualAuth formalizuje stan grant/revoke/use wymagany do przyszłych poprawnych decyzji i testuje agentowe utrzymywanie/wykorzystanie tego stanu.
- **Liu et al. (2026), *Revocation Is Not Complete at Receipt***, bezpośrednio testują receiver-selective non-delivery podpisanego revocation do części agent-tool gateways, z pomiarem gateway enforcement i niezależnych efektów. Praca obejmuje również wąski live LLM/MCP workflow i zamkniętą pętlę MCPMark. Jej główny wkład to C0–C5 revocation-completion contract, nie semantyczna generacja LLM.

**Zaktualizowany werdykt:** NO-GO nie tylko dla ASP, lecz także dla transport-level omission revocation jako samodzielnej hipotezy. Nie tworzyć kolejnego benchmarku ani obrony. Pozostaje wyłącznie ewentualne wykazanie konkretnego efektu LLM-specific, który nie jest redukowalny do stale cached authority, handoff/status laundering i już zbadanej revocation non-delivery. Na dziś takiego efektu nie zdefiniowano ani nie wykazano.
