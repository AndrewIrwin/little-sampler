# Exercises with solutions

`little-sampler-solutions.pdf` repeats every exercise in the book and gives a solution.

The exercises and their solutions are written in `source/`, one file for each chapter (`19a.txt` is the appendix to chapter 19). Edit them there, and not in the chapters. Then, from this folder, run

```sh
python3 build.py source .. solutions.qmd
quarto render solutions.qmd
mv solutions.pdf little-sampler-solutions.pdf
```

The first command computes the numbers in R, rewrites the "Exercises" section at the end of each chapter, and makes `solutions.qmd`. The second makes the PDF.
