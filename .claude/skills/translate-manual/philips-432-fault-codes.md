# Philips 432 fault codes

The pages hold only headings and tables.

- Never number a heading: use `\section*{}`.
- Put each table in a `tabular` inside a `table` with `[!h]`, not in a `tabularx`. Use `{ll}` for two
  columns and `{lll}` for three:

```latex
\begin{table}[!h]
    \begin{tabular}{ll}
    O140 & Decimal point not allowed \\
    O141 & Address not allowed \\
    \end{tabular}
\end{table}
```
