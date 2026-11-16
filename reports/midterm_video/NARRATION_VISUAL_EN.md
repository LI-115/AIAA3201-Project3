# Midterm narration for the illustrated revision

10 slides, planned4:40. English remains a suggested language. Timing requires rehearsal. Names and IDs follow the user's supplied order.

## 1 · 00:00–00:20 · Goal and team

We are KamSeng Lei and Zixiang Zeng. A depth map can look plausible while giving inaccurate distances or flickering between frames. Our project examines metric depth accuracy and temporal consistency. At this checkpoint, we have implemented the baselines and completed development set diagnosis.

## 2 · 00:20–00:50 · Approach

Our approach has three experimental branches. StereoSGBM provides a classical stereo baseline on Middlebury. UniDepthV2 predicts metric depth from NYU images. For video, we compare framewise Depth Anything V2 with Video Depth Anything on the same frames. These previews show each branch's input and output. We use official pretrained weights and implement the input checks, evaluation and diagnostic workflow.

## 3 · 00:50–01:10 · Stereo summary

We completed all fifteen Middlebury scenes. This Adirondack example shows the RGB input, ground truth disparity, prediction and invalid regions. Scene-equal disparity error is about one point nine seven pixels, with seventy six percent valid coverage. Reporting both quantities matters because some pixels have no valid prediction.

## 4 · 01:10–01:30 · Stereo visual example

The motorcycle scene shows all six baseline panels. Alongside disparity, we preserve the invalid mask, calibrated depth and absolute error. Calibration converts disparity to meters using focal length, baseline and disparity offset. The error and missing regions show why a convincing overall shape does not guarantee accurate local geometry.

## 5 · 01:30–02:00 · Metric evaluation

For UniDepthV2, we evaluated seven hundred ninety five development images and six hundred fifty four test images. The frozen test baseline has an absolute relative error of about zero point one one five. We evaluate filled depths in meters under a fixed crop and average image metrics equally. This dining-room example is the development case nearest the median error.

## 6 · 02:00–02:25 · Development gallery

These two cases show the variation behind the average. In the lowest-error development example, broad surfaces agree closely with filled ground truth. In the high-error example, large regions disagree. The panels show RGB, ground truth, prediction and relative error under fixed display ranges. Both examples come from our previously fixed case-selection rules.

## 7 · 02:25–03:15 · Video

Here, RGB, Depth Anything V2 and Video Depth Anything appear side by side. Both models consume the same seventy real frames. Each method keeps a fixed color mapping over the clip. We show normal playback followed by a clearly labelled quarter-speed replay. In our human review, Depth Anything V2 flickers more, especially where objects overlap. Video Depth Anything changes more smoothly in this clip, while distant tree detail remains unclear. This is a qualitative observation on one clip. The outputs are relative depth and we have no video depth ground truth.

## 8 · 03:15–03:55 · Diagnosis

We diagnosed the existing development predictions without new model inference. Relative error is higher in the near and far depth groups, although the groups contain different images. Around fixed ground truth depth discontinuities, conditional AbsRel is about zero point one four six, compared with zero point one one three elsewhere. However, the band contributes only about twenty percent of existing total AbsRel. Boundary refinement alone may therefore have limited impact.

## 9 · 03:55–04:20 · Limitations

The bathroom case has the largest boundary error gap. In the bright entrance case, disagreement extends across large background regions. Filled ground truth and visible scene structure differ in places, so the physical causes remain uncertain. These selected examples support diagnosis, without establishing which refinement will work.

## 10 · 04:20–04:40 · Future work

After the midterm, we plan to test one refinement hypothesis, comparing it with the baseline and ordinary smoothing. We will check regional gains and errors elsewhere, freeze the method, then evaluate it and demonstrate background blur. Today, baseline implementation and diagnosis are complete.
