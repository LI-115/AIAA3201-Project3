# Midterm narration with a problem, evidence and limitations structure

10 slides, planned4:40. Final75 seconds cover limitations and future validation. This is a script, not an actual timed recording.

## 1 · 00:00–00:15 · Project goal

We are KamSeng Lei and Zixiang Zeng. Our project asks how accurately depth models estimate distances, and how stable their predictions remain across video frames. We have completed baseline implementation and development diagnosis.

## 2 · 00:15–00:40 · Approach and evaluation

We use stereo geometry as a foundation, then study two evaluation questions. UniDepthV2 addresses metric accuracy on NYU images. Depth Anything V2 and Video Depth Anything address temporal stability on the same video frames. These are parallel experiments with different outputs. We use official pretrained weights and implement the shared inputs, evaluation and output verification.

## 3 · 00:40–01:05 · Stereo foundation

First, StereoSGBM connects image correspondence to depth. We completed fifteen Middlebury scenes and converted disparity to meters using calibration. The scene-equal disparity error is about one point nine seven pixels, with seventy six percent valid coverage. The invalid mask shows that a plausible shape can still contain missing predictions. This establishes the geometric baseline before the learned models.

## 4 · 01:05–01:35 · Metric accuracy

For metric accuracy, UniDepthV2 completed all seven hundred ninety five development images and six hundred fifty four test images. The frozen test baseline has an AbsRel of about zero point one one five. We use filled depth in meters, a fixed crop and equal averaging across images, without ground truth scale alignment. The dining-room example is the development case nearest the median error.

## 5 · 01:35–01:55 · Variation across images

The average score does not describe every image. These previously selected development examples show close agreement on broad surfaces in one case, and large disagreement in another. RGB, filled ground truth, prediction and error appear under fixed display ranges. This variation motivates the next diagnostic step.

## 6 · 01:55–02:20 · Error diagnosis

Using only existing development predictions, we found higher relative error in near and far distance groups. Around ground truth depth jumps, conditional AbsRel is about zero point one four six, compared with zero point one one three elsewhere. Yet that band contributes only twenty percent of existing total AbsRel. Local edge refinement therefore needs a global error check.

## 7 · 02:20–02:40 · Remaining metric errors

The bathroom example has the largest boundary error gap. The entrance example shows disagreement over a large background region. These cases illustrate local and broader failures together. Filled ground truth and visible structure also differ in places, so the physical causes remain uncertain.

## 8 · 02:40–03:25 · Temporal stability

We now move to the second question: stability across time. Both methods consume the same seventy real frames. The movie plays normally and then repeats at quarter speed. In our human review, framewise Depth Anything V2 flickers more near overlapping objects, while Video Depth Anything changes more smoothly in this clip. Distant tree detail remains unclear. These are relative depth outputs with fixed whole-clip mappings. One clip without depth ground truth supports qualitative observations, rather than a general accuracy ranking.

## 9 · 03:25–04:00 · Current limitations

Our current limitations fall into four areas. Local depth errors remain near discontinuities. Most existing AbsRel still lies outside the boundary band, so fixing boundaries may have limited overall effect. Video evidence is restricted to one short clip without depth ground truth. Finally, we have not implemented an improvement, an ablation or the application. We can report verified baselines and diagnosed problems, but no measured improvement gains yet.

## 10 · 04:00–04:40 · Future optimization

Our priority candidate is RGB-guided local edge refinement. On development data, we will compare the unchanged baseline, ordinary smoothing and guided refinement. Removing RGB guidance provides the mechanism control. We will check both boundary and global errors, together with runtime and failure cases. After freezing the method, we plan a full test evaluation and a background blur demonstration with fixed settings. Later, the provided BMX and tennis clips can extend qualitative video stress tests. These are proposed next steps, with benefits still to be measured.
