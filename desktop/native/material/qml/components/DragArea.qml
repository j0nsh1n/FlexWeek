import QtQuick

// An empty stretch of the window bar. The system moves the window while it is dragged, so snapping and
// tiling keep working; a double click maximizes or restores it.
Item {
    id: root
    property var bridge
    readonly property bool maximized: Window.window ? Window.window.visibility === Window.Maximized : false

    DragHandler {
        target: null
        onActiveChanged: if (active && root.bridge) root.bridge.moveWindow()
    }
    TapHandler {
        acceptedButtons: Qt.LeftButton
        onDoubleTapped: {
            if (!root.bridge)
                return
            if (root.maximized)
                root.bridge.restoreWindow()
            else
                root.bridge.maximizeWindow()
        }
    }
}
