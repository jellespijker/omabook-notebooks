// PdfPaper: a PDF's pages as the paper of a notebook's pages, lecture slides
// and forms written and typed on (#10).
//
// Omabook 0.6.0 reads and draws a PDF for a plugin (`omabook.pdf.info`,
// `render`, `copyBook`, and PdfPage in QML; jellespijker/omabook#304). An
// older one has none of that: no PDF can be added, a page already printed on
// one (from another computer) keeps what is written on it, and says so.
//
// The PDF is copied into data/pdfs/ under a new name, so it goes to the
// person's other computers with the pages; each page's paper names it, the
// page and its size in millimetres (Paper). The file goes when the last page
// printed on it does (Store).
var PdfPaper = (function () {
    "use strict";

    const folder = "data/pdfs/";
    // The most pages of one PDF, and how many are added in one call of the script.
    const most = 500;
    const atOnce = 25;
    // Drawn into an export at 150 dots to the inch, no wider than this many pixels.
    const dots = 150;
    const widest = 2000;
    // A stand-in for `omabook.pdf`, for the tests on an Omabook without it.
    let standIn = null;

    function reading() { return standIn || omabook.pdf || {}; }

    function use(other) { standIn = other; }

    function available() { return typeof reading().info === "function" && typeof reading().render === "function"; }

    function need() {
        if (!available())
            throw new Error("Writing on a PDF's pages needs Omabook 0.6.0 or newer.");
    }

    // Whether a library book has a PDF to write on.
    function ofBook(bookId) {
        const book = available() ? omabook.library.get(Number(bookId)) : null;
        return !!book && Object.keys(Util.object(book.files)).indexOf("pdf") >= 0;
    }

    function millimetres(points) { return Math.round(Math.max(28, Math.min(14400, Number(points) || 0)) * 2540 / 72) / 100; }

    // The paper of each of a PDF's pages, from what `info` says of it.
    function papers(found, file, name) {
        const pages = found && found.pages ? found.pages : [];
        if (!pages.length)
            throw new Error("This PDF has no pages.");
        if (pages.length > most)
            throw new Error("This PDF has " + pages.length + " pages; at most " + most + " are added to a notebook.");
        return pages.map(function (page, at) {
            return {pdf: {file: file, page: at, width: millimetres(page.width), height: millimetres(page.height), name: name}};
        });
    }

    // A page for each of the PDF's, a few at a time, so each call stays short.
    function add(notebookId, file, name) {
        return Promise.resolve().then(function () { return reading().info(file); }).then(function (found) {
            const all = papers(found, file, name);
            const some = [];
            for (let at = 0; at < all.length; at += atOnce)
                some.push(all.slice(at, at + atOnce));
            return Util.steps(some, function (few) { Store.addPages(notebookId, few); }).then(function () {
                Shelf.refresh(notebookId);
                return {notebook: notebookId, pages: all.length};
            });
        });
    }

    // As `add`, of a PDF just copied in: one that can't be added isn't left behind.
    function addCopied(notebookId, file, name) {
        return add(notebookId, file, name).catch(function (why) {
            Store.dropPdfs([file]);
            throw why;
        });
    }

    function fresh() { return folder + Util.id("f") + ".pdf"; }

    function fromBook(notebookId, bookId) {
        const book = omabook.library.get(Number(bookId));
        if (!book)
            throw new Error("There is no such book in the library.");
        const file = fresh();
        reading().copyBook(book.id, file);
        return addCopied(notebookId, file, book.title);
    }

    // The person picks a file: asked at once, while Omabook still knows they asked.
    function picked(notebookId) {
        return omabook.ui.pickFile({kinds: [".pdf"], title: "Write on a PDF's pages"}).then(function (chosen) {
            if (!chosen)
                return {notebook: notebookId, pages: 0};
            const file = fresh();
            chosen.copyTo(file);
            return addCopied(notebookId, file, chosen.name);
        });
    }

    // Pages added to a notebook for a PDF's: `source` {book} or {file}, or none to pick one.
    function addTo(notebookId, source) {
        need();
        const id = Store.notebook(notebookId).id;
        source = Util.object(source);
        if (source.book)
            return fromBook(id, source.book);
        if (source.file)
            return add(id, String(source.file), String(source.file).replace(/^.*\//, ""));
        return picked(id);
    }

    // A promise of a page's PDF page as the export's PDF takes a picture, or
    // null where it can't be drawn: its file not here yet, or no way to.
    function drawn(pdf) {
        if (!available())
            return Promise.resolve(null);
        const width = Math.max(64, Math.min(widest, Math.round(pdf.width / 25.4 * dots)));
        return Promise.resolve().then(function () { return reading().render(pdf.file, pdf.page, {width: width}); })
            .then(function (png) { return Images.forPdf(new Uint8Array(png), "image/png", true); })
            .catch(function (why) {
                omabook.log("A PDF's page couldn't be drawn: " + (why && why.message ? why.message : why));
                return null;
            });
    }

    return {available: available, ofBook: ofBook, addTo: addTo, drawn: drawn, use: use, most: most};
})();
