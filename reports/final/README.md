# Final report draft

[Compiled English paper](../../output/pdf/AIAA3201_Project3_Final_Report_Draft.pdf) · [Editable LaTeX](main.tex). Six pages of main text followed by one page of references. The authors follow the two names and student IDs supplied for this project.

## Build from a clone

From the repository root, run the following commands with TeX Live and latexmk. All figure inputs are included in this branch. The style file is from the locally supplied [CVPR 2025 author kit](https://github.com/cvpr-org/author-kit). The document uses its two-column style with page numbers.

```sh
mkdir -p outputs/final-report-build
cd reports/final
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=../../outputs/final-report-build main.tex
```

## Evidence behind the figures and tables

- Stereo panel from the [midterm stereo asset manifest](../midterm_video/assets/provenance.json). The 15-scene aggregate and scene-specific results are in the [stereo archive](../../results/part1a-stereo/README.md).
- [UniDepthV2 baseline](../../results/part2a-nyu/README.md), [formal clip and playback observation](../../results/video-comparison70/README.md), [NYU case-selection rules and error decomposition](../../results/part3-diagnostics/README.md).
- [Development selection](../../results/part3-improvement/dev795_local_edge_20261120/README.md) and [held-out ablation](../../results/part3-improvement/test654_local_edge_20261120/README.md). The outside-band regression and the unguided RMSE advantage are reported in the paper.
- The two PNGs under `figures/` are unmodified copies of the dining-room and glass-entrance application composites. Their hashes and the third case are in the [application archive](../../results/application/background_blur_20261120/summary.json).

Before submission, the two authors should review the interpretations, confirm course-specific disclosure and final submission instructions in Canvas, and coordinate the required public repository link. The current link targets the private project. The separate demo ZIP and Canvas submission remain outstanding.
