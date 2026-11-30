import QtQuick
import components 1.0

// Everything that sits over the screens: the open sheet, the question on top of it, the More
// menu, and the notice a finished sheet leaves. Esc closes; focus goes back to where it was.
Item {
    id: root
    objectName: "sheetHost"
    property var bridge
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    property bool phone: false
    // The bridge is cleared while the page is torn down.
    readonly property var sheets: bridge ? bridge.sheets : null
    readonly property string kind: sheets ? sheets.kind : ""
    readonly property bool asking: sheets ? sheets.ask.id !== undefined : false
    readonly property bool menu: sheets ? sheets.moreOpen : false
    readonly property bool active: sheets ? sheets.active : false
    property Item before: null
    readonly property Item focused: Window.activeFocusItem
    signal restoreFocus(Item item)

    anchors.fill: parent
    // Clicks and keys go to the sheet while it is open, not to the screen behind it.
    enabled: true
    // The notice's own visible is false while this host is hidden, so the host reads the text instead.
    visible: active || (sheets !== null && sheets.notice !== "")

    // The Edit sheet opens on the first click of a double-click on a block, so the second click lands on what
    // the sheet put under that spot. This one area lives as long as the window: a block (which the screen may
    // rebuild at any time) only tells it where it was clicked.
    function holdAt(scenePoint) {
        var spot = root.mapFromItem(null, scenePoint.x, scenePoint.y)
        var reach = Application.styleHints.mouseDoubleClickDistance
        guard.x = spot.x - reach
        guard.y = spot.y - reach
        guard.width = 2 * reach
        guard.height = 2 * reach
        guard.openedKind = ""
        guard.armed = true
        guardTimer.restart()
    }

    MouseArea {
        id: guard
        property bool armed: false
        // The kind of the sheet this hold was set for; any other sheet opening, or this one closing, ends it.
        property string openedKind: ""
        z: 100000
        enabled: armed && root.kind !== ""
        // Qt's own double-click test is per axis, so the area is a square, not a circle.
        onPressed: (mouse) => mouse.accepted = true
        Timer {
            id: guardTimer
            interval: Application.styleHints.mouseDoubleClickInterval
            onTriggered: guard.armed = false
        }
    }

    function inside(item) {
        while (item) {
            if (item === root)
                return true
            item = item.parent
        }
        return false
    }

    function remember() {
        var held = focused
        if (held && !inside(held))
            before = held
    }

    onFocusedChanged: {
        if (!active && focused && !inside(focused))
            before = focused
    }

    function returnFocus() {
        var held = before
        before = null
        Qt.callLater(function () {
            if (held && held.visible) {
                held.forceActiveFocus()
            } else {
                restoreFocus(null)
            }
        })
    }

    onActiveChanged: {
        if (active)
            Qt.callLater(function () {
                if (menu)
                    more.focusFirst()
                else if (loader.item)
                    loader.item.focusFirst()
            })
        else
            returnFocus()
    }
    property Item lastFocusItem: null

    onAskingChanged: {
        if (asking) {
            lastFocusItem = Window.activeFocusItem
            Qt.callLater(function () { if (prompt.item) prompt.item.focusFirst() })
        } else if (active && loader.item) {
            var target = lastFocusItem
            lastFocusItem = null
            Qt.callLater(function () {
                if (target && target.visible && target.enabled)
                    target.forceActiveFocus()
                else if (loader.item)
                    loader.item.focusFirst()
            })
        }
    }
    // The Loader builds the new sheet in this same change, so look for it a turn later.
    onKindChanged: {
        if (guard.armed) {
            if (kind === "" || (guard.openedKind !== "" && kind !== guard.openedKind))
                guard.armed = false
            else if (guard.openedKind === "")
                guard.openedKind = kind
        }
        Qt.callLater(function () { if (root.kind !== "" && loader.item) loader.item.focusFirst() })
    }
    onMenuChanged: if (menu) remember()

    Connections {
        target: root.sheets
        function onChanged() {
            if (root.sheets.kind !== "" && root.before === null)
                root.remember()
        }
    }

    Loader {
        id: loader
        anchors.fill: parent
        active: root.kind !== ""
        sourceComponent: {
            switch (root.kind) {
            case "homework": return homework
            case "block": return block
            case "late": return late
            case "unfinished": return unfinished
            case "weekList": return weekList
            case "preview": return preview
            case "routines": return routines
            case "alarm": return alarm
            case "help": return help
            case "about": return about
            case "update": return update
            case "account": return account
            case "restore": return restore
            }
            return null
        }
    }
    Component { id: homework; HomeworkSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: block; BlockSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: late; LateSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: unfinished; UnfinishedSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: weekList; WeekListSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: preview; PreviewSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: alarm; AlarmSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: help; HelpSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: about; AboutSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: update; UpdateSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: account; AccountSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: restore; RestoreSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }
    Component { id: routines; RoutinesSheet { sheets: root.sheets; theme: root.theme; density: root.density; reduceMotion: root.reduceMotion; highContrast: root.highContrast; phone: root.phone } }

    Loader {
        id: prompt
        anchors.fill: parent
        // Above the notice bar (z 3): a question dims and blocks everything behind it, Undo included.
        z: 4
        active: root.asking
        sourceComponent: askDialog
    }
    Component {
        id: askDialog
        PromptDialog {
            sheets: root.sheets
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            phone: root.phone
        }
    }

    MoreMenu {
        id: more
        objectName: "materialMore"
        visible: root.menu
        z: 1
        sheets: root.sheets
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        phone: root.phone
        onCloseRequested: root.sheets.closeMore()
    }

    Shortcut {
        sequence: "Escape"
        context: Qt.WindowShortcut
        enabled: root.active && !(root.bridge && root.bridge.ring && root.bridge.ring.open)
        onActivated: root.menu ? root.sheets.closeMore() : root.sheets.escapeSheet()
    }

    Snackbar {
        id: notice
        objectName: "sheetNotice"
        maxWidth: Math.max(240, root.width - 48)
        visible: root.sheets !== null && root.sheets.notice !== ""
        z: 3
        message: root.sheets ? root.sheets.notice : ""
        actionText: root.sheets && root.sheets.noticeUndo ? "UNDO" : "OK"
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: root.phone ? 96 : 24
        onPauseRequested: if (root.sheets) root.sheets.pauseNotice()
        onResumeRequested: if (root.sheets) root.sheets.resumeNotice()
        onActionClicked: root.sheets.noticeUndo ? root.sheets.undoNotice() : root.sheets.dismissNotice()
    }
}
