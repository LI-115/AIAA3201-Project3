# Midterm video narration draft

Draft English narration for the 4:40 content plan. English is a suggested production language, not a stated course requirement. Rehearse and time the actual recording. Word counts do not include headings or production notes.

## 1 · 00:00–00:20 · Project goal

A depth map can look plausible while still giving inaccurate distances or flickering between frames. Our project examines metric depth accuracy and temporal consistency. At this checkpoint, we have implemented the baselines, verified their outputs, and completed development set error diagnosis.

## 2 · 00:20–00:50 · Current approach

Our approach has three experimental branches. StereoSGBM provides a classical stereo baseline on Middlebury. UniDepthV2 predicts metric depth from individual NYU images. For video, we compare framewise Depth Anything V2 with Video Depth Anything on exactly the same frames. We use official pretrained weights and implement the data preparation, evaluation, visualization, and diagnostic workflow.

## 3 · 00:50–01:20 · Stereo baseline

We completed all fifteen Middlebury scenes. This example shows the input, ground truth disparity, predicted disparity, and invalid regions. The average disparity error is about one point nine seven pixels, with seventy six percent valid coverage. Showing coverage alongside error matters because some regions have no valid prediction. We also convert disparity to depth using the supplied calibration.

## 4 · 01:20–02:00 · Monocular metric depth

For UniDepthV2, we completed seven hundred ninety five development images and six hundred fifty four test images. The frozen test baseline has an absolute relative error of about zero point one one five. The table also reports RMSE and threshold accuracy. This example comes from the development set. We evaluate filled depths in meters under a fixed crop, average metrics equally across images, and preserve the original floating point predictions for independent checking.

## 5 · 02:00–02:55 · Video comparison

Here, RGB, Depth Anything V2, and Video Depth Anything appear side by side. Both models consume the same seventy real frames. Each method keeps one fixed color mapping across the clip. First, we show normal playback, followed by slower playback of the same frames. In our human review, Depth Anything V2 flickers more, particularly where objects overlap. Video Depth Anything changes more smoothly in this example, although distant tree detail remains unclear. This is a qualitative observation on one clip. The displayed values are relative depth, and we have no video ground truth for a numerical accuracy comparison.

## 6 · 02:55–03:40 · Development diagnosis

We diagnosed the existing development predictions without new model inference. Relative error is higher in the near and far depth groups than in the middle group, although these groups contain different sets of images. Around fixed ground truth depth discontinuities, average relative error is about zero point one four six, compared with zero point one one three elsewhere. However, this boundary band contributes only about twenty percent of the existing total error. Most error remains outside the band, so boundary refinement alone may have limited impact.

## 7 · 03:40–04:10 · Cases and limitations

These examples show why aggregate scores need visual inspection. In the bathroom example, some errors concentrate near depth transitions. In the bright entrance example, disagreement extends across large background regions. Filled ground truth and visible scene structure also differ in parts of the image, so the physical cause remains uncertain. We selected these cases using fixed development set rules.

## 8 · 04:10–04:40 · Next stage

Our next stage will test one refinement hypothesis on development data. Edge aware refinement is a candidate, with the unchanged baseline and ordinary smoothing as controls. We will check boundary gains and errors elsewhere. After freezing the method, we plan a final test evaluation and background blur demonstration. Today, baseline implementation and diagnosis are complete.

## Production notes

- Keep about 10–15 seconds of the video comparison available for quiet observation or short pauses. Speech can continue over part of the slow playback.
- Numeric phrases need rehearsal. The displayed table carries the full NYU values, so the speaker only needs to read the main AbsRel result.
- “Next stage” describes proposed future work. No improvement, smoothing, ablation or application run has occurred.
- Captions should distinguish metric NYU depth from relative video depth. Use the verified method names and units from the content plan.
