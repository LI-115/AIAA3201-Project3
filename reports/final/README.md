# Final report

[Compiled English paper](../../output/pdf/AIAA3201_Project3_Final_Report_Draft.pdf) · [Editable LaTeX](main.tex). Six pages of main text and one page of references. The authors follow the two names and student IDs supplied for this project.

## Build from a clone

From the repository root, run the following commands with TeX Live and latexmk. All figure inputs for compiling the PDF are included. The style file is from the locally supplied [CVPR 2025 author kit](https://github.com/cvpr-org/author-kit). The document uses its two-column style with page numbers.

```sh
mkdir -p outputs/final-report-build
cd reports/final
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=../../outputs/final-report-build main.tex
```

## Evidence behind the figures and tables

Part 3 explains the choice of one-step MoGe-3 within the three-model NYU comparison, the development-fitted post-processing applied to the frozen model, and the paired test654 comparison that isolates the 14.19% relative reduction in whole-image AbsRel. See the [report revision and verification record](../../worklogs/2026-12-11-final-report-part3-claims.md).

- Stereo panel from the [midterm stereo asset manifest](../midterm_video/assets/provenance.json). The 15-scene aggregate and scene-specific results are in the [stereo archive](../../results/part1a-stereo/README.md).
- [UniDepthV2 baseline](../../results/part2a-nyu/README.md), [formal clip and playback observation](../../results/video-comparison70/README.md), [NYU case-selection rules and error decomposition](../../results/part3-diagnostics/README.md).
- Part 3 uses the [same-image baseline comparison](../../results/part3-improvement/nyu_fit623_model_comparison_20261210/README.md), the [fit623 five-fold study](../../results/part3-improvement/moge3_fit623_calibration_20261210/README.md), the [confirm172 selection](../../results/part3-improvement/moge3_calibration_confirm172_20261210/README.md), the [pre-test freeze](../../assets/diagnostics/moge3_calibration_freeze_20261210.json) and [the final one-time test654](../../results/part3-improvement/moge3_single_scale_test654_20261210/README.md). The qualitative panel uses fitting images 452, 164 and 740 and the saved float maps. Regenerate it with [the figure script](build_calibration_figure.py) and the local NYU file plus the verified fit623 raw run.
- The [MoGe-3 fixed-focus comparison](../../results/application/moge3_calibration_blur_20261210/README.md) uses the same development cases and focus pixels as the [earlier UniDepthV2 application](../../results/application/background_blur_20261120/README.md). The new panel displays the original one-step and frozen-scale blur renders side by side.

- The [paired calibration-efficiency comparison](../../results/part3-improvement/moge3_calibration_efficiency_20261211/README.md) records 120 paired measurements on an RTX A6000, plus a separate CUDA-event operation test.

## Demo package

The verified local archive `outputs/submission/depth_results.zip` contains the 70-frame RGB/DAV2/VDA comparison and all three MoGe-3 fixed-focus background-blur comparisons. The [package record](../../worklogs/2026-12-11-depth-results-submission-package.md) lists the contents, archive checksum, and extraction checks.

## Remaining checks

Before submission, the two authors should review the interpretations, confirm course-specific disclosure and final submission instructions in Canvas, and coordinate the required public repository link. The abstract links to the `submission/project3-final` branch. The repository owner can confirm the required public access before Canvas submission.
