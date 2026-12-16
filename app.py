from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
RESEARCH_TITLE = (
    "Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams "
    "under Correlated Perception Failures"
)

st.set_page_config(
    page_title="VLA Team Research Platform",
    page_icon="🤖",
    layout="wide",
)


def flatten_numeric(value: Any, prefix: str = "") -> dict[str, float]:
    """Collect numeric scalar metrics from nested experiment output."""
    found: dict[str, float] = {}
    if isinstance(value, dict):
        for key, item in value.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            found.update(flatten_numeric(item, name))
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        found[prefix] = float(value)
    return found


def parse_uploaded_json(raw: bytes, filename: str) -> list[dict[str, Any]]:
    text = raw.decode("utf-8-sig")
    if filename.lower().endswith(".jsonl"):
        records = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        payload = json.loads(text)
        records = payload if isinstance(payload, list) else [payload]
    if not records or any(not isinstance(item, dict) for item in records):
        raise ValueError("Plik musi zawierać obiekt JSON albo listę obiektów.")
    return records


def run_synthetic_baseline(
    episodes: int,
    robots: int,
    marginal_error: float,
    correlation: float,
    sensitivity: float,
    fpr: float,
    seed: int,
) -> dict[str, Any]:
    command = [
        sys.executable, "-m", "vla_team.cli",
        "--episodes", str(episodes),
        "--robots", str(robots),
        "--marginal-error", str(marginal_error),
        "--correlation", str(correlation),
        "--sensitivity", str(sensitivity),
        "--fpr", str(fpr),
        "--seed", str(seed),
    ]
    completed = subprocess.run(
        command,
        cwd=APP_DIR,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
        env=os.environ.copy(),
    )
    if completed.returncode != 0:
        details = (completed.stderr or completed.stdout or "Brak szczegółów błędu.")[-8000:]
        raise RuntimeError(f"Polecenie zakończyło się kodem {completed.returncode}.\n{details}")
    try:
        result = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Eksperyment nie zwrócił poprawnego JSON. Wyjście:\n"
            + completed.stdout[-4000:]
        ) from exc
    if not isinstance(result, dict):
        raise RuntimeError("Oczekiwano obiektu JSON z wynikami eksperymentu.")
    return result


def page_overview() -> None:
    st.title("VLA Team Research Platform")
    st.caption("Interfejs badawczy repozytorium TestD2")
    st.subheader(RESEARCH_TITLE)
    st.write(
        "Badamy, jak zespół robotów wykorzystujących modele Vision-Language-Action "
        "powinien diagnozować lokalne i skorelowane błędy percepcji oraz bezpiecznie "
        "zmieniać podział ról, gdy dostępne dowody są niepełne lub niejednoznaczne."
    )

    a, b, c = st.columns(3)
    a.metric("Jednostka badania", "Zespół robotów")
    b.metric("Główne zjawisko", "Skorelowane błędy percepcji")
    c.metric("Mechanizm reakcji", "Diagnoza → rekonfiguracja")

    st.subheader("Przepływ badawczy")
    st.code(
        "Obserwacje RGB / sygnały sensoryczne\n"
        "          ↓\n"
        "Detekcja anomalii i synchronizacja\n"
        "          ↓\n"
        "Diagnoza: identified / ambiguous / unknown\n"
        "          ↓\n"
        "Ocena łączności i zatwierdzeń bezpieczeństwa\n"
        "          ↓\n"
        "Rekonfiguracja ról albo team_hold",
        language="text",
    )
    st.info(
        "Zasada konserwatywna: niejednoznaczna diagnoza nie uzasadnia automatycznego "
        "wykluczenia robota. Brak wymaganych dowodów, łączności lub zgody bezpieczeństwa "
        "powinien prowadzić do zatrzymania zespołu."
    )

    st.subheader("Co można zrobić w tej aplikacji?")
    st.markdown(
        "- Uruchomić syntetyczny baseline skorelowanych błędów percepcji.\n"
        "- Zachować wyniki w bieżącej sesji i porównać metryki.\n"
        "- Wczytać istniejące artefakty JSON/JSONL do inspekcji.\n"
        "- Przejrzeć zakres i ograniczenia aktualnej implementacji."
    )


def page_experiment() -> None:
    st.title("Eksperyment: syntetyczne błędy percepcji")
    st.caption(
        "Uruchamia istniejący moduł vla_team.cli. Nie wywołuje zewnętrznych API, "
        "nie ładuje VLA i nie steruje robotami."
    )

    with st.form("synthetic_experiment"):
        left, right = st.columns(2)
        episodes = left.number_input("Liczba epizodów", min_value=100, max_value=200000, value=10000, step=100)
        robots = right.number_input("Liczba robotów", min_value=2, max_value=20, value=3, step=1)
        marginal_error = left.slider("Marginalne prawdopodobieństwo błędu", 0.0, 1.0, 0.2, 0.01)
        correlation = right.slider("Korelacja błędów", 0.0, 1.0, 0.4, 0.01)
        sensitivity = left.slider("Czułość alarmu", 0.0, 1.0, 0.85, 0.01)
        fpr = right.slider("Fałszywie dodatni alarm (FPR)", 0.0, 1.0, 0.05, 0.01)
        seed = st.number_input("Seed", min_value=0, max_value=2_147_483_647, value=7, step=1)
        submitted = st.form_submit_button("Uruchom baseline", type="primary")

    if submitted:
        try:
            with st.spinner("Uruchamiam syntetyczny eksperyment Monte Carlo..."):
                result = run_synthetic_baseline(
                    int(episodes), int(robots), float(marginal_error),
                    float(correlation), float(sensitivity), float(fpr), int(seed),
                )
            record = {
                "run_id": f"synthetic-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "experiment": "vla_team.cli",
                "parameters": {
                    "episodes": int(episodes), "robots": int(robots),
                    "marginal_error": float(marginal_error),
                    "correlation": float(correlation), "sensitivity": float(sensitivity),
                    "fpr": float(fpr), "seed": int(seed),
                },
                "results": result,
                "execution_scope": "synthetic_simulation_no_robot_actions",
            }
            st.session_state.setdefault("vla_experiment_runs", []).append(record)
            st.success("Eksperyment zakończony. Wynik dodano do bieżącej sesji.")
            st.json(result)
            st.download_button(
                "Pobierz wynik JSON",
                data=json.dumps(record, ensure_ascii=False, indent=2).encode("utf-8"),
                file_name=f"{record['run_id']}.json",
                mime="application/json",
            )
        except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError) as exc:
            st.error(f"Nie udało się uruchomić eksperymentu: {exc}")

    st.divider()
    st.subheader("Inne ścieżki eksperymentalne w repozytorium")
    st.markdown(
        "- **MuJoCo:** uproszczona symulacja zespołu i scenariuszy awarii; wymaga "
        "zależności MuJoCo oraz jawnej konfiguracji. Nie jest walidacją fizycznego robota.\n"
        "- **RGB → diagnoza → rekonfiguracja:** kontrolowany replay danych wejściowych; "
        "nie jest sterowaniem online.\n"
        "- **SmolVLA:** istnieją narzędzia integracyjne i propozycyjne, ale nie oznacza "
        "to kompletnego, zamkniętego sterowania VLA."
    )


def page_results() -> None:
    st.title("Wyniki i artefakty")
    runs = st.session_state.get("vla_experiment_runs", [])
    st.subheader("Eksperymenty uruchomione w tej sesji")
    if runs:
        summary = []
        for run in runs:
            metrics = flatten_numeric(run.get("results", {}))
            row = {
                "run_id": run["run_id"],
                "episodes": run["parameters"]["episodes"],
                "robots": run["parameters"]["robots"],
                "correlation": run["parameters"]["correlation"],
                "seed": run["parameters"]["seed"],
            }
            row.update(metrics)
            summary.append(row)
        st.dataframe(pd.DataFrame(summary), use_container_width=True, hide_index=True)
        st.download_button(
            "Eksportuj wyniki sesji (JSON)",
            data=json.dumps(runs, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="vla_team_session_results.json",
            mime="application/json",
        )
        metric_names = sorted({
            key for run in runs for key in flatten_numeric(run.get("results", {}))
        })
        if metric_names:
            selected = st.selectbox("Metryka do porównania", metric_names)
            points = []
            for run in runs:
                values = flatten_numeric(run.get("results", {}))
                if selected in values:
                    points.append({
                        "Uruchomienie": run["run_id"],
                        "Wartość": values[selected],
                    })
            if points:
                st.plotly_chart(
                    px.bar(pd.DataFrame(points), x="Uruchomienie", y="Wartość", title=selected),
                    use_container_width=True,
                )
    else:
        st.info("W tej sesji nie uruchomiono jeszcze eksperymentów.")

    st.divider()
    st.subheader("Wczytaj istniejący artefakt")
    uploaded = st.file_uploader("Plik JSON lub JSONL", type=["json", "jsonl"])
    if uploaded is not None:
        try:
            records = parse_uploaded_json(uploaded.getvalue(), uploaded.name)
            st.success(f"Wczytano {len(records)} rekord(ów).")
            st.json(records if len(records) > 1 else records[0])
            numeric = flatten_numeric(records[0]) if len(records) == 1 else {}
            if numeric:
                st.dataframe(
                    pd.DataFrame([{"Metryka": key, "Wartość": value} for key, value in numeric.items()]),
                    use_container_width=True,
                    hide_index=True,
                )
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            st.error(f"Nie można odczytać artefaktu: {exc}")


def page_methodology() -> None:
    st.title("Architektura, status i ograniczenia")
    st.subheader("Główne komponenty repozytorium")
    components = [
        ("vla_team/diagnosis_evidence.py", "Wspólny kontrakt dowodów diagnozy."),
        ("vla_team/team_reconfiguration.py", "Allocator ról z histerezą i konserwatywnym team_hold."),
        ("vla_team/synchronized_perception.py", "Walidacja zsynchronizowanych sygnałów wielorobotowych."),
        ("vla_team/rgb_perception_pipeline.py", "Przetwarzanie obrazów RGB i ekstrakcja cech."),
        ("vla_team/rgb_reconfiguration_experiment.py", "Offline replay RGB → diagnoza → logiczna alokacja."),
        ("vla_team/mujoco_team_simulator.py", "Uproszczony backend symulacyjny MuJoCo."),
        ("vla_team/safety_gateway.py", "Numeryczna bramka fail-closed; nieformalnie zweryfikowany shield."),
        ("vla_team/episode.py", "Ślady epizodów z oddzieleniem online evidence i ground truth."),
    ]
    st.table(pd.DataFrame(components, columns=["Moduł", "Rola"]))

    st.subheader("Ograniczenia, które trzeba zachować w interpretacji wyników")
    st.warning(
        "Aktualny prototyp nie jest fizycznie zwalidowanym systemem autonomicznym. "
        "Wyniki syntetyczne i MuJoCo nie stanowią dowodu skuteczności na rzeczywistych robotach."
    )
    st.markdown(
        "- Syntetyczne eksperymenty używają jawnych modeli probabilistycznych.\n"
        "- Detektor RGB bazuje na prostym czerwonym markerze, nie na semantycznym rozumieniu sceny.\n"
        "- Część sygnałów niezależnych w MuJoCo jest idealizowaną proxą geometryczną.\n"
        "- SafetyGateway jest numeryczną bramką fail-closed, a nie formalnie zweryfikowanym kontrolerem bezpieczeństwa.\n"
        "- Propozycje SmolVLA nie są równoznaczne z wykonaniem akcji ani zamkniętą pętlą sterowania.\n"
        "- Brakuje sparowanego, fizycznego zbioru danych wielorobotowych."
    )
    st.subheader("Dokumenty źródłowe")
    st.markdown(
        "- [Stała karta doktorska](docs/doctoral-charter-fixed-v1.0.md)\n"
        "- [README repozytorium](README.md)\n"
        "- [Lista kompletności kodu](docs/doctoral-code-completeness-master-checklist-v1.0.md)\n"
        "- [Granice architektury](docs/vla-team-architecture-boundaries-v1.0.md)"
    )


def main() -> None:
    with st.sidebar:
        st.title("🤖 VLA Team Research")
        st.caption("TestD2 · platforma badawcza")
        page = st.radio(
            "Nawigacja",
            ["Przegląd", "Eksperyment", "Wyniki i artefakty", "Architektura i ograniczenia"],
        )
        st.divider()
        st.caption("Aktywna ścieżka badawcza: vla_team/")

    pages = {
        "Przegląd": page_overview,
        "Eksperyment": page_experiment,
        "Wyniki i artefakty": page_results,
        "Architektura i ograniczenia": page_methodology,
    }
    pages[page]()


if __name__ == "__main__":
    main()
