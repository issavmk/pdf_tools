#!/usr/bin/env python3
"""Compresse un PDF en jouant sur le ratio poids/qualité.

Niveaux :
  light      sans perte : optimisation des objets (pikepdf), aucun dégradé
  medium     images -> JPEG ~150 dpi, qualité 65, polices en sous-ensembles
  extreme    images -> JPEG ~100 dpi, qualité 40, optionnel grayscale (-g)

Usage :
  python compress_pdf.py doc.pdf                # medium par défaut
  python compress_pdf.py doc.pdf -n extreme     # plus agressif
  python compress_pdf.py doc.pdf -n best        # essaie light+medium+extreme
                                                # et garde le plus léger
  python compress_pdf.py doc.pdf -o out.pdf     # fichier de sortie
"""
import argparse
import shutil
import sys
from pathlib import Path

def _kb(n):
    return f"{n/1e6:.2f} Mo"


def pass_pikepdf(src: Path, dst: Path):
    """Optimisation structurelle sans perte."""
    import pikepdf
    with pikepdf.open(src) as pdf:
        pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate,
                 compress_streams=True, recompress_flate=True,
                 normalize_content=True)


def pass_pymupdf(src: Path, dst: Path, dpi: int, quality: int, gray: bool):
    """Réécrit les images (JPEG) + sous-ensemble des polices."""
    import pymupdf
    with pymupdf.Document(src) as doc:
        doc.subset_fonts(verbose=False)
        doc.rewrite_images(dpi_threshold=int(dpi * 1.05), dpi_target=dpi,
                           quality=quality, set_to_gray=gray)
        doc.save(dst, garbage=4, deflate=True, deflate_images=True,
                 deflate_fonts=True, clean=True)


def run(level: str, src: Path, out: Path, gray: bool) -> Path:
    tmp = out.with_suffix(".tmp.pdf")
    if level == "light":
        pass_pikepdf(src, tmp)
    elif level == "medium":
        pass_pymupdf(src, tmp, dpi=150, quality=65, gray=False)
        pass_pikepdf(tmp, out)  # squeeze final
        tmp.unlink(missing_ok=True)
        return out
    elif level == "extreme":
        pass_pymupdf(src, tmp, dpi=100, quality=40, gray=gray)
        pass_pikepdf(tmp, out)
        tmp.unlink(missing_ok=True)
        return out
    else:  # pragma: no cover
        raise ValueError(level)
    shutil.move(tmp, out)
    return out


def main():
    ap = argparse.ArgumentParser(description="Compresse un PDF.")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("-n", "--niveau", default="medium",
                    choices=["light", "medium", "extreme", "best"])
    ap.add_argument("-o", "--out", type=Path,
                    help="fichier de sortie (défaut : <nom>_compresse.pdf)")
    ap.add_argument("-g", "--gris", action="store_true",
                    help="niveaux de gris (avec extreme ; gros gain sur docs scannés)")
    a = ap.parse_args()

    src = a.pdf.resolve()
    if not src.is_file():
        sys.exit(f"fichier introuvable : {src}")
    base = src.stat().st_size
    print(f"source : {src.name}  {_kb(base)}")

    levels = ["light", "medium", "extreme"] if a.niveau == "best" else [a.niveau]
    results = []
    for lv in levels:
        out = (a.out.resolve() if len(levels) == 1 and a.out
               else src.with_name(src.stem + "_compresse.pdf"))
        run(lv, src, out, gray=a.gris and lv == "extreme")
        size = out.stat().st_size
        results.append((lv, out, size))
        print(f"  {lv:<8} -> {_kb(size)}  (-{100*(1-size/base):.0f} %)")

    if len(levels) > 1:
        best = min(results, key=lambda r: r[2])
        for _, f, s in results:
            if f != best[1]:
                f.unlink()
        print(f"garde : {best[0]} ({_kb(best[2])}), supprime les autres.")


if __name__ == "__main__":
    main()
