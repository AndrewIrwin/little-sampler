# The Little Sampler

An introduction to statistics and probability for first-year university students, written as a conversation of small questions and answers in the manner of *The Little LISPer*. No calculus is required.

The book is at <https://andrewirwin.github.io/little-sampler/>.

It has 21 chapters. Each begins with what you need to know and ends with what you have learned and a set of exercises. Answers start hidden, and a small button shows each one. Buttons at the top of each chapter hide or show all the answers, the optional calculus questions (∫), and the optional computing examples in R.

The text was drafted with Claude, an AI model made by Anthropic.

## Building the book

You need [Quarto](https://quarto.org), and R with the packages `knitr`, `rmarkdown`, and `tidyverse`. The examples use base R and the tidyverse.

```
quarto preview             # read it while you edit
quarto render              # build it in docs/
quarto publish gh-pages    # put it on the web
```

R results are kept in `_freeze/`, so a chapter's code runs again only when that chapter changes.

## Editing

There is one `.qmd` file for each chapter. A question and its answer look like this, with a horizontal rule between them:

```
::: frame
What is the mean of (2 4 9)?

---

5, because $2 + 4 + 9 = 15$ and $15/3 = 5$.
:::
```

Use `::: {.frame .calculus}` or `::: {.frame .computing}` for the optional questions. The numbers are added by `theme/frames.lua`, so questions can be added, moved, or removed freely. An exercise is written `::: exercise`, or `::: {.exercise .computing}` and so on. Give a question a name, as in `::: {.frame #binomial}`, to link to it from another page; `distributions.qmd` uses these names. A boxed law is written `::: {.law title="The Law of the Spoon"}`, and is also listed in `laws.qmd`.

`theme/sampler.scss` holds the colours and layout, and `theme/buttons.html` the buttons. [KaTeX](https://katex.org) is included in `katex/` under its own MIT license.

## License

© 2026 Andrew Irwin. The book is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License](https://creativecommons.org/licenses/by-nc/4.0/) (CC BY-NC 4.0): you may share and adapt it for noncommercial purposes if you give credit. The full text is in `LICENSE`. KaTeX, in `katex/`, keeps its own MIT license.
