# Rozprawa doktorska — manuskrypt roboczy

**Język:** polski (z angielskim tytułem i abstraktem roboczym).  
**Status:** manuskrypt koncepcyjny, niezatwierdzony przez promotora.  
**Docelowa objętość:** około 150 stron tekstu głównego wraz z elementami wymaganymi przez uczelnię; objętość nie jest celem samym w sobie.

## Tytuł roboczy

**Provenance-Aware Diagnosability and Safe Reconfiguration of LLM-Based Multi-Agent Workflows under Correlated Information Failures**

**Diagnozowalność uwzględniająca pochodzenie informacji i bezpieczna rekonfiguracja wieloagentowych workflow opartych na LLM w warunkach skorelowanych błędów informacyjnych**

## Budowanie PDF

Projekt używa XeLaTeX i Biber. W Overleaf ustaw kompilator XeLaTeX i backend bibliografii Biber. Lokalnie:

```bash
latexmk -xelatex -use-biber main.tex
```

Nie jest to jeszcze format uczelniany. Marginesy, strona tytułowa, deklaracje, styl cytowań i wymagane oświadczenia należy dopasować do regulaminu właściwej szkoły doktorskiej.

## Struktura

- `main.tex` — główny dokument.
- `chapters/` — rozdziały rozprawy.
- `frontmatter/` — strona tytułowa i abstrakty.
- `appendices/` — dodatki.
- `references.bib` — bibliografia.

## Zasady rzetelności

1. Nie wpisywać wyników, których nie wygenerowano i nie zweryfikowano.
2. Nie przedstawiać luki badawczej jako potwierdzonej, dopóki nie zakończono systematycznego przeglądu.
3. Wyniki benchmarku syntetycznego oddzielać od eksperymentów na rzeczywistych dokumentach, systemach RAG i modelach LLM.
4. Każde twierdzenie empiryczne powinno wskazywać źródło danych, wersję kodu, konfigurację i artefakt wynikowy.
5. Cytowania oznaczone w pliku BibTeX komentarzem `% VERIFY` wymagają sprawdzenia z oryginalną publikacją przed złożeniem rozprawy.
6. Tekst w nawiasach kwadratowych jest polem do uzupełnienia, a nie informacją o autorze lub uczelni.

## Status naukowy

To początkowy manuskrypt i plan badawczy. W repozytorium istnieją prototypy programowe oraz syntetyczny benchmark, ale nie stanowią one jeszcze walidacji proponowanej metody na rzeczywistych workflow LLM/RAG. Kwestia oryginalności wkładu pozostaje otwarta.


## Aktualizacja merytoryczna — przegląd literatury i formalizacja

Rozdział 3 został rozszerzony o mapę literatury do 2026 r., protokół przeglądu, macierz porównawczą i falsyfikowalne warunki odrzucenia hipotezy luki. To nadal celowany audyt i protokół, a nie zakończony SLR: nie wykonano eksportu i deduplikacji z baz Scopus/Web of Science/IEEE/ACM.

Rozdział 5 formalizuje workflow jako system przejść, graf provenance, zależności dowodów, zaufanie i kompletność lineage, zbiór hipotez, równoważność obserwacyjną, granicę identyfikacji, trzy statusy diagnozy oraz specyfikację warunków bezpiecznej kontynuacji. Formalizacja jest propozycją badawczą wymagającą dalszej weryfikacji, nie udowodnioną teorią ani gwarancją dla prototypu.

Dokumenty uzupełniające:
- `docs/literature-review-protocol-v0.1.md`
- `docs/literature-evidence-matrix-v0.1.md`

Nowe źródła dodano do `references.bib`; metadane preprintów i niektórych rekordów z 2026 r. wymagają finalnego sprawdzenia przed złożeniem rozprawy.


## Aktualizacja implementacji — lineage-derived independence

Prototyp ma teraz dodatkowy punkt wejścia `multiagent_ai.diagnosis.diagnose_with_provenance`. W odróżnieniu od wcześniejszego baseline'u nie opiera niezależności wyłącznie na różnych `origin_id` z obiektu obserwacji: rozwiązuje identyfikatory dowodów do grafu provenance, weryfikuje kompletność wszystkich ścieżek do korzeni i liczy maksymalny zbiór dowodów o parami rozłącznych źródłach pierwotnych. Brak lub brak zaufania do lineage prowadzi do UNKNOWN. Nierozróżnialne hipotezy nadal pozostają AMBIGUOUS.

Nowe testy jednostkowe obejmują wspólny upstream, rozłączne korzenie, niekompletne/niezaufane lineage i obserwacyjną równoważność. Kontrakt i ograniczenia: `docs/provenance-lineage-independence-v0.1.md`. Jest to nadal prototyp: atrybuty zaufania są deklaracjami granicy ingestii, nie kryptograficzną atestacją; rozłączność korzeni nie dowodzi statystycznej niezależności i nie wykrywa niewymodelowanych wspólnych przyczyn.

Literatura została uzupełniona o TraceElephant, DeFA, przegląd evidence tracing/execution provenance oraz failure-aware observability. Te prace dodatkowo zawężają potencjalną lukę. W szczególności DeFA jest obowiązkowym baseline'em pełnotekstowym. Przegląd systematyczny nie jest zakończony: dodatkowe wyszukiwanie webowe nie zastępuje eksportu, deduplikacji i selekcji z baz bibliograficznych.


## DeFA i TraceElephant — porównanie pełnotekstowe

Dodano pełnotekstowy audyt [DeFA i TraceElephant](../docs/defa-traceelephant-comparative-audit-v0.1.md), zaktualizowano rozdziały 3, 8, 9 i 10 oraz bibliografię. DeFA jest bliską metodą grafowej atrybucji: modeluje zależności protokołu i semantyczne, propagację awarii i kontrfaktyczną adjudication. Proponowany wkład musi być węższy i dotyczyć formalnego modelu korzeni źródeł, niezależności lineage, diagnosability i bezpiecznej abstencji. Nie twierdzimy, że DeFA nie śledzi źródeł.

TraceElephant jest zewnętrznym benchmarkiem pełnych śladów. Dodano adapter, który oddziela etykiety gold od danych widocznych dla diagnozy. Dane nie zostały jeszcze pobrane, a wyniki na 220 anotowanych trajektoriach nie zostały wykonane. Syntetyczny test mechanizmu jest opisany w [benchmark protocol](../docs/trace-lineage-comparison-benchmark-v0.1.md).
