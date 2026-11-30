import QtQuick
import QtQuick.Layouts
import components 1.0

// The focus timer as the whole window, as in the mockup's `?do=startFocus`. It only draws the
// session's timer (bridge.focus) and says what was pressed; the session does the rest.
FocusScope {
    id: root
    objectName: "materialFocus"
    property var bridge
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    // The shell clears `bridge` while the page is torn down. These stay readable then.
    readonly property var focusBridge: bridge ? bridge.focus : null
    readonly property bool shown: focusBridge ? focusBridge.open : false
    readonly property bool ending: endDialog.open
    readonly property real scale: Math.max(0.5, Math.min(1, width / 700))

    visible: shown
    z: 10
    opacity: shown ? 1 : 0
    Accessible.role: Accessible.Dialog
    Accessible.name: "Focus"
    Behavior on opacity {
        NumberAnimation {
            duration: Motion.fade(300, root.reduceMotion)
            easing.type: Easing.BezierSpline
            easing.bezierCurve: [0.2, 0, 0, 1, 1, 1]
        }
    }

    M3Palette { id: palette; theme: root.theme }
    TextMetrics {
        id: pauseWord
        font.family: M3Font.family
        font.pixelSize: M3Font.px(14)
        font.weight: Font.Medium
        text: "Pause"
    }
    TextMetrics {
        id: resumeWord
        font.family: M3Font.family
        font.pixelSize: M3Font.px(14)
        font.weight: Font.Medium
        text: "Resume"
    }

    function cycle(step) {
        FocusCycle.take(FocusCycle.nextItem([root], step, Window.activeFocusItem), step)
    }

    onShownChanged: {
        if (shown)
            Qt.callLater(function() { actions.takeFocus() })
        else
            endDialog.open = false
    }

    Rectangle {
        anchors.fill: parent
        color: palette.surface
    }

    // Swallow clicks so the rail and FAB underneath do not act.
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.AllButtons
        hoverEnabled: true
    }

    focus: shown
    Keys.onTabPressed: (event) => {
        if (!root.ending)
            root.cycle(1)
        event.accepted = true
    }
    Keys.onBacktabPressed: (event) => {
        if (!root.ending)
            root.cycle(-1)
        event.accepted = true
    }
    Keys.onPressed: (event) => {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            event.accepted = true
        }
    }

    IconButton {
        id: backButton
        objectName: "focusBack"
        x: 12
        y: 12
        enabled: !root.ending
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        icon: "arrow_back"
        accessName: "Back"
        onClicked: if (root.focusBridge) root.focusBridge.back()
    }

    Column {
        id: content
        enabled: !root.ending
        anchors.centerIn: parent
        width: Math.min(parent.width - 48, 640)
        spacing: 12

        Text {
            objectName: "focusPhase"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            text: root.focusBridge ? root.focusBridge.phaseText : ""
            color: palette.primary
            font.family: M3Font.family
            font.pixelSize: M3Font.px(14)
            font.weight: 500
            Accessible.role: Accessible.StaticText
            Accessible.name: "Focus phase " + text
        }

        Text {
            objectName: "focusTitle"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            maximumLineCount: 2
            wrapMode: Text.Wrap
            text: root.focusBridge ? root.focusBridge.title : ""
            color: palette.inkSurface
            font.family: M3Font.family
            font.pixelSize: M3Font.px(28)
            font.weight: 400
            Accessible.role: Accessible.StaticText
            Accessible.name: "Task " + text
        }

        Text {
            objectName: "focusTime"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            text: root.focusBridge ? root.focusBridge.timeText : ""
            color: palette.inkSurface
            font.family: M3Font.family
            font.pixelSize: Math.round(88 * root.scale)
            font.weight: 400
            font.features: { "tnum": 1 }
            Accessible.role: Accessible.StaticText
            Accessible.name: "Time left " + text
        }

        Text {
            objectName: "focusNote"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            height: 20
            text: root.focusBridge ? root.focusBridge.note : ""
            color: palette.inkMuted
            font.family: M3Font.family
            font.pixelSize: M3Font.px(14)
            font.weight: 400
            Accessible.role: Accessible.StaticText
            Accessible.name: text
        }

        Text {
            objectName: "focusTotal"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            visible: text !== ""
            text: root.focusBridge ? root.focusBridge.endedTotal : ""
            color: palette.inkMuted
            font.family: M3Font.family
            font.pixelSize: M3Font.px(14)
            font.weight: 400
            Accessible.role: Accessible.StaticText
            Accessible.name: text
        }

        Item {
            width: parent.width
            height: 24
        }

        // One centered row; when the buttons do not fit (a narrow window, Large text) each takes its own
        // centered line rather than running past the edge.
        GridLayout {
            id: actions
            objectName: "focusActions"
            readonly property real natural: {
                var total = 0
                var shown = 0
                for (var index = 0; index < children.length; index++) {
                    if (children[index].visible) {
                        total += children[index].width
                        shown++
                    }
                }
                return total + spacing * Math.max(0, shown - 1)
            }
            readonly property int shown: {
                var count = 0
                for (var index = 0; index < children.length; index++) {
                    if (children[index].visible)
                        count++
                }
                return count
            }
            readonly property real spacing: 8
            columns: natural <= parent.width ? Math.max(1, shown) : 1
            rowSpacing: spacing
            columnSpacing: spacing
            anchors.horizontalCenter: parent.horizontalCenter
            function takeFocus() {
                var order = [start, justTimer, pause, doneForNow, finished]
                for (var index = 0; index < order.length; index++) {
                    if (order[index].visible) {
                        order[index].forceActiveFocus()
                        return
                    }
                }
                backButton.forceActiveFocus()
            }

            Button {
                id: start
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusStart"
                visible: root.focusBridge ? root.focusBridge.ready : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "filled"
                icon: "play_arrow"
                text: "Start"
                onClicked: root.focusBridge.begin()
            }

            Button {
                id: justTimer
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusJustTimer"
                visible: root.focusBridge ? root.focusBridge.ready && root.focusBridge.offered : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "text"
                text: "Just a timer"
                accessName: "Start a timer that isn't tied to any homework"
                onClicked: root.focusBridge.beginTimer()
            }

            Button {
                id: skip
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusSkip"
                visible: root.focusBridge ? root.focusBridge.active : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "text"
                text: "Skip"
                accessName: root.focusBridge ? root.focusBridge.skipHint : "Skip"
                onClicked: root.focusBridge.skip()
            }

            Button {
                id: pause
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusPause"
                visible: root.focusBridge ? root.focusBridge.active : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "filled"
                icon: root.focusBridge && root.focusBridge.running ? "pause" : "play_arrow"
                text: root.focusBridge ? root.focusBridge.pauseText : "Pause"
                // Button sets its width from implicitWidth, so the widest label goes there, not in Layout.
                implicitWidth: Math.max(pauseWord.width, resumeWord.width) + pause.iconSize + 8 + pause.padH * 2
                onClicked: root.focusBridge.togglePause()
            }

            Button {
                id: finish
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusFinish"
                visible: root.focusBridge ? root.focusBridge.active : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "tonal"
                text: "Finish"
                accessName: "Finish and end this session"
                onClicked: root.focusBridge.finish()
            }

            Button {
                id: doneForNow
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusDoneForNow"
                visible: root.focusBridge ? root.focusBridge.ended : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "tonal"
                text: "Done for now"
                accessName: "Done for now. End this session and keep the homework open"
                onClicked: root.focusBridge.doneForNow()
            }

            Button {
                id: finished
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusFinished"
                visible: root.focusBridge ? root.focusBridge.canFinishHomework : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "tonal"
                text: "Homework finished"
                accessName: "Mark this homework as finished"
                onClicked: root.focusBridge.markFinished()
            }

            Button {
                id: takeBreak
                Layout.alignment: Qt.AlignHCenter
                objectName: "focusTakeBreak"
                visible: root.focusBridge ? root.focusBridge.ended : false
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                kind: "text"
                text: "Take a break"
                onClicked: root.focusBridge.takeBreak()
            }
        }
    }

    Dialog {
        id: endDialog
        objectName: "focusEndDialog"
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        title: "End this session?"
        body: root.focusBridge ? root.focusBridge.endQuestion : ""
        confirmText: "End session"
        dismissText: "Keep going"
        onConfirmed: root.focusBridge.confirmEnd()
        onDismissed: if (root.shown) Qt.callLater(function() { actions.takeFocus() })
    }

    Connections {
        target: root.focusBridge
        function onEndRequested() { endDialog.open = true }
    }

    // The week's own snackbar sits under this screen, so a notice raised while it is open (a focus phase
    // ending) is shown here instead. Main hides its copy while this screen is open.
    Snackbar {
        id: focusNoticeBar
        objectName: "focusNotice"
        maxWidth: Math.max(240, root.width - 48)
        visible: root.shown && !!root.bridge && root.bridge.snackText !== ""
        z: 3
        message: root.bridge ? root.bridge.snackText : ""
        actionText: root.bridge && root.bridge.snackAction === "UNDO" ? "Undo " + root.bridge.snackSeconds : (root.bridge ? root.bridge.snackAction : "")
        accessActionText: root.bridge ? root.bridge.snackAction : ""
        fraction: root.bridge ? root.bridge.snackFraction : 1
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 24
        onActionClicked: if (root.bridge && root.bridge.snackAction !== "") root.bridge.snackActed()
        onPauseRequested: if (root.bridge) root.bridge.pauseSnack()
        onResumeRequested: if (root.bridge) root.bridge.resumeSnack()
    }
}
