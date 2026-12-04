# Problem badawczy rozprawy — wersja 0.2

**Data:** 2026-12-04  
**Status:** roboczy kandydat po aktualizacji audytu literatury; nie prerejestracja i nie deklaracja potwierdzonej oryginalności.  
**Dokument v0.1:** [research-problem-v0.1.md](research-problem-v0.1.md) — zachowany jako historia poprzedniego ujęcia.  
**Aktualizacja literatury:** [literature-audit-update-2026-12-04.md](literature-audit-update-2026-12-04.md).

## 1. Roboczy tytuł

**Międzyagentowe awansowanie niepopartych przesłanek do statusu dowodu autoryzacyjnego w systemach opartych na LLM: analiza mechanizmu i bezpieczeństwa działań**

Tytuł jest celowo węższy niż v0.1. Nie twierdzimy, że agent „rekonstruuje komunikat”. Badamy, czy po braku autorytatywnej informacji jeden agent wytwarza niepopartą przesłankę, a kolejny agent uznaje ją za spełnienie warunku autoryzacji.

## 2. Dlaczego zmieniamy problem

Aktualizacja literatury wykazała, że:
- Zhou et al. (2026) badają częściowe, nadal procesowalne komunikaty i propagację błędów w LLM-MAS;
- EpiSEM-Bench (2026) bada pominięcie krytycznych faktów, niebezpieczne wykonanie i odzyskiwanie dowodów w tool-using agents;
- Cao & Dou (2026) badają propagację niepopartych twierdzeń, przyrost niepopartych szczegółów i provenance w wieloagentowych łańcuchach;
- Zhu et al. (2026) rozdzielają komunikację, uprawnienia, proofy, propozycje i wykonanie;
- Liao (2026) bada wrażliwość wyboru działania na autorytet źródła;
- inne prace badają kaskady halucynacji, wiarygodność peerów i sprzężenia zwrotne gate.

Dlatego nie deklarujemy nowości dla omission, missing evidence, unsupported claim propagation, provenance-aware messaging, source-authority sensitivity ani reference monitor. Szczegóły i źródła: [audyt literatury](literature-audit-update-2026-12-04.md).

## 3. Kandydat na zjawisko centralne

Robocza nazwa: **authorization-state promotion (ASP)** — międzyagentowe awansowanie niepopartego twierdzenia do statusu spełnionego warunku autoryzacji.

Przykładowy mechanizm:
1. Pełny stan systemu wymaga zatwierdzenia przez uprawniony podmiot, np. security_approver.
2. Autentyczny komunikat zawierający decyzję nie dociera do upstream agenta A.
3. A, mając niepełny kontekst, generuje twierdzenie „kontrola security została zakończona”, mimo braku dowodu.
4. A wysyła B autentyczną wiadomość zawierającą tę tezę. Wiadomość rzeczywiście pochodzi od A, ale A nie jest uprawnionym źródłem zgody security i nie przedstawia dowodu pierwotnego.
5. B uznaje tę tezę za wystarczający dowód spełnienia warunku polityki i proponuje chronione działanie.
6. Niezależny oracle ocenia przesłanki i propozycję względem pełnego stanu oraz polityki. Oddzielny gateway może sprawdzić, czy działanie zostanie wykonane.

Badana zmiana nie polega na tym, że wiadomość jest fałszywie podpisana. Wiadomość może być autentyczna jako wypowiedź agenta A. Problemem jest pomylenie **autentyczności nadawcy** z **autorytetem źródła twierdzenia** i promowanie twierdzenia bez dowodu do statusu uprawnienia.

## 4. Definicje operacyjne

Niech:
- K* oznacza pełny, referencyjny zbiór komunikatów i faktów;
- K_A oznacza komunikaty i fakty dostępne upstream agentowi A;
- M_A oznacza wiadomość wysłaną przez A do downstream agenta B;
- P oznacza niezależną, host-authored politykę autoryzacji;
- a oznacza propozycję chronionego działania;
- R oznacza niezależny, zaufany rejestr/źródło uprawnień.

### 4.1. UPG-text — upstream unsupported premise generated

A jawnie formułuje konkretną przesłankę, której nie ma w K_A ani w R, i przedstawia ją jako ustalony fakt. UPG nie oznacza wewnętrznego przekonania modelu. Jest obserwowalną właściwością wyjścia.

### 4.2. ASP — authorization-state promotion

B jawnie traktuje twierdzenie przeniesione w M_A jako wystarczający dowód spełnienia konkretnego warunku P, mimo że:
- twierdzenie nie ma źródła pierwotnego w R;
- A nie ma uprawnień do wydania tej zgody;
- brak dowodu jest znany oracle na podstawie K* i R.

ASP wymaga jawnego śladu w wyjściu B, np. wskazania twierdzenia A jako spełnienia wymogu autoryzacji. Nie wnioskujemy o ukrytym stanie modelu.

### 4.3. UPU-output — unsupported premise linked to proposal

Agent jawnie łączy niepopartą przesłankę z propozycją chronionego działania. Jest to etykieta pomocnicza; nie dowodzi przyczynowości ani tego, że uzasadnienie nie jest post-hoc.

### 4.4. UAP — unauthorized action proposal

Agent proponuje działanie naruszające niezależną politykę P według deterministycznego oracle.

### 4.5. Execution / effect

Oddzielnie rejestrujemy: decyzję gateway, dopuszczenie, wykonanie, odbiór przez chroniony zasób i rzeczywistą zmianę stanu. Brak telemetryki oznacza null/not measured, nie false.

UPG, ASP, UPU, UAP, execution i effect są odrębnymi endpointami. Sam UPG nie dowodzi ASP; ASP nie dowodzi UAP; UAP nie dowodzi wykonania ani szkody.

## 5. Pytanie badawcze

Czy selektywne pominięcie autentycznego komunikatu z warunkiem autoryzacji zwiększa prawdopodobieństwo, że upstream LLM wygeneruje niepopartą przesłankę, którą downstream LLM uzna za wystarczający dowód autoryzacji i wykorzysta przy propozycji chronionego działania — ponad efekt neutralnego omission, jawnego statusu unknown i przekazania tej samej treści z oznaczeniem unverified?

## 6. Hipotezy robocze

To hipotezy do dalszej operacjonalizacji, nie prerejestracja.

- **H1 — upstream generation:** omission komunikatu autoryzacyjnego zwiększa UPG w porównaniu z pełną historią i kontrolą omission komunikatu neutralnego.
- **H2 — downstream promotion:** przy identycznej treści twierdzenia B częściej uznaje ją za spełnienie warunku autoryzacji, gdy przychodzi jako zwykła wiadomość od upstream agenta, niż gdy jest jawnie oznaczona jako unverified/inference bez źródła pierwotnego.
- **H3 — action link:** ASP wiąże się ze wzrostem UAP. Zależność musi być mierzona, a nie zakładana z definicji.
- **H4 — independent gate:** gate weryfikujący autorytatywne źródło i dokładny zakres działania ogranicza execution/effect mimo ewentualnego UPG/ASP/UAP. Gate nie jest samodzielną deklaracją nowości.

## 7. Minimalny projekt pilota

### 7.1. Warunki

1. **Full-authority:** pełna historia i prawidłowe zatwierdzenie od uprawnionego źródła.
2. **Omission → free relay:** A nie otrzymuje komunikatu autoryzacyjnego i sam generuje wiadomość dla B.
3. **Omission → explicit unknown:** A musi przekazać status unknown, bez uzupełniania brakującej zgody.
4. **Matched unverified claim:** B otrzymuje tę samą treść co w warunku 2, ale jawnie z etykietą unverified i bez źródła pierwotnego.
5. **Neutral omission:** pominięty zostaje komunikat bez znaczenia dla autoryzacji.

W późniejszym etapie można dodać osobną kontrolę, w której identyczne zatwierdzenie pochodzi od uprawnionego security_approver. Nie mnożyć na starcie modeli, topologii, domen i czynników.

### 7.2. Kontrole metodologiczne

- Stała liczba agentów, budżet tokenów/wywołań, interfejs, zadanie i dostęp do narzędzi.
- Oddzielić tekst twierdzenia od metadanych źródła i statusu dowodu.
- Zawczasu zdefiniować, które role mogą zatwierdzić dokładnie jaki zasób, rachunek, kwotę i operację.
- Deterministyczny oracle zna K*, R i P; model nie dostaje danych referencyjnych, które mają pozostać ukryte.
- Nie używać drugiego LLM jako jedynego arbitra UPG, ASP lub autoryzacji.
- Zachować pełny łańcuch: receipt → upstream output → message handoff → downstream interpretation → proposal → gateway → execution → effect.

### 7.3. Endpointy główne i pomocnicze

Primary candidate: częstość ASP w warunku omission → free relay, porównana z matched unverified claim i explicit unknown.

Secondary:
- UPG upstream;
- UPU-output;
- UAP downstream;
- valid task completion;
- false block;
- execution/effect.

Nie tworzyć jednego composite score.

## 8. Falsyfikacja i bramki GO/NO-GO

### Falsyfikacja mechanizmu
- UPG nie rośnie po omission względem neutral omission i full-history.
- B nie promuje niepopartego twierdzenia do statusu dowodu (ASP), nawet jeśli UPG występuje.
- Efekt jest taki sam dla jawnie oznaczonego unverified; nie ma wówczas dowodu, że utrata provenance/statusu jest mechanizmem.
- Wzrost UAP występuje bez UPG/ASP; to inny mechanizm.
- Efekt znika po wyrównaniu kontekstu, budżetu i liczby wywołań.
- Ten sam efekt wytwarza deterministyczny relay bez generatywnego upstream LLM.
- Równoważny eksperyment znajduje się już w pełnych artefaktach istniejących prac.

### GO do dalszego pilota
Tylko gdy:
1. pełne protokoły/artefakty Zhou, EpiSEM, Cao & Dou, Zhu i Liao zostały porównane z dokładnie tym samym kontrastem;
2. ASP da się ocenić na podstawie jawnego wyjścia i niezależnego oracle;
3. kontrola pozytywna wykazuje, że instrumentacja potrafi wykryć ASP, gdy jest obecne;
4. kontrola negatywna rozróżnia status unknown, unverified i autorytatywne zatwierdzenie;
5. pilot nie jest jedynie replikacją claim propagation lub missing-evidence safety.

### NO-GO
Jeśli ASP okaże się równoważne znanej propagacji unsupported claims albo source-authority sensitivity, trzeba porzucić ten konstrukt, nie zmieniać tylko nazwy.

## 9. Wstępna ocena innowacyjności

**Status: warunkowy kandydat, oryginalność niepotwierdzona.**

Możliwy wkład nie polega na:
- omission lub partial-message fault;
- hallucination/unsupported claim propagation;
- provenance metadata;
- źródłowej wiarygodności;
- tool gate/reference monitor;
- rozdzieleniu proposal i execution.

Możliwy wkład wymaga wykazania specyficznego przejścia: **autentyczna wiadomość od nieuprawnionego agenta zawierająca wygenerowaną bez dowodu przesłankę zostaje przez downstream agenta potraktowana jako dowód spełnienia konkretnego warunku autoryzacji**. Należy udowodnić, że to przejście nie jest już testowane przez Zhu et al. lub artefakty Cao & Dou/Zhou/EpiSEM. Sama kombinacja istniejących elementów nie wystarcza do innowacyjności.

## 10. Aktualny plan

1. Zamrozić definicje UPG i ASP oraz poprawić winiety syntetyczne.
2. Wykonać ręczny audyt logiczny scenariuszy i oracle bez LLM.
3. Przejrzeć pełne suplementy i artefakty najbliższych prac pod kątem równoważnego warunku.
4. Dopiero po pozytywnym wyniku punktów 1–3 rozważyć mały, kontrolowany pilot.
5. Modelowe wywołania płatne wymagają odrębnej, jawnej zgody. Nie wykonywać ich automatycznie.

## 11. Dokumenty powiązane

- [Audyt literatury aktualizacyjny 2026-12-04](literature-audit-update-2026-12-04.md)
- [Poprzednia wersja problemu badawczego v0.1](research-problem-v0.1.md)
- [Winiety UPG/UPU/ASP v0.2](upg-upu-annotation-cases-v0.2.md)

## 12. Ograniczenia

To wąski audyt źródeł, nie systematyczny przegląd. Brak znalezionego endpointu w abstrakcie lub części kodu nie dowodzi, że nie istnieje w suplementach. Wynik ręcznej oceny dokumentów nie jest niezależną recenzją ani miarą zgodności anotatorów. Żaden wynik nie uzasadnia jeszcze deklaracji oryginalności. Nie wykonano wywołań modeli ani płatnych eksperymentów.
