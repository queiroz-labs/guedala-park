# MEDIDAS: nao se aplica - so montagem de video, audio e imagem ja prontos
"""Monta o MP4 publicado: thumbnail de abertura, walkthrough e trilha sincronizada as viradas de comodo.

Uso: python montar_video.py <walkthrough.mp4> <musica.mp3> <thumb_1920x1080.jpg> <capa_1280x720.jpg> <saida.mp4> [ffmpeg]
     [quadros_walkthrough inicio_faixa_s]   (padrao: parte 1, 2009 quadros e 0,9 s)
Parte 2 (portas e gavetas, walkthrough_moveis.py): 4897 quadros e 23,3 s; nesse ponto da faixa 8 das 12 aberturas
caem a menos de 1 s de uma virada da musica (picos de novidade MFCC+croma, librosa).
A musica nao fica no repositorio (faixa comercial; Elias, 06/12/2026: "Tycho - Awake").
Sincronia: a faixa entra a 0,9 s do inicio no primeiro quadro do walkthrough; as mudancas de secao (11,1, 32,9,
44,0, 58,4, 69,4 e 80,3 s da faixa) caem em cozinha->lavanderia, sala, corredor, escritorio, saida do escritorio e
canto da cama. O thumbnail fica 1 s e se dissolve em 0,5 s na entrada; o audio e atrasado para manter a sincronia.
A capa vai como attached_pic (previa em players e gerenciadores de arquivo).
"""
import subprocess, sys

WALK, MUSICA, THUMB, CAPA, SAIDA = sys.argv[1:6]
FFMPEG = sys.argv[6] if len(sys.argv) > 6 else "ffmpeg"
DUR_WALK = (int(sys.argv[7]) if len(sys.argv) > 7 else 2009) / 24  # quadros do walkthrough.py a 24 fps
ABRE, FUNDE = 1.0, 0.5        # thumbnail parado, depois dissolve
INICIO_FAIXA = float(sys.argv[8]) if len(sys.argv) > 8 else 0.9  # segundo da faixa no primeiro quadro do walkthrough
TOTAL = ABRE + DUR_WALK       # o dissolve sobrepoe 0,5 s do thumbnail ao walkthrough
ATRASO_MS = max(0, int(round((ABRE - INICIO_FAIXA) * 1000)))
CORTE = max(0.0, INICIO_FAIXA - ABRE)  # faixa entrando no meio: corta o comeco em vez de atrasar
SOBE = 0.7 if CORTE == 0 else 1.5    # no meio da faixa o som ja esta cheio: sobe mais devagar

filtro = (
    "[0:v]format=yuv420p,setsar=1,settb=1/12288[a];[1:v]format=yuv420p,setsar=1,settb=1/12288[b];"
    f"[a][b]xfade=transition=fade:duration={FUNDE}:offset={ABRE}[v];"
    f"[2:a]atrim=start={CORTE:.3f}:duration={TOTAL:.2f},asetpts=PTS-STARTPTS,adelay={ATRASO_MS}:all=1,"
    f"afade=t=in:st=0:d={SOBE},afade=t=out:st={TOTAL - 4.0:.2f}:d=4.0[au]"
)
subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
                "-loop", "1", "-framerate", "24", "-t", str(ABRE + FUNDE), "-i", THUMB,
                "-i", WALK, "-i", MUSICA, "-i", CAPA,
                "-filter_complex", filtro, "-map", "[v]", "-map", "[au]", "-map", "3:v",
                "-c:v:0", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:v:1", "mjpeg", "-disposition:v:1", "attached_pic",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", SAIDA], check=True)
print("VIDEO", SAIDA, f"{TOTAL:.2f} s")
