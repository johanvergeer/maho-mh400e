# Manufacturer Docs Linker

VS Code extension that makes filenames and topics clickable in manufacturer parts YAML files,
opening PDFs directly at specific pages in your browser.

## Features

- Click on `filename` values to open the PDF
- Click on `topic` values to open the PDF at the specific page
- Supports Chrome, Firefox, Edge, or system default browser
- Automatically maps manufacturer names to folder structure

## Installation

1. Install dependencies:

```bash
cd manufacturer-docs-linker
npm install
```

1. Install vsce (VS Code Extension Manager):

```bash
npm install -g @vscode/vsce
```

1. Package the extension:

```bash
vsce package
```

This creates a `.vsix` file.

1. Install in VS Code:
   - Open VS Code
   - Ctrl+Shift+P (or Cmd+Shift+P on Mac) → "Extensions: Install from VSIX..."
   - Select the generated `.vsix` file

## Configuration

Open VS Code settings (Ctrl+, or Cmd+,) and configure:

- **manufacturerDocsLinker.basePath**: Base path where your manufacturer documentation folders are
  stored

  Example: `/path/to/maho-mh400e-data/suppliers`

  Your folder structure should look like:

```text
  suppliers/
  ├── delta_electronics/
  │   ├── Manual_MS300.pdf
  │   └── MS300_Brochure.pdf
  ├── beckhoff/
  │   └── EL_Series_Manual.pdf
  └── phoenix_contact/
      └── Terminal_Catalog.pdf
```

- **manufacturerDocsLinker.browser**: Browser to use
  - Windows: `chrome`, `firefox`, `edge`, or `default`
  - macOS: `Google Chrome`, `Firefox`, or `default`
  - Linux: `chrome`, `firefox`, or `default`

## Usage

1. Create a YAML file with your manufacturer parts documentation (see schema)
2. Configure the `basePath` setting to point to your documentation folder
3. In your YAML file, Ctrl+Click (or Cmd+Click on Mac) on:
   - Any `filename` value to open that PDF
   - Any `topic` value to open the PDF at the specified `pdf_page`

## Folder Naming Convention

The extension converts manufacturer names to folder names by:

- Converting to lowercase
- Replacing spaces with underscores

Examples:

- "Delta Electronics" → `delta_electronics/`
- "Phoenix Contact" → `phoenix_contact/`
- "Beckhoff" → `beckhoff/`

## Example YAML

```yaml
# yaml-language-server: $schema=./manufacturer-parts-schema.json
manufacturers:
  - name: Delta Electronics
    parts:
      - reference: VFD9A0MS43AFSAA
        description: Frequentieregelaar MS300, 3,7 kW
        files:
          - type: manual
            filename: Manual_MS300.pdf  # <- Click to open PDF
            sections:
              - pdf_page: 23
                topic: Frame dimensions  # <- Click to open at page 23
              - pdf_page: 49
                topic: Main circuit terminal specifications  # <- Click to open at page 49
```

## Troubleshooting

- **Links not appearing**: Make sure you've set the `basePath` in settings and have a YAML file open
- **PDF not opening**: Check that the file exists at the expected path
- **Wrong page on macOS**: Use `Google Chrome` as browser setting (not `chrome`). Chrome must be
  installed in `/Applications/`
- **Extension not loading**: Check Developer Tools (Help → Toggle Developer Tools) for errors. Make
  sure `node_modules/` is NOT in `.vscodeignore`

## Development

To modify the extension:

1. Make changes to `src/extension.ts`
1. Run `npm run compile`
1. Repackage with `vsce package --allow-missing-repository`
1. Reinstall the `.vsix` in VS Code
