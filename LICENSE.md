# Licence

Copyright (c) 2026 Abdulrahman Mohsen Afif and Abdulrahim Mohsen Afif.

This repository holds three kinds of material. Each has its own terms.

## 1. Code: the MIT License

The program code in `method/scripts/` (files ending in `.py`, `.js`, `.sh` and `.ps1`) is under the MIT License:

> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the Software without restriction, including without limitation
> the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and
> to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of
> the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
> THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
> CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
> IN THE SOFTWARE.

## 2. Data and documents: CC BY-NC-SA 4.0

Everything else that the authors made is under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0
International licence (<https://creativecommons.org/licenses/by-nc-sa/4.0/>): the census and its tables, the coding
manual, the reading sheets and the rules, the readings, the decision files, the result tables, the notes and the
figures.

You may copy and adapt this material for any purpose that is not commercial, if you give credit and share what you
make from it under the same licence. To give credit, cite the article and this repository as `CITATION.cff` sets out.

The reason for this licence: the census carries passages of Arabic text from the OpenITI corpus, which is released
under the same licence, and that licence asks that work built on it be shared on the same terms.

## 3. Material of others

The licences above do not cover the following. Each stays under its own terms.

- **Arabic text from the OpenITI corpus.** The Arabic passages in `evidence/` and `analysis/` that come from the
  corpus are excerpts of: Open Islamicate Texts Initiative. (2019). *OpenITI: A machine-readable corpus of Islamicate
  texts* [Data set]. Zenodo. <https://doi.org/10.5281/zenodo.3082463>. Licence: CC BY-NC-SA 4.0.
  `sources/corpus-openiti/README.md` names the text versions used.
- **Map data.** The map of earlier drafts (`analysis/figures/fig1-map.*`) and the distances from Madinah in
  `analysis/figures/figure-data.json` were made from the places and routes of the al-Ṯurayyā Gazetteer Project
  (<https://github.com/althurayya/althurayya.github.io>, CC BY 4.0) and the coastlines of Natural Earth
  (<https://www.naturalearthdata.com>, public domain). The base files are not in this repository;
  `method/scripts/figure_data.py` and `method/scripts/make_figures.py` name the ones they read.
- **Passages of printed works.** Classical texts are quoted from modern printed editions; editors' gradings and
  works of modern scholarship are quoted in short passages. Each is quoted for study and criticism, with its source,
  and stays the property of its rights holder. The printed works themselves are not in this repository.
