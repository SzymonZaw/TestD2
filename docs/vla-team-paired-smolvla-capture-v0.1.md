# Paired SmolVLA inference capture v0.1

## What this captures

The paired capture command runs two independently instantiated SmolVLA adapters
on two LeRobot recordings. It requires equal task instructions at each paired
step and records each model's raw output, postprocessed proposal, observation
state, image fingerprints, checkpoint/config metadata, runtime, and the
dataset's reference action as a separate field. The proposals are never executed.

This is **offline paired-recording evidence**, not a physical multi-robot
experiment. The two recordings must represent the same task and aligned step
semantics. Equal instruction strings alone do not prove equal scene state,
timing, difficulty, camera calibration, or object configuration. The user must
establish those conditions in the acquisition protocol.

## Run

Install the repository and a compatible LeRobot v0.4.4 environment. Provide
two recording sources and two checkpoint paths:

```bash
python scripts/run_paired_smolvla_capture.py \
  --dataset-a lerobot/svla_so100_pickplace \
  --dataset-b path-or-hub-id-for-second-recording \
  --revision-a 728583b5eaf9e739a7f119e2def466fa1d552402 \
  --episode-a 0 --episode-b 0 --step-start 0 --steps 20 \
  --robot-a robot-a --robot-b robot-b \
  --checkpoint-a /path/to/checkpoint-a \
  --checkpoint-b /path/to/checkpoint-b \
  --condition nominal --pair-episode-id paired-0001 \
  --cluster-id session-0001 \
  --output results/paired-smolvla-traces.jsonl
```

The second recording and second checkpoint are intentionally explicit; this
repository does not fabricate a second robot's observations. A checkpoint may
be reused for both agents, but then the models are not independent model
replicates. Prefer recording exact immutable dataset revisions and checkpoint
hashes in the experiment archive. Do not mix different tasks or unaligned steps.

## Annotation protocol and limits

The captured dataset action is a demonstration/reference label, not a verified
physical execution outcome and not automatically the unique correct action.
Action-error labels require a pre-registered equivalence/tolerance protocol
that accounts for action chunk semantics, channel order, units, timing and
multimodal valid actions. The existing action audit explicitly warns when
comparability is not established.

The trace contains RGB fingerprints, not image pixels. Annotators must reopen
the original pinned dataset frames. A perception-error label requires an
independent scene-state ground truth (object identity, pose/relations, occlusion,
hazard state) and a valid measure of what the model perceived. SmolVLA's action
proposal alone does not expose a semantic perception report, so perception
error must remain unlabelled unless the protocol supplies a defensible,
independent perception target. Execution error cannot be labelled from an
offline proposal; it requires observed execution telemetry or video from a
real/simulated actuator run with a defined execution ground truth.

Never convert missing evidence into a negative label. Use null and
`unverified` in the empirical annotation schema until independent review is
complete. Keep perception, action, and execution labels separate.

## Evidence ladder

1. One model, one recording: single-agent offline inference sanity check.
2. Two paired recordings and two model instances: paired offline dependence
   study, subject to matching and annotation quality.
3. Two robots acting in one shared environment with timestamped execution and
   independently measured state: closed-loop multi-robot evidence.

Only level 3 directly supports claims about naturally occurring team-level
dependence under interaction. A positive statistical association in levels 1–2
does not establish a common causal mechanism.

## GitHub jako kanoniczne archiwum wyników

Notebook Colab zapisuje wyniki bezpośrednio w repozytorium
`SzymonZaw/TestD2`, na gałęzi `main`. Colab jest wyłącznie środowiskiem
obliczeniowym; jego lokalny filesystem nie jest archiwum badania.

- Surowe ślady: `results/empirical/paired-smolvla/<pair-episode-id>.jsonl`
- Szablony anotacji: `data/empirical/annotation-templates/<pair-episode-id>.jsonl`

Przed uruchomieniem dodaj w Colab Secrets sekret `GITHUB_TOKEN` z
uprawnieniem Contents: Read and write ograniczonym do tego repozytorium.
Notebook używa tokenu tylko do pojedynczego polecenia `git push`; nie
zapisuje go w notebooku, remote URL ani historii Git. Po udanym pushu
wyświetla SHA commita oraz bezpośrednie URL-e do obu plików. Nieudany push
kończy komórkę błędem — lokalny plik nie jest uznawany za zapisany wynik.

Każdy `PAIR_EPISODE_ID` musi być unikalny. Notebook odmawia nadpisania
istniejącego pliku, aby zachować surowe ślady. Przed commitowaniem danych
sprawdź, czy nagrania nie zawierają danych poufnych lub danych osób trzecich:
repozytorium jest publiczne. Nie commituj kluczy, tokenów ani checkpointów.
Checkpoint może być pobierany z Drive, ale wyniki eksperymentu są archiwizowane
na GitHubie.

## Colab bez Google Drive

Notebook nie montuje Google Drive. Checkpointy są pobierane bezpośrednio z
Hugging Face Hub przez identyfikatory repozytoriów przekazywane do
`LeRobotSmolVLAAdapter.from_pretrained`. Publiczny punkt startowy to
`lerobot/smolvla_base`. Prywatne repozytoria wymagają sekretu Colab
`HF_TOKEN`. Sekret `GITHUB_TOKEN` służy wyłącznie do zapisu wyników w tym
repozytorium.

Uwaga: checkpoint fine-tuningu z wcześniejszego pilota był zapisany na Google
Drive. Usunięcie montowania Drive oznacza, że ten konkretny checkpoint nie jest
automatycznie dostępny. Aby kontynuować na jego wagach, należy opublikować
checkpoint jako prywatne lub publiczne repozytorium modelu na Hugging Face Hub
i ustawić `CHECKPOINT_A` / `CHECKPOINT_B` na jego identyfikator. Domyślne
`lerobot/smolvla_base` jest modelem bazowym, a nie tym fine-tuned pilotem.
