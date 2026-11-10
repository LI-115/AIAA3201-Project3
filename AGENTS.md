# Instructions for an AI working in this repository

Read `README.md`, `STATUS.md`, `AI_HANDOFF.md`, the relevant part README, and the latest `WORKLOG.md` entry before changing experiments. This repository supports a two-person course project; ownership labels are proposals until confirmed by the humans.

- Work within the human's current request. Make routine reversible implementation choices autonomously; do not introduce extra approval steps for read-only reviews, documentation, or authorized fixes.
- Keep verified baseline code, numerical results, and protocol provenance intact. Use separate files/outputs for improvements. Do not rerun completed baselines without a concrete reason.
- NYU: 795 development / 654 test, MATLAB indices minus one; use filled `depths` in meters, size 480x640, crop `[45:471,41:601]`, valid GT `[0.001,10]`, clip predictions, reject non-finite predictions, compute metrics per image then mean. No test scale fitting or test-driven tuning.
- The specified video has 70 frames and the requirement remains 100. No frame repetition, interpolation, concatenation across scenes, silent clip replacement, or claiming a smoke/pilot is course completion. Environment preparation is independent and can proceed.
- Do not infer server access, GPU execution, teacher permission, teammate identity, or successful tests from plans. Distinguish user-provided logs from inspected artifacts and independently recomputed metrics.
- Keep datasets, weights, third-party source, environments, secrets, access details and full predictions out of Git. Machine-specific settings live in ignored `LOCAL_CONTEXT.md`.
- Preserve other contributors' changes. Keep tasks on branches and explain verification in the PR. Never invent previous commits or human contribution history.
- At the end of actual work, update the relevant README, `STATUS.md`, `WORKLOG.md`, and a dated file under `worklogs/`; include what remains unresolved and how another AI resumes.
- Preserve the separate legacy experiment directory. Do not use destructive resets, relocate the server environments, or remove original results as part of repository organization.
