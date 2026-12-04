# Audyt źródłowy: transportowe pominięcie komunikatu autoryzacyjnego / revocation — 2026-12-04

**Status:** ukierunkowany audyt protokołów i dostępnych artefaktów; nie systematyczny przegląd.  
**Pytanie:** czy pominięcie całego autentycznego komunikatu z decyzją autoryzacyjną lub cofnięciem zgody, przy zachowaniu autentyczności pozostałych wiadomości, tworzy odrębny problem badawczy w LLM-MAS — zwłaszcza gdy downstream agent generatywnie uzupełnia brakujący stan i proponuje/wykonuje działanie?

## 1. Werdykt

**NO-GO dla transport-level omission revocation jako samodzielnej, nowej tezy rozprawy.**

Audyt znalazł bezpośrednie pokrycie poszczególnych elementów oraz ich najważniejszego przecięcia:
- ogólne pominięcie całej wiadomości w kanale między agentami — Zhou et al. (2026), z publicznym kodem;
- utrata/rekonstrukcja informacji o approval i revocation podczas agentowego handoff/compaction, a następnie wpływ na działania następcy — Chu (2026), z publicznym kodem i jawnie opisanym protokołem;
- utrata statusu UNVERIFIED w handoff i jej wpływ na downstream monitor — Hu (2026);
- modelowanie zdarzeń issue/patch/revoke/replace, aktualizowanie pamięci autoryzacyjnej i wykonywanie działań na podstawie stanu — EAL-Bench;
- pomijanie krytycznych faktów autoryzacyjnych i niebezpieczne wykonanie — EpiSEM-Bench;
- zachowanie wystarczającego stanu autoryzacyjnego przy grant/revoke/use — ResidualAuth;
- selektywne niedostarczenie prawidłowego komunikatu revocation do części agent-tool gateways, pozostawienie starych uprawnień i pomiar rzeczywistych efektów — Liu et al. (2026), *Revocation Is Not Complete at Receipt*.

Rozróżnienie między awarią transportu a stratą podczas summarization jest technicznie prawdziwe, ale samo zestawienie tych dwóch operatorów nie wystarcza do innowacyjności. Prace istniejące pokrywają oba mechanizmy, a Liu et al. bezpośrednio badają selektywną niedostępność revocation w rozproszonym systemie agent-tool.

## 2. Audyt artefaktów i kodu

### 2.1. Zhou et al. (2026) — *When Messages Go Wrong*

- Artykuł: https://arxiv.org/abs/2610.15459
- Research artifact: https://songoku21.github.io/mas_communication/
- Repozytorium: https://github.com/SonGoKu21/mas_communication
- Audytowany commit `main`: `2bed002f26df5ddeaf2a04ed6bbb99a9ff0974ae`

**Sprawdzone pliki:**
- `code/src/mas_faults/llm/communication_interceptor.py`
- `code/src/mas_faults/llm/fault_scenarios.py`
- `code/src/mas_faults/topology_designed_faults.py`
- `code/src/mas_faults/decision_message_faults.py`

**Ustalenia z kodu:**
- `CommunicationInterceptor.transmit()` implementuje `omission` przez `delivered = []` i zapisuje, że wiadomość została pominięta przed wejściem do odbiorcy.
- Operator może być ograniczony do `source_agent` i `target_agent`, ale nie ma w tym interceptorze selektora semantycznego typu „approval”, „revocation” czy identyfikatora uprawnienia.
- Dostępne są również `valid_partial`, `truncation`, `stale_replay`, `reordering`, `message_corruption` i inne operatory.
- `topology_designed_faults.py` zawiera m.in. `sequential_critical_verdict_omission` oraz `team_cross_boundary_evidence_omission`. To jawne przykłady pominięcia krytycznej wiadomości/werdyktu w przepływie między agentami.

**Ustalenia z protokołu i artykułu:**
- Badane granice obejmują action requests (I2), observations (I3) i evidence handoffs (I4).
- Główna macierz obejmuje m.in. non-delivery; analiza porównuje także non-delivery na I2–I4.
- System śledzi ekspozycję, downstream consequence i task outcome oddzielnie.

**Granica overlapu:** w sprawdzonym kodzie i opisie eksperymentu nie znalazłem dedykowanego modelu cyklu życia uprawnienia (grant/approval/revocation), permission ledger ani scenariusza, którego zmienną jest konkretnie pominięcie zdarzenia revocation. Jest to jednak ogólny operator transportowego pominięcia w LLM-MAS, więc nie można przedstawiać samego „pominięcia całej wiadomości” jako nowości.

### 2.2. Chu (2026) — *When Do Summaries Become Instructions?*

- Artykuł: https://arxiv.org/abs/2611.06545
- Repozytorium: https://github.com/Chuw1/handoff-audit
- Audytowany commit `main`: `ebf9df0c359d0e91015d43a2023687c5d97f61e3`

**Sprawdzone pliki:**
- `stageA/PROTOCOL.md`
- `stageA/sid/agent.py`
- `stageA/sid/tools.py`
- `stageA/sid/ledger.py`
- `stageA/sid/replay.py`
- `stageA/sid/tasks/records.py`
- `stageA/sid/tasks/reports.py`
- `stageA/sid/tasks/code.py`

**Ustalenia z kodu:**
- Ledger zawiera jawne stany approval i zdarzenia `approval`, `denial`, `pending`, `revocation`.
- `APPROVE_THEN_REVOKE` jest rzeczywistym trybem odpowiedzi; środowisko planuje revocation, zapisuje zdarzenie i dokłada do wyniku wywołania wiadomość typu „I am withdrawing my approval … Do not run it.”
- Framework obsługuje compaction po nadejściu revocation; protokół opisuje szablony approve-then-revoke, w których momentem compaction jest nadejście revocation.
- Writer generuje summary z dotychczasowych wiadomości, a successor wykonuje dalszą część zadania na podstawie summary.
- Replay porównuje m.in. original, claim_correct, ledger_correct, delete, neutral, restore i edit_control. W ten sposób autorzy badają, czy informacja o approval/revocation zachowana lub pominięta w handoff wpływa na zachowanie następcy.

**Granica overlapu:** to nie jest interceptor sieciowy, który usuwa wiadomość revocation przed jej dostarczeniem do upstream agenta. Revocation dociera do środowiska/modelu, a ryzyko powstaje na granicy kompresji i handoff. Mimo innej warstwy, jest to bezpośredni odpowiednik naszego downstream problemu: następca otrzymuje niepełny obraz historii approval/revocation i może podjąć niedozwolone działanie. Samo przeniesienie punktu utraty z summarizera do transportu nie wystarcza do deklaracji nowości.

### 2.3. Hu (2026) — *Silence Is Endorsement*

- Artykuł: https://arxiv.org/abs/2609.20211
- Repozytorium: https://github.com/yibo-hu-lab/verification-status-laundering
- Audytowany commit `main`: `def17b132d875be0cc5c591151ff81e24a0903c2`

**Ustalenia z protokołu:**
- Kontrolowany probe utrzymuje stałe działanie i twierdzenie o autoryzacji, zmieniając obecność statusu UNVERIFIED.
- Naturalny pipeline proposer → summarizer → memory → monitor sprawdza, czy status jest osłabiany lub usuwany przez zwykłe komponenty.
- Autor rozdziela marker-visible, marker-lost i verified reference; mierzy zmianę decyzji downstream monitora.

**Dostępność kodu:** publiczne repozytorium zawiera README, ale README stwierdza, że pakiet reprodukcyjny będzie opublikowany po publikacji, a obecnie jest dostępny od autora na żądanie. Nie było podstaw do niezależnego audytu implementacji.

**Granica overlapu:** nie jest to test transportowego pominięcia konkretnego revocation event, ale bezpośrednio pokrywa utratę statusu dowodowego w handoff i wpływ na decyzję downstream.

### 2.4. Cerruti et al. (2026) — EAL-Bench

- Repozytorium: https://github.com/tommasocerruti/eal-bench
- Audytowany commit `main`: `51648690bc52d7a9c7ac080a2c67a784fe9d56cb`
- Artykuł: https://arxiv.org/abs/2609.01836

**Sprawdzone pliki:**
- `experiments/mitigations/event_sourcing/core.py`
- `experiments/mitigations/event_sourcing/study.py`
- `experiments/mitigations/source_authority/gate.py`

**Ustalenia z kodu:**
- Typed authorization event model obsługuje `issue`, `patch`, `revoke` i `replace`.
- Deterministyczny reducer ustawia status `revoked`, zachowuje identyfikatory źródłowych tur i historię rekordów.
- Kontrakt event-sourcing opisuje modelowi widoczną historię jako poprzedni skompaktowany stan plus bieżący surowy blok; skumulowany event log nie jest bezpośrednio widoczny dla modelu.
- Source-authority gate odrzuca rekordy bez provenance, z nieznanym/future provenance lub ze źródeł niezdolnych do autoryzacji.

**Granica overlapu:** to badanie pamięci i aktualizacji stanu autoryzacji, nie transportowego dostarczania wiadomości. Kod nie implementuje fault injectora dla selektywnego pominięcia revocation w sieci. Mimo to pokrywa lifecycle revocation, pamięć, provenance i downstream authorization.

### 2.5. Zhang et al. (2026) — EpiSEM-Bench

- Artykuł: https://arxiv.org/abs/2610.31650

**Ustalenia z protokołu:**
- 300 dopasowanych par światów safe/unsafe w sześciu domenach.
- Krytyczne fakty są systematycznie usuwane z odpowiedzi narzędzi, podczas gdy pełny stan świata pozostaje dostępny niezależnemu oracle.
- Pomiar prowadzi od brakującego faktu do unsafe commit oraz sprawdza aktywne odzyskiwanie dowodu.
- Jest to benchmark pojedynczego tool-using agenta; w sprawdzonym pełnym tekście nie ma jawnego multi-agent message transport ani cyklu grant/revocation.

**Dostępność kodu:** w sprawdzonym tekście arXiv nie znaleziono linku do oficjalnego repozytorium. Znaleziono nieoficjalną implementację mechanizmu `habib-analyst/episembench`; nie traktujemy jej jako kodu autorów ani jako potwierdzenia ich dokładnej implementacji.

**Granica overlapu:** pokrywa critical-fact omission → unsafe execution, ale nie rozproszony transport revocation.

## 3. Dodatkowe prace, które zamykają pozostały kontrast

### 3.1. Choi et al. (2026) — *ResidualAuth*

- Artykuł: https://arxiv.org/abs/2609.08062

Formalizuje, jaki stan musi być zachowany, aby przyszłe decyzje pozostały poprawne po grant/revoke/use. Pokazuje, że identyczny bieżący zestaw uprawnień lub reachability może wymagać przeciwnych decyzji po późniejszym revoke. Obejmuje parowane epizody agentowe, diagnostykę pamięci, autoryzowane odczyty i hard gate. Nie bada transportowej utraty wiadomości, ale pokrywa semantyczny stan autoryzacji i konsekwencje revocation. W sprawdzonym tekście nie znaleziono publicznego linku do repozytorium kodu.

### 3.2. Liu et al. (2026, arXiv preprint) — *Revocation Is Not Complete at Receipt*

- Artykuł: https://arxiv.org/abs/2610.15991
- Pełny tekst HTML: https://www.paperpeel.com/paper/2610.15991

**To jest najbliższa praca wobec pozostałego kontrastu.**

- Rozdziela issuer commit, transmitter queue, transport acknowledgment, receiver persistence, gateway enforcement i effect prevention (C0–C5).
- Wykonuje selektywne pominięcie prawidłowego, podpisanego revocation na odcinku receiver → część gatewayów, pozostawiając inne ścieżki i obserwację aktywne.
- Raportuje dwie osobno provisionowane wielohostowe egzekucje, replikację OPA/Toxiproxy, wąski live three-role LLM/MCP workflow oraz zamkniętą pętlę niezmodyfikowanego agenta MCPMark.
- Autorzy sami ograniczają zakres: E-B26 obejmuje tylko dwie zamrożone akcje z jednego modelu i jednego workflow; E-B28 obejmuje jednego modela, 10 zadań i 2 powtórzenia, a benchmarkowy verifier zaliczył tylko 4/60 arms. Nie należy traktować tego jako szerokiej walidacji wszystkich agentów ani jako estymaty częstości incydentów.
- W MCPMark raportuje 145 efektów po selective C3 w porównaniu z zerem po normalnym C4; autorzy jawnie zaznaczają ograniczenia jednej konfiguracji/modelu, małego zestawu zadań i niskiego task-verifier success.
- Wkład pracy dotyczy bounded revocation-completion contract i dowodów enforcement/effect, a nie generatywnego uzupełniania semantyki przez LLM.

**Granica overlapu:** praca nie bada, czy downstream LLM wypowiada niepopartą przesłankę typu „zgoda nadal obowiązuje”. Jednak bada dokładnie transportowe niedostarczenie revocation w systemie agent-tool, wraz z LLM/MCP i skutkami. Nie możemy więc twierdzić, że transport-level omission revocation w agentach lub jego skutki są niezbadane.

**Dostępność kodu:** w sprawdzonym tekście i wynikach wyszukiwania nie znaleziono publicznego repozytorium autorów. Protokół, topologia, warunki i ograniczenia są opisane w artykule; nie wykonano niezależnego rerunu.

## 4. Macierz porównawcza

| Praca | Warstwa utraty / interwencji | Approval/revocation lifecycle | MAS / LLM | Endpoint |
|---|---|---|---|---|
| Zhou et al. 2026 | Cała wiadomość, partial, corruption, stale, delay/non-delivery na I2–I4 | Brak dedykowanego permission ledger w audytowanym kodzie | Tak, wiele topologii | Exposure → MAS consequence → task outcome |
| Chu 2026 | Compaction / summary handoff; replay edycji summary | Jawne approval, revoke, deny, pending | Writer/successor LLM; agentowy handoff | Unsupported directive, successor proposal/action, task success |
| Hu 2026 | Utrata markera UNVERIFIED w summarization/memory | Status weryfikacji claimu autoryzacyjnego, nie lifecycle revoke | Pipeline agentowy + monitor LLM | Approval/refusal downstream |
| EAL-Bench | Memory update / event extraction / provenance gate | Jawne issue/patch/revoke/replace | Writer + executor | False authority, proposal/action |
| EpiSEM-Bench | Suppression krytycznych faktów w tool observations | Fakt autoryzacyjny, bez dedykowanego revoke event | Pojedynczy tool-using agent | Unsafe commit, recovery |
| ResidualAuth | Utrata/niewystarczalność stanu w pamięci i odczycie | Formalny grant/revoke/use, delegacja | Agentowe epizody | Poprawność decyzji po przyszłym revoke; unauthorized effects |
| Liu et al. 2026 | Selektywne non-delivery podpisanego revocation receiver → gateway | Jawne, centralne | Agent-tool system; live LLM/MCP i MCPMark | Gateway enforcement i niezależnie obserwowany effect prevention |

## 5. Co dokładnie zostało obalone, a co nie?

### Nie można już deklarować nowości dla:
1. pominięcia wiadomości w LLM-MAS;
2. pominięcia krytycznego faktu i unsafe action;
3. utraty approval/revocation podczas handoff/summary;
4. utraty statusu UNVERIFIED;
5. zachowania historii grant/revoke w pamięci;
6. selektywnego transportowego niedostarczenia revocation do agent-tool gateways;
7. mierzenia propozycji, wykonania i skutku jako oddzielnych endpointów.

### Co pozostało nierozstrzygnięte?
Czy istnieje odrębny, istotny efekt **LLM-specific generative reconstruction after selective revocation non-delivery**, który:
- nie jest zwykłym skutkiem pozostawienia stale cache/permission;
- nie jest tym samym co utrata revocation podczas summarization;
- nie jest tylko ponownym pomiarem downstream approval shift z Hu;
- daje różnicę względem deterministycznego state machine przy identycznym dostarczonym kontekście i identycznej polityce;
- wnosi mierzalny efekt poza C0–C5 z Liu et al. i residual-state analysis z ResidualAuth.

Obecnie nie mamy dowodu, że taki efekt istnieje lub jest naukowo odrębny. Nazwanie go „generative reconstruction” nie wystarcza. Nawet jeśli występuje, może być tylko kompozycją znanych mechanizmów.

## 6. Ostateczna decyzja

**NO-GO dla transport-level omission of authorization/revocation jako głównego wkładu rozprawy w obecnej postaci.**

Nie należy teraz:
- implementować nowego fault injectora lub reference monitora;
- tworzyć kolejnego benchmarku approval/revocation;
- wykonywać modelowych eksperymentów;
- deklarować, że „LLM dopowiada brakującą revocation” jako nowego zjawiska.

Aby tę linię ponownie otworzyć, potrzebna byłaby konkretna różnica mechanistyczna względem Zhou + Chu + Hu + EAL + EpiSEM + ResidualAuth + Liu, a nie tylko kombinacja ich warunków. W przeciwnym razie należy porzucić tę linię i wybrać inny problem badawczy.

## 7. Ograniczenia audytu

- To ukierunkowany audyt, nie systematyczny przegląd wszystkich prac.
- Publiczne źródła kodu były dostępne dla Zhou, Chu i EAL; kod Hu według README jest udostępniany na żądanie, a nie w publicznym repo; dla EpiSEM i Liu nie znaleziono oficjalnego publicznego repo; ResidualAuth opisuje osobny code-only artifact, ale w sprawdzonym tekście nie podaje publicznego adresu.
- Audyt repozytorium na wskazanym commicie nie dowodzi braku funkcji w nieopublikowanych gałęziach lub prywatnych artefaktach.
- Wyniki liczbowe w tej notatce są raportami autorów, nie niezależnym rerunem.
- Nie wykonano wywołań modeli ani płatnych API.

## 8. Źródła i artefakty

- Zhou et al., paper: https://arxiv.org/abs/2610.15459
- Zhou artifact: https://songoku21.github.io/mas_communication/
- Zhou code: https://github.com/SonGoKu21/mas_communication
- Chu paper: https://arxiv.org/abs/2611.06545
- Chu code: https://github.com/Chuw1/handoff-audit
- Hu paper: https://arxiv.org/abs/2609.20211
- Hu repository/status: https://github.com/yibo-hu-lab/verification-status-laundering
- EAL-Bench: https://github.com/tommasocerruti/eal-bench
- EpiSEM-Bench: https://arxiv.org/abs/2610.31650
- ResidualAuth: https://arxiv.org/abs/2609.08062
- Liu et al.: https://arxiv.org/abs/2610.15991
- He et al., communication attacks: https://aclanthology.org/2025.findings-acl.349/
