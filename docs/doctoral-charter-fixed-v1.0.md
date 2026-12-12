# Karta doktorska — stały temat, cel i zadania badawcze (wersja 1.0)

> **STATUS FORMALNY W DOKUMENTACJI: STAŁE / NIEZMIENNE RAMY ROZPRAWY.**
>
> Niniejsza karta ustanawia wiążącą ramę całej pracy doktorskiej w repozytorium: temat, cel główny, problem nadrzędny i zadania szczegółowe. Żaden późniejszy audyt literatury, wynik eksperymentu, ograniczenie implementacyjne ani nowy pomysł asystenta nie upoważnia do samodzielnej zmiany tej ramy, zastąpienia jej innym tematem lub przeniesienia priorytetu na inny program badawczy.
>
> Zmiana tej karty może nastąpić wyłącznie na wyraźne polecenie i po decyzji autora pracy (oraz — w zakresie wymaganym procedurą akademicką — promotora/rady). Wyniki badań mogą zmieniać hipotezy robocze, dobór metod, kolejność i zakres eksperymentów oraz siłę wniosków, ale nie zmieniają automatycznie zatwierdzonego tu tematu, celu i zadań.
>
> **Stałość ramy nie jest twierdzeniem, że luka literaturowa została już dowiedziona.** Oryginalność wkładu wymaga udokumentowanej weryfikacji. Jeśli literatura ujawni bliskie rozwiązanie, należy zawęzić lub przeformułować konkretny wkład w granicach tego samego tematu i celu, przedstawić konflikt autorowi i udokumentować decyzję. Nie wolno ukrywać pokrycia literaturowego ani deklarować nowości bez podstaw.

**Wersja:** 1.0  
**Data ustanowienia:** 12 grudnia 2026 r.  
**Repozytorium:** `SzymonZaw/TestD2`, gałąź `main`.

---

## 1. Niepodważalny temat rozprawy

### Tytuł angielski — tytuł nadrzędny

**Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**

### Tytuł polski

**Diagnozowalność i bezpieczna rekonfiguracja zespołów robotów VLA w warunkach skorelowanych błędów percepcji**

Temat obejmuje bezpieczeństwo i odporność zdecentralizowanych zespołów robotów wykorzystujących modele Vision-Language-Action (VLA), ze szczególnym uwzględnieniem wspólnych (common-mode) błędów percepcji i interpretacji semantycznej, możliwości ich wykrycia i diagnozy na podstawie informacji dostępnej w zespole oraz bezpiecznej reakcji/rekonfiguracji, gdy pewność diagnozy jest ograniczona.

Nie jest to rozprawa o samym benchmarku SAFE/VLA-Tug, samym wykrywaniu awarii pojedynczego VLA, ogólnym konsensusie wieloagentowym, stigmergii, bezpieczeństwie agentów webowych ani o ogólnej fuzji sensorów. Są to ewentualnie narzędzia, baseline'y lub odrębne kierunki — nie temat tej rozprawy.

## 2. Niepodważalny problem nadrzędny

W zespole robotów VLA kilka robotów może jednocześnie otrzymać podobne lub częściowo wspólne obserwacje, korzystać z podobnych modeli, danych, reprezentacji albo warunków środowiskowych. W rezultacie ich błędy semantyczne mogą być zależne. Zgodność decyzji robotów nie gwarantuje wtedy poprawności: kilka robotów może zgodnie zaakceptować tę samą błędną interpretację i zaproponować niebezpieczne działanie.

Indywidualne monitory awarii, głosowanie większościowe, konsensus i zwykła redundancja mogą nie wystarczyć, gdy źródło błędu jest wspólne. Jednocześnie diagnoza przyczyny może być nieidentyfikowalna na podstawie dostępnych obserwacji. System powinien zatem rozróżniać co najmniej:
1. lokalny błąd/awarię pojedynczego robota;
2. wspólny błąd wielu robotów;
3. stan niejednoznaczny, w którym nie można wiarygodnie wskazać przyczyny lub źródła;
4. stan nominalny.

Problemem naukowym jest ustalenie warunków, w których takie stany są wykrywalne i diagnozowalne, oraz zaprojektowanie i zweryfikowanie bezpiecznej reakcji zespołu, która nie zakłada diagnozy silniejszej niż pozwalają na to dane.

## 3. Niepodważalny cel główny

**Celem głównym rozprawy jest opracowanie i empiryczna walidacja metody diagnozowalnościowo świadomego monitorowania bezpieczeństwa oraz bezpiecznej rekonfiguracji zdecentralizowanych zespołów robotów VLA, która uwzględnia zależność błędów percepcji między robotami, rozpoznaje granice identyfikowalności lokalnych i wspólnych awarii oraz dobiera reakcję zespołu adekwatną do poziomu dostępnej diagnozy.**

Cel obejmuje cały łańcuch:
- modelowanie i pomiar zależności błędów;
- wykrywanie niebezpiecznego stanu zespołu;
- diagnozę lokalną/wspólną lub jawne stwierdzenie nieidentyfikowalności;
- wybór bezpiecznej reakcji/rekonfiguracji;
- ocenę wpływu na bezpieczeństwo, skuteczność zadania, fałszywe alarmy, opóźnienie i koszt działania.

Samo porównanie SAFE i VLA-Tug jest etapem wstępnym i nie realizuje samodzielnie celu głównego. Nowy algorytm nie jest z góry przesądzony: jego zaprojektowanie i zakres wynikają z tego, co wykażą baseline'y i formalna analiza diagnozowalności. Jeśli istniejące metody okażą się wystarczające, rozprawa ma to rzetelnie wykazać i wskazać warunki ich wystarczalności; nie wolno sztucznie dodawać złożoności dla pozornej nowości.

## 4. Niepodważalne zadania szczegółowe całej rozprawy

Poniższe zadania są stałym zakresem pracy. Mogą być realizowane iteracyjnie, a ich metody i szczegółowe eksperymenty mogą być aktualizowane, ale nie mogą być po cichu usuwane ani zastępowane innym programem badawczym.

### Z1. Systematyczny przegląd literatury i analiza stanu wiedzy
Przeprowadzić reprodukowalny przegląd prac dotyczących: detekcji awarii VLA/VLM i robot foundation models; skorelowanych/common-mode failures; rozproszonej diagnostyki i diagnosability w zespołach robotów; cooperative perception i social diagnosis; różnorodności modeli/sensorów; fault-tolerant control, runtime assurance i safe reconfiguration. Porównać założenia, klasy awarii, obserwowalność, modele zależności, dane, baselines, metryki, walidację i dostępność kodu. Wskazać, które elementy są już znane, a które pozostają niewystarczająco zbadane w kontekście VLA.

### Z2. Formalizacja modelu zespołu i klas błędów
Zdefiniować model zdecentralizowanego zespołu VLA, przepływ obserwacja–reprezentacja–propozycja akcji–wykonanie, lokalne i wspólne przyczyny błędów, zależność błędów, obserwowalność, diagnozy i warunki identyfikowalności. Rozdzielić błąd percepcji, błąd interpretacji semantycznej, błąd propozycji akcji, błąd wykonania oraz niebezpieczny skutek.

### Z3. Charakterystyka i kontrolowane badanie korelacji błędów
Opracować eksperymentalne warunki niezależnych, częściowo zależnych i wspólnych błędów. Mierzyć marginalne prawdopodobieństwo błędu każdego robota, współwystępowanie błędów, zależność statystyczną, wspólny błąd zespołu i poprawność konsensusu. Kontrolować marginalną kompetencję, trudność zadań i budżet fałszywych alarmów. Oddzielić zależność naturalnie zaobserwowaną, wywołaną wspólnym czynnikiem oraz uzyskaną przez offline pairing.

### Z4. Ocena istniejących detektorów awarii pojedynczego VLA
Zbadać, jak detektory takie jak SAFE, VLA-Tug i odpowiednie baseline'y zachowują skuteczność, kalibrację, czasowość i FPR w warunkach rosnącej zależności błędów. Przeprowadzić uczciwe porównania na wspólnych danych/cechach tam, gdzie jest to metodologicznie poprawne, oraz osobno porównania kompletnych pipeline'ów. Wyraźnie oznaczać adaptacje i nie nazywać ich replikacją oryginału bez spełnienia warunków zgodności.

### Z5. Wyznaczenie granic diagnozowalności zespołowej
Ustalić, kiedy dostępne obserwacje, reprezentacje, wyniki detektorów i komunikaty robotów pozwalają rozróżnić błąd lokalny, wspólny błąd zespołu i stan nominalny, a kiedy różne przyczyny są obserwacyjnie nierozróżnialne. Porównać informację zespołową z indywidualnymi alarmami, OR alarmów, majority vote, prostą miarą rozbieżności oraz niezależną weryfikacją. Określić warunki, w których informacja zespołowa wnosi mierzalną wartość.

### Z6. Opracowanie strategii bezpiecznej reakcji i rekonfiguracji
Zaprojektować strategię reakcji zależną od poziomu diagnozy i jej niepewności. Rozważyć m.in. żądanie niezależnej obserwacji, ograniczenie zakresu działania/uprawnień, zmianę przydziału ról, odseparowanie źródła informacji, bezpieczne zatrzymanie lub przejście do trybu degradacji. Reakcja nie może przypisywać winy konkretnemu robotowi, jeśli dane nie identyfikują źródła. Uwzględnić koszt fałszywych alarmów, opóźnienie, utratę wydajności i ryzyko przeniesienia obciążenia na pozostałe roboty.

### Z7. Walidacja eksperymentalna od offline do closed-loop
Przeprowadzić walidację etapową: (a) offline na poprawnie opisanych i jawnie sparowanych trajektoriach, (b) w kontrolowanym środowisku symulacyjnym, w którym działania robotów zmieniają wspólny stan świata i obserwacje pozostałych, (c) w bardziej realistycznym środowisku lub na sprzęcie, jeżeli będzie dostępny i bezpieczny. Nie przedstawiać offline pairing jako rzeczywistej interakcji zespołu ani symulacji jako certyfikacji bezpieczeństwa fizycznego.

### Z8. Ocena końcowa i sformułowanie warunków stosowalności
Ocenić skuteczność diagnozy i rekonfiguracji względem baseline'ów pod kątem: ryzyka niebezpiecznej propozycji i wykonania, recall/precision, FPR, kalibracji, czasu wykrycia, poprawności izolacji przyczyny, sukcesu zadania, czasu wykonania, komunikacji i obciążenia obliczeniowego. Wskazać ograniczenia, warunki stosowalności, scenariusze nieidentyfikowalności oraz zalecenia dla projektowania bezpiecznych zespołów VLA.

## 5. Pytania badawcze przypisane do zadań

- **GQ:** Jak zależność błędów percepcji w zdecentralizowanym zespole VLA wpływa na diagnozowalność i bezpieczeństwo działań zespołu oraz jak wykorzystać dostępne informacje do bezpiecznej rekonfiguracji?
- **RQ1:** Jak wspólne czynniki obserwacji, podobieństwo modeli i współdzielone informacje wpływają na zależność semantycznych błędów robotów przy porównywalnej kompetencji marginalnej?
- **RQ2:** Jak zmieniają się skuteczność, kalibracja i czasowość detektorów pojedynczego VLA przy rosnącej zależności błędów?
- **RQ3:** Jakie warunki obserwowalności i różnorodności informacji pozwalają rozróżnić awarię lokalną, wspólną i stan nominalny, a kiedy diagnoza przyczyny jest niemożliwa?
- **RQ4:** Czy diagnoza zespołowa przewyższa indywidualne monitory i proste agregatory w wykrywaniu niebezpiecznych stanów?
- **RQ5:** Jaką reakcję/rekonfigurację należy wybrać przy diagnozie pewnej, niepewnej lub nieidentyfikowalnej, aby ograniczyć ryzyko przy akceptowalnym koszcie dla zadania?

## 6. Stałe zasady metodologiczne

1. **Marginal competence matching:** porównanie zależności błędów musi kontrolować indywidualne prawdopodobieństwo błędu; sama zmiana backbone'u nie jest kontrolą korelacji.
2. **Pomiar zamiast założenia:** podobieństwo modeli, reprezentacji lub kamer nie jest samo w sobie miarą korelacji błędów. Korelację liczymy na etykietach błędów i wynikach.
3. **Progi bez przecieku:** progi alarmów ustalamy na odrębnym zbiorze kalibracyjnym i nie dostrajamy ich na teście dla każdego poziomu korelacji.
4. **Dwa poziomy porównania:** wspólne cechy i kompletne pipeline'y analizujemy osobno.
5. **Offline ≠ closed-loop:** parowanie trajektorii nie odtwarza wpływu akcji jednego robota na innych.
6. **Diagnoza ≠ wykrycie ryzyka:** można wykryć niebezpieczny stan bez możliwości wskazania przyczyny; system musi umieć jawnie zgłosić nieidentyfikowalność.
7. **Proste baseline'y obowiązkowe:** OR alarmów, majority vote, disagreement i niezależna weryfikacja muszą być porównane przed uzasadnieniem złożonej metody.
8. **Rozdzielenie zdarzeń:** propozycja akcji, decyzja safety gateway, wykonanie, skutek w świecie i sukces zadania to osobne zmienne.
9. **Brak nadmiernych wniosków:** symulacja nie dowodzi bezpieczeństwa fizycznego; wynik z jednego benchmarku/backbone'u nie dowodzi uniwersalności.
10. **Brak sztucznej innowacji:** nie dodajemy nowej architektury, jeśli baseline'y rozwiązują problem w badanym zakresie.

## 7. Stałe granice zakresu

- Główny obiekt: zespoły robotów wykorzystujące VLA, nie ogólne systemy multi-agent ani swarm robotics jako takie.
- Główna klasa ryzyka: skorelowane błędy percepcji i interpretacji semantycznej, które mogą prowadzić do błędnych lub niebezpiecznych propozycji działań.
- Główny problem metodologiczny: zależność błędów, diagnozowalność i granice identyfikowalności.
- Główny cel systemowy: bezpieczna reakcja i rekonfiguracja zespołu adekwatna do diagnozy.
- SAFE, VLA-Tug, FailureSpot i podobne narzędzia są baseline'ami/komponentami etapu badań, nie tematem rozprawy.
- Sentinel/IPI i wizualna stigmergia są odrębnymi liniami repozytorium i nie zastępują tej rozprawy.
- π0.5 jest kandydatem do pierwszych testów technicznych, nie zamrożonym wyborem całej rozprawy. Wybór backbone'u może się zmienić, o ile nie zmienia problemu, celu i zadań.

## 8. Co może się zmieniać, a co nie

| Element | Status |
|---|---|
| Temat i tytuł nadrzędny | **STAŁE — tylko autor może zatwierdzić zmianę** |
| Cel główny | **STAŁY — tylko autor może zatwierdzić zmianę** |
| Zadania Z1–Z8 | **STAŁY ZAKRES — metody i kolejność mogą być dopracowane** |
| Pytanie nadrzędne | **STAŁE** |
| Hipotezy szczegółowe | Robocze; mogą być odrzucone lub doprecyzowane na podstawie wyników |
| Konkretna architektura algorytmu | Otwarta; wybór wynika z dowodów |
| Backbone VLA i benchmark | Otwarty; decyzja techniczna po audycie |
| Zestaw baseline'ów | Może być rozszerzany; podstawowe proste baseline'y pozostają obowiązkowe |
| Liczebność próby i protokół | Do uzasadnienia/prerejestracji |
| Wniosek o oryginalności | Nie jest z góry przesądzony; wymaga pełnego przeglądu i oceny promotora/recenzentów |

## 9. Reguła zarządzania zmianą

Każda przyszła propozycja zmiany ma zawierać:
1. dokładny fragment karty, którego dotyczy;
2. dowód lub ograniczenie uzasadniające zmianę;
3. wpływ na Z1–Z8 i spójność całej pracy;
4. wariant zachowujący stały temat/cel;
5. jawny status: propozycja, nie decyzja.

Bez wyraźnej zgody autora nie wolno zmieniać statusu tematu, celu ani zadań na „alternatywny”, „zamknięty”, „NO-GO” ani zastępować ich inną tematyką. Wynik negatywny dla konkretnej hipotezy lub algorytmu jest wynikiem naukowym w ramach tej samej rozprawy, a nie automatyczną decyzją o porzuceniu doktoratu.

## 10. Powiązane dokumenty

- [Kandydat problemu i program eksperymentalny](correlated-vla-failures-doctoral-direction-2026-12.md)
- [Porównanie najbliższych publikacji i wstępna mapa luki](literature-comparison-correlated-vla-failures-v0.1.md)

---

**Decyzja dokumentacyjna:** od wersji 1.0 ta karta jest nadrzędnym źródłem prawdy dla tematu, celu i zadań doktoratu w tym repozytorium. Pozostałe dokumenty badawcze mają być z nią zgodne.