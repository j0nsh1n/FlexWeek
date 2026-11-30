import QtQuick
import components 1.0
import "../setup"

// Covers the shell while the student is signing in, saving recovery codes, or in first-run setup.
// The window decides when; this only draws what the account bridge says.
FocusScope {
    id: root
    objectName: "accountFlow"
    property var bridge
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    // Room the window buttons take at the top right, so a page keeps its top row clear of them.
    property real windowButtonsWidth: 0
    // The window bar's strip across the top: sign-in and recovery scroll below it, never under it.
    property real topClearance: 0
    // The empty stretch of the page's top row where a window drag may start (x range, in this item).
    readonly property real barGapX: loader.item && loader.item.barGapX !== undefined ? loader.item.barGapX : 0
    readonly property real barGapEnd: loader.item && loader.item.barGapEnd !== undefined ? loader.item.barGapEnd : width
    readonly property bool phone: width < 640
    readonly property string phase: bridge ? bridge.phase : "app"

    M3Palette { id: palette; theme: root.theme }

    Rectangle {
        anchors.fill: parent
        color: palette.surface
    }

    Loader {
        id: loader
        anchors.fill: parent
        focus: true
        // Opening: a kept session is being tried, so only the background shows (no card to flash).
        sourceComponent: root.phase === "opening" ? null
                         : root.phase === "setup" ? setupFlow
                         : root.phase === "recovery" ? recoveryCard : authCard
        onLoaded: item.forceActiveFocus()
    }
    Component {
        id: authCard
        AuthCard {
            topClearance: root.topClearance
            bridge: root.bridge
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            phone: root.phone
        }
    }
    Component {
        id: recoveryCard
        RecoveryCard {
            topClearance: root.topClearance
            bridge: root.bridge
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            phone: root.phone
        }
    }
    Component {
        id: setupFlow
        SetupFlow {
            windowButtonsWidth: root.windowButtonsWidth
            bridge: root.bridge
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            phone: root.phone
        }
    }

    // The shell's number and Z keys are not for these screens.
    Keys.onPressed: (event) => {
        if (event.key !== Qt.Key_Tab && event.key !== Qt.Key_Backtab)
            event.accepted = true
    }
}
