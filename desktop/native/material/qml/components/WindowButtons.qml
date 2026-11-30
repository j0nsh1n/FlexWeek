import QtQuick

// Minimize, maximize or restore, and close, behind a thin divider at the end of the window bar.
Item {
    id: root
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    property var bridge
    readonly property bool maximized: Window.window ? Window.window.visibility === Window.Maximized : false

    implicitWidth: 12 + divider.width + 8 + row.width + 8
    implicitHeight: 40
    width: implicitWidth

    M3Palette { id: palette; theme: root.theme }

    Rectangle {
        id: divider
        anchors.left: parent.left
        anchors.leftMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        width: root.highContrast ? 1.5 : 1
        height: 24
        color: root.highContrast ? palette.outline : palette.outlineVariant
    }

    Row {
        id: row
        anchors.left: divider.right
        anchors.leftMargin: 8
        anchors.verticalCenter: parent.verticalCenter
        spacing: 4

        // Like a system title bar, the buttons are for the pointer only: Tab never lands on them (it would
        // leave an open prompt), and the keyboard keeps the system's own window shortcuts.
        IconButton {
            objectName: "materialMinimize"
            activeFocusOnTab: false
            small: true
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            icon: "minimize"
            accessName: "Minimize"
            onClicked: root.bridge.minimizeWindow()
        }
        IconButton {
            objectName: "materialMaximize"
            activeFocusOnTab: false
            small: true
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            icon: root.maximized ? "filter_none" : "crop_square"
            accessName: root.maximized ? "Restore" : "Maximize"
            onClicked: root.maximized ? root.bridge.restoreWindow() : root.bridge.maximizeWindow()
        }
        IconButton {
            objectName: "materialClose"
            activeFocusOnTab: false
            small: true
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            icon: "close"
            accessName: "Close"
            onClicked: root.bridge.closeWindow()
        }
    }
}
