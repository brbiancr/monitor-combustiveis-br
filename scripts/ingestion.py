import re
import shutil
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests

PAGINA = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "serie-historica-de-precos-de-combustiveis"
)
DESTINO = Path("../data/raw")
ANO_INICIAL, ANO_FINAL = 2016, 2026
CABECALHOS = {"User-Agent": "Mozilla/5.0 (projeto de estudo)"}


def listar_arquivos(html: str) -> dict[str, str]:
    """Devolve {nome_local: url} a partir dos links da página."""
    links = [urljoin(PAGINA, h) for h in re.findall(r'href="([^"]+)"', html)]
    arquivos: dict[str, str] = {}
    mensais: dict[str, str] = {}

    for url in links:
        nome = url.rsplit("/", 1)[-1]

        if "/shpc/dsas/ca/" in url:  # semestrais
            extensao = nome.rsplit(".", 1)[-1]
            achado = re.search(r"(\d{4})-(\d{2})", nome)
            if achado:
                ano, semestre = int(achado[1]), int(achado[2])
            elif nome == "precos-semestrais-ca.zip":  # nome fora do padrão
                ano, semestre = 2022, 1
            else:
                print(f"Aviso: link não reconhecido: {url}")
                continue
            if ANO_INICIAL <= ano <= ANO_FINAL:
                arquivos[f"ca_{ano}_s{semestre}.{extensao}"] = url

        elif f"/shpc/dsan/{ANO_FINAL}/" in url:  # mensais do último ano
            mes = re.match(r"(\d{2})-", nome)
            for grupo in ("gasolina-etanol", "diesel-gnv"):
                if mes and grupo in nome:
                    mensais[f"{grupo}_{ANO_FINAL}_{mes[1]}.csv"] = url

    # Usa os mensais só nos meses ainda sem arquivo semestral (evita duplicar)
    for nome, url in mensais.items():
        semestre = 1 if int(nome[-6:-4]) <= 6 else 2
        if not any(a.startswith(f"ca_{ANO_FINAL}_s{semestre}.") for a in arquivos):
            arquivos[nome] = url

    return dict(sorted(arquivos.items()))


def baixar(url: str, destino: Path, tentativas: int = 3) -> None:
    """Salva o arquivo sem alterar o conteúdo."""
    parcial = destino.with_name(destino.name + ".part")
    for tentativa in range(1, tentativas + 1):
        try:
            with requests.get(url, headers=CABECALHOS, stream=True, timeout=120) as r:
                r.raise_for_status()
                if "text/html" in r.headers.get("Content-Type", ""):
                    raise ValueError("o servidor devolveu uma página, não o arquivo")
                with parcial.open("wb") as f:
                    for bloco in r.iter_content(chunk_size=1024 * 1024):
                        f.write(bloco)
            if destino.suffix == ".zip" and not zipfile.is_zipfile(parcial):
                raise ValueError("ZIP corrompido")
            parcial.replace(destino)
            return
        except (requests.RequestException, ValueError):
            parcial.unlink(missing_ok=True)
            if tentativa == tentativas:
                raise
            time.sleep(5 * tentativa)


def descompactar(arquivo_zip: Path) -> list[str]:
    """Extrai o ZIP, renomeia se houver 1 arquivo interno e remove o .zip."""
    pasta_destino = arquivo_zip.parent
    extraidos = []

    with zipfile.ZipFile(arquivo_zip, "r") as zf:
        # Filtra apenas arquivos (ignora eventuais pastas vazias dentro do zip)
        membros = [m for m in zf.infolist() if not m.is_dir()]

        for membro in membros:
            extensao = Path(membro.filename).suffix or ".csv"
            # Se o zip só tem 1 arquivo, usa o nome padronizado (ex: ca_2022_s1.csv)
            if len(membros) == 1:
                nome_final = f"{arquivo_zip.stem}{extensao}"
            else:
                nome_final = f"{arquivo_zip.stem}_{Path(membro.filename).name}"

            caminho_final = pasta_destino / nome_final
            with zf.open(membro) as origem, caminho_final.open("wb") as destino:
                shutil.copyfileobj(origem, destino)
            extraidos.append(nome_final)

    arquivo_zip.unlink()  # Apaga o .zip após extrair com sucesso
    return extraidos


def main() -> int:
    DESTINO.mkdir(parents=True, exist_ok=True)
    resposta = requests.get(PAGINA, headers=CABECALHOS, timeout=60)
    resposta.raise_for_status()

    arquivos = listar_arquivos(resposta.text)
    if not arquivos:
        print("Nenhum link encontrado. A página pode ter mudado.")
        return 1

    falhas = []
    for nome, url in arquivos.items():
        destino = DESTINO / nome

        # Verifica se o arquivo direto já existe OU se a versão extraída já existe
        ja_extraido = destino.suffix == ".zip" and any(
            DESTINO.glob(f"{destino.stem}*.csv")
        )
        if destino.exists() or ja_extraido:
            print(f"já existe  {nome}")
            continue

        try:
            baixar(url, destino)
            if destino.suffix == ".zip":
                nomes_extraidos = descompactar(destino)
                print(f"extraído   {nome} -> {', '.join(nomes_extraidos)}")
            else:
                print(f"baixado    {nome}")
        except (requests.RequestException, ValueError, zipfile.BadZipFile) as erro:
            falhas.append(nome)
            print(f"FALHOU     {nome}: {erro}")

    print(f"\n{len(arquivos) - len(falhas)} de {len(arquivos)} arquivos disponíveis.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())

    