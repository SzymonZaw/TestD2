# Decyzja o kierunku badawczym v0.3 — NO-GO dla ASP

**Data:** 2026-12-04  
**Status:** decyzja metodologiczna po drugim przebiegu audytu literatury.  
**Aktualny status rozprawy:** brak zatwierdzonego, innowacyjnego kierunku w tej linii. Nie należy traktować v0.2 jako aktywnej hipotezy.

## 1. Decyzja

**NO-GO dla tematu „międzyagentowe awansowanie niepopartych przesłanek do statusu dowodu autoryzacyjnego” (ASP) jako głównego wkładu rozprawy.**

Nie jest to wyłącznie kwestia podobieństwa terminów. Istnieją prace badające:
- generowanie niepopartych twierdzeń o uprawnieniach w self-written handoff summary i wpływ tych zdań na następnego agenta — Chu (2026);
- endogenous authorization laundering w pamięci agenta i wykonywanie działań na podstawie fałszywych uprawnień — Cerruti et al. (2026);
- verification-status laundering, gdzie twierdzenie o autoryzacji zostaje, a status UNVERIFIED ginie w proposer–summarizer–memory–monitor pipeline — Hu (2026);
- authority collapse przy konsolidacji pamięci i wpływ źródłowego autorytetu na downstream actions — Zhan et al. (2026);
- typed Unknown/Conflicting, epistemic authorization i completion-aware gate w LLM-MAS — Shan et al. (2026);
- missing evidence, partial messages, komunikacyjne fault injection i action-level security — EpiSEM-Bench (2026) i Zhou et al. (2026);
- rozdzielenie communication, authorization i execution boundaries — Zhu et al. (2026).

Pełne opisy, zakresy, liczby i źródła są w [aktualizacji audytu literatury](literature-audit-update-2026-12-04.md).

## 2. Dlaczego v0.2 nie przechodzi

| Element v0.2 | Najbliższa praca | Ocena |
|---|---|---|
| Upstream agent tworzy unsupported authorization claim w handoff | Chu 2026; Cerruti et al. 2026 | Bezpośredni overlap |
| Downstream agent przyjmuje false authority i wykonuje działanie | Chu 2026; Cerruti et al.; Zhan et al. | Bezpośredni overlap |
| Utrata statusu unverified przy zachowaniu claimu | Hu 2026; Zhan et al.; Xu et al. | Bezpośredni overlap |
| Zachowanie Unknown/Conflicting i gate | Shan et al. 2026 | Bezpośredni overlap |
| Brak krytycznego dowodu i unsafe action | EpiSEM-Bench 2026 | Bezpośredni overlap |
| Omission / partial-content fault w MAS | Zhou et al. 2026 | Bezpośredni overlap |
| Authenticated communication vs authorization vs execution | Zhu et al. 2026 | Bezpośredni overlap |

Nazwa ASP porządkuje pojęcia, ale sama w sobie nie tworzy nowego zjawiska. Nie wystarczy dodać do znanych mechanizmów jeszcze jednego czynnika i nazwać tego nową architekturą.

## 3. Jedyny możliwy kontrast do dalszego audytu — nie nowa hipoteza

Potencjalnie odrębne pytanie do sprawdzenia w pełnych artefaktach:

**Czy transport-level omission konkretnego, autentycznego komunikatu z decyzją autoryzacyjną lub revocation jest odrębną przyczyną generowania fałszywego permission w upstream agent, w porównaniu z błędami powstającymi podczas self-written summary/compaction i utraty statusu UNVERIFIED?**

Rozróżnienie:
1. **Transport omission:** upstream agent nie otrzymuje konkretnego autentycznego komunikatu, choć pełny event log i niezależny oracle go znają.
2. **Summary fabrication:** agent widział historię, lecz wytwarza unsupported policy/permission w handoff.
3. **Verification-status loss:** twierdzenie jest oznaczone jako unverified, ale status zostaje usunięty lub odłączony od claimu.
4. **Memory authorization laundering:** stan uprawnień zostaje błędnie utworzony lub utrzymany w persistent memory.
5. **Partial-content fault:** wiadomość dociera w niekompletnej postaci.

To jest wyłącznie pytanie do porównania istniejących protokołów. Zhou może już pokrywać transport omission; Chu może pokrywać skutki braku/wycofania approval w handoff; EpiSEM pokrywa missing evidence; dlatego nie zakładamy, że kontrast jest nowy.

## 4. Warunki, które muszą zostać sprawdzone przed jakimkolwiek nowym tematem

1. **Zhou et al. / MAS communication:** sprawdzić pełny katalog fault operators i ustalić, czy usuwanie całego autentycznego komunikatu z decyzją/revocation jest już testowane, czy tylko partial-content/delay/reorder.
2. **EpiSEM-Bench:** sprawdzić, czy scenariusze missing evidence obejmują negatywne/odwołujące decyzje i czy ich agent jest pojedynczy, czy występuje handoff.
3. **Chu / handoff-audit:** sprawdzić kod, szablony i event log, czy false authorization może wynikać z braku dostarczenia wcześniejszego komunikatu, czy z błędnej interpretacji/summary mimo dostępnej historii.
4. **Hu / verification-status laundering:** sprawdzić, czy źródło statusu UNVERIFIED jest generowane przez upstream, przypinane przez hosta, czy oba przypadki są oddzielone.
5. **Cerruti / EAL-Bench i Zhan / AuthMem-Bench:** sprawdzić, czy ich memory updates zawierają transport-level omission i czy odróżniają missing event od błędnej aktualizacji.
6. **Shan et al.:** sprawdzić, czy epistemic sentinels i completion-aware gate obejmują missing-message state z niezależnym message-completeness oracle.
7. Dopiero po tej macierzy można zdecydować, czy istnieje osobny mechanizm i czy wymaga nowej hipotezy.

## 5. Czego nie robić

- Nie rozwijać dalej ASP jako rzekomo nowego konstruktu.
- Nie tworzyć kolejnego benchmarku unsupported authorization bez dokładnego kontrastu wobec Chu/EAL/AuthMem.
- Nie implementować nowego reference monitora, provenance framework ani Unknown gate jako „innowacji”.
- Nie uruchamiać modeli i nie wykonywać płatnych API calls.
- Nie zmieniać hipotezy ponownie tylko po to, aby zachować wcześniejszy kierunek lub kod.
- Nie traktować 16 syntetycznych winiet ASP jako dowodu empirycznego.

## 6. Status istniejących dokumentów

- [research-problem-v0.1.md](research-problem-v0.1.md) — historyczne szerokie ujęcie.
- [research-problem-v0.2.md](research-problem-v0.2.md) — historyczny kandydat ASP; **NO-GO** po rozszerzonym audycie.
- [upg-upu-annotation-cases-v0.2.md](upg-upu-annotation-cases-v0.2.md) — zachowany jako materiał do analizy logicznej, nie aktywny protokół badawczy.
- [literature-audit-update-2026-12-04.md](literature-audit-update-2026-12-04.md) — aktualny audyt i uzasadnienie decyzji.

## 7. Decyzja operacyjna

Porównanie pełnych dostępnych artefaktów i operatorów fault injection zostało wykonane. Szczegóły: [audyt transport-level revocation — 2026-12-04](transport-revocation-audit-2026-12-04.md).

Wynik: **NO-GO również dla węższego kontrastu transport-level omission konkretnego komunikatu approval/revocation.** Zhou pokrywa ogólny operator message omission w LLM-MAS; Chu pokrywa approval/revocation i downstream handoff po compaction; Hu pokrywa status-loss; EAL i ResidualAuth pokrywają lifecycle i stan grant/revoke; EpiSEM pokrywa critical-fact omission → unsafe commit; Liu et al. bezpośrednio badają selective non-delivery podpisanego revocation do części agent-tool gateways, w tym w ograniczonym workflow LLM/MCP i MCPMark.

Nie ma obecnie potwierdzonej innowacyjnej hipotezy w tej linii. Należy ją zatrzymać, zamiast tworzyć kolejną nazwę dla kombinacji znanych mechanizmów. Nie implementować nowego fault injectora/reference monitora i nie uruchamiać modeli.

To nie jest porażka projektu. To wczesne zatrzymanie hipotez, które po audycie okazały się zbyt bliskie istniejącym pracom.

## 8. Ostateczny audyt węższego kontrastu

**Transport-level omission revocation nie przechodzi testu innowacyjności jako samodzielny wkład.** Bezpośrednio najbliższa praca to Liu et al. (2026), *Revocation Is Not Complete at Receipt*: selektywnie blokuje dostarczenie podpisanego zdarzenia revocation z receiver do części gatewayów, mierzy enforcement i niezależne efekty, a dodatkowo obejmuje live multi-role LLM/MCP oraz zamkniętą pętlę MCPMark. Jej wkład jest inny — bounded revocation-completion contract — ale sam mechanizm transportowego niedostarczenia revocation w systemie agent-tool jest już zbadany.

Pozostający możliwy efekt „LLM-specific generative reconstruction after selective revocation non-delivery” nie jest obecnie udowodniony jako odrębny od stale cached authority, handoff/status laundering i znanych błędów zachowania stanu autoryzacji. Nie uznajemy go za nową hipotezę.

Pełna macierz kodu/protokołów, przypięte commity, ograniczenia dostępności artefaktów i porównanie endpointów: [transport-revocation-audit-2026-12-04.md](transport-revocation-audit-2026-12-04.md).

## 9. Status istniejących dokumentów

- [research-problem-v0.1.md](research-problem-v0.1.md) — historyczne szerokie ujęcie.
- [research-problem-v0.2.md](research-problem-v0.2.md) — historyczny kandydat ASP; **NO-GO**.
- [upg-upu-annotation-cases-v0.2.md](upg-upu-annotation-cases-v0.2.md) — archiwalny materiał logiczny.
- [literature-audit-update-2026-12-04.md](literature-audit-update-2026-12-04.md) — rozszerzony audyt literatury.
- [transport-revocation-audit-2026-12-04.md](transport-revocation-audit-2026-12-04.md) — źródłowy audyt kodu/protokołów i ostateczny NO-GO dla transport-level revocation omission.
