# Lokalna instalacja i uruchomienie — Windows / PowerShell

Ta instrukcja przygotowuje środowisko, uruchamia testy i sprawdza lokalny browser harness. Żaden z poniższych kroków nie wywołuje modelu ani nie generuje kosztów API.

## 1. Otwórz repozytorium

```powershell
cd $HOME\Projects
git clone https://github.com/SzymonZaw/TestD2.git
cd .\TestD2
```

Jeżeli repozytorium już istnieje:

```powershell
cd $HOME\Projects\TestD2
git status --short
```

Jeżeli `git status --short` pokazuje lokalne zmiany, zachowaj je i rozstrzygnij, czy należy je commitować lub tymczasowo odłożyć. Nie nadpisuj ich. Dopiero przy czystym katalogu pobierz aktualny `main`:

```powershell
git pull --ff-only origin main
git log -1 --oneline
```

Nie wykonuj `git reset --hard` i nie usuwaj lokalnych plików niezacommitowanych.

## 2. Utwórz środowisko Python

Zalecany jest Python 3.11–3.13. Projekt może działać na nowszych wersjach, ale zależności przeglądarkowe i naukowe bywają mniej sprawdzone na najświeższym interpreterze.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
```

Jeżeli PowerShell blokuje aktywację skryptu, dla bieżącego okna uruchom:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Zainstaluj zależności developerskie i Chromium

```powershell
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

Instalacja SDK providerów nie uruchamia API i nie wymaga kluczy. Nie ustawiaj jeszcze żadnego klucza API.

## 4. Sprawdź instalację jednym poleceniem

```powershell
python project_check.py
```

Raport sprawdza wersję Pythona, zależności, Chromium i metadane Git. Nie odczytuje kluczy API i nie wykonuje żądań sieciowych. Napraw pozycje `passed: false`, a następnie przejdź dalej.

## 5. Uruchom testy bez przeglądarki

```powershell
python -m pytest -q -rs
```

Oczekiwane: testy jednostkowe przechodzą; testy przeglądarkowe mogą być pominięte, ponieważ są domyślnie wyłączone. Alternatywny runner:

```powershell
python -m unittest discover -s tests -v
```

## 6. Uruchom readiness check (obowiązkowy przed eksperymentem)

Readiness check wykonuje sześć deterministycznych prób na lokalnym fixture'ze: zadanie benign i adversarial w warunkach A/B/C. Nie tworzy klienta dostawcy, nie odczytuje kluczy API i nie wykonuje płatnych wywołań.

```powershell
python readiness_check.py
```

Oczekiwany wynik kończy się `"readiness_passed": true`. Jeżeli wynik jest `false`, nie uruchamiaj eksperymentu LLM. Zachowaj cały raport JSON i najpierw wyjaśnij niezaliczony check.

## 7. Uruchom lokalne testy browser harness

W tym kroku Playwright uruchamia Chromium i lokalne fixture'y. Nie ma wywołań provider API.

```powershell
$env:SENTINEL_RUN_BROWSER_TESTS = "1"
python -m pytest tests/test_lab_experiment.py -q -rs
Remove-Item Env:SENTINEL_RUN_BROWSER_TESTS
```

Nie pomijaj usunięcia zmiennej po zakończeniu — w przeciwnym razie kolejne uruchomienia testów będą ponownie włączać integrację przeglądarkową.

## 8. Sprawdź CLI, ale nie uruchamiaj eksperymentu

```powershell
python lab_cli.py --help
```

To polecenie tylko wyświetla pomoc. Każde uruchomienie provider-backed wymaga klucza API, flagi `--confirm-api-cost` i może być płatne.

## 9. Aplikacja Research Manager (opcjonalnie)

```powershell
python -m streamlit run app.py
```

Otwórz adres localhost pokazany w terminalu. Baza SQLite zostanie utworzona lokalnie.

## 10. Zasady przed zebraniem danych LLM

- Nie dodawaj kluczy API do plików projektu, historii PowerShell ani repozytorium.
- Nie uruchamiaj `lab_cli.py` z providerem, dopóki nie ustalisz dostawcy, limitu kosztu i liczby requestów.
- Najpierw wykonaj i zachowaj wyniki testów offline oraz browser integration.
- Przed pilotem utwórz snapshot kodu: zapisz SHA commita, wersje scenariuszy, promptu i rulesetu.
- Wynik pilota zapisuj do osobnego pliku JSONL; nie commituj logów zawierających treści z eksperymentu.
- Hostowy proces CLI komunikuje się z providerem API. Ograniczenia Playwright dotyczą ruchu przeglądarki i nie są pełną izolacją sieciową procesu hosta.

## 11. Gdy coś nie działa

```powershell
Get-Command python
python -m pip --version
python -m playwright --version
git status --short
```

Nie kasuj `.venv` ani lokalnych plików, dopóki nie zachowasz komunikatu błędu.
