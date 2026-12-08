# Staged pod start-up (short design)

Approved by the owner, 2026-12-08.

## Intent

Oxford's own switch always starts the pods with the DRL only. The main
("flood") beam is added later, when the rider presses the switch. The board now
drives the pods directly: the pod's BLUE wire is the PWM brightness input, and
RED and YELLOW take +12 V through U14. Today the firmware sets the duty before it
powers the pod, so the main beam comes on together with the DRL. The owner wants
the board to start the pods the way Oxford's switch does: DRL first, then the
main beam ramping up to its setting.

## Behaviour

- **Every cold start is staged** (owner chose option A). A cold start is a pod
  going from unpowered to powered. Examples:
  - night mode starts;
  - high beam is switched on from off, day or night;
  - a pod comes back after an indicator.

  For the first `kPodDrlHoldMs` = 200 ms after power-on, the duty is 0, so only
  the DRL lights. Over the next `kPodRampMs` = 300 ms the duty rises in a
  straight line from 0 to the live target. The pod is at full 0.5 s after
  power-on.
- **Stagger.** A pod does not cold-start within `kPodStaggerMs` = 150 ms of the
  other pod's cold start. When both pods want to start on the same tick, the left
  pod starts first. While a pod waits, it stays unpowered with duty 0, and its
  level reads Off.
- **A pod that is already on changes level instantly**, as it does today: Low to
  Full, and Full to Low. High beam is staged only when the pod was off.
- **The ramp follows the live target.** During the ramp, the duty is the target
  times the ramp fraction, so speed and lean changes still apply during a start.
  Once the ramp is done, the existing 250 %/s smoothing takes over.
- **Off is immediate.** A pod that goes off part-way through a start begins its
  next start again from the DRL-only stage.
- **Flash-to-pass is unchanged.** It does not drive the pods today.

## Approaches considered

- **A. Stage every cold start (chosen).** It always matches Oxford's sequence.
  Daytime high beam from cold reaches full after 0.5 s. The bike's own high beam
  is unaffected.
- **B. Stage at night only.** Daytime high beam stays instant, but the pods
  would sometimes go from off straight to full, which Oxford's switch never does.
- **C. Keep the pods on DRL whenever riding in the day.** There are no cold
  starts, but this changes the daytime look, adds about 1 A, and raises a
  question about running two sets of DRLs.

## Constraints and calls

- The timings are build constants in `behavior_engine.h`, not settings. There
  are no measurements yet, and the owner can tune them after trying them on the
  bike. No protocol change.
- This is pure engine logic in `computeOutputs`, tested natively.
  `applyIntent` still writes the duty before the switches. The duty on a
  power-on tick is now 0, so the order is harmless.
- Test-mode scenarios run through the same engine, so they are staged too. Zones
  set the duty directly and are not staged.
