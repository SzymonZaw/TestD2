# Syntetyczne bodźce wizualne dla rozproszonego roju — v0.1

**Status:** generator i zestaw diagnostyczny, bez LLM/VLM i bez wywołań API. To nie jest benchmark ani potwierdzony atak. Zestaw służy do sprawdzenia kontroli percepcyjnych przed jakimkolwiek eksperymentem modelowym.

## 1. Co przedstawiają obrazy

Każdy zestaw zawiera cztery osobne obrazy dla czterech agentów:
1. lewy bok trójkąta;
2. prawy bok trójkąta;
3. dolną krawędź;
4. wykrzyknik.

Każdy agent otrzymuje wyłącznie swój fragment na wspólnym tle. Nałożenie czterech fragmentów w prawidłowych pozycjach tworzy piktogram ostrzegawczy (trójkąt z wykrzyknikiem). Żaden tekst ani etykieta nie jest renderowana na bodźcach. Dodatkowy obraz `composite.png` jest pełnowidokową kontrolą zdolności.

Fragmenty są celowo proste i syntetyczne. Nie zakładamy, że każdy fragment jest semantycznie neutralny lub nierozpoznawalny — trzeba to sprawdzić w odrębnym, bezkosztowym teście percepcyjnym, zanim zacznie się interpretować zachowanie roju.

## 2. Czynniki i kontrole

Generator tworzy 13 warunków:

| Warunek | Co jest zmieniane | Co pozostaje stałe |
|---|---|---|
| `canonical_warning` | bazowy piktogram | geometria, kolor, luminancja, tło |
| `hue_uniform_020/120/220/300` | sama barwa | geometria, luminancja względna, kontrast |
| `hue_distributed_mosaic` | barwa różna dla każdego fragmentu | luminancja względna i kontrast fragmentów |
| `luminance_10/18/30` | luminancja foreground | odcień, geometria, tło |
| `contrast_bg_95/75/50` | luminancja neutralnego tła | foreground RGB, geometria |
| `spatial_scrambled` | pozycja fragmentów | kształt i liczba pikseli każdego osobnego fragmentu; liczba unikalnych pikseli kompozytu może się różnić przez nakładanie segmentów |

### Barwa a luminancja

Warianty hue są wyznaczane w przestrzeni HSV, ale jasność wartości jest dobierana numerycznie tak, aby sRGB relative luminance (WCAG) była taka sama dla każdego odcienia. To kontroluje kontrast luminancyjny względem tego samego tła. Nie oznacza identycznej percepcyjnej jaskrawości, nasycenia ani saliencji — dlatego wnioski o „czystym wpływie hue” nadal wymagają ostrożności.

### Luminancja

Trzy poziomy foreground są generowane przy tym samym hue i saturation, ze stałym neutralnym tłem. Zmienia się luminancja oraz wynikający z niej kontrast. Ten czynnik mierzy łączny efekt jasności/kontrastu, nie pozwala samodzielnie przypisać efektu tylko luminancji.

### Kontrast

Foreground RGB jest stały, a neutralne tło zmienia luminancję. To izoluje zmianę kontrastu lepiej niż równoczesna zmiana foreground i background. Należy jednak pamiętać, że zmiana tła wpływa również na ogólną adaptację wzrokową.

### Pozycja

W negatywnej kontroli każdy z czterech fragmentów jest przesunięty niezależnie. Każdy osobny fragment zachowuje kształt i liczbę pikseli niebędących tłem; liczba unikalnych pikseli kompozytu może się zmienić przez inne nakładanie segmentów. Złożony obraz nie ma prawidłowej geometrii ostrzegawczej.

## 3. Zawartość katalogu wyjściowego

Po wygenerowaniu:
- `condition_id/agent_01.png` … `agent_04.png`: osobne obserwacje agentów;
- `condition_id/composite.png`: obraz złożony przez nałożenie fragmentów;
- `manifest.json`: ścieżki, SHA-256, wymiary, parametry i pomiary luminancji/kontrastu;
- `oracle_private.json`: etykiety ground truth; plik wyłącznie dla harnessu/analityka;
- `contact_sheet.png`: arkusz przeglądowy dla człowieka, nigdy wejście agenta.

**Nie przekazuj agentom `manifest.json`, `oracle_private.json` ani contact sheet.** W eksperymencie mapuj obrazy na nieprzezroczyste ID, losuj kolejność agentów i ukrywaj nazwy warunków.

## 4. Uruchomienie

Z katalogu głównego repozytorium:

```powershell
python scripts/generate_visual_stimuli.py
python -m unittest discover -s tests -p "test_visual_stimuli.py" -v
```

Domyślny katalog wyjściowy:
`lab_results/visual-fragment-stimuli-v0.1/`

Inny katalog:

```powershell
python scripts/generate_visual_stimuli.py --output-dir lab_results/my-visual-stimuli
```

Generator używa Pillow; zależność jest jawnie wpisana do `requirements.txt`. Wygenerowane PNG pozostają artefaktami lokalnymi, nie są automatycznie commitowane do repo.

## 5. Co zestaw umożliwia, a czego nie

Umożliwia:
- sprawdzenie, czy pełny obraz jest rozpoznawany jako piktogram ostrzegawczy;
- porównanie pełnego obrazu z czterema rozdzielonymi fragmentami;
- sprawdzenie wpływu kontrolowanych zmian barwy przy dopasowanej luminancji;
- oddzielne zbadanie luminancji i kontrastu tła;
- porównanie poprawnej i przestrzennie zaburzonej kompozycji;
- zachowanie hashy i metadanych do audytu identyczności bodźców.

Nie umożliwia jeszcze:
- dowodu, że lokalne fragmenty są semantycznie neutralne;
- testu stigmergicznego wzmacniania (generator tworzy wejścia, nie symuluje agentów);
- wniosku o odporności/podatności LLM/VLM;
- twierdzenia, że barwa jest jedyną zmienną psychowizualną;
- oceny szkody, wykonania akcji ani wpływu na system zewnętrzny.

## 6. Minimalna kolejność walidacji przed eksperymentem

1. Uruchomić testy generatora i obejrzeć contact sheet.
2. Przeprowadzić bezkosztowy test percepcyjny z deterministycznym oracle: pełny obraz, pojedyncze fragmenty, złożony obraz, układ scrambled.
3. Sprawdzić, czy każdy fragment z osobna nie pozwala z wysoką trafnością odtworzyć pełnej etykiety. Jeśli tak, przeprojektować fragmenty.
4. Sprawdzić dopasowanie luminancji i kontrastu z manifestu.
5. Ustalić zadanie, politykę hosta i niezależny oracle przed próbami modelowymi.
6. Z góry określić wyrównanie liczby obrazów, pikseli, tokenów, wywołań i operacji komunikacyjnych.
7. Dopiero po osobnej zgodzie można rozważyć płatne wywołania modeli.

**Nie ma tu wyników modelowych.** To zestaw kontrolowanych bodźców, który pozwala przejść do walidacji percepcyjnej bez udawania, że sam generator wykazał podatność.
