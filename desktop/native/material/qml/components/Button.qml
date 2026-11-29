import QtQuick

Item {
    id: root
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    // filled, tonal, outlined, text, danger, or danger-outlined (red-outlined destructive action).
    property string kind: "filled"
    property string text: "Button"
    property string icon: ""
    property string accessName: ""
    // A quiet button that stays readable while disabled: muted ink at full opacity, not the 38 % disabled ink.
    property bool mutedWhenDisabled: false
    // A filled button that is still clickable but should not look ready (a step the student must fix first):
    // 12 % of the accent over the sheet's surface, with the accent as its ink.
    property bool held: false
    // The button's own value is refused: it is outlined in the error colour.
    property bool problem: false
    signal clicked()

    readonly property bool quiet: kind === "text"
    readonly property int padH: quiet ? 12 : 20
    readonly property real btnRadius: palette.cornerFor(20, height / 2)
    height: 40
    implicitHeight: 40
    // The icon grows with the label (18 px beside 14 px text) and shares its centre line.
    readonly property int iconSize: M3Font.px(18)
    implicitWidth: label.implicitWidth + (icon !== "" ? iconSize + 8 : 0) + padH * 2
    width: implicitWidth

    M3Palette { id: palette; theme: root.theme }
    property bool keyDown: false

    readonly property color fill: {
        if (!root.enabled)
            return root.quiet ? "transparent" : palette.disabledFill
        if (root.kind === "filled")
            return root.held ? Qt.tint(palette.dialogSurface, Qt.rgba(palette.primary.r, palette.primary.g, palette.primary.b, 0.12)) : palette.primary
        if (root.kind === "danger")
            return palette.error
        if (root.kind === "tonal")
            return palette.secondaryContainer
        return "transparent"
    }
    readonly property color ink: {
        if (!root.enabled)
            return root.mutedWhenDisabled ? palette.inkMuted : palette.disabledInk
        if (root.kind === "filled")
            return root.held ? palette.primary : palette.inkPrimary
        if (root.kind === "danger")
            return palette.inkError
        if (root.kind === "danger-outlined")
            return palette.error
        if (root.kind === "tonal")
            return palette.inkSecondaryContainer
        return palette.primary
    }

    Rectangle {
        id: shape
        objectName: "shape"
        anchors.fill: parent
        radius: root.btnRadius
        color: root.fill
        border.width: root.problem ? 2 : ((root.kind === "outlined" || root.kind === "danger-outlined")
                      ? (root.highContrast ? 1.5 : 1) : 0)
        border.color: (root.problem || root.kind === "danger-outlined") ? palette.error : palette.outline
        Behavior on color {
            ColorAnimation {
                duration: Motion.fade(200, root.reduceMotion)
                easing.type: Easing.BezierSpline
                easing.bezierCurve: [0.2, 0, 0, 1, 1, 1]
            }
        }
    }
    M3StateLayer {
        anchors.fill: parent
        radius: root.btnRadius
        color: root.ink
        hovered: hover.hovered && root.enabled
        down: (tap.pressed || root.keyDown) && root.enabled
        reduceMotion: root.reduceMotion
    }
    M3FocusRing {
        id: focusRing
        anchors.fill: parent
        anchors.margins: -4
        ring: palette.focusRing
        ringRadius: root.btnRadius + 4
    }
    Row {
        anchors.centerIn: parent
        spacing: 8
        M3Icon {
            visible: root.icon !== ""
            name: root.icon
            width: root.iconSize
            height: root.iconSize
            anchors.verticalCenter: parent.verticalCenter
            color: root.ink
        }
        Text {
            id: label
            objectName: "label"
            text: root.text
            color: root.ink
            font.family: M3Font.family
            font.pixelSize: M3Font.px(14)
            font.weight: 500
        }
    }

    HoverHandler { id: hover; enabled: root.enabled }
    TapHandler { id: tap; enabled: root.enabled; onTapped: root.clicked() }
    activeFocusOnTab: root.enabled
    Accessible.role: Accessible.Button
    Accessible.name: accessName !== "" ? accessName : text
    Accessible.onPressAction: if (root.enabled) root.clicked()
    Keys.onPressed: (event) => {
        if (!root.enabled)
            return
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            root.keyDown = true
            event.accepted = true
        }
    }
    Keys.onReleased: (event) => {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            var fire = root.keyDown && root.enabled
            root.keyDown = false
            event.accepted = true
            if (fire)
                Qt.callLater(function() { root.clicked() })
        }
    }
}
