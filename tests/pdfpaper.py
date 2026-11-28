"""A PDF's pages as paper (#10): added to a notebook from a file or a library book, written on,
kept in its file, exported with the page under the ink, and the PDF gone with its last page.

Omabook reads and draws PDFs for plugins from 0.6.0 (jellespijker/omabook#304). On one before it,
this says so, checks that the plugin says so too, and then runs the same steps with a stand-in for
`omabook.pdf` put into the scratch copy of the plugin (FAKE): what Omabook itself does with a PDF
is then not tested. tests/run.py calls check().
"""

import os
import shutil
import subprocess
import zlib

import strokes

# `omabook.pdf` as far as the plugin uses it: the pages' sizes read from the test's own PDFs, and
# every page drawn as one picture.
FAKE = """
var FakePdf = {
    info: function (file) {
        return Promise.resolve().then(function () {
            const words = omabook.files.read(file);
            if (!words || words.indexOf("%PDF") !== 0)
                throw new Error("This isn't a PDF.");
            const pages = [];
            const boxes = /MediaBox \\[0 0 ([0-9.]+) ([0-9.]+)\\]/g;
            for (let found = boxes.exec(words); found; found = boxes.exec(words))
                pages.push({width: Number(found[1]), height: Number(found[2])});
            return {pages: pages};
        });
    },
    render: function (file) {
        return Promise.resolve().then(function () {
            if (!omabook.files.exists(file))
                throw new Error("There is no file " + file);
            return omabook.files.readBytes("data/fake-page.png");
        });
    },
    copyBook: function (book, path) {
        if (!omabook.library.get(book).files.pdf)
            throw new Error("Book " + book + " has no PDF.");
        omabook.files.write(path, omabook.files.read("data/fake-book.pdf"));
    }
};
PdfPaper.use(FakePdf);
"""

A5 = (420, 595)
SLIDE = (720, 405)


def pdf(*sizes):
    """A PDF of a page of each size (in points), each red all over."""
    objects = ["<</Type /Catalog /Pages 2 0 R>>", ""]
    kids = []
    for width, height in sizes:
        content = f"1 0 0 rg 0 0 {width} {height} re f"
        objects.append(f"<</Length {len(content)}>>\nstream\n{content}\nendstream")
        stream = len(objects)
        objects.append(f"<</Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /Contents {stream} 0 R>>")
        kids.append(f"{len(objects)} 0 R")
    objects[1] = f"<</Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)}>>"
    out, offsets = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n"
    table = "".join(f"{at:010d} 00000 n \n" for at in offsets)
    start = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n{table}"
    return out + f"trailer\n<</Size {len(objects) + 1} /Root 1 0 R>>\nstartxref\n{start}\n%%EOF\n"


def write(path, words):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii") as file:
        file.write(words)


def pages_of(bench, notebook):
    return [one for one in bench.ok("notebooks")["notebooks"] if one["id"] == notebook][0]["pages"]


def pdfs(bench):
    folder = os.path.join(bench.plugin, "data", "pdfs")
    return sorted(os.listdir(folder)) if os.path.isdir(folder) else []


def stand_in(bench):
    """Puts the stand-in into the scratch plugin; answers main.js as it was."""
    main = os.path.join(bench.plugin, "main.js")
    with open(main, encoding="utf-8") as file:
        was = file.read()
    write(os.path.join(bench.plugin, "lib", "fakepdf.js"), FAKE)
    with open(main, "a", encoding="utf-8") as file:
        file.write('omabook.include("lib/fakepdf.js");\n')
    os.makedirs(os.path.join(bench.plugin, "data"), exist_ok=True)
    with open(os.path.join(bench.plugin, "data", "fake-page.png"), "wb") as file:
        file.write(red_page())
    write(os.path.join(bench.plugin, "data", "fake-book.pdf"), pdf(A5, A5))
    return was


def red_page():
    """An opaque red page as Omabook draws one: a PNG with an alpha channel."""

    def chunk(kind, data):
        return len(data).to_bytes(4, "big") + kind + data + zlib.crc32(kind + data).to_bytes(4, "big")

    width, height = 100, 56
    rows = (b"\x00" + bytes([255, 0, 0, 255]) * width) * height
    header = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, 6, 0, 0, 0])
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def without(bench, step):
    made = bench.ok("makeNotebook", "Slides before", {})
    assert bench.ok("pdfPapers") == {"available": False} and bench.ok("pdfOfBook", 1) is False
    assert "0.6.0" in bench.refused("addPdfPages", made["notebook"], {})
    page = pages_of(bench, made["notebook"])[0]["id"]
    bench.ok("setPaper", page, {"pdf": {"file": "data/pdfs/elsewhere.pdf", "page": 2, "width": 254, "height": 142.88}})
    assert bench.ok("ink", page, strokes.batch(strokes.line(10, 10))) == 1
    done = bench.ok("exportNotebook", made["notebook"], {})
    assert done["missed"] == 1, done
    bench.ok("removeNotebook", made["notebook"])
    step("an Omabook without PDF reading says what it needs; a page printed elsewhere on a PDF is kept, written on and exported")


def adding(bench, step):
    made = bench.ok("makeNotebook", "Lecture", {"kind": "lined", "size": "A5"})
    notebook = made["notebook"]
    write(os.path.join(bench.plugin, "data", "pdfs", "slides.pdf"), pdf(SLIDE, A5, SLIDE))
    told = bench.ok("addPdfPages", notebook, {"file": "data/pdfs/slides.pdf"})
    assert told == {"notebook": notebook, "pages": 3}, told
    pages = pages_of(bench, notebook)
    assert len(pages) == 4 and "pdf" not in pages[0]["paper"], pages
    papers = [page["paper"]["pdf"] for page in pages[1:]]
    assert [one["page"] for one in papers] == [0, 1, 2] and {one["file"] for one in papers} == {"data/pdfs/slides.pdf"}
    assert (papers[0]["width"], papers[0]["height"]) == (254, 142.88), papers[0]
    assert pages[2]["title"] == "PDF page 2 of slides.pdf"
    drawn = bench.ok("paper", pages[1]["paper"])
    assert (drawn["width"], drawn["height"], drawn["lines"], drawn["pdf"]["page"]) == (254, 142.88, [], 0), drawn
    step("a PDF's pages are added after the notebook's, one page each at the PDF page's size")

    first = pages[1]["id"]
    assert bench.ok("ink", first, strokes.batch(strokes.line(200, 100))) == 1
    bench.ok("addText", first, {"x": 20, "y": 30, "width": 80, "text": "On the slide"})
    bench.ok("pageWritten", first)
    kept = bench.snapshot(notebook)["pages"][1]
    assert kept["paper"] == pages[1]["paper"] and len(kept["strokes"]) == 1
    assert bench.ok("readSnapshot", bench.ok("snapshotText", bench.ok("snapshot", notebook)))["pages"][1]["paper"] == kept["paper"]
    assert "PDF page 1 of slides.pdf" in bench.omabook("text", made["book"], "--section", 1).stdout
    step("a PDF's page is written and typed on as any paper, past A4's width too, and the notebook's file keeps which page it is")
    return notebook, pages


def exporting(bench, step, notebook, pages):
    done = bench.ok("exportNotebook", notebook, {"name": "lecture"})
    assert done["missed"] == 0 and done["pages"] == 4, done
    with open(done["path"], "rb") as file:
        written = file.read()
    assert written.count(b"/Subtype /Image") == 3 and written.count(b"/MediaBox [0 0 720 405") == 2, done
    if shutil.which("pdftoppm"):
        out = os.path.join(bench.scratch, "exported")
        subprocess.run(["pdftoppm", "-r", "20", "-f", "2", "-l", "2", done["path"], out], check=True, capture_output=True)
        (name,) = [one for one in os.listdir(bench.scratch) if one.startswith("exported")]
        with open(os.path.join(bench.scratch, name), "rb") as file:
            picture = file.read()
        dots = picture.split(b"255\n", 1)[1]
        middle = dots[len(dots) // 2 // 3 * 3 :][:3]
        assert middle[0] > 240 and middle[1] < 15 and middle[2] < 15, middle
    step("exported, each PDF page is drawn under its ink and words, at the PDF page's size")


def refusing(bench, step, notebook):
    before = pdfs(bench)
    for file in ("data/pdfs/missing.pdf", "data/notes.pdf"):
        bench.refused("addPdfPages", notebook, {"file": file})
    write(os.path.join(bench.plugin, "data", "pdfs", "junk.pdf"), "not a PDF")
    bench.refused("addPdfPages", notebook, {"file": "data/pdfs/junk.pdf"})
    os.remove(os.path.join(bench.plugin, "data", "pdfs", "junk.pdf"))
    bad = {"pdf": {"file": "data/pdfs/../../main.js", "page": 0, "width": 10, "height": 10}}
    assert "data/pdfs/" in bench.refused("paper", bad)
    named = {"pdf": {"file": "data/pdfs/a.pdf", "page": 0, "width": 100, "height": 50, "name": "<b>*a_1*</b>.pdf"}}
    assert "<" not in bench.ok("paper", named)["title"] and "a_1" in bench.ok("paper", named)["title"]
    assert "no such notebook" in bench.refused("addPdfPages", "nothing", {})
    assert len(pages_of(bench, notebook)) == 4 and pdfs(bench) == before
    assert bench.ok("addPdfPages", notebook, {}) == {"notebook": notebook, "pages": 0}, "with nobody to pick one, nothing"
    step("what isn't a PDF under data/pdfs/, or for no notebook, is refused and adds nothing; with no file picked, nothing happens")


def from_a_book(bench, step, notebook):
    path = os.path.join(bench.scratch, "books", "handout.pdf")
    write(path, pdf(A5, A5))
    bench.omabook("add", path)
    book = [one for one in bench.json("list") if not one.get("generated")][-1]
    assert bench.ok("pdfOfBook", book["id"]) is True
    assert bench.ok("addPdfPages", notebook, {"book": book["id"]})["pages"] == 2
    paper = pages_of(bench, notebook)[-1]["paper"]["pdf"]
    assert paper["name"] == book["title"] and paper["page"] == 1 and paper["file"] != "data/pdfs/slides.pdf", paper
    assert os.path.exists(os.path.join(bench.plugin, paper["file"]))
    own = pages_of(bench, notebook)
    other = [one for one in bench.json("list") if one.get("generated")][0]["id"]
    assert bench.ok("pdfOfBook", other) is False
    before = pdfs(bench)
    bench.refused("addPdfPages", notebook, {"book": other})
    assert pages_of(bench, notebook) == own and pdfs(bench) == before
    bench.omabook("remove", book["id"])
    step("a library book's PDF is copied into data/pdfs/ and its pages added; a book without one is refused")


def removing(bench, step, notebook):
    pages = pages_of(bench, notebook)
    slides = [page["id"] for page in pages if page["paper"].get("pdf", {}).get("file") == "data/pdfs/slides.pdf"]
    for page in slides[:-1]:
        bench.ok("removePage", page)
    assert "slides.pdf" in pdfs(bench)
    bench.ok("removePage", slides[-1])
    assert "slides.pdf" not in pdfs(bench) and len(pdfs(bench)) == 1
    bench.ok("removeNotebook", notebook)
    assert pdfs(bench) == []
    step("a PDF goes with the last page printed on it, removed alone or with its notebook")


def many(bench, step):
    made = bench.ok("makeNotebook", "Long deck", {})
    write(os.path.join(bench.plugin, "data", "pdfs", "deck.pdf"), pdf(*[SLIDE] * 200))
    assert bench.ok("addPdfPages", made["notebook"], {"file": "data/pdfs/deck.pdf"})["pages"] == 200
    pages = pages_of(bench, made["notebook"])
    assert [page["paper"]["pdf"]["page"] for page in pages[1:]] == list(range(200)) and len({page["id"] for page in pages}) == 201
    bench.ok("removeNotebook", made["notebook"])
    write(os.path.join(bench.plugin, "data", "pdfs", "long.pdf"), pdf(*[SLIDE] * 501))
    made = bench.ok("makeNotebook", "Too long", {})
    assert "at most 500" in bench.refused("addPdfPages", made["notebook"], {"file": "data/pdfs/long.pdf"})
    os.remove(os.path.join(bench.plugin, "data", "pdfs", "long.pdf"))
    bench.ok("removeNotebook", made["notebook"])
    step("a long deck's pages are all added in their order; one of more than 500 is refused")


def check(bench, step):
    real = bench.ok("pdfPapers")["available"]
    was = None
    if not real:
        print("    (this Omabook reads no PDFs for plugins: the PDF steps run with a stand-in for omabook.pdf)", flush=True)
        without(bench, step)
        was = stand_in(bench)
    try:
        notebook, pages = adding(bench, step)
        exporting(bench, step, notebook, pages)
        refusing(bench, step, notebook)
        from_a_book(bench, step, notebook)
        removing(bench, step, notebook)
        many(bench, step)
    finally:
        if was is not None:
            with open(os.path.join(bench.plugin, "main.js"), "w", encoding="utf-8") as file:
                file.write(was)
            os.remove(os.path.join(bench.plugin, "lib", "fakepdf.js"))
