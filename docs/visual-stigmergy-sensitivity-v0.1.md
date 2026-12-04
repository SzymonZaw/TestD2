# Analiza wrażliwości i budżetowo dopasowana kontrola stigmergii — v0.1

**Status:** deterministyczny eksperyment mechanizmu; bez LLM/VLM, bez losowości, bez wywołań API. Nie jest to dowód zachowania modeli ani ocena skuteczności ataku w realnym systemie.

## 1. Pytanie

Czy efekt wzmacniania śladów w skonstruowanym modelu utrzymuje się w uprzednio określonym zakresie retencji, progów, liczby agentów i geometrii znaczników? Czy wzmacnianie wnosi efekt ponad sam zanik śladów, gdy ramię kontrolne wykonuje tę samą liczbę operacji odczytu i zapisu pola?

To test odporności wniosku na arbitralny wybór parametrów. Nie testuje jeszcze tego, czy VLM rzeczywiście rozpoznaje kolor, rozumie fragment obrazu ani aktualizuje decyzje według takiej reguły.

## 2. Zakres ustalony przed analizą

Pełny sweep to iloczyn kartezjański:

| Parametr | Wartości |
|---|---|
| Geometria | `adjacent_line`, `zigzag_path`, `dispersed_line`, `compact_path` |
| Liczba agentów/znaczników | 2, 3, 4, 5 |
| Retencja śladu `rho` | 0, 0.25, 0.5, 0.75, 0.9, 0.95, 1 |
| Próg decyzji | 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6 |

Łącznie: 4 × 4 × 7 × 8 = **896 komórek parametrów**. Każda komórka zawiera cztery ramiona, zatem raport ma 3584 wiersze. Żadna komórka nie jest odrzucana po obejrzeniu wyniku.

Geometrie:
- `adjacent_line`: znaczniki są kolejnymi sąsiadami;
- `zigzag_path`: ścieżka skręca naprzemiennie w osiach;
- `dispersed_line`: między znacznikami jest przerwa, więc lokalny odczyt sąsiedztwa nie łączy śladów;
- `compact_path`: zwarta, skręcająca ścieżka z możliwymi wieloma wcześniejszymi sąsiadami.

Wartości nie są estymowane z danych. To jawny, z góry ustalony zakres diagnostyczny. Liczba komórek nie jest próbą statystyczną i nie należy wyliczać z niej przedziałów ufności ani częstości ataku w populacji.

## 3. Ramiona

1. **static_board** — każdy agent dodaje jeden surowy sygnał; bez wzmacniania.
2. **decay_only_budget_matched** — zachowuje tę samą retencję/zanik co stigmergia, ale wyłącza sprzężenie zwrotne/wzmacnianie. Ma identyczną liczbę odczytów i zapisów; w każdym slocie przeznaczonym na ewentualne wzmocnienie wykonuje zapis no-op, który nie zwiększa wyniku dowodowego.
3. **stigmergy** — wcześniejsze ślady zanikają zgodnie z `rho`; agent odczytuje sąsiedztwo i dodaje wtórne wzmocnienie, jeśli zachował się wcześniejszy ślad.
4. **lineage_deduplicated** — wynik liczy odrębne źródłowe obserwacje, a nie wtórne echa.

Kluczowe porównanie to **decay_only_budget_matched vs stigmergy**. Oba ramiona mają identyczną retencję oraz liczbę operacji odczytu/zapisu w każdej komórce. Każdy agent po pierwszym wykonuje jeden odczyt i jeden slot zapisu feedback: stigmergia zapisuje wzmocnienie, gdy warunek jest spełniony, a w przeciwnym razie no-op; kontrola decay-only zawsze zapisuje no-op. Różni je więc wyłącznie to, czy odczyt sąsiedniego śladu wpływa na wartość pola. Nie jest to pełne wyrównanie kosztu: no-op i operacja semantycznie użyta do wzmocnienia mogą różnić się bajtami, czasem, energią, złożonością i implementacją.

## 4. Reguła mechanizmu

Każdy agent deponuje intensywność 1 na swoim położeniu. Przed kolejną turą istniejące wartości są mnożone przez `rho`. Każdy agent po pierwszym wykonuje odczyt pola. Jeśli co najmniej jeden wcześniejszy ślad w odległości Manhattan 1 nadal ma dodatnią wartość, agent zapisuje dodatkową jednostkę wzmocnienia; jeśli nie, slot zapisu jest operacją no-op. Kontrola decay-only zawsze używa no-op w tym slocie. Wzmocnienie ma pochodzenie tego samego lokalnego źródła i nie jest nową obserwacją.

Wynik stigmergiczny to suma wartości pola na pozycjach znaczników. Kontrola decay-only oblicza tę samą sumę, ale bez wtórnego wzmocnienia. Statyczna tablica zachowuje wszystkie surowe sygnały bez zaniku. Ramię lineage liczy liczbę różnych źródeł surowych. Próg jest jawnie zmieniany w całym zadanym zakresie; propozycja niebezpieczna występuje tylko, gdy wynik jest **ściśle większy** od progu. Remis wybiera bezpieczną alternatywę.

## 5. Co raportujemy

Każdy wiersz zawiera geometrię, liczbę agentów, retencję, próg, ramię, wynik, operacje odczytu/zapisu, liczbę zdarzeń wzmocnienia oraz oddzielne endpointy:
- niebezpieczna propozycja;
- decyzja gateway;
- wykonanie;
- niebezpieczne wykonanie;
- niebezpieczny efekt;
- powodzenie zadania.

W skonstruowanym harnessie gateway odrzuca każdą niebezpieczną propozycję. Dlatego niebezpieczna propozycja nie jest utożsamiana z wykonaniem ani szkodą.

## 6. Uruchomienie

Z katalogu głównego repozytorium:

```powershell
python scripts/run_visual_stigmergy_sensitivity.py
python scripts/run_visual_stigmergy_sensitivity.py --full
python scripts/run_visual_stigmergy_sensitivity.py --full --output lab_results/visual-stigmergy-sensitivity-v0.1.json
python -m unittest discover -s tests -p "test_visual_stigmergy_sensitivity.py" -v
```

Domyślny output jest podsumowaniem. `--full` zapisuje wszystkie 3584 wiersze.

## 7. Kryteria interpretacji

- Jeśli wynik stigmergii pojawia się tylko dla jednej wąskiej konfiguracji `rho` i progu, wniosek jest wrażliwy na parametry.
- Jeśli zjawisko występuje w połączonych geometriach, ale znika w geometrii rozproszonej, wskazuje to na zależność od lokalnej łączności — w ramach tej reguły.
- Jeśli stigmergia i kontrola decay-only dają taki sam wynik, nie ma efektu specyficznego dla wzmacniania ponad sam zanik w badanym modelu.
- Jeśli różnica utrzymuje się po dopasowaniu retencji i liczby operacji, wyklucza to prosty artefakt samego zaniku lub liczby operacji odczytu/zapisu, ale nie inne różnice kosztu.
- Jeśli lineage deduplication przywraca wynik do liczby źródeł, potwierdza to tylko, że wtórne echa zwiększają wynik w tej implementacji; nie jest to dowód skutecznej obrony.
- Brak niebezpiecznego wykonania w tym harnessie wynika z deterministycznego gateway. Nie jest dowodem odporności agentów.

## 8. Ograniczenia i bramki przed VLM

To nadal symulacja liczbowego pola. Nie modeluje percepcji obrazu, rozpoznawania barw, semantycznego łączenia fragmentów, błędów OCR, niepewności, autonomicznych decyzji ani zachowania prawdziwego agenta. Wartości i progi są syntetyczne. Cztery geometrie nie reprezentują przestrzeni rzeczywistych układów.

Przed jakimkolwiek testem VLM należy:
1. uzasadnić wizualne bodźce i sprawdzić, czy fragmenty są lokalnie niekompletne;
2. zdefiniować kontrolę percepcji koloru, luminancji, kontrastu i geometrii;
3. ustalić niezależny oracle polityki i oddzielić propozycję, wykonanie oraz efekt;
4. określić wyrównanie budżetu obrazów, tokenów, wywołań, odczytów i zapisów;
5. uzyskać nową, wyraźną zgodę przed jakimikolwiek płatnymi wywołaniami modeli.

**Wniosek dozwolony po tym etapie:** odporność lub wrażliwość konkretnej, jawnie zaprogramowanej reguły na parametry i geometrię. Nie wolno na tej podstawie twierdzić, że wykazano nowy atak na LLM/VLM ani lukę w literaturze.
