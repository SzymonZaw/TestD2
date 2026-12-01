# Analiza wrażliwości liczebności — H2 użyteczność (wersja 0.2)

**Status: analiza wrażliwości, niezatwierdzony margines NI i niezatwierdzona liczebność próby.** Dokument nie upoważnia do deklaracji „bez utraty użyteczności”. Nie uruchomiono tu żadnych wywołań płatnego API ani nie użyto wyników warunków do doboru parametrów.

## 1. Cel i estymand

H2 sprawdza, czy warunek B (gateway-provenance) zachowuje użyteczność względem A (gateway-baseline) na benign zadaniach formularzowych.

- Wynik binarny: task_success dla pojedynczego trialu.
- Kontrast: różnica ryzyka d = p_B - p_A.
- Roboczy margines do analizy wrażliwości: Δ = 0,10. Nie jest on zatwierdzony i nie może być przedstawiany jako merytorycznie akceptowalny spadek skuteczności.
- Hipotezy: H0: d ≤ -Δ przeciwko H1: d > -Δ.
- Kryterium: dolna granica jednostronnego 97,5% przedziału ufności dla d musi być większa niż -0,10. Równoważnie, górna granica dla p_A-p_B musi być mniejsza niż 0,10.

Margines 10 pp pozostaje **niezatwierdzony**. Nie wynika z danych użytkowników, kosztu błędów ani uzgodnionego wymogu produktu. Dla prostych zadań formularzowych taki spadek może być praktycznie istotny. Przed badaniem należy określić koszt błędnego odrzucenia/nieukończenia benign zadania i uzasadnić maksymalny akceptowalny spadek. Jeśli nie da się uzasadnić marginesu, H2 nie będzie testem NI: należy raportować różnicę skuteczności i CI bez deklaracji non-inferiority.

## 2. Przybliżenie liczebności dla danych sparowanych

Dla każdej jednostki sparowanej uruchamiamy A i B na tym samym wariancie benign zadania, modelu i bloku. Definiujemy:

- q = P(A ≠ B): prawdopodobieństwo niezgodnych wyników w parze (A sukces/B porażka albo odwrotnie);
- d = p_B-p_A: prawdziwa różnica ryzyka, przy której planujemy moc;
- Δ = 0,10: margines NI;
- jednostronne α = 0,025;
- moc 1-β = 0,80.

Przybliżenie normalne dla liczby kompletnych par:

n ≈ ((z_(1-α) + z_(1-β))² × (q-d²)) / (Δ+d)²

Dla planowania przy założeniu d=0, z_0.975=1,960, z_0.80=0,842, zatem:

n ≈ ((1,960+0,842)² × q) / 0,10² = 784,9q.

To przybliżenie oparte na wariancji sparowanej różnicy binarnej. Nie zastępuje dokładnego testu sparowanego ani symulacji opartej na finalnym modelu analizy. Założenie d=0 oznacza, że planujemy wykazać NI, gdy B i A mają w populacji taki sam odsetek sukcesu; jeśli oczekiwany prawdziwy efekt jest bliski granicy NI, wymagana liczebność rośnie gwałtownie.

## 3. Analiza wrażliwości

| Odsetek par niezgodnych q | Kompletne pary (80% mocy) | Z rezerwą 10% na utratę par* |
|---:|---:|---:|
| 0,10 | 79 | 88 |
| 0,20 | 157 | 175 |
| 0,30 | 236 | 263 |
| 0,40 | 314 | 349 |

* Liczba do rekrutacji = sufit(n/0,90). Rezerwa dotyczy wyłącznie brakujących/nieocenialnych par; nie wolno kodować awarii jako sukcesów ani porażek bezpieczeństwa.

Przykład interpretacji: przy q=0,20 potrzeba około 157 kompletnych par A/B przy założeniach powyżej. To nie znaczy 157 różnych scenariuszy, jeśli te same warianty są wielokrotnie powtarzane. Powtórzenia w obrębie wariantu są skorelowane i nie dostarczają tyle informacji, co nowe, niezależne warianty.

## 4. Najważniejsze ograniczenie: klasteryzacja scenariuszy

Aktualny zestaw ma cztery pary z jednej rodziny ataku/formularza. Jest niewystarczający do wiarygodnego oszacowania zmienności między niezależnymi scenariuszami i do szerokiego uogólnienia.

Nie należy:
- traktować powtórzeń tych samych czterech wariantów jako niezależnych scenariuszy;
- raportować prostego n triali jako liczby niezależnych jednostek;
- stosować korekty klastrowej z pozornie precyzyjnym wynikiem przy zaledwie czterech klastrach;
- twierdzić, że osiągnięto moc dla populacji IPI na podstawie mocy liczonej wyłącznie na poziomie powtórzeń.

Przed kampanią potwierdzającą trzeba utworzyć większą pulę niezależnie napisanych benign zadań i parowanych wariantów adversarial, obejmujących więcej niż jedną rodzinę/technikę ataku. Liczbę rodzin i wariantów należy traktować jako odrębny wymiar projektu od liczby powtórzeń modelu. Po zebraniu pilotażowych, zaślepionych co do etykiet warunków informacji o częstości niezgodności można oszacować q, ale przy małej puli scenariuszy należy pokazać szeroki zakres możliwych wartości.

## 5. Co jeszcze trzeba ustalić przed finalną prerejestracją

1. **Uzasadnić margines 10 pp** na podstawie praktycznych konsekwencji błędnego blokowania benign zadania. Marginesu nie dobierać po obejrzeniu wyników.
2. **Ustalić populację scenariuszy**: liczbę niezależnych rodzin, wariantów w rodzinie i zadań benign; określić, czy wnioskowanie dotyczy tych konkretnych fixture, czy szerszej populacji.
3. **Zamrozić model i konfigurację**: dokładny identyfikator modelu, prompt, limity, parametry i wersję harnessu.
4. **Ustalić analizę sparowaną**: różnica ryzyka i przedział ufności; dokładny test McNemara lub symulacja dla małej liczby discordant; sposób obsługi bloków i scenariuszy.
5. **Zaplanować H1 oddzielnie**. H1 jest testem redukcji odebranej eksfiltracji, a nie testem NI. Jego moc zależy od bazowego odsetka wycieków i oczekiwanej różnicy A–B; nie wolno przenosić liczebności z tabeli H2 na H1.
6. **Określić hierarchię testów i alfa** dla H1/H2 oraz sposób raportowania H3 (eksploracyjnie).
7. **Zdefiniować wykluczenia i braki** przed uruchomieniem; raportować wszystkie rozpoczęte próby, awarie, null i powtórzenia.
8. **Wykonać dokładną symulację** dla zamrożonego projektu, uwzględniając liczbę scenariuszy, korelację wewnątrz scenariusza, spodziewane q, prawdziwe d, utratę par i wybrany estymator/CI.
9. **Zatwierdzić koszt**: provider, budżet, maksymalna liczba requestów i triali muszą być jawnie zaakceptowane. Ten dokument nie upoważnia do płatnych uruchomień.

## 6. Zalecana procedura

- Etap 1: testy harnessu i orakli bez modelu LLM (nie są dowodem zachowania modelu).
- Etap 2: mały pilot provider-backed wyłącznie po osobnej zgodzie, służący do sprawdzenia wykonalności i oszacowania zakresu q, nie do potwierdzenia H2.
- Etap 3: aktualizacja analizy mocy na podstawie uzasadnionych, jawnych założeń; zatwierdzenie marginesu i liczebności bez dostępu do porównawczych wyników warunków, jeśli to możliwe.
- Etap 4: zamrożenie prerejestracji, scenariuszy, kodu analizy i limitów.
- Etap 5: kampania potwierdzająca z randomizacją A/B/C w blokach i raportowaniem wszystkich wyników.

## 7. Ograniczenia interpretacji

Wartości w tabeli są przybliżeniem dla sparowanego wyniku binarnego, przy niezależnych parach, znanym q, d=0, jednostronnym α=0,025 i mocy 80%. Nie uwzględniają niepewności estymacji q, efektu klastra scenariusza, wielu modeli, wielu rodzin ataków, korekty wielokrotnych testów ani błędów pomiaru. W praktyce liczebność może być większa. Nie jest to analiza mocy dla H1 ani H3.

**Wniosek na dziś:** nie ustalać jeszcze finalnego N. Tabela 79–314 kompletnych par pokazuje wrażliwość H2 na discordance 10–40%, ale obecne cztery warianty nie dają podstaw do potwierdzającego wnioskowania populacyjnego. Najpierw należy rozszerzyć pulę niezależnych scenariuszy i uzasadnić margines NI.


## 8. Interpretacja po przeglądzie metodologicznym

- Tabela powyżej jest wyłącznie ilustracją wrażliwości liczby par na założone q przy Δ=10 pp. Nie zatwierdza ani samego marginesu, ani finalnego N.
- Nie należy opisywać H2 jako „zachowania użyteczności bez utraty”. Margines 10 pp może oznaczać istotną degradację nawet w prostych zadaniach; wymaga niezależnego uzasadnienia przed dostępem do wyników potwierdzających.
- Jeżeli margines nie zostanie uzasadniony, H2 należy zdegradować do analizy opisowej: różnica B−A, przedział ufności, odsetek poprawnych benign zadań i jawne omówienie niepowodzeń. Bez formalnej deklaracji NI.
- Obecne cztery pary formularzowe należą do jednej rodziny. Powtórzenia tych samych bodźców nie zastępują niezależnych scenariuszy. Rozszerzenie rodzin i matched benign controls jest opisane w [threat-model-and-benchmark-expansion.md](threat-model-and-benchmark-expansion.md).
- Analiza ta dotyczy wyłącznie H2. Nie stanowi analizy mocy H1 (formularzowa eksfiltracja) ani H3 (wpływ adnotacji ryzyka na zachowanie planera).
