"""Check frame order, FPS, short-clip rejection and fixed normalization without a GPU."""
from pathlib import Path
import tempfile
import contextlib
import io
import cv2
import numpy as np
from framewise_baseline import read_first_frames, colorize_fixed, make_visuals, parse_args


def main():
    assert parse_args(['--frames','1','--output','unused']).run_kind == 'smoke'
    assert parse_args(['--output','unused']).run_kind == 'course_100'
    assert parse_args(['--frames','70','--pilot','--output','unused']).run_kind == 'pilot_70'
    for invalid in [['--frames','70','--output','unused'],['--frames','100','--pilot','--output','unused']]:
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                parse_args(invalid)
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError('Ambiguous provisional/course run accepted')
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        video = root/'fixture.avi'
        writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'MJPG'), 25.0, (80,60))
        if not writer.isOpened():
            raise RuntimeError('Cannot create local video fixture')
        for value in [20,80,140,200]:
            writer.write(np.full((60,80,3),value,dtype=np.uint8))
        writer.release()
        frames,fps,original = read_first_frames(video,3,40)
        assert len(frames)==3 and original==[60,80] and abs(fps-25)<1e-6
        assert frames[0].shape==(30,40,3)
        np.testing.assert_allclose([frame.mean() for frame in frames],[20,80,140],atol=3)
        try:
            read_first_frames(video,5,40)
        except ValueError:
            pass
        else:
            raise AssertionError('Short video was silently accepted')
        first = colorize_fixed(np.array([[0,1]],dtype=np.float32),0,2)
        second = colorize_fixed(np.array([[1,2]],dtype=np.float32),0,2)
        np.testing.assert_array_equal(first[0,1],second[0,0])
        depths=np.stack([np.full((30,40),value,dtype=np.float32) for value in [0,1,2]])
        normalization=make_visuals(frames,depths,fps,root)
        assert normalization['min']==0 and normalization['max']==2
    print('PASS: explicit pilot labeling, frame order/count, original FPS, resize shape, short-clip rejection, fixed colors and encoded video validation')


if __name__=='__main__':
    main()
