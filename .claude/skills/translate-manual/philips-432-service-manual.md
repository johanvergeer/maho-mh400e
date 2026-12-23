# Philips 432 service manual

The number before a heading gives its level: one digit is a chapter, two a section, three a
subsection. A heading without a number is none of these.

Text may be reformatted, as a list for example, and set in bold when that makes it easier to read.

Use `\notes`, `\procedure` and `\example` above notes, procedures and examples. They take no
parameters.

For a list item with icons in the left margin, use `\iconitem{text}{images}`. It takes one or more
images, separated by commas:

```latex
\begin{itemize}
    \iconitem{Press the \textbf{MENU} button.}{menu.jpg}
\end{itemize}
```

Add `\vspace{.5cm}` between two of these when the text of the first is shorter than two lines.

Center other images:

```latex
\begin{center}
    \includegraphics[width=0.6\linewidth]{program_entry.jpg}
\end{center}
```
