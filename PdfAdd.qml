import QtQuick
import QtQuick.Controls

// Adding a PDF's pages to the notebook shown, to write on (#10): of a file the
// person picks, or, beside a book that has a PDF, of that book. By mouse,
// finger or pen, or D and Shift+D (NotebookView). Shown only where Omabook can
// read a PDF for a plugin (0.6.0); the keys say so elsewhere.
Flow {
    id: adding

    property string plugin: ""
    // The notebook the pages go to, "" for none.
    property string notebook: ""
    property bool beside: false
    readonly property bool offered: notebook !== "" && !!(backend.scripts.call(plugin, "pdfPapers", []) || {}).available
    readonly property bool ofBook: offered && beside && reader.open
                                   && backend.scripts.call(plugin, "pdfOfBook", [reader.bookId]) === true
    // What to add: {} for a file to pick, {book} for the book being read.
    signal asked(var source)

    function request(fromBook) { asked(fromBook && reader.open ? {book: reader.bookId} : {}) }

    spacing: 6

    component Choice: Button {
        id: choice
        flat: true
        font.pixelSize: 13
        implicitHeight: 44
        // A pen's press comes as a tablet's, which a list around it may take before a button hears it.
        TapHandler {
            acceptedDevices: PointerDevice.Stylus
            gesturePolicy: TapHandler.WithinBounds
            onTapped: choice.clicked()
        }
    }

    Choice { text: "Add a PDF's pages (D)"; onClicked: adding.request(false) }
    Choice { visible: adding.ofBook; text: "Pages of this book's PDF (Shift+D)"; onClicked: adding.request(true) }
}
