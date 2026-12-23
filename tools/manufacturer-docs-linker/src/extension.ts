import * as vscode from 'vscode';
import * as path from 'path';
import * as fs from 'fs';
import { parse as parseYaml } from 'yaml';

interface Section {
  pdf_page: number;
  doc_page?: number;
  topic: string;
}

interface FileEntry {
  type: string;
  filename: string;
  sections?: Section[];
}

interface Part {
  reference: string;
  description: string;
  manufacturer_url?: string;
  supplier_url?: string;
  properties?: Record<string, string>;
  files: FileEntry[];
}

interface Manufacturer {
  name: string;
  parts: Part[];
}

interface ManufacturerData {
  manufacturers: Manufacturer[];
}

class ManufacturerDocsLinkProvider implements vscode.DocumentLinkProvider {

  provideDocumentLinks(
    document: vscode.TextDocument,
    token: vscode.CancellationToken
  ): vscode.ProviderResult<vscode.DocumentLink[]> {
    const links: vscode.DocumentLink[] = [];
    const text = document.getText();

    // Check if this looks like a manufacturer parts YAML
    if (!text.includes('manufacturers:') || !text.includes('filename:')) {
      return links;
    }

    const config = vscode.workspace.getConfiguration('manufacturerDocsLinker');
    const basePath = config.get<string>('basePath', '');

    if (!basePath) {
      return links;
    }

    try {
      const data = parseYaml(text) as ManufacturerData;
      if (!data.manufacturers) {
        return links;
      }

      // Find all filename occurrences and their associated data
      for (const manufacturer of data.manufacturers) {
        const manufacturerFolder = this.sanitizeFolderName(manufacturer.name);

        for (const part of manufacturer.parts) {
          for (const file of part.files) {
            // Find filename in document and create link
            const filenameLinks = this.findFilenameLinks(
              document,
              file.filename,
              basePath,
              manufacturerFolder
            );
            links.push(...filenameLinks);

            // Find topic links with their pdf_page
            if (file.sections) {
              for (const section of file.sections) {
                const topicLinks = this.findTopicLinks(
                  document,
                  section,
                  file.filename,
                  basePath,
                  manufacturerFolder
                );
                links.push(...topicLinks);
              }
            }
          }
        }
      }
    } catch (e) {
      // YAML parsing failed, return empty links
      console.error('Failed to parse YAML:', e);
    }

    return links;
  }

  private sanitizeFolderName(name: string): string {
    // Convert manufacturer name to folder name
    // e.g., "Delta Electronics" -> "delta_electronics"
    return name.toLowerCase().replace(/\s+/g, '_');
  }

  private findFilenameLinks(
    document: vscode.TextDocument,
    filename: string,
    basePath: string,
    manufacturerFolder: string
  ): vscode.DocumentLink[] {
    const links: vscode.DocumentLink[] = [];
    const text = document.getText();

    // Find all occurrences of this filename
    const regex = new RegExp(`filename:\\s*${this.escapeRegex(filename)}`, 'g');
    let match;

    while ((match = regex.exec(text)) !== null) {
      const startPos = match.index + match[0].indexOf(filename);
      const endPos = startPos + filename.length;

      const startPosition = document.positionAt(startPos);
      const endPosition = document.positionAt(endPos);
      const range = new vscode.Range(startPosition, endPosition);

      const pdfPath = path.join(basePath, manufacturerFolder, filename);
      const uri = vscode.Uri.parse(`command:manufacturerDocsLinker.openPdf?${encodeURIComponent(JSON.stringify({ path: pdfPath, page: 1 }))}`);

      const link = new vscode.DocumentLink(range, uri);
      link.tooltip = `Open ${filename}`;
      links.push(link);
    }

    return links;
  }

  private findTopicLinks(
    document: vscode.TextDocument,
    section: Section,
    filename: string,
    basePath: string,
    manufacturerFolder: string
  ): vscode.DocumentLink[] {
    const links: vscode.DocumentLink[] = [];
    const text = document.getText();

    // Find the topic string in context of its pdf_page
    // We look for the pattern: topic: "..." or topic: ...
    const topicValue = section.topic;
    const pdfPage = section.pdf_page;

    // Search for topic occurrences
    const regex = new RegExp(`topic:\\s*${this.escapeRegex(topicValue)}`, 'g');
    let match;

    while ((match = regex.exec(text)) !== null) {
      const startPos = match.index + match[0].indexOf(topicValue);
      const endPos = startPos + topicValue.length;

      const startPosition = document.positionAt(startPos);
      const endPosition = document.positionAt(endPos);
      const range = new vscode.Range(startPosition, endPosition);

      const pdfPath = path.join(basePath, manufacturerFolder, filename);
      const uri = vscode.Uri.parse(`command:manufacturerDocsLinker.openPdf?${encodeURIComponent(JSON.stringify({ path: pdfPath, page: pdfPage }))}`);

      const link = new vscode.DocumentLink(range, uri);
      link.tooltip = `Open ${filename} at page ${pdfPage}`;
      links.push(link);
    }

    return links;
  }

  private escapeRegex(string: string): string {
    return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  }
}

export function activate(context: vscode.ExtensionContext) {
  console.log('Manufacturer Docs Linker is now active');

  // Register the document link provider
  const linkProvider = vscode.languages.registerDocumentLinkProvider(
    { language: 'yaml', scheme: 'file' },
    new ManufacturerDocsLinkProvider()
  );

  // Register command to open PDF
  const openPdfCommand = vscode.commands.registerCommand(
    'manufacturerDocsLinker.openPdf',
    async (args: { path: string; page: number }) => {
      const config = vscode.workspace.getConfiguration('manufacturerDocsLinker');
      const browser = config.get<string>('browser', 'chrome');

      if (!fs.existsSync(args.path)) {
        vscode.window.showErrorMessage(`PDF not found: ${args.path}`);
        return;
      }

      // Convert to file:// URL with page anchor
      const fileUrl = `file:///${args.path.replace(/\\/g, '/')}#page=${args.page}`;

      const { spawn } = require('child_process');
      let proc;

      switch (process.platform) {
        case 'win32':
          switch (browser) {
            case 'chrome':
              proc = spawn('cmd', ['/c', 'start', '', 'chrome', fileUrl], { shell: false });
              break;
            case 'firefox':
              proc = spawn('cmd', ['/c', 'start', '', 'firefox', fileUrl], { shell: false });
              break;
            case 'edge':
              proc = spawn('cmd', ['/c', 'start', '', 'msedge', fileUrl], { shell: false });
              break;
            default:
              proc = spawn('cmd', ['/c', 'start', '', fileUrl], { shell: false });
          }
          break;
        case 'darwin':
          if (browser === 'Google Chrome' || browser === 'chrome') {
            // Use Chrome binary directly for proper #page= support
            proc = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [fileUrl]);
          } else if (browser === 'default') {
            proc = spawn('open', [fileUrl]);
          } else {
            proc = spawn('open', ['-a', browser, fileUrl]);
          }
          break;
        default: // linux
          proc = browser === 'default'
            ? spawn('xdg-open', [fileUrl])
            : spawn(browser, [fileUrl]);
      }

      proc.on('error', (error: Error) => {
        vscode.window.showErrorMessage(`Failed to open PDF: ${error.message}`);
      });
    }
  );

  context.subscriptions.push(linkProvider, openPdfCommand);
}

export function deactivate() {}
