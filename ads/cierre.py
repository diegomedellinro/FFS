"""Pega el cierre aprobado del logo (blender/cierre_ff) al final de un reel ya musicalizado.
python3 cierre.py out/con_musica/reel.mp4 salida.mp4"""
import os, subprocess, sys
CIERRE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blender/cierre_ff/out/final.mp4")
CRUCE = .3


def dur(f, s):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", s, "-show_entries", "stream=duration", "-of", "csv=p=0", f]))


def pegar(reel, salida):
    assert os.path.abspath(reel) != os.path.abspath(salida), "la salida debe ser otro archivo"
    d = dur(reel, "v:0"); ini = d - CRUCE
    v = "fps=30,scale=1080:1920,setsar=1,format=yuv420p,settb=1/30,setpts=PTS-STARTPTS"
    a = "aresample=44100,aformat=channel_layouts=stereo"
    fc = (f"[0:v]{v}[a];[1:v]{v}[b];[a][b]xfade=transition=fade:duration={CRUCE}:offset={ini:.4f}[v];"
          f"[0:a]{a},apad,atrim=0:{d:.4f},afade=t=out:st={ini:.4f}:d={CRUCE}[x];[1:a]{a},adelay={int(ini * 1000)}:all=1[y];"
          f"[x][y]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=.9:level=0,atrim=0:{ini + 3:.4f}[s]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", reel, "-i", CIERRE, "-filter_complex", fc, "-map", "[v]", "-map", "[s]",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-colorspace", "bt709",
                    "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida], check=True)


if __name__ == "__main__":
    pegar(*sys.argv[1:3])
