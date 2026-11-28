# Omabook Notebooks

A plugin for [Omabook](https://github.com/jellespijker/omabook): notebooks of pages on paper (lined,
squared, dotted, blank, music staves or Cornell), written with a pen, typed, with pictures and
recordings, recognised (transcripts of what was said, the text of what was written) and linked to the
knowledge graph of what you read.

Version 1.2. The plan is [#1](https://github.com/jellespijker/omabook-notebooks/issues/1); its words
are in [GLOSSARY.md](GLOSSARY.md). It needs Omabook 0.2.0 (a full plugin view, an ink surface, audio,
recognition, plugin data in the change log: Omabook's
[ADR 0002](https://github.com/jellespijker/omabook/blob/main/docs/adr/0002-plugin-data-in-the-change-log.md),
a save dialog for plugins, `omabook://` links and the AI's whereabouts). A PDF's pages as paper need
Omabook 0.6.0.

## What it does

- **Notebooks on the shelf.** A notebook is a book of the plugin's own format (`.omanotebook`), on the
  shelf, in collections and in search like any book. *Notebooks* on the shelf, or `Alt+N`, opens the view of
  notebooks and their pages; opening a notebook from the shelf opens it there too.
- **Pages on paper.** Each page has one paper: lined (narrow, college or wide), squared (5 mm), dotted
  (5 mm), blank, music staves or Cornell, at A4, A5 or Letter. Pages are added, reordered and removed.
- **A PDF's pages as paper.** *Add a PDF's pages* (`D`) puts a page in the notebook for each page of a PDF
  you pick, such as lecture slides or a form, at the PDF page's size; beside a book with a PDF, *Pages of this
  book's PDF* (`Shift+D`) does the same of that book. Write, type and put pictures on them as on any paper;
  an export has the PDF page under your ink, drawn as a picture. At most 500 pages and 64 MB a PDF; its copy goes
  to your other computers with the pages and goes with the last of them. It needs Omabook 0.6.0: an older one
  says so on such a page and keeps what you write on it. A form's own fields aren't filled in: you write over them.
- **Ink.** A page opens to write on (a click, or `Enter` and `Page Down`): a pen and a highlighter in a few
  colours and thicknesses, an eraser that takes out what it covers or whole strokes, undo and redo, and zoom.
  The pen's pressure makes the line wider, its other end erases, and a palm on the screen is ignored while
  the pen is near; a finger writes until a pen has been seen and scrolls after (or as you set it), and the
  mouse writes too. Keys: `P` pen, `H` highlighter, `E` eraser (again for whole strokes), `1` to `4` a colour,
  `[` and `]` thinner and thicker, `F` what a finger does, `Ctrl+Z` and `Ctrl+Shift+Z`, `Ctrl+=` and
  `Ctrl+-`. Each pause of the pen is one write to the change log, so a page written on two computers has
  both computers' strokes.
- **The page is the view.** An open page fills the view and fits its height. Its tools are a slim column in
  the margin, for a finger and the pen too: back to the pages, the pens, the eraser, the colours, undo and
  redo, Record, Play and what was said. `\` or the column's handle shows every tool above the page; `Escape`
  puts them away, and again (or `Backspace`) goes back to the pages.
- **Said rather than typed.** With Omabook 0.4.0, a text block chosen with the Type tool has a microphone in
  the column, and the recognised text one beside it: held while you speak, or pressed once to start and again
  to stop, by mouse, finger or pen, or `Ctrl+M` while you type in it, it writes what you say where the cursor
  is. It goes through speech to text as you chose it in Omabook, to a hosted service only for a notebook that
  lets its recordings go to one. An older Omabook has no microphone.
- **Recognised text.** A moment after the pen rests, a page's handwriting is read to text by a vision
  model on your AI server, in the background, and kept with the strokes it came from; when the ink changes it
  is read again. `R` shows it under the tools, where it is corrected by typing in it (your words are never
  written over unless you ask) and made a text block where the ink lies, beside the ink or in its place. The
  Select tool (`S`) chooses strokes with a rectangle, to be read and made a text block on their own. With no
  AI server that may read handwriting, the page says so and the ink is kept as it is.
- **Recordings.** `V` records what is said while you write, and each stroke keeps its moment in the
  recording: with the Listen tool (`A`) a tap on the ink plays from when it was written, and while a recording
  plays the ink shows as it was then. Each recording is transcribed in the background by the way Omabook's
  settings chose for speech to text (voxtype or whisper.cpp on this computer, or your own transcription
  server), and shown beside the page (`W`); with none, it says why, in Omabook's words. whisper.cpp and most
  servers give each word its moment; voxtype doesn't, so there a word found plays from the start of its
  sentence, and the transcript says so. Speech goes
  to a hosted server only for a notebook that chose it, and only when Omabook's settings allow it.
- **Shapes and a ruler.** With neat shapes on (`O`), a line, arrow, circle, ellipse, rectangle or triangle
  drawn roughly in one stroke is drawn neat once the pen lifts; writing and small loops stay as written. An
  arrow's head is drawn without lifting the pen. `U` lays a ruler on the page, and a line drawn beside either
  edge is laid straight on it. The mouse, a finger or the pen drags it and turns it by its knob (two fingers
  and the wheel turn it too); the arrows move it (Shift: further), Alt with left and right turns it (Shift:
  finer), and its × or `U` puts it away. Undo takes a neat stroke away.
- **The lasso.** `L` goes around strokes to move, recolour (`1` to `4`), copy, cut, paste or take them away;
  it is kept as erasing is, so it merges between computers too.
- **Beside the book.** `Alt+N` while reading opens the notebooks beside the page, with every page that refers
  to the book. A page made there refers to where you are reading, and `B` on a page refers to it again
  (`Shift+B` to the words you copied in the reader): a chip on the page that opens the book at that passage
  (`G`), found again by its words when the book's file changes. In a shared notebook a reference never
  shows what lies past where you have read to.
- **Export.** A notebook, or the page open, as a PDF (paper and ink as lines, typed text, pictures, place
  references as `omabook://` links that open the book there) or as Markdown (typed text, the handwriting's
  words, what was said, pictures, place references as links), saved where you choose. From the command line,
  `exportNotebook` saves under the plugin's `data/exports/`, a Markdown's pictures as files beside it.
- **Ask about a notebook.** A question, or a summary, answered by the AI chosen in Omabook's settings from
  the notebook's own words, and of its books only what you have read. Your own AI reads any notebook; a
  hosted one (Omabook says which it is) only a notebook you let it read.
- **Loose notes.** A page of no notebook, filed into one later (or taken out again).
- **Live in the change log.** Notebooks and pages are kept as operations in Omabook's change log, so they
  go to your other computers and merge there; the notebook file is a snapshot written from them.

From the command line, as the tests do:

```bash
omabook plugin run notebooks makeNotebook '["Physics", {"kind": "squared", "size": "A4"}]'
omabook plugin run notebooks notebooks
omabook plugin run notebooks paper '[{"kind": "cornell", "size": "Letter"}]'   # what a paper draws, in mm
omabook plugin run notebooks strokes '["<page id>"]'                           # a page's ink, {id: base64}
omabook plugin run notebooks recognise '["<page id>", {}]'                     # its handwriting read to text
omabook plugin run notebooks addPdfPages '["<notebook id>", {"book": 12}]'        # a book's PDF, to write on
omabook plugin run notebooks setNotebookRecognition '["<notebook id>", {"hosted": true}]'
omabook plugin run notebooks exportNotebook '["<notebook id>", {"format": "markdown"}]'
omabook plugin run notebooks askNotebook '["<notebook id>", "What did I write about tides?"]'
```

- **Private.** A notebook stays on your computers; it goes into a shared space only when you switch it on.
- **Your own servers first.** Handwriting and recordings are recognised by a server you mark as your own
  (this computer or your tailnet); a hosted service only for a notebook you choose it for.

## License

MIT; see [LICENSE](LICENSE).
