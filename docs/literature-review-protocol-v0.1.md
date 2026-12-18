# Protokół systematycznego przeglądu literatury — wersja 0.1

**Status:** protokół do wykonania; nie jest raportem zakończonego SLR.  
**Zakres czasowy:** 2018–2026 plus prace fundamentalne.  
**Data sporządzenia wersji:** 18 grudnia 2026 r.

## 1. Cel
Ustalić, czy istnieje odrębny problem na przecięciu:
1. provenance/data lineage w LLM-based multi-agent workflows;
2. formalnej diagnosability przy częściowych obserwacjach i zależnych dowodach;
3. bezpiecznej rekonfiguracji uzależnionej od statusu diagnozy.

## 2. Pytania przeglądu
- RQ-L1: Jakie metody diagnozy i atrybucji błędów w LLM-MAS już istnieją?
- RQ-L2: Jak reprezentują trace, causal/error dependency graphs i provenance?
- RQ-L3: Czy rozróżniają IDENTIFIED, AMBIGUOUS i UNKNOWN lub równoważne stany?
- RQ-L4: Czy diagnoza steruje runtime reconfiguration/abstention/hold?
- RQ-L5: Jakie założenia przyjmują o kompletności śladów, zaufaniu i niezależności dowodów?

## 3. Bazy i źródła do przeszukania
Scopus, Web of Science Core Collection, IEEE Xplore, ACM Digital Library, ACL Anthology, OpenAlex, arXiv. Dodatkowo backward/forward snowballing dla prac kluczowych.

## 4. Zapytania bazowe
Adaptować składnię do każdej bazy i zapisywać dokładną wersję:
- `("multi-agent" OR multiagent) AND (LLM OR "large language model") AND (failure OR fault OR diagnosis OR attribution)`
- `("agent trajectory" OR "execution trace") AND ("failure attribution" OR "root cause" OR diagnosis)`
- `(provenance OR lineage OR "data dependency") AND (diagnosis OR "fault localization" OR "root cause")`
- `("runtime assurance" OR "runtime verification" OR "safe reconfiguration") AND (agent OR workflow OR LLM)`
- `(diagnosability OR "model-based diagnosis") AND ("partial observation" OR indistinguishable) AND (distributed OR multi-agent)`

## 5. Kryteria włączenia
- recenzowana publikacja lub jawnie oznaczony preprint o istotnym wkładzie;
- opisuje metodę, model, benchmark, dane empiryczne albo standard;
- dotyczy co najmniej jednego z pięciu pytań przeglądu;
- zawiera wystarczające metadane i abstrakt/pełny tekst do ekstrakcji.

## 6. Kryteria wyłączenia
- duplikaty wersji tej samej pracy;
- materiały marketingowe i nieudokumentowane wpisy;
- prace bez związku z diagnozą, provenance, obserwowalnością lub rekonfiguracją;
- publikacje bez wystarczających informacji do klasyfikacji.

## 7. Proces selekcji
1. Wykonać zapytania w każdej bazie i zapisać datę, query, filtry i liczbę rekordów.
2. Wyeksportować DOI/arXiv ID, tytuł, autorów, rok, venue, abstrakt i URL.
3. Deduplikować po DOI, arXiv ID i podobieństwie tytułu.
4. Przeprowadzić screening tytuł/abstrakt.
5. Ocenić pełne teksty według kryteriów włączenia/wyłączenia.
6. Zastosować backward i forward snowballing.
7. Udokumentować liczbę rekordów na każdym etapie i przyczyny wykluczenia.
8. Zamrozić arkusz ekstrakcji i wersję macierzy.

## 8. Pola ekstrakcji
Bibliografia, status recenzji, domena, typ workflow, klasy awarii, model systemu, obserwacje, trace, provenance, causal graph, kompletność, trust/attestation, niezależność dowodów, formalna diagnosability, statusy abstencji, reconfiguration, benchmark, baseline'y, metryki, kod/dane, ograniczenia.

## 9. Ocena jakości
Oceń: precyzję definicji, adekwatność ground truth, kontrolę leakage, rzetelność baseline'ów, analizę niepewności, odtwarzalność, dostępność artefaktów i proporcjonalność wniosków do danych. Nie sumuj punktów jakości w jedną ocenę bez uzasadnienia.

## 10. Aktualny stan wykonania
Wstępny audyt celowany z 18.12.2026 zidentyfikował m.in. MAST/MAST-Data, Who&When, MA-RCA, MAS-FIRE, prace o błędach komunikacji, DCFA, EDGE, AgentTrace, przegląd trajektorii agentów, W3C PROV-DM oraz klasyczną diagnosability DES. To nie jest kompletna lista wynikowa SLR. Liczba rekordów, liczba duplikatów, screening i pełnotekstowe decyzje pozostają **nieustalone** do czasu wykonania wyszukiwań w bazach.

## 11. Reguła raportowania
Nie wolno podawać liczby prac jako wyniku systematycznego przeglądu, jeżeli nie istnieje eksport rekordów i rejestr selekcji. Wersje preprint/venue należy rozróżniać. Wnioski o luce powinny być formułowane jako hipotezy, dopóki przegląd nie zostanie zamknięty.


## 12. Dodatkowe wyszukiwanie celowane z 18.12.2026

W ramach uzupełniającego rozpoznania tytułów i abstraktów wyszukano kombinacje:
- `2026 2025 provenance-aware diagnosis LLM multi-agent workflow correlated failures trace fault attribution safe reconfiguration research papers`
- `LLM multi-agent failure diagnosis provenance lineage correlated evidence RAG agent traces 2026 2025 research`

Zidentyfikowano co najmniej cztery bezpośrednio istotne rekordy: TraceElephant (arXiv:2604.22708), DeFA (arXiv:2610.01256), *From Agent Traces to Trust* (arXiv:2606.04990) i *Early Diagnosis of Wasted Computation* (arXiv:2606.01365). Ich abstrakty wskazują odpowiednio na pełne ślady, grafy zależności i propagacji, przegląd provenance/evidence tracing oraz operacyjną observability workflow.

**Ograniczenie:** jest to uzupełniające wyszukiwanie celowane, nie eksport z baz bibliograficznych. Nie jest ono podstawą do PRISMA flow ani do podania kompletnej liczby rekordów. Wszystkie cztery prace wymagają pełnotekstowej ekstrakcji; DeFA jest szczególnie ważnym baseline do sprawdzenia semantyki zależności upstream i źródeł pierwotnych. Przed zamknięciem SLR należy odnotować dokładne zapytania i liczbę rekordów osobno dla każdej bazy, wersje publikacyjne, duplikaty oraz przyczyny wykluczeń.


## Uzupełnienie protokołu — DeFA i TraceElephant (18.12.2026)

Wykonano analizę pełnego tekstu DeFA (arXiv:2610.01256), pełnej publikacji ACL 2026 TraceElephant oraz oficjalnego kodu/README TraceElephant. Klasyfikację i porównanie zapisano w `docs/defa-traceelephant-comparative-audit-v0.1.md`. TraceElephant należy uwzględnić jako zewnętrzny benchmark pełnych trace'ów, ale jego opublikowany schemat nie dostarcza jawnego atestowanego DAG źródeł. DeFA należy uwzględnić jako bliski baseline grafowej atrybucji; nie wolno utożsamiać deterministycznego proxy z reimplementacją oryginalnej metody.

Ta aktualizacja nie zamyka SLR. Wciąż wymagane są bazy bibliograficzne, eksport rekordów, deduplikacja, screening i pełnotekstowa ekstrakcja według protokołu.
