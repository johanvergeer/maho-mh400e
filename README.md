# Maho MH400E retrofit

Everything that belongs to the retrofit of a Maho MH400E milling machine: electrical design,
control cabinet, mechanical parts, calculations and translated manuals.

> **Warning**
> This is a hobby project. No qualified professional has reviewed or approved the design.
> Mains voltage and moving axes can kill. Do not build or energize anything based on this
> repository without your own verification.

## Where things live

- **This repository** holds the sources: text, code and data that people edit.
- **The data folder** `maho-mh400e-data` is outside git. It holds original documents, exports,
  CAD files and photos.
- **Related repositories** are listed in [`repos.toml`](repos.toml). Clone them next to this one.

## Setup

Needs [uv](https://docs.astral.sh/uv/) and [prek](https://prek.j178.dev/).

```sh
uv sync --all-packages
prek install
```

Run the tests with `uv run pytest`. `repo-guard` holds the checks that `prek` runs on each commit.

Draw the cabinet layout and its wiring overview again after a change in one of their lists:

```shell
cd electrical/cabinet
uv run cabinet-layout draw dimensions.toml layout.svg
uv run cabinet-layout wiring dimensions.toml connections.toml wiring.svg
```

The review comments on the schematic are kept with
[`schematic-review`](apps/schematic-review/README.md).

## Code layout

A monorepo with one uv workspace: `apps/` holds what you run, `libs/` what apps share. The root
`pyproject.toml` owns all dependency versions, so members list only package names.

Kotlin code is built by Gradle, also from the root: `./gradlew check` runs its tests. Its versions are
in `gradle/libs.versions.toml`.

## License

| What                                                              | License                                      |
|-------------------------------------------------------------------|----------------------------------------------|
| Code: `apps/`, `libs/`, `tools/`, `buildSrc/` and the build files | [MIT](LICENSE)                               |
| Everything else: documentation, electrical data and calculations  | [CC BY 4.0](LICENSE-CC-BY-4.0)               |
| `manuals/`                                                        | None, see [Rights](manuals/README.md#rights) |

The Gradle wrapper (`gradlew`, `gradlew.bat` and `gradle/wrapper/`) is not ours. It keeps its own
Apache 2.0 license.
