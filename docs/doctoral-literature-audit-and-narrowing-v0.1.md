# Wstępny audyt literatury i zawężenie problemu — v0.1

**Data przeglądu:** 17.12.2026  
**Status:** przegląd wstępny, nie systematyczny (scoping review).  
**Wniosek:** ogólna luka „diagnozowanie błędów wieloagentowych AI” nie jest nowa. Proponowany doktorat wymaga zawężenia i dalszego, systematycznego przeglądu. Nie ma podstaw do deklarowania potwierdzonej oryginalności.

## 1. Cel audytu

Sprawdzić, czy da się uzasadnić doktorat bez robotów i symulacji robotycznych, koncentrujący się na programowych systemach wieloagentowych AI. Przegląd dotyczy czterech przecinających się obszarów:
- model-based diagnosis (MBD) i diagnozowalność systemów wieloagentowych;
- skorelowane błędy agentów LLM, agregacja i konsensus;
- błędy komunikacji, propagacja informacji i provenance;
- bezpieczna reakcja runtime, odzyskiwanie i rekonfiguracja workflow.

To jest rozpoznanie wstępne. Nie jest to PRISMA/systematic literature review, nie obejmuje wszystkich baz, wersji konferencyjnych, cytowań wstecznych ani pełnej oceny jakości każdego artykułu.

## 2. Najważniejsze ustalenia

### 2.1. Diagnoza wieloagentowa jest już ugruntowanym obszarem

Kalech i Natan (AAAI 2022) opublikowali przegląd model-based diagnosis systemów wieloagentowych, obejmujący około dwóch dekad prac. Rozróżniają m.in. diagnozę planów i koordynacji, rozwiązania scentralizowane i rozproszone oraz diagnozę temporalną i nietemporalną.

**Konsekwencja:** nie można twierdzić, że diagnozowanie awarii w systemach wieloagentowych samo w sobie jest luką. Nowy zakres musi wykazać, co zmieniają systemy oparte na LLM, semantyczne komunikaty, zależne źródła informacji i niejawne wspólne zasoby.

### 2.2. Korelacja błędów LLM i ograniczenia głosowania są już bezpośrednio badane

Morante i Romero García-Rubio (Discover Informatics, 2026) analizują wpływ korelacji błędów na niezawodność agregacji odpowiedzi LLM. Pokazują ograniczenie efektywnej liczby niezależnych głosów przy dodatniej korelacji i raportują pomiary dla różnych konfiguracji modeli.

Praca *Minority Sentinel* (2026) bada przypadki, w których poprawna odpowiedź mniejszości jest tłumiona przez większość w debatach LLM, oraz proponuje klasyfikator wykrywający, kiedy warto odwrócić wynik głosowania.

**Konsekwencja:** korelacja błędów, krytyka majority voting, odzyskiwanie poprawnej opinii mniejszości i meta-klasyfikacja debaty nie mogą być przedstawiane jako nowy wkład bez porównania z tymi pracami.

### 2.3. Błędy komunikacji i propagacja w LLM-MAS mają już empiryczne benchmarki

Zhou i in., *When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems* (arXiv:2610.15459, 2026), przedstawiają taksonomię błędów komunikacji, fault injection i tracing. Raportują eksperymenty na wielu zadaniach, domenach, topologiach i konfiguracjach modeli. Rozróżniają m.in. awarie dostarczenia komunikatu od semantycznego uszkodzenia treści i analizują propagację oraz ochronę dowodów.

**Konsekwencja:** sam benchmark fault injection dla komunikacji, śledzenie propagacji i pomiar skutków utraty/opóźnienia/niekompletności komunikatów są już bliskie istniejącej pracy. Trzeba porównać zakresy szczegółowo, a nie proponować drugi podobny pipeline.

### 2.4. Diagnoza śladów i przypisywanie odpowiedzialności są aktywnym kierunkiem

Prace takie jak *Towards Self-Improving Error Diagnosis in Multi-Agent Systems* (Findings of ACL 2026) podejmują lokalizowanie odpowiedzialnego agenta i kroku błędu w długich śladach. Dodatkowe prace o error dependency graphs i error cascades wskazują, że zależności między błędami i ich propagacja są już eksplorowane.

**Konsekwencja:** przypisywanie błędu agentowi, lokalizacja kroku i grafy zależności nie wystarczą jako samodzielny wkład.

### 2.5. Runtime assurance i kontrakty wykonania również są badane

W 2026 r. opublikowano prace dotyczące trace-based assurance, kontraktów kroków i śladów, fault injection na granicach usług/retrieval/memory oraz runtime governance/uprawnień agentów.

**Konsekwencja:** samo dodanie policy gate, walidatora lub fail-closed wrappera nie stanowi automatycznie nowej metody. Potrzebne jest precyzyjne powiązanie decyzji z diagnozowalnością i dowodami.

## 3. Wstępna mapa pokrycia literaturą

| Obszar | Stan literatury | Wniosek dla doktoratu |
|---|---|---|
| MBD dla MAS | Ugruntowany, istnieją przeglądy | Nie deklarować ogólnej nowości diagnozy MAS |
| Korelacja błędów LLM | Bezpośrednie modele i pomiary | Korelacja nie jest sama w sobie luką |
| Majority voting / minority recovery | Istnieją dedykowane metody | Konieczne silne baseline'y i porównania |
| Communication fault injection | Są nowe empiryczne benchmarki | Unikać odtwarzania ich taksonomii/pipeline'u |
| Error attribution i trace diagnosis | Aktywny obszar | Sama lokalizacja agenta/kroku jest niewystarczająca |
| Runtime assurance / policy gating | Istnieją kontrakty i runtime governance | Nie przedstawiać prostego gate jako nowości |
| Łączne: granice identyfikowalności + provenance + decyzja rekonfiguracji | Wstępnie interesujący punkt przecięcia; niezweryfikowany | Kandydat do dalszego przeglądu, nie potwierdzona luka |

## 4. Kandydat na zawężony problem badawczy

Najbardziej obiecujący kierunek do dalszego sprawdzenia nie brzmi „wykrywanie skorelowanych błędów agentów”, lecz:

**Jakie przyczyny błędów wieloagentowego workflow można zidentyfikować z dostępnych śladów i pochodzenia informacji, gdy agenci współdzielą modele, kontekst, dokumenty lub narzędzia, a kiedy różne przyczyny są obserwacyjnie nierozróżnialne — oraz jak bezpiecznie dobrać reakcję systemu do tego poziomu identyfikowalności?**

Potencjalny wkład naukowy (do weryfikacji):
1. formalna reprezentacja zależności pochodzenia dowodów (provenance/dependency graph) na poziomie źródeł, transformacji, agentów i komunikatów;
2. definicja i analiza klas obserwacyjnej równoważności przyczyn błędów w śladach agentowych;
3. metoda diagnozy zwracająca zbiór hipotez oraz rozróżniająca IDENTIFIED / AMBIGUOUS / UNKNOWN z kontrolą fałszywej atrybucji;
4. polityka rekonfiguracji zależna od zbioru możliwych przyczyn, jakości i niezależności dowodów oraz kosztu błędnej kontynuacji;
5. ewaluacja, czy polityka ogranicza nieuzasadnione przypisania i niebezpieczną kontynuację w porównaniu z baseline'ami.

To nadal może pokrywać się z istniejącymi pracami MBD, trace diagnosis, causal attribution, provenance i runtime assurance. Oryginalność musi zostać wykazana dokładnym porównaniem algorytmów, założeń, definicji i eksperymentów.

## 5. Proponowane doprecyzowanie tytułu (kandydat)

**Provenance-Aware Diagnosability and Safe Reconfiguration of LLM-Based Multi-Agent Workflows under Correlated Information Failures**

**Diagnozowalność uwzględniająca pochodzenie informacji i bezpieczna rekonfiguracja wieloagentowych workflow LLM w warunkach skorelowanych błędów informacyjnych.**

Tytuł jest roboczy. Ogranicza zakres do workflow LLM, gdzie można jawnie rejestrować źródła informacji, wywołania narzędzi, komunikaty i transformacje. Nie oznacza, że metoda lub luka są już potwierdzone.

## 6. Projekt eksperymentalny do dalszego opracowania

### Zadania
Wybrać 2–3 klasy zadań, w których można mieć niezależny ground truth, np.:
- wieloetapowe QA z dokumentami źródłowymi;
- zadania RAG z kontrolowanym zanieczyszczeniem / uszkodzeniem źródła;
- workflow analizy kodu lub danych, gdzie błędny artefakt przechodzi między agentami.

Nie należy zaczynać od wszystkich tych domen jednocześnie. Najpierw wybrać jedną domenę podstawową i jedną replikacyjną.

### Czynniki eksperymentalne
- współdzielenie tego samego modelu vs heterogeniczne modele;
- wspólny vs niezależny prompt i kontekst;
- wspólne vs niezależne źródło dokumentów;
- wspólny vs niezależny retrieval/tool;
- lokalne błędy agenta vs wspólny błąd źródła vs błędy komunikacji;
- brak dowodu / niekompletny ślad / sprzeczne dowody;
- awaria pojedyncza vs kilka współwystępujących przyczyn.

### Metody bazowe
- pojedynczy agent;
- majority vote / self-consistency;
- OR alarmów;
- LLM-as-a-judge;
- niezależna weryfikacja względem oryginalnego źródła;
- MBD lub zbiorowa diagnoza hipotez;
- trace/error attribution baseline;
- HOLD bez diagnozy;
- prosty fail-closed policy gate.

### Metryki
- detection precision/recall/F1 i false-positive rate;
- identyfikowalność, coverage zbioru hipotez i false attribution rate;
- calibration, jeśli metoda zwraca prawdopodobieństwa;
- unsafe continuation i unjustified recovery;
- poprawność wybranej rekonfiguracji;
- jakość i ukończenie zadania;
- latencja, tokeny, wywołania narzędzi i koszt.

### Kontrole metodologiczne
- dopasować marginalną jakość agentów między warunkami korelacji;
- zachować ground truth awarii poza decyzją online;
- rozdzielać splity według dokumentu/źródła/zadania, by ograniczać leakage;
- nie uznawać ponownego wywołania tego samego modelu na tym samym materiale za niezależny dowód;
- stosować paired seeds i bootstrap na poziomie niezależnych zadań/źródeł;
- raportować nieudane i niejednoznaczne diagnozy, nie tylko trafne przypadki.

## 7. Decyzja o dalszym kierunku

**Rekomendacja:** kontynuować bez robotów i bez symulacji robotycznych, ale nie rozpoczynać jeszcze implementacji nowego frameworka. Najpierw:
1. wykonać systematyczniejszy przegląd publikacji z lat 2022–2026 i cytowań prac najbliższych;
2. przygotować macierz porównawczą metod, założeń, danych, definicji awarii i ograniczeń;
3. wybrać precyzyjną definicję „safe reconfiguration” dla workflow informacyjnych (np. HOLD, ponowne pobranie z niezależnego źródła, izolacja źródła, cofnięcie zależnych kroków, przekazanie zadania);
4. sformułować jedną hipotezę główną i 3–4 mierzalne RQ;
5. skonsultować zawężony temat z promotorem.

## 8. Bibliografia początkowa

1. Meir Kalech, Avraham Natan, **Model-Based Diagnosis of Multi-Agent Systems: A Survey**, AAAI 2022, pp. 12334–12341. DOI: [10.1609/aaai.v36i11.21498](https://doi.org/10.1609/aaai.v36i11.21498). Pełny opis: https://mlanthology.org/aaai/2022/kalech2022aaai-model/
2. Santiago Morante, Marta Romero García-Rubio, **Correlation limits the reliability of ensemble decision making with large language models**, Discover Informatics (2026). DOI: [10.1007/s44564-026-00040-z](https://doi.org/10.1007/s44564-026-00040-z).
3. Chuan He et al., **Minority Sentinel: When to Overturn Majority Voting in Multi-Agent LLM Debates**, arXiv:2606.29270 (2026). https://arxiv.org/abs/2606.29270
4. Jinhao Zhou et al., **When Messages Go Wrong: Understanding Communication Faults in LLM-Based Multi-Agent Systems**, arXiv:2610.15459 (2026). https://arxiv.org/abs/2610.15459
5. Jiazheng Li, Emine Yilmaz, Bei Chen, Thu Le, **Towards Self-Improving Error Diagnosis in Multi-Agent Systems**, Findings of ACL 2026. Wstępny rekord bibliograficzny; należy zweryfikować oficjalny ACL Anthology i wersję finalną przed cytowaniem.
6. Ciprian Paduraru, Petru-Liviu Bouruc, Alin Stefanescu, **A Trace-Based Assurance Framework for Agentic AI Orchestration: Contracts, Testing, and Governance**, proceedings 2026. Należy zweryfikować finalny DOI/wersję konferencyjną przed cytowaniem.

## 9. Ograniczenia tego audytu

- To szybki, celowany przegląd źródeł odnalezionych online, a nie pełny systematyczny przegląd literatury.
- Nie wykonano jeszcze pełnej analizy cytowań, wyszukiwania w Scopus/Web of Science/IEEE Xplore/ACM DL ani deduplikacji rekordów.
- Część prac z 2026 r. to preprinty lub świeże publikacje; trzeba sprawdzić status recenzji, wersję finalną i artefakty.
- Nie można na tej podstawie stwierdzić, że proponowany wkład jest pierwszy lub oryginalny.
- Przed złożeniem propozycji doktoratu należy zweryfikować bibliografię i dopasowanie do dyscypliny oraz wymagań promotora.
