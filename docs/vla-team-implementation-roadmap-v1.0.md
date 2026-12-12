# Plan realizacji pełnego kodu doktoratu — wersja 1.0

**Repozytorium:** `SzymonZaw/TestD2`  
**Gałąź robocza:** `main` (bez tworzenia nowych gałęzi)  
**Zakres nadrzędny:** karta doktorska `doctoral-charter-fixed-v1.0.md`  
**Status:** plan wykonawczy; ukończenie któregokolwiek etapu nie oznacza potwierdzenia oryginalności rozprawy.

## 1. Zasada prowadzenia implementacji

Rozwijamy istniejący pakiet `vla_team/`. Nie tworzymy równoległego projektu i nie przenosimy historycznych modułów Sentinel/IPI ani stigmergii do aktywnej ścieżki doktoratu. Zachowujemy kompatybilność dotychczasowych modułów do czasu, aż testy regresji potwierdzą bezpieczną migrację.

Prace są prowadzone bezpośrednio na `main`, zgodnie z decyzją autora. Każdy etap kończy się:
1. kodem i testami;
2. dokumentacją założeń i ograniczeń;
3. kryteriami odbioru;
4. zielonym CI dla odpowiedniego zakresu;
5. jawnie zapisanym statusem: complete / partial / blocked.

Nie uruchamiamy płatnych API ani nie wykonujemy działań na fizycznych robotach bez odrębnej zgody.

## 2. Stan bazowy i uczciwa ocena

### Istniejące elementy

- syntetyczny generator skorelowanych błędów;
- statystyki marginalne i pairwise dependence;
- domenowe etykiety błędów/zdarzeń;
- proste agregatory OR, majority i disagreement;
- deterministyczna diagnoza zbiorowa i równoważność obserwacyjna;
- probabilistyczne likelihood/prior z częściowymi śladami;
- wspólny model obserwacji i dostępności komunikatów;
- jednopunktowy protokół Monte Carlo diagnozy łącznej i marginalnej;
- testy jednostkowe oraz odrębny workflow dla rdzenia.

### Ograniczenia bazowe, które pozostają otwarte

- likelihood i priory są ręcznie zadawane;
- komunikacja ma jeden krok czasowy i uproszczone warunkowe niezależne dropouty;
- hipotezy eksperymentu Monte Carlo są binarnymi wektorami błędów, nie semantycznymi przyczynami VLA;
- nie ma rzeczywistego backbone'u VLA ani adaptera do SAFE/VLA-Tug;
- nie ma zespołu agentów działających w wspólnym środowisku;
- nie ma dynamicznej diagnozowalności w modelu przejść;
- nie ma runtime safety supervisor ani algorytmu rekonfiguracji;
- nie ma walidacji closed-loop.

Zielone testy rdzenia potwierdzają tylko zachowanie zaimplementowanego kodu, nie realizację całego celu doktorskiego.

## 3. Etapy implementacji i kryteria odbioru

## Etap 0 — zamknięcie i audyt rdzenia syntetycznego

**Powiązanie:** Z2, Z3, Z5, częściowo Z8.

Zakres:
- walidacja parametrów, kształtów i wartości numerycznych;
- testy właściwości generatora korelacji (marginal p, pairwise rho, przypadki brzegowe);
- sprawdzenie spójności likelihoodów joint i marginal;
- deterministyczność seedów;
- kontrola negatywna: równy dropout nominalny i awaryjny;
- analiza wrażliwości po p, rho, TPR/FPR i różnicy dropout;
- zapis konfiguracji, seedów i wersji protokołu w wynikach;
- testy regresji i CI.

Kryteria odbioru:
- wszystkie parametry niepoprawne i wartości NaN/Inf są odrzucane;
- empiryczne marginesy i korelacje odtwarzają wartości docelowe w zadanych tolerancjach;
- model joint po zsumowaniu po maskach komunikacji zgadza się z modelem marginal;
- przy identycznym dropoutie oba posterior scores są zgodne numerycznie;
- wyniki są powtarzalne dla tego samego seeda;
- testy całego pakietu i smoke tests CLI przechodzą;
- dokumentacja rozdziela zależność statystyczną od przyczynowości.

Testy wymagane:
- unit tests dla walidacji i rozkładów;
- property/statistical tests dla generatora;
- marginalization identity tests;
- deterministic replay;
- CLI JSON schema/smoke tests;
- testy kontrolne przy p=0, p=1, rho=0 i rho=1 tam, gdzie model jest zdefiniowany.

## Etap 1 — kontrakt danych epizodu i interfejsu VLA

**Powiązanie:** Z2, Z4.

Zakres:
- neutralny względem frameworka kontrakt obserwacji, propozycji akcji i identyfikatora modelu/checkpointu;
- rozdzielenie propozycji akcji od jej wykonania;
- zachowanie episode_id, robot_id, step_index i timestampów;
- jawne pola na latent features, jeśli backbone je udostępnia;
- serializacja manifestu modelu, preprocessing i wersji adaptera;
- testowy stub bez zależności ML.

Kryteria odbioru:
- adapter może zostać podmieniony bez zmian w silniku diagnozy;
- propozycja jest przypisana do właściwego robota, epizodu i kroku;
- inference nie wykonuje akcji;
- brak latent features jest legalny i jawny;
- stub jest jednoznacznie oznaczony jako test-only, nigdy jako wynik VLA.

Testy:
- adapter contract tests;
- identity/step mismatch;
- niepoprawne/niekończone wartości;
- brak latent features;
- test, że propose nie wywołuje żadnego wykonania.

## Etap 2 — pierwszy rzeczywisty adapter VLA i offline inference

**Powiązanie:** Z4, Z7(a).

Zakres:
- wybór jednego dostępnego open-weight checkpointu po audycie licencji, wymagań sprzętowych i możliwości eksportu cech;
- adapter dla wybranego modelu (kandydat techniczny, nie stały wybór rozprawy);
- jawne preprocessing i action decoding;
- offline inference na zapisanych obserwacjach;
- zapis propozycji, latentów (jeśli dostępne), czasu inference i błędów;
- adapter nie może wykonywać akcji na sprzęcie.

Kryteria odbioru:
- wersja checkpointu, commit kodu i preprocessing są odtwarzalne;
- inference działa na udokumentowanym środowisku;
- ten sam input/seed daje deterministyczny wynik tam, gdzie backend to gwarantuje;
- wynik zawiera action proposal, a latent feature extraction jest oznaczona jako optional;
- testy nie wymagają pobierania dużego modelu w CI; używają stubu i małych fixture'ów.

Testy:
- adapter unit tests na fixture'ach;
- integration test oznaczony opt-in dla pobranego checkpointu;
- testy preprocess/decode;
- model metadata and checkpoint hash;
- test błędów OOM/timeout/invalid output.

## Etap 3 — detektory pojedynczego VLA i uczciwe baseline'y

**Powiązanie:** Z4.

Zakres:
- wspólny interfejs detektora `score/predict`;
- adapter SAFE oraz VLA-Tug, z jawnym rozróżnieniem wiernej replikacji i adaptacji;
- proste baseline'y;
- podział train/calibration/test bez przecieku;
- kontrola marginalnej TPR/FPR przed badaniem korelacji;
- ocena timestamp-level i epizodowa, jeśli etykiety na to pozwalają.

Kryteria odbioru:
- wszystkie detektory oceniają te same epizody lub różnice są jawnie opisane;
- progi pochodzą z kalibracji, nie z testu;
- raporty zawierają TPR/FPR, precision/recall, AUROC/AUPRC, calibration i detection delay;
- adaptacje SAFE/VLA-Tug są opisane jako adaptacje;
- porównania cech wspólnych i kompletnych pipeline'ów są rozdzielone.

## Etap 4 — realistyczny zespół i model komunikacji

**Powiązanie:** Z2, Z3, Z5, Z7(b).

Zakres:
- wiele instancji agentów z indywidualnymi stanami i rolami;
- wspólny stan środowiska;
- indywidualne i wspólne sensory/obserwacje;
- podobieństwo backbone'ów, preprocessing i wspólny kontekst;
- sieć z topologią, opóźnieniami, dropoutem, burst loss i partycjami;
- fault injection dla przyczyn lokalnych, wspólnych i mieszanych;
- eksperymentalne dopasowanie marginalnej kompetencji.

Kryteria odbioru:
- roboty mają odrębne identyfikatory, obserwacje, akcje i kanały komunikacji;
- akcja jednego robota może zmienić obserwacje pozostałych w kolejnym kroku;
- generator raportuje rzeczywiste marginalne error rates i zależności;
- źródło korelacji (model, obserwacja, środowisko, komunikat) jest jawne w ground truth;
- offline pairing nie jest oznaczane jako closed-loop.

## Etap 5 — dynamiczna diagnozowalność i estymacja

**Powiązanie:** Z2, Z5.

Zakres:
- modele czasowe/stanowe;
- diagnoza sekwencji z opóźnieniami i brakami;
- dynamiczne sygnatury i klasy równoważności;
- unknown/out-of-model;
- estymacja likelihoodów i priorów z danych treningowych;
- kalibracja posteriorów i analiza misspecification;
- diagnoza lokalna, common-mode, multiple-local i nominal.

Kryteria odbioru:
- rozróżnione są identyfikowalność strukturalna i pewność probabilistyczna;
- model nie wymusza przyczyny przy nierozróżnialnych śladach;
- kalibracja oceniana na odrębnym zbiorze;
- błędny model i out-of-distribution prowadzą do mierzalnego wzrostu niepewności lub jawnego unknown;
- wyniki porównane z OR, majority, disagreement i niezależną weryfikacją.

## Etap 6 — runtime safety i bezpieczna rekonfiguracja

**Powiązanie:** Z6.

Zakres:
- reprezentacja ograniczeń bezpieczeństwa i warunków zatrzymania;
- safety supervisor niezależny od VLA;
- polityka reakcji na diagnozę identified/ambiguous/unknown;
- niezależna weryfikacja;
- ograniczenie akcji, role reassignment, isolation, degraded mode, safe stop;
- koszt rekonfiguracji i ryzyko przeniesienia obciążenia.

Kryteria odbioru:
- wszystkie akcje przechodzą przez safety gate w symulacji;
- brak diagnozy nie prowadzi do arbitralnego przypisania winy;
- każda reakcja ma uzasadnienie, warunki wejścia/wyjścia i timeout;
- polityka jest porównana z no-reconfiguration, always-stop i prostymi regułami;
- testy wykazują zachowanie w warunkach awarii monitora/komunikacji, w zakresie przyjętego modelu.

## Etap 7 — closed-loop simulation

**Powiązanie:** Z7.

Zakres:
- zadania wielorobotowe w środowisku symulacyjnym;
- wykonywanie dozwolonych akcji;
- wpływ akcji na stan świata i obserwacje;
- awarie dynamiczne;
- integracja VLA, detektorów, diagnozy i safety supervisor.

Kryteria odbioru:
- działają pełne epizody od instrukcji do zakończenia;
- logowane są propozycje, decyzje safety gate, wykonanie i skutki oddzielnie;
- można odtworzyć epizod z manifestu;
- mierzone są unsafe action/execution, task success, czas, komunikacja i koszty;
- porównanie z baseline'ami i ablacjami.

## Etap 8 — pełna ewaluacja, reprodukowalność i raporty

**Powiązanie:** Z1, Z3–Z8.

Zakres:
- prerejestrowane protokoły;
- ablations i sensitivity analysis;
- wiele seedów i scenariuszy;
- przedziały ufności i testy statystyczne;
- raporty maszynowe i tabele/wykresy;
- analiza ograniczeń i warunków stosowalności;
- ewentualna walidacja na realistycznym środowisku/sprzęcie, wyłącznie jeśli dostępna i bezpieczna.

Kryteria odbioru:
- kompletna macierz eksperymentów i baseline'ów;
- manifest środowiska, modeli, danych, konfiguracji i seeda;
- wyniki odtwarzalne;
- wszystkie wnioski ograniczone do faktycznie zbadanych warunków;
- dokumentacja mapuje każdy wynik na Z1–Z8 i RQ.

## 4. Kolejność priorytetów i zależności

```text
Etap 0: zamknięcie rdzenia syntetycznego
   |
Etap 1: kontrakt epizodu i interfejs VLA
   |
Etap 2: jeden rzeczywisty adapter VLA + offline inference
   |
Etap 3: detektory pojedynczego VLA
   |
Etap 4: realistyczny zespół i komunikacja
   |
Etap 5: dynamiczna diagnozowalność
   |
Etap 6: safety supervisor i rekonfiguracja
   |
Etap 7: closed-loop simulation
   |
Etap 8: pełna ewaluacja i reprodukowalność
```

Etapy mogą mieć ograniczone równoległe prace dokumentacyjne, ale nie należy implementować rekonfiguracji fizycznej przed ustaleniem kontraktów bezpieczeństwa i walidacją w symulacji.

## 5. Wymagany wspólny format artefaktów

Każdy epizod ma docelowo zachować:
- `episode_id`, `scenario_id`, `seed`, `time_step`;
- `robot_id`, role i model/checkpoint hash;
- surowe obserwacje i identyfikatory preprocessing;
- latent features (jeśli dostępne) i action proposal;
- detector score, threshold i alarm;
- dostępność, opóźnienie i treść komunikatu;
- ground-truth fault labels oddzielone od informacji dostępnej online;
- diagnosis posterior/candidate set/status;
- safety decision, action execution i world outcome;
- wersje kodu, konfiguracji, datasetu i środowiska.

Ground truth nie może być dostępny dla detektora, diagnozy ani polityki podczas epizodu; służy wyłącznie ewaluacji.

## 6. Pierwsze zadania wykonawcze po przyjęciu planu

1. Zamknąć Etap 0: dodać testy tożsamości joint-to-marginal likelihood i przypadków brzegowych oraz raport sensitivity grid.
2. Dodać backend-neutralny kontrakt VLA i testowy stub (Etap 1).
3. Na podstawie sprzętu/licencji/danych wybrać jeden checkpoint do adaptera offline (Etap 2). Nie zamrażać go jako jedynego backbone'u rozprawy.
4. Dopiero potem implementować integrację detektorów SAFE/VLA-Tug.

## 7. Definition of Done dla całego kodu

Kod można uznać za kompletną implementację badawczą dopiero wtedy, gdy:
- istnieje rzeczywisty adapter VLA;
- działa zespół wielu robotów w wspólnym środowisku;
- błędy są kontrolowane i mierzone przy dopasowanej kompetencji marginalnej;
- detektory są porównane na uczciwych splitach;
- diagnoza dynamiczna raportuje identyfikowalność i unknown;
- polityka bezpiecznej rekonfiguracji jest wykonywana przez safety supervisor;
- cały pipeline działa closed-loop;
- istnieją baseline'y, ablations, sensitivity analysis i przedziały ufności;
- eksperymenty są odtwarzalne z manifestu;
- CI obejmuje testy jednostkowe, integracyjne i end-to-end (te ostatnie mogą być opt-in dla ciężkich modeli).

**Nie oznacza to automatycznie ukończenia doktoratu, potwierdzenia nowości naukowej ani certyfikacji bezpieczeństwa.**
