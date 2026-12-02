# pdf_tools

Arrêtez d'uploader vos documents sensibles sur des serveurs inconnus.

À chaque démarche administrative, c'est toujours la même galère : ces sites de merde qui limitent l'envoi à 5 Mo, aucun outil natif sur l'OS pour compresser le fichier, et l'urgence qui pousse à cliquer sur le premier compresseur en ligne trouvé sur Google. Franchement, ça casse les couilles.

Résultat : vos factures, contrats et justificatifs finissent sur un serveur tiers sans aucune garantie, juste pour gagner quelques mégaoctets. Ce git offre enfin une alternative locale.

## Ce que contient ce dossier

Un dossier d'outils que je met à jour à chaque fois que je vais être en galère pour envoyer un PDF.

### compress_pdf.py

Compresse un PDF avec trois niveaux :

- **light** : optimisation structurelle sans perte (pikepdf) - -2 à -10 %
- **medium** : images JPEG ~150 dpi, qualité 65, polices en sous-ensembles - -40 à -60 %
- **extreme** : images JPEG ~100 dpi, qualité 40, optionnel grayscale - -80 à -95 %

#### Usage

```bash
python compress_pdf.py doc.pdf              # medium par défaut
python compress_pdf.py doc.pdf -n extreme   # plus agressif
python compress_pdf.py doc.pdf -n best      # essaie light+medium+extreme
python compress_pdf.py doc.pdf -o out.pdf   # fichier de sortie
python compress_pdf.py doc.pdf -g           # niveaux de gris (extreme)
```

#### Dépendances

- `pikepdf` : optimisation structurelle sans perte
- `pymupdf` : réécriture des images et polices

#### Installation

```bash
pip install pikepdf pymupdf
```
