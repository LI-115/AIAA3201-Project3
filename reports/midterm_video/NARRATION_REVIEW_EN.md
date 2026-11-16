# Midterm narration after review fixes

10 slides, planned 4:40. The methods section has 40 seconds. The final 75 seconds cover limitations and proposed validation. This is not a timed recording.

## 1 · 00:00–00:15 · Project goal

We are KamSeng Lei and Zixiang Zeng. Our project asks how accurately depth models estimate distances, and how stable their predictions remain across video frames. We have completed baseline implementation and development diagnosis.

## 2 · 00:15–00:55 · Approach and principles

StereoSGBM matches corresponding points in the left and right images. Disparity and camera calibration give depth. UniDepthV2 instead predicts metric depth from a single RGB image, which we compare against ground truth distances. For video, Depth Anything V2 predicts each frame independently, while Video Depth Anything processes multiple frames jointly. We compare their changes over time using identical inputs. We use official pretrained models and implement input verification, evaluation and diagnosis. These experiments address different depth outputs and evaluation questions.

## 3 · 00:55–01:20 · Stereo foundation

We completed fifteen Middlebury scenes and converted disparity to meters using calibration. The scene-equal disparity error is about one point nine seven pixels, with seventy six percent valid coverage. The invalid mask shows that a plausible shape can still contain missing predictions. We report error and coverage together to show this limitation.

## 4 · 01:20–01:50 · Metric accuracy

UniDepthV2 completed all development and test images. The frozen test AbsRel is about zero point one one five. AbsRel measures relative error, RMSE measures error in meters, and delta one measures the fraction within a ratio threshold of one point two five. Lower errors and higher delta one are better. The yellow box marks the evaluation crop. We average per-image metrics without ground truth scale alignment.

## 5 · 01:50–02:02 · Variation across images

These fixed development examples show strong agreement in one image and large errors in another. The yellow box marks the evaluation crop. This variation motivates regional diagnosis.

## 6 · 02:02–02:27 · Error diagnosis

Existing development predictions show higher relative errors in near and far distance groups. Boundary regions have higher local error, but most error lies elsewhere. The depth-jump band contains fifteen percent of valid pixels and contributes twenty percent of existing AbsRel. We therefore need to check whether edge refinement helps without damaging other regions.

## 7 · 02:27–02:40 · Remaining metric errors

The bathroom has the largest boundary error gap. The entrance shows broad background disagreement. The yellow box marks the evaluation crop. These selected cases show local and broader failures, with physical causes still uncertain.

## 8 · 02:40–03:25 · Temporal stability

We now move to stability across time. Both methods consume the same seventy real frames. The movie plays normally and then repeats at quarter speed. In our human review, framewise Depth Anything V2 flickers more near overlapping objects, while Video Depth Anything changes more smoothly in this clip. Distant tree detail remains unclear. These are relative depth outputs with fixed whole-clip mappings. One clip without depth ground truth supports qualitative observations, rather than a general accuracy ranking.

## 9 · 03:25–04:00 · Current limitations

Our current limitations fall into four areas. Local depth errors remain near discontinuities. Most existing AbsRel still lies outside the boundary band, so fixing boundaries may have limited overall effect. Video evidence is restricted to one short clip without depth ground truth. Finally, we have not implemented an improvement, an ablation or the application. We can report verified baselines and diagnosed problems, but no measured improvement gains yet.

## 10 · 04:00–04:40 · Future optimization

Our proposed target is UniDepthV2's existing depth prediction. We will use the corresponding RGB image to guide local depth post-processing. On development data, we plan to compare original predictions, ordinary smoothing and RGB-guided refinement. Removing RGB guidance provides a mechanism control. We will measure boundary, nonboundary and whole-image errors, plus added runtime. After freezing the method, we plan a full test evaluation and fixed-setting background blur demonstration. Extra BMX and tennis clips are optional later qualitative tests. All benefits remain to be measured.
