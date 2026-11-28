import QtQuick
import QtQuick.Controls

// A page's paper, drawn from what the script says it holds in millimetres
// (`paper()`), scaled to the width it is given. Paper is paper in a light
// theme and a dark one alike, a sheet on the desk: ink keeps the colour it
// was written in (#3), so the sheet under it keeps its own colours too.
//
// A PDF's page as paper (#10) is drawn by Omabook's PdfPage (PdfSheet), which
// is loaded apart, so that on an Omabook without it the sheet still shows,
// saying why the page under the ink isn't there.
Canvas {
    id: sheet
    // The plugin's name, to ask the script (NotebookView.plugin).
    property string plugin: ""
    property var paper: ({})
    readonly property var layout: plugin === "" ? fallback : (backend.scripts.call(plugin, "paper", [paper]) || fallback)
    readonly property var fallback: ({width: 148, height: 210, lines: []})
    // Pixels to a millimetre at the width it has.
    readonly property real unit: width / layout.width
    implicitHeight: width * layout.height / layout.width
    onLayoutChanged: requestPaint()
    onWidthChanged: requestPaint()

    // The PDF's page this paper is, or null; and whether this Omabook draws it.
    readonly property var pdf: layout.pdf || null
    readonly property bool drawsPdf: !!pdf && !!(backend.scripts.call(plugin, "pdfPapers", []) || {}).available
    property bool retrying: false
    // A file that couldn't be read before, still on its way perhaps, is tried again at the next page shown.
    onPdfChanged: if (printed.shown && printed.shown.failed) { retrying = true; retrying = false }

    Loader {
        id: printed
        readonly property var shown: item
        anchors.fill: parent
        active: sheet.drawsPdf && !sheet.retrying
        source: "PdfSheet.qml"
    }
    Binding { target: printed.item; when: printed.item !== null; property: "file"; value: sheet.pdf ? sheet.pdf.file : "" }
    Binding { target: printed.item; when: printed.item !== null; property: "page"; value: sheet.pdf ? sheet.pdf.page : 0 }
    Label {
        anchors.centerIn: parent
        width: parent.width * 0.8
        visible: !!sheet.pdf && (!sheet.drawsPdf || printed.status === Loader.Error)
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.Wrap
        color: "#5a5a5a"
        text: sheet.pdf ? "Page " + (sheet.pdf.page + 1) + " of " + (sheet.pdf.name || "a PDF") + ". Omabook 0.6.0 or newer shows it; "
                          + "what you write on it is kept." : ""
    }

    readonly property var colours: ({paper: "#fdfcf8", rule: "#b4c0d0", grid: "#d4dae4", staff: "#5a5a5a",
                                     margin: "#d98c8c", cue: "#d98c8c", dot: "#9aa3b0"})

    onPaint: {
        const g = getContext("2d")
        const scale = unit
        g.reset()
        g.fillStyle = colours.paper
        g.fillRect(0, 0, width, height)
        for (const l of layout.lines) {
            g.strokeStyle = colours[l.role] || colours.rule
            g.lineWidth = Math.max(0.5, (l.role === "staff" ? 0.15 : 0.1) * scale)
            g.beginPath()
            g.moveTo(l.x1 * scale, l.y1 * scale)
            g.lineTo(l.x2 * scale, l.y2 * scale)
            g.stroke()
        }
        const d = layout.dots
        if (d) {
            g.fillStyle = colours.dot
            const r = Math.max(0.6, 0.25 * scale)
            for (let i = 0; i < d.columns; i++)
                for (let j = 0; j < d.rows; j++)
                    g.fillRect((d.x + i * d.pitch) * scale - r / 2, (d.y + j * d.pitch) * scale - r / 2, r, r)
        }
    }
}
