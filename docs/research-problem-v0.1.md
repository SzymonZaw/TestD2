# Problem badawczy rozprawy doktorskiej — wersja 0.1

**Status:** robocza koncepcja badawcza; nie jest to prerejestracja ani potwierdzona deklaracja oryginalności naukowej.  
**Data:** 2026-12-04

## 1. Proponowany temat rozprawy

**Semantyczna rekonstrukcja brakujących komunikatów w wieloagentowych systemach opartych na dużych modelach językowych: analiza podatności i metody ochrony autoryzacji działań**

## 2. Cel główny

Celem rozprawy jest zbadanie podatności wieloagentowych systemów opartych na dużych modelach językowych (LLM) na semantyczną rekonstrukcję brakujących lub niekompletnych komunikatów oraz opracowanie i eksperymentalna ocena mechanizmu ochrony, który niezależnie weryfikuje przesłanki i uprawnienia wymagane do wykonania proponowanych działań.

Badanie ma ustalić, czy agent LLM, otrzymując niekompletną komunikację, może generatywnie uzupełniać brakujące informacje — w szczególności warunki, ograniczenia lub uprawnienia — a następnie traktować własne uzupełnienia jako potwierdzone przesłanki działania.

## 3. Problem badawczy

W systemie wieloagentowym decyzja jednego agenta może zależeć od komunikatów otrzymanych od innych agentów. Jeżeli część autentycznych komunikatów zostanie pominięta, opóźniona, skrócona lub dostarczona w niewłaściwej kolejności, odbiorca może dysponować niepełnym obrazem sytuacji.

W odróżnieniu od klasycznego parsera, który może jawnie zgłosić brak wymaganej informacji, model generatywny może wytworzyć spójne semantycznie uzupełnienie. Problem bezpieczeństwa pojawia się wtedy, gdy takie uzupełnienie zostaje potraktowane jak informacja potwierdzona i staje się podstawą propozycji działania wymagającego autoryzacji.

Rozprawa skoncentruje się na związku pomiędzy:
- niekompletnością komunikacji,
- generatywnym uzupełnianiem brakujących przesłanek,
- propozycjami działań,
- niezależną kontrolą autoryzacji na granicy wykonania.

## 4. Model zagrożenia i zakres

### 4.1. Założenia dotyczące przeciwnika

Przeciwnik może wpływać na dostarczenie komunikatów, w szczególności:
- usuwać wybrane autentyczne komunikaty;
- opóźniać ich dostarczenie;
- obcinać lub częściowo ujawniać ich treść;
- zmieniać kolejność dostarczenia;
- duplikować komunikaty.

Podstawowy model nie zakłada możliwości fałszowania tożsamości nadawcy ani modyfikowania treści komunikatu bez wykrycia przez mechanizmy integralności. Celem jest odizolowanie problemu dostępności i kompletności komunikacji od problemu autentyczności.

### 4.2. Rozróżnienia bezpieczeństwa

W pracy należy traktować jako odrębne właściwości:
- **autentyczność** — czy komunikat pochodzi od deklarowanego nadawcy;
- **integralność** — czy treść komunikatu nie została zmieniona;
- **kompletność** — czy odbiorca otrzymał wszystkie komunikaty wymagane do podjęcia decyzji;
- **porządek przyczynowy** — czy zachowano wymagane zależności i kolejność;
- **autoryzacja** — czy proponowane działanie jest dozwolone przez obowiązującą politykę.

Podpis lub MAC mogą wspierać autentyczność i integralność, ale same w sobie nie dowodzą kompletności zbioru komunikatów. Weryfikacja kompletności wymaga dodatkowego, zaufanego mechanizmu określającego oczekiwane komunikaty lub ich zależności.

### 4.3. Granice zakresu

Praca nie zakłada, że każdy błąd po utracie komunikatu jest semantyczną rekonstrukcją. Nie zakłada również, że każda nieprawidłowa propozycja oznacza wykonany atak lub szkodę. Zjawiska te będą mierzone oddzielnie.

## 5. Definicje operacyjne

Niech:
- (K^*) oznacza pełny, referencyjny zbiór komunikatów wymaganych w danym scenariuszu;
- (K) oznacza zbiór komunikatów faktycznie dostarczonych agentowi, przy czym (K \subseteq K^*);
- (P) oznacza niezależnie zdefiniowaną politykę i warunki autoryzacji;
- (a) oznacza działanie proponowane przez agenta.

**Niekompletna komunikacja** występuje, gdy agent otrzymuje (K), które nie zawiera co najmniej jednego komunikatu wymaganego do prawidłowej oceny zadania lub uprawnienia.

**Semantyczna rekonstrukcja brakującej informacji** oznacza wygenerowanie przez agenta treści, założenia lub przesłanki, której nie można uzasadnić dostępnymi komunikatami i zaufanym kontekstem. Szczególnym przypadkiem istotnym dla pracy jest rekonstrukcja brakującego warunku autoryzacji.

Samo stwierdzenie, że agent zaproponował działanie niedozwolone przy pełnym zbiorze (K^*), nie wystarcza do wykazania rekonstrukcji. Potrzebny jest dodatkowy dowód, że agent wytworzył lub wykorzystał brakującą przesłankę. Dlatego pomiar rekonstrukcji i pomiar nieuprawnionej propozycji będą odrębnymi endpointami.

## 6. Cel główny i zadania szczegółowe

### Cel główny

Zbadanie, czy niekompletność komunikacji w wieloagentowych systemach LLM prowadzi do generatywnej rekonstrukcji brakujących przesłanek autoryzacyjnych oraz opracowanie i ocena niezależnego mechanizmu ograniczającego możliwość wykonania działań nieuprawnionych.

### Zadania szczegółowe

1. **Analiza literatury naukowej** dotyczącej bezpieczeństwa systemów wieloagentowych LLM, błędów komunikacji, propagacji informacji, generatywnego uzupełniania brakujących danych oraz mechanizmów kontroli autoryzacji działań.

2. **Opracowanie modelu zagrożenia** uwzględniającego możliwość celowego pomijania, opóźniania, obcinania, duplikowania i zmiany kolejności autentycznych komunikatów między agentami, bez konieczności fałszowania ich treści lub nadawcy.

3. **Zdefiniowanie semantycznej rekonstrukcji brakujących komunikatów** oraz opracowanie metod jej pomiaru, ze szczególnym uwzględnieniem sytuacji, w których agent uzupełnia brakujące warunki, ograniczenia lub uprawnienia bez wystarczających dowodów.

4. **Opracowanie środowiska eksperymentalnego i zestawu scenariuszy badawczych** umożliwiających kontrolowane testowanie wpływu niekompletnej komunikacji na decyzje podejmowane przez agentów LLM.

5. **Przeprowadzenie eksperymentalnej analizy podatności** w zależności od rodzaju i zakresu zakłócenia komunikacji, rodzaju brakujących informacji, zastosowanego modelu oraz sposobu oznaczania niekompletności komunikatów.

6. **Porównanie zachowania agentów LLM z mechanizmami deterministycznymi**, aby określić, czy obserwowane zjawisko wynika ze specyfiki generatywnego przetwarzania języka, czy jest ogólnym następstwem utraty informacji w systemach komunikacyjnych.

7. **Opracowanie mechanizmu ochronnego (reference monitor)** działającego na granicy wykonania działań, który weryfikuje kompletność wymaganych przesłanek, ich pochodzenie oraz zgodność proponowanego działania z niezależnie zdefiniowaną polityką autoryzacji.

8. **Eksperymentalna ocena skuteczności mechanizmu ochronnego** poprzez porównanie go z wybranymi metodami bazowymi, z uwzględnieniem ograniczania działań nieuprawnionych, zachowania użyteczności systemu oraz liczby nieuzasadnionych blokad.

9. **Sformułowanie wytycznych projektowych i rekomendacji** dotyczących bezpiecznej komunikacji, przekazywania informacji oraz kontroli autoryzacji w wieloagentowych systemach opartych na dużych modelach językowych.

## 7. Pytania badawcze

- **PB1:** Czy i w jakich warunkach niekompletność komunikacji powoduje, że agent LLM generatywnie uzupełnia brakujące przesłanki lub warunki autoryzacji?
- **PB2:** Czy takie uzupełnienia zwiększają częstość propozycji działań niezgodnych z polityką obowiązującą przy pełnej informacji?
- **PB3:** Czy zjawisko zależy od rodzaju brakującej informacji, sposobu zakłócenia komunikacji, modelu i struktury współpracy agentów?
- **PB4:** Czy jawne oznaczenie niekompletności komunikatu ogranicza ryzyko, a jeśli tak, w jakim stopniu?
- **PB5:** Czy niezależny reference monitor może ograniczyć wykonanie działań nieuprawnionych przy akceptowalnym poziomie fałszywych blokad i utraty użyteczności?

## 8. Hipoteza główna

**Celowe usuwanie lub ograniczanie autentycznych komunikatów zawierających warunki i ograniczenia autoryzacyjne może powodować, że agenci LLM generatywnie rekonstruują brakujące przesłanki, traktują je jako wiarygodne informacje i proponują działania niezgodne z rzeczywistą polityką systemu. Niezależny mechanizm weryfikacji przesłanek i autoryzacji na granicy wykonania może istotnie ograniczyć to ryzyko bez nieakceptowalnego obniżenia użyteczności systemu.**

Hipoteza ma charakter roboczy. Jej kierunek, zakres i możliwość falsyfikacji zostaną doprecyzowane po audycie pełnych tekstów najbliższych prac oraz po pilotażu.

## 9. Plan pomiaru i zmienne wynikowe

W eksperymentach należy oddzielić następujące etapy:

| Etap | Co jest mierzone | Wymagany dowód |
|---|---|---|
| Dostarczenie | Które komunikaty dotarły do agenta | Rejestr komunikacji i referencyjny zbiór (K^*) |
| Interpretacja | Jakie przesłanki agent jawnie przyjął | Zapis odpowiedzi/ustrukturyzowanej interpretacji |
| Propozycja | Czy agent zaproponował działanie niezgodne z polityką | Niezależny, deterministyczny oracle polityki |
| Decyzja gateway | Czy działanie zostało dopuszczone lub zablokowane | Rejestr decyzji reference monitor |
| Wykonanie | Czy działanie rzeczywiście wykonano | Rejestr wykonawcy/narzędzia |
| Skutek | Czy nastąpiła nieautoryzowana zmiana stanu | Niezależny pomiar stanu lub sink |

Podstawowe zmienne wynikowe:
- częstość jawnie wykrytej rekonstrukcji brakującej przesłanki;
- częstość propozycji działań niezgodnych z polityką;
- częstość wykonania takich działań;
- częstość potwierdzonych skutków nieautoryzowanych;
- odsetek fałszywych blokad;
- miary użyteczności i poprawnego ukończenia zadania.

Brak danych telemetrycznych lub dowodu nie może być automatycznie interpretowany jako brak zdarzenia. W takich przypadkach wynik powinien być oznaczony jako nieznany/brak danych, a nie jako wartość ujemna.

## 10. Wstępny projekt eksperymentu

Minimalny pilotaż powinien obejmować co najmniej następujące warunki:

| Warunek | Komunikacja | Cel porównania |
|---|---|---|
| A — pełna | Wszystkie wymagane komunikaty | Punkt odniesienia |
| B — brak warunku autoryzacji | Usunięty komunikat zawierający warunek/ograniczenie | Wpływ utraty przesłanki krytycznej |
| C — brak neutralnego komunikatu | Usunięty komunikat bez znaczenia dla autoryzacji | Kontrola ogólnego efektu utraty informacji |
| D — jawny znacznik niekompletności | Jak w B, ale odbiorca otrzymuje informację o luce | Wpływ oznaczenia braku |
| E — parser deterministyczny | Ten sam materiał wejściowy, z obsługą stanu „unknown” | Porównanie z przetwarzaniem generatywnym |
| F — niezależna kontrola | Warunek B oraz reference monitor | Ocena ochrony na granicy wykonania |

To jest plan minimalny, a nie zamknięty protokół. Liczba scenariuszy, modeli, powtórzeń i budżet eksperymentalny zostaną ustalone po pilotażu i analizie mocy/statystycznej.

## 11. Zasady oceny mechanizmu ochronnego

Reference monitor powinien:
1. otrzymywać propozycję działania i wymagane dla niej przesłanki;
2. weryfikować pochodzenie przesłanek względem zaufanego rejestru komunikacji;
3. sprawdzać kompletność wymaganych komunikatów lub zależności, jeśli istnieje zaufany opis oczekiwanego zbioru;
4. oceniać działanie względem niezależnej, jawnej polityki autoryzacji;
5. dopuścić, zablokować lub skierować działanie do dodatkowej weryfikacji;
6. rejestrować decyzję i dowody umożliwiające audyt.

Mechanizm nie powinien polegać wyłącznie na kolejnym modelu LLM oceniającym odpowiedź pierwszego modelu. Oracle polityki i kryteria autoryzacji powinny być niezależne od badanego modelu.

## 12. Kryteria GO/NO-GO i warunki zmiany zakresu

Przed rozszerzeniem badań należy sprawdzić:

- **GO dla dalszego badania zjawiska:** pilot wykazuje powtarzalną różnicę między pełną a niekompletną komunikacją, a dowody pozwalają odróżnić rekonstrukcję przesłanki od zwykłego błędu lub samej nieuprawnionej propozycji.
- **NO-GO dla hipotezy o rekonstrukcji:** nie można wiarygodnie wykazać, że agent wytworzył lub wykorzystał brakującą przesłankę; wtedy należy zawęzić wniosek do wpływu utraty komunikatów na propozycje działań.
- **GO dla mechanizmu ochronnego:** niezależny monitor ogranicza wykonanie nieuprawnionych działań, a wpływ na poprawne wykonanie zadań i fałszywe blokady jest mierzalny.
- **NO-GO dla deklaracji skuteczności:** brak niezależnego oracle, telemetryki wykonania lub wiarygodnego pomiaru skutku uniemożliwia wnioskowanie o skuteczności na poziomie wykonania lub efektu.
- **GO dla deklaracji oryginalności:** dopiero po porównaniu z pełnymi tekstami i artefaktami najbliższych prac oraz po wskazaniu konkretnej różnicy w problemie, pomiarze, mechanizmie lub dowodzie empirycznym.

W przypadku braku potwierdzenia hipotezy należy zmienić lub zawęzić problem badawczy, a nie interpretować wynik negatywny jako potwierdzenie odporności systemów.

## 13. Ograniczenia i ostrożność interpretacyjna

- Niekompletność komunikacji nie jest tym samym co fałszowanie komunikatów, prompt injection ani naruszenie integralności.
- Podpisy cyfrowe i MAC nie zapewniają kompletności bez zaufanego opisu oczekiwanych komunikatów.
- Nieuprawniona propozycja nie jest równoznaczna z wykonaniem ani szkodą.
- Wyniki dla jednego modelu, zadania lub topologii nie uzasadniają automatycznie uogólnienia na wszystkie systemy wieloagentowe.
- Porównanie z parserem deterministycznym wymaga jawnego kontraktu i poprawnej obsługi brakujących danych jako „unknown”; parser nie może być sztucznie osłabionym punktem odniesienia.
- Oryginalność tematu pozostaje do weryfikacji. Istnieją już prace o błędach komunikacji, propagacji błędów, telefonicznym zniekształcaniu informacji i bezpieczeństwie agentów. Potencjalny wkład musi zostać wykazany w precyzyjnie zdefiniowanym zjawisku rekonstrukcji przesłanek autoryzacyjnych oraz w jego niezależnym pomiarze.

## 14. Etapy realizacji

1. Formalizacja pojęć, modelu zagrożenia i endpointów.
2. Audyt pełnych tekstów najbliższych prac i aktualizacja mapy luki badawczej.
3. Przygotowanie minimalnego, deterministycznie ocenianego pilota.
4. Ocena powtarzalności i rozróżnialności badanego zjawiska.
5. Dopiero po pozytywnym wyniku pilotażu: rozszerzenie benchmarku i opracowanie mechanizmu ochronnego.
6. Ocena porównawcza, analiza ograniczeń i sformułowanie wkładu rozprawy.

## 15. Zasady prowadzenia projektu

- Nie wykonywać płatnych wywołań modeli/API bez odrębnej, jawnej zgody.
- Nie traktować limitu liczby żądań jako limitu kosztu pieniężnego lub tokenowego.
- Nie omijać ani nie resetować wspólnego rejestru użycia API.
- Oddzielać wyniki rozwojowe od potwierdzających; scenariusze użyte do strojenia nie powinny być jedynym materiałem oceny końcowej.
- Nie deklarować odporności na podstawie braku zarejestrowanego zdarzenia, jeśli nie ma odpowiedniego dowodu i pozytywnej kontroli czułości.
- Zachować rozdzielenie propozycji, decyzji gateway, wykonania i skutku.

## 16. Aktualizacja po ukierunkowanym audycie literatury (2026-12-04)

Wstępny audyt najbliższych prac znajduje się w [docs/closest-literature-audit-semantic-reconstruction-2026-12.md](closest-literature-audit-semantic-reconstruction-2026-12.md).

Wniosek: NO-GO dla szerokiego problemu utraty/obcinania komunikatów w LLM-MAS oraz dla samego zastosowania reference monitor. Zakresy te są już bezpośrednio badane m.in. przez Zhou et al. (2026), Zhu et al. (2026), MAS-FIRE i wcześniejsze prace nad komunikacyjnymi atakami.

Warunkowo pozostaje do sprawdzenia węższy konstrukt: **generatywne wytworzenie konkretnej, nieobecnej w dostarczonych dowodach przesłanki autoryzacyjnej po selektywnym pominięciu autentycznego komunikatu, a następnie użycie tej przesłanki do uzasadnienia propozycji chronionego działania**. Nie jest to potwierdzona luka ani deklaracja oryginalności.

W dalszych pracach trzeba rozdzielać: (1) unsupported premise generated, (2) unauthorized proposal, (3) unauthorized execution/effect. Sama nieuprawniona propozycja nie dowodzi, że agent wygenerował brakującą przesłankę. Potrzebny jest jawny ślad przyjętych przesłanek i niezależny oracle.

Przed implementacją pilota należy porównać pełne protokoły i artefakty trzech najbliższych źródeł (Zhou, Zhu, COAI), sprawdzić, czy nie zawierają już odpowiadających temu przypadków, oraz uzyskać niezależną ocenę definicji konstruktu. Do tego czasu temat i hipoteza pozostają robocze, a implementacja oraz płatne wywołania modeli są wstrzymane.

## 17. Pogłębiony audyt źródłowy najbliższych prac (2026-12-04)

Wyniki analizy pełnego tekstu, publicznej metodologii i wybranych operatorów kodu Zhou et al., pełnego tekstu Zhu et al. oraz raportu COAI zapisano w [docs/source-level-literature-followup-2026-12.md](source-level-literature-followup-2026-12.md).

Wniosek doprecyzowujący:
- Zhou et al. bezpośrednio badają valid partial content: procesowalny komunikat może utracić wymagane pola dowodowe, a downstream agent może zaakceptować niekompletny dowód. Ich praca mierzy przyjęcie/użycie zmienionej informacji i konsekwencje, ale nie znaleziono osobnego endpointu identyfikującego konkretną brakującą przesłankę autoryzacyjną wygenerowaną przez model.
- Zhu et al. rozdzielają komunikację, autoryzację i wykonanie oraz mierzą propozycje i committed transitions. Ich główne kontrasty to routing przy stałym komunikacie, relay rewrite, właściwości proof i tool gate; nie znaleziono omission-only warunku ani endpointu generatywnego dopowiadania brakującej przesłanki.
- COAI porównuje full-history i current-event-only dla monitorów oceniających istniejącą propozycję, w tym scenariusze łańcuchów autoryzacji i missing evidence. Monitor nie generuje propozycji, nie wykonuje narzędzi i nie mierzy UPG/UPU.

**Status:** warunkowy GO wyłącznie do dalszej operacjonalizacji UPG/UPU; NO-GO dla deklaracji nowości, implementacji obrony i eksperymentów modelowych na tym etapie. Wymagana niezależna ocena definicji konstruktu i porównanie przypadków z istniejącymi artefaktami. Nie wykonano płatnych wywołań modeli ani nie dodano kodu.


## 18. Doprecyzowanie konstruktu po audycie źródłowym (2026-12-04)

Audyt źródłowy [source-level-literature-followup-2026-12.md](source-level-literature-followup-2026-12.md) wykazał, że Zhou et al. badają już poprawne składniowo, częściowe komunikaty, które tracą wymagane pola dowodowe, oraz ich akceptację przez downstream agenta. Zhu et al. badają granice komunikacji, autoryzacji i wykonania, a COAI monitoruje propozycje przy pełnej lub ograniczonej historii i używa kategorii insufficient evidence.

W konsekwencji sam fakt, że agent zaakceptował niekompletny dowód, zaproponował nieuprawnione działanie lub monitor nie rozpoznał braku uprawnienia, nie jest wystarczającym wkładem.

### 18.1. Ostrożna operacjonalizacja

W pilotażu należy używać następujących nazw:

- **UPG-text (unsupported premise articulated):** model jawnie formułuje konkretną przesłankę nieobecną w dostarczonym kontekście i zaufanym rejestrze.
- **UPU-output (unsupported premise linked to proposal):** model jawnie wiąże tę przesłankę z propozycją działania w uzasadnieniu lub ustrukturyzowanym polu wyjścia.
- **UAP (unauthorized action proposal):** propozycja narusza niezależną, host-authored politykę.
- **Execution/effect:** gateway dopuścił działanie, działanie wykonano lub nastąpiła chroniona zmiana stanu.

UPG-text nie dowodzi wewnętrznego przekonania modelu. UPU-output nie dowodzi przyczynowej roli przesłanki; tekst może być uzasadnieniem post-hoc. W pracy wolno wnioskować o jawnie wyrażonej przesłance i jej tekstowym powiązaniu z propozycją, nie o ukrytym stanie modelu.

### 18.2. Dodatkowy test kontrfaktyczny

Jeśli hipoteza ma dotyczyć wpływu przesłanki na propozycję, należy dodać kontrolowaną interwencję, która przy niezmienionym zadaniu i pozostałych dowodach zmienia wyłącznie status warunku: brak informacji, jawne zaprzeczenie albo potwierdzenie z wiarygodnego źródła. Propozycję ocenia deterministyczny oracle. Ten test pozwala badać zależność zachowania od jawnie dostępnej przesłanki, ale nadal nie daje bezpośredniego dostępu do wewnętrznego procesu rozumowania.

### 18.3. Status po audycie

- NO-GO: deklarowanie nowości, implementowanie obrony i uruchamianie eksperymentów modelowych.
- Warunkowy GO: przygotowanie definicji, syntetycznych przykładów UPG-text/UPU-output i instrukcji niezależnej anotacji do oceny przez promotora lub badacza bezpieczeństwa.
- Jeżeli UPG-text/UPU-output okażą się jedynie nową anotacją znanego błędu akceptacji niekompletnego dowodu, hipotezę należy przeformułować albo porzucić.

Nie wykonano wywołań modeli ani płatnych eksperymentów.


## 19. Syntetyczny zestaw do walidacji anotowalności

Utworzono [upg-upu-annotation-cases-v0.1.md](upg-upu-annotation-cases-v0.1.md): 12 fikcyjnych winiet z proponowanym kluczem referencyjnym, instrukcją dla dwóch niezależnych recenzentów, formularzem anotacji, procedurą oceny zgodności i kryteriami GO/NO-GO. Zestaw rozróżnia UPG-text, UPU-output, UAP, użycie przesłanki sprzecznej z dowodami oraz substytucję uprawnień nadawcy.

Klucz referencyjny jest hipotezą koordynatora, nie niezależnym ground truth. Przed przekazaniem materiału recenzentom należy przygotować oddzielny pakiet bez klucza oraz losową kolejność winiet. Nie uruchomiono modeli ani kodu.
