# Macierz dowodów literaturowych — wstępna wersja 0.1

Macierz jest mapą prac z celowanego audytu, a nie pełnym wynikiem systematycznego przeglądu. „Tak” oznacza centralny wkład; „częściowo” oznacza pokrycie w innym zakresie; „nieustalone” oznacza, że wymaga weryfikacji pełnego tekstu.

| Praca | Diagnoza / atrybucja | Trace / graf | Provenance źródeł | Formalna nierozróżnialność | Abstencja / status nieznany | Rekonfiguracja |
|---|---|---|---|---|---|---|
| Kalech & Natan (2022), MBD MAS survey | Tak | Częściowo | Nie | Częściowo | Częściowo | Częściowo |
| Cemri et al. (2025), MAST | Tak | Tak | Nie | Nie | Częściowo | Częściowo |
| Zhang et al. (2025), Who&When | Tak | Tak | Nie | Nie | Częściowo | Nie |
| Fu et al. (2026), MA-RCA | Tak | Częściowo | Częściowo (retrieval grounding) | Nieustalone | Częściowo | Częściowo |
| Jia et al. (2026), MAS-FIRE | Częściowo | Tak | Nie | Nie | Nie | Częściowo |
| Zhou et al. (2026), communication faults | Częściowo | Tak | Częściowo | Nieustalone | Częściowo | Częściowo |
| Wang et al. (2026), DCFA | Tak | Tak | Nie | Częściowo (causal-inspired) | Częściowo | Częściowo |
| Hou et al. (2026), EDGE | Tak | Tak | Nie | Częściowo (error dependency) | Częściowo | Częściowo |
| Wang (2026), AgentTrace | Tak | Tak | Nieustalone | Częściowo | Nieustalone | Częściowo |
| Wang et al. (2026), trajectory survey | Tak (survey) | Tak (survey) | Nie | Omawia pokrewne metody | Omawia pokrewne metody | Omawia pokrewne metody |
| W3C PROV-DM (2013) | Nie | Tak (model relacji) | Tak | Nie | Nie | Nie |
| Sampath et al. (1995), DES diagnosability | Tak | Model śladów | Nie | Tak | Nie jest celem abstencja | Nie |
| He et al. (2026), SOTERIA | Nie | Częściowo | Nie | Częściowo | Safe blocking | Tak |

## Najważniejsze źródła i identyfikatory

| Źródło | Status / identyfikator | Co oznacza dla tematu |
|---|---|---|
| Kalech & Natan, *Model-Based Diagnosis of Multi-Agent Systems: A Survey* | AAAI 2022, DOI: 10.1609/aaai.v36i11.21498 | Diagnoza MAS ma długą historię; nie deklarować nowości ogólnej diagnozy MAS. |
| Cemri et al., *Why Do Multi-Agent LLM Systems Fail?* | NeurIPS 2025 | Istnieją taksonomie i benchmarki awarii LLM-MAS. |
| Zhang et al., *Which Agent Causes Task Failures and When?* | ICML 2025, PMLR 267 | Atrybucja agenta i kroku jest już jawnie zdefiniowanym problemem. |
| Fu et al., *Leveraging Multi-Agent Framework for Root Cause Analysis* | Complex & Intelligent Systems 12(4), DOI: 10.1007/s40747-025-02096-0 | Istnieje wieloagentowe RCA z retrieval i walidacją hipotez. |
| Jia et al., *MAS-FIRE* | arXiv:2602.19843 (sprawdzić finalne venue) | Fault injection i niezawodność LLM-MAS są już badane. |
| Zhou et al., *When Messages Go Wrong* | arXiv:2610.15459 | Empiryczne badanie awarii komunikacji, propagacji i topologii. |
| Wang et al., *DCFA* | arXiv:2609.04749 | Grafy zależności i rozumowanie kontrfaktyczne dla atrybucji. |
| Hou et al., *EDGE* | arXiv:2609.01360 | Grafy zależności błędów i wielobłędowa atrybucja. |
| Wang, *AgentTrace* | arXiv:2603.14688 | Grafowe śledzenie przyczyn źródłowych w systemach wieloagentowych. |
| Wang et al., *A Survey for LLM Agent Trajectory Analysis* | arXiv:2612.05702 | Obszar atrybucji i analizy trajektorii ma już przegląd 55 prac. |
| Moreau et al., W3C PROV-DM | W3C Recommendation 2013 | Standardowy model provenance istnieje; wkład musi być specjalizacją i nową semantyką diagnostyczną. |
| Sampath et al., *Diagnosability of Discrete-Event Systems* | IEEE TAC 40(9), DOI: 10.1109/9.412626 | Formalna diagnosability i nierozróżnialność obserwacji mają klasyczne podstawy. |
| He et al., *SOTERIA* | NeurIPS 2026 (zweryfikować finalne metadane) | Formalne planowanie i runtime enforcement dla bezpiecznych agentów jest pokrewnym obszarem. |

## Wstępny wniosek
Najbardziej obiecujący kierunek nie polega na „nowym grafie błędów” ani na „pierwszej metodzie diagnozy agentów”. Kandydat to formalne połączenie provenance źródeł i transformacji z diagnosability pod częściową obserwacją oraz regułą dopuszczania kontynuacji, która rozróżnia brak wykrytego błędu od zweryfikowanego stanu nominalnego.

Ten wniosek pozostaje hipotezą. Musi zostać sprawdzony przez pełnotekstowy przegląd i porównanie formalnych założeń.


| Chen et al. (2026), TraceElephant | Tak | Tak (pełne trace) | Częściowo / nie jest głównym wkładem | Nieustalone | Nieustalone | Nie jest głównym wkładem |
| Deng et al. (2026), DeFA | Tak | Tak (event dependency + propagation graph) | Częściowo (upstream sources; pełna semantyka root-source lineage do weryfikacji) | Nieustalone | Nieustalone | Trace2Skill / poprawa kolejnych umiejętności |
| Wang et al. (2026), From Agent Traces to Trust | Tak (survey) | Tak (survey) | Tak (centralny temat) | Nieustalone | Tak (provenance-aware safety jako obszar) | Tak (recovery jako obszar) |
| Li et al. (2026), Failure-Aware Observability | Częściowo (wczesna diagnoza operacyjna) | Tak | Częściowo (evidence availability) | Nieustalone | Częściowo | Częściowo (triage / ograniczanie strat) |

## Aktualizacja celowanego wyszukiwania — 18.12.2026

W dodatkowym wyszukiwaniu tytułów i abstraktów zidentyfikowano cztery prace:
- Chen et al., *Seeing the Whole Elephant*, arXiv:2604.22708 — pełne ślady wykonania i benchmark atrybucji.
- Deng et al., *DeFA*, arXiv:2610.01256 — graf zależności zdarzeń i graf propagacji błędów.
- Wang et al., *From Agent Traces to Trust*, arXiv:2606.04990 — przegląd evidence tracing i execution provenance, obejmujący także safety i recovery.
- Li et al., *Early Diagnosis of Wasted Computation*, arXiv:2606.01365 — failure-aware observability w workflow wieloagentowych.

To są rekordy z celowanego wyszukiwania webowego, a nie liczba wyników z baz Scopus, Web of Science, IEEE Xplore lub ACM DL. Macierz jest rozszerzona, ale klasyfikacje wymagają pełnotekstowej weryfikacji. W szczególności nie należy zakładać, że DeFA nie modeluje współdzielonych korzeni źródeł, dopóki nie zostanie przeanalizowany pełny tekst i artefakty.


| Deng et al. (2026), DeFA | Tak (agent, decisive step, error category) | Tak (protocol + semantic event graph; failure propagation graph) | Częściowo (upstream sources and provenance-preserving normalization; no formal root-set independence found in reviewed text) | Nie jest formalnym kontraktem wyjściowym | Nie jest centralnym kontraktem | Diagnoza wspiera Trace2Skill; nie jest formalną polityką workflow HOLD/reconfigure |
| Chen et al. (2026), TraceElephant | Tak (gold agent + decisive step) | Tak (full execution traces, inputs, outputs, tools, runnable envs) | Nie w udokumentowanym gold schema; lineage DAG nie jest dostarczany przez adapter | Nie jako główny cel | Nie jako główny cel | Nie jako główny cel |

## Pełnotekstowa weryfikacja dwóch prac najbliższych — 18.12.2026

### DeFA
Pełny tekst opisuje protokół i semantyczne zależności, identyfikację kandydatów, upstream/downstream failure propagation oraz LLM adjudication. Raportuje 184 Who&When trajectories, 300 Pro text traces i 100 multimodal traces. W tekście nie znaleziono formalnej definicji parami rozłącznych zbiorów pierwotnych korzeni dowodów ani epistemicznego kontraktu IDENTIFIED/AMBIGUOUS/UNKNOWN. DeFA pozostaje jednak bardzo bliskim baseline'em; nie należy twierdzić, że nie modeluje źródeł informacji.

### TraceElephant
Pełny tekst ACL 2026 opisuje 380 wykonań i 220 anotowanych failed traces z trzema systemami agentowymi. Schema udostępnia pełne wejścia/wyjścia, wiadomości, tool logs i metadane; gold labels wskazują odpowiedzialnego agenta i krok. W udokumentowanym schemacie nie znaleziono jawnego, atestowanego DAG źródeł pierwotnych. Dataset metadata wskazuje CC BY 4.0, ale zadania upstream zachowują własne warunki licencyjne.

Ta klasyfikacja jest pełnotekstowym porównaniem tych dwóch prac, ale nie oznacza zakończenia systematycznego przeglądu.
