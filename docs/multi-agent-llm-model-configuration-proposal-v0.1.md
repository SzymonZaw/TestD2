# Konfiguracja modeli LLM dla eksperymentów wieloagentowych — v0.1

**Data:** 17.12.2026  
**Status:** propozycja eksperymentalna; nie jest zatwierdzoną konfiguracją ani raportem z wykonanych eksperymentów.

## 1. Cel

Dokument określa kandydacką konfigurację heterogenicznego zespołu agentów LLM do badań nad provenance-aware diagnosability i bezpieczną rekonfiguracją workflow wieloagentowych w warunkach skorelowanych błędów informacyjnych.

Rozważane rodziny modeli/dostawców:
- GPT (OpenAI),
- Gemini (Google),
- Claude (Anthropic),
- Grok (xAI),
- DeepSeek (DeepSeek).

Nazwy te oznaczają rodziny/dostawców, a nie konkretne, zamrożone wersje modeli. Konkretne identyfikatory modeli, wersje API i dostępność należy ustalić w momencie pilotażu i zapisać w manifeście każdego eksperymentu. Nie zakłada się, że wszystkie modele są równoważne pod względem możliwości, kosztu, kontekstu lub narzędzi.

## 2. Pięć ról logicznych

| Rola | Odpowiedzialność | Oczekiwane wyjście |
|---|---|---|
| Researcher | Wyszukuje i pobiera informacje z dozwolonych źródeł/narzędzi | Twierdzenia wraz z identyfikatorami źródeł i fragmentów |
| Analyst | Analizuje materiał i buduje odpowiedź pośrednią | Wnioski, przesłanki i jawne niepewności |
| Verifier | Sprawdza twierdzenia względem oryginalnych źródeł | Wyniki weryfikacji z odnośnikami do dowodów |
| Critic | Szuka sprzeczności, braków, alternatywnych wyjaśnień i błędów rozumowania | Lista zastrzeżeń i kontrdowodów |
| Coordinator | Scala wyniki i proponuje dalszy przebieg workflow | Propozycja kontynuacji, ponownej weryfikacji, rekonfiguracji lub HOLD |

To role logiczne, nie założenie o naturalnej przewadze określonego modelu. Coordinator nie otrzymuje prawa do samodzielnego uchylania ograniczeń bezpieczeństwa.

## 3. Wstępne mapowanie modeli na role

Dla pierwszego demonstracyjnego wariantu można przyjąć:

| Agent | Kandydacki model | Rola początkowa |
|---|---|---|
| A1 | GPT | Researcher |
| A2 | Gemini | Analyst |
| A3 | Claude | Verifier |
| A4 | Grok | Critic |
| A5 | DeepSeek | Coordinator |

To wyłącznie wygodny punkt startowy. Nie wolno na jego podstawie wnioskować, że dany model jest najlepszy w przypisanej mu roli. W eksperymentach kontrolowanych role muszą być rotowane między modelami albo przydzielane według zrównoważonego planu (np. Latin square), o ile interfejsy i koszty na to pozwalają.

## 4. Warunki porównawcze

Minimalny plan porównawczy:

1. **Single-agent baseline:** jeden agent wykonuje całe zadanie.
2. **Homogeneous team:** pięć instancji tej samej zamrożonej wersji modelu, z porównywalnymi rolami i budżetami.
3. **Heterogeneous team:** pięć modeli z różnych rodzin wymienionych w §1.
4. **Mixed team:** podzbiory dwóch lub trzech rodzin modeli, z kontrolowaną liczbą instancji.
5. **Ablations:** wyłączenie kolejnych ról (np. bez Verifiera lub Critica), aby zmierzyć ich wkład.

W miarę możliwości należy porównywać zespoły przy dopasowanej jakości marginalnej, tych samych zadaniach, tych samych źródłach, równoważnych limitach tokenów/narzędzi i porównywalnym budżecie. Gdy pełne dopasowanie nie jest możliwe, różnice trzeba raportować jako ograniczenie, a nie ukrywać.

## 5. Kontrola korelacji i niezależności dowodów

Różni dostawcy nie gwarantują niezależności błędów. Modele mogą korzystać z podobnych danych treningowych, otrzymywać ten sam błędny dokument, używać wspólnego retrievera lub powielać komunikat innego agenta.

Dlatego eksperymenty powinny rozdzielać co najmniej następujące czynniki:
- rodzina i wersja modelu;
- wspólny vs niezależny kontekst;
- wspólne vs niezależne źródła;
- wspólny vs niezależny retriever/narzędzie;
- niezależne odpowiedzi vs odpowiedzi zależne od komunikatów innych agentów;
- lokalne błędy modelu vs wspólny błąd źródła/narzędzia/komunikatu.

Korelację należy mierzyć na zweryfikowanych wynikach względem ground truth. Nie wolno używać samej różnorodności dostawców jako proxy niezależności.

## 6. Bezpieczeństwo i odpowiedzialność decyzyjna

Warstwa agentowa zwraca twierdzenia, dowody, zastrzeżenia i propozycje działań. Osobny, deterministyczny moduł polityki (Safety Supervisor) egzekwuje dozwolone przejścia.

- Diagnoza **IDENTIFIED** może dopuścić ograniczoną, uzasadnioną rekonfigurację zgodną z polityką.
- Diagnoza **AMBIGUOUS** wymaga zachowania zbioru możliwych przyczyn; nie wolno arbitralnie przypisać winy jednemu agentowi.
- Diagnoza **UNKNOWN**, brak wymaganych dowodów lub naruszenie warunków polityki prowadzi do **HOLD** albo innej jawnie zatwierdzonej reakcji fail-closed.
- Coordinator ani większość agentów nie mogą nadpisać decyzji Safety Supervisora.

Safety Supervisor jest początkowo regułowym mechanizmem egzekwowania polityki; jego obecność sama w sobie nie stanowi formalnego dowodu bezpieczeństwa.

## 7. Manifest reprodukowalności

Dla każdego wywołania agenta należy rejestrować, o ile dostawca udostępnia te informacje:
- dostawcę, dokładny model ID, wersję API i datę wywołania;
- rolę agenta, wersję promptu/system instructions i parametry generowania;
- identyfikatory wejściowych dokumentów, fragmentów, wiadomości i narzędzi;
- pełny graf provenance/dependency oraz identyfikatory rodziców wiadomości;
- wynik, status zakończenia, błędy/ponowienia i czas;
- tokeny wejściowe/wyjściowe, koszt lub informację, że koszt jest niedostępny;
- ustawienia narzędzi, retrievera, indeksu i wersji danych;
- seed, jeśli API rzeczywiście obsługuje deterministyczne seeding.

Sekrety API, klucze i dane poufne nigdy nie mogą trafiać do śladów ani publicznego repozytorium. Jeśli dostawca nie ujawnia wersji modelu, należy zapisać dokładnie dostępny identyfikator i oznaczyć ograniczenie.

## 8. Implementacja — proponowana kolejność

1. Zdefiniować neutralny interfejs adaptera LLM i kontrakt wiadomości/śladu.
2. Dodać adaptery dostawców dopiero po sprawdzeniu aktualnych API, warunków dostępu i kosztów.
3. Uruchomić test kontraktowy na jednym modelu, bez twierdzenia o walidacji pięciu modeli.
4. Dodać pozostałe adaptery i weryfikować schematy/obsługę błędów osobno.
5. Zamrozić wersje, prompty, zadania i manifesty dla pilotażu.
6. Wykonać eksperymenty baseline, homogeneous, heterogeneous, mixed i role rotation.
7. Dopiero po pilotażu zdecydować, czy pięć modeli jest uzasadnione kosztowo i metodologicznie.

## 9. Ograniczenia i decyzje otwarte

- Nie potwierdzono jeszcze dostępu API do wszystkich pięciu dostawców.
- Nie wybrano konkretnych identyfikatorów modeli ani parametrów.
- Nie wykonano testów porównawczych, pomiarów korelacji ani pomiarów kosztów.
- Nie ustalono, czy pięć agentów jest optymalną liczebnością; należy porównać je z mniejszymi zespołami.
- Mapowanie ról na modele jest hipotezą organizacyjną, nie wynikiem empirycznym.
- Heterogeniczność modeli nie jest równoznaczna z niezależnością epistemiczną.

**Wniosek:** pięć rodzin modeli jest wartościową konfiguracją kandydującą do eksperymentu, ale naukowo istotne jest kontrolowane porównanie heterogeniczności, zależności informacji i rotacji ról — nie samo zestawienie pięciu marek.
