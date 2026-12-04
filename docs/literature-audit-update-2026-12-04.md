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
