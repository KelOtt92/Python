import sys
import os
import shutil
from yt_dlp import YoutubeDL

PASTA_DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube")


def verificar_dependencias():
    if shutil.which("ffmpeg") is None:
        print("⚠️  FFmpeg não encontrado no PATH.")
        print("   Instale com: 'winget install ffmpeg' (Windows) ou 'brew install ffmpeg' (Mac)")
        print("   Sem o FFmpeg, o merge de vídeo+áudio e a conversão para MP3 vão falhar.\n")


def escolher_formato():
    print("\nO que você quer baixar?")
    print("1 - Vídeo (melhor qualidade disponível)")
    print("2 - Vídeo em qualidade específica (ex: 720p, 1080p)")
    print("3 - Áudio (MP3)")
    escolha = input("Escolha uma opção [1]: ").strip() or "1"
    return escolha


def montar_opcoes(escolha):
    os.makedirs(PASTA_DOWNLOADS, exist_ok=True)
    base_opts = {
        "outtmpl": os.path.join(PASTA_DOWNLOADS, "%(title)s.%(ext)s"),
        "progress_hooks": [mostrar_progresso],
        "quiet": False,        # deixa os erros reais aparecerem
        "no_warnings": False,
        "ignoreerrors": False,
        "noprogress": True,    # evita conflito com nosso próprio hook de progresso
    }

    if escolha == "1":
        base_opts["format"] = (
            "bestvideo[vcodec^=avc1][ext=mp4]+bestaudio[ext=m4a]/"
            "bestvideo[ext=mp4]+bestaudio[ext=m4a]/"
            "best[ext=mp4]/best"
        )
        base_opts["merge_output_format"] = "mp4"
    elif escolha == "2":
        qualidade = input("Digite a altura desejada (ex: 720, 1080, 480): ").strip()
        base_opts["format"] = (
            f"bestvideo[vcodec^=avc1][height<={qualidade}][ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={qualidade}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={qualidade}]"
        )
        base_opts["merge_output_format"] = "mp4"
    elif escolha == "3":
        base_opts["format"] = "bestaudio/best"
        base_opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    else:
        print("Opção inválida, baixando na melhor qualidade padrão.")
        base_opts["format"] = "best"

    return base_opts


def mostrar_progresso(d):
    if d["status"] == "downloading":
        percentual = d.get("_percent_str", "").strip()
        velocidade = d.get("_speed_str", "").strip()
        eta = d.get("_eta_str", "").strip()
        print(f"\rBaixando... {percentual}  |  {velocidade}  |  ETA: {eta}   ", end="")
    elif d["status"] == "finished":
        print("\nDownload concluído! Processando arquivo final...")


def baixar_video(url, opcoes):
    try:
        with YoutubeDL(opcoes) as ydl:
            info = ydl.extract_info(url, download=True)
            titulo = info.get("title", "arquivo")
            print(f"\n✅ '{titulo}' baixado com sucesso em: {PASTA_DOWNLOADS}")
    except Exception as e:
        print(f"\n❌ Erro ao baixar o vídeo: {e}")


def main():
    print("=" * 50)
    print("   DOWNLOADER DE VÍDEOS DO YOUTUBE")
    print("=" * 50)

    verificar_dependencias()

    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input("\nCole o link do vídeo do YouTube: ").strip()

    if not url:
        print("Nenhum link informado. Encerrando.")
        return

    escolha = escolher_formato()
    opcoes = montar_opcoes(escolha)
    baixar_video(url, opcoes)


if __name__ == "__main__":
    main()