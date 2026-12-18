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
