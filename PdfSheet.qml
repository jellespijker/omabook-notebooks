import QtQuick
import Omabook

// The page of a PDF under a page's ink (#10), drawn by Omabook's PdfPage,
// which Omabook 0.6.0 brings: this file is loaded only where it is
// (PaperSheet). `file` is a path in the plugin's folder, `page` from 0.
PdfPage {
    id: printed

    readonly property bool failed: status === PdfPage.Error

    Text {
        anchors.centerIn: parent
        width: parent.width * 0.8
        visible: printed.failed
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.Wrap
        color: "#5a5a5a"
        text: "This page's PDF can't be shown (it may still be on its way from another computer): " + printed.error
    }
}
