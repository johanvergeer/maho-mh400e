# Indramat

- Use `\chapter{}` for `1.`, `\section{}` for `1.1` and `\subsection{}` for `1.1.1`.
- Keep two columns where the original has them, with `multicols`.
- Some bold lines look like headings but have no number, such as "Netzteil". Use
  `\manualheader{Power Supply}` for these. They stay out of the table of contents.
- Give every figure a border and a caption: `\manualfigure{file}{caption}{label}`. Two figures that
  belong together may go side by side with `subfigure`.
- Turn a reference such as "vgl. Abb. 1a" into `(see Figure~\ref{fig:label})`.
