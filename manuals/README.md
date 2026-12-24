# Manuals

English translations of the original manuals of the Maho MH400E, in LaTeX.

> **Note**
> The translator is not a native English speaker and not a professional machinist. Check the
> original scan when something matters.

| Folder                       | Original                                   | Translation                 |
|------------------------------|--------------------------------------------|-----------------------------|
| `operator-manual`            | Operator manual                            | Chapters 0 to 9             |
| `philips-432-service-manual` | Philips CNC 432 service manual             | Chapters 0 to 10            |
| `philips-432-fault-codes`    | Philips CNC 432 fault codes                | One file                    |
| `assemblies`                 | Main assembly structure and parts lists    | Started, not complete       |
| `indramat`                   | Indramat 3TRM2 servo amplifier             | Started, first chapter only |

The scans are in the data folder (`manuals.scans` in [`data/index.toml`](../data/index.toml)), under
the same folder names. It also has the original
electrical schematic (`electrics`) and a Dutch Philips 432 manual, which have no translation here.

The manuals still call the vertical axis Y, like the originals. In this project it is Z:
[#5](https://github.com/johanvergeer/maho-mh400e/issues/5).

## Build a manual

```sh
cd manuals/operator-manual
latexmk -pdf main.tex
```

To make a smaller file, for a forum for example:

```sh
gs -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -o main_compressed.pdf main.pdf
```

## Translate more pages

The steps and rules are in the Claude Code skill
[`translate-manual`](../.claude/skills/translate-manual/SKILL.md). To turn the pages of a scan into
images, use `pdftoppm` from [Poppler](https://poppler.freedesktop.org/). Write them outside the
repository:

```sh
mkdir -p /tmp/pages
pdftoppm -jpeg -r 300 chapter_1.pdf /tmp/pages/page
```

## Rights

The licenses of this repository do not cover this folder. The original texts, drawings and logos
belong to their manufacturers, so we cannot give permission to reuse them or the translations.

This project is not affiliated with the manufacturers. A manual will be taken down when its
manufacturer asks for that.
