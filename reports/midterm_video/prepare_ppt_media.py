"""Create a clearly labelled presentation replay from verified existing outputs."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--ffmpeg',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
source=a.repo/'outputs/course_video_comparison_20261112/rgb_dav2_vda.mp4'
expected=json.loads((a.repo/'results/video-comparison70/summary.json').read_text())['video_sha256']
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
assert not a.output.exists();a.output.mkdir(parents=True)
movie=a.output/'depth_comparison_normal_then_quarter.mp4'
filters="[0:v]split=2[n][s];[n]setpts=PTS-STARTPTS,pad=iw:ih+32:0:0:black,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='Normal playback 1.00x':x=18:y=h-26:fontcolor=white:fontsize=20[n1];[s]setpts=4*(PTS-STARTPTS),pad=iw:ih+32:0:0:black,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='Replay of the same 70 source frames  0.25x':x=18:y=h-26:fontcolor=white:fontsize=20[s1];[n1][s1]concat=n=2:v=1:a=0,fps=24[v]"
subprocess.run([a.ffmpeg,'-v','error','-i',str(source),'-filter_complex',filters,'-map','[v]','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True)
subprocess.run([a.ffmpeg,'-v','error','-i',str(movie),'-frames:v','1',str(a.output/'video_poster.png')],check=True)
metadata={'source_video_sha256':expected,'created_video_sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'presentation-only playback: original then explicit quarter-speed replay; no interpolation, new model prediction or added real source frames','unique_source_frames':70,'playback_repetitions':2,'slow_playback_speed':0.25,'fps':24,'source_experiment_unchanged':True}
(a.output/'media_provenance.json').write_text(json.dumps(metadata,indent=2)+'\n')
print('PRESENTATION_MEDIA_READY',movie.name)
