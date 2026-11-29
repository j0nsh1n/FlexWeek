import QtQuick
import QtQuick.Controls
import components 1.0

// The frame every sheet shares: a dialog in the middle on a desktop, a bottom sheet under 768.
// Esc and a tap on the scrim ask to close. Tab stays inside the sheet.
FocusScope {
    id: root
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    property bool phone: false
    property string heading: ""
    property string accessName: ""
    property Item initialFocus: null
    default property alias content: body.data
    property alias leading: leadingRow.data
    property alias trailing: trailingRow.data
    // True when the footer's buttons do not fit side by side; they then stack, one per line.
    property bool stacked: false
    signal closeRequested()

    anchors.fill: parent
    property int desktopMaxWidth: 560
    // Opt-in centered floating pop-up at narrow/phone widths too (used by UpdateSheet).
    property bool alwaysCentered: false
    // An Edit sheet opens on the first click of a double-click on its block, so the second click lands on
    // the scrim: it must not count as a tap outside while it can still be that click.
    property bool guardDoubleClick: false
    // Runs for one double-click interval from when the sheet is shown; a timer, not the wall clock, which QML
    // never reads itself (backend/tests/test_one_wall_clock.py).
    Timer {
        id: justShown
        running: true
        interval: Application.styleHints.mouseDoubleClickInterval
    }
    readonly property bool bottomSheet: phone && !alwaysCentered
    readonly property int margin: 24
    readonly property real cardWidth: bottomSheet ? width : Math.min(desktopMaxWidth, Math.max(0, width - 32))
    readonly property real chrome: (bottomSheet ? 12 + 4 + 16 : 24) + titleText.height + 16 + 16 + footer.height + 24

    M3Palette { id: pal; theme: root.theme }

    function cycle(step) {
        FocusCycle.take(FocusCycle.nextItem([body, footer], step, Window.activeFocusItem), step)
    }

    // Whether a scene point lies on a popup that is open now (a picker's list).
    function popupHolds(scenePoint) {
        var kids = Overlay.overlay ? Overlay.overlay.children : []
        for (var i = 0; i < kids.length; i++) {
            var spot = kids[i].mapFromItem(null, scenePoint.x, scenePoint.y)
            if (kids[i].visible && kids[i].contains(spot))
                return true
        }
        return false
    }

    function focusTarget(item) {
        if (!item)
            return null
        var kids = item.children ? item.children : []
        for (var i = 0; i < kids.length; i++) {
            if (kids[i].objectName === "fieldInput" && kids[i].visible && kids[i].enabled)
                return kids[i]
        }
        return item
    }

    // A sheet that is only read (Help) scrolls with the arrow and page keys.
    function scrollBy(dy) {
        scroller.contentY = Math.max(0, Math.min(scroller.contentHeight - scroller.height, scroller.contentY + dy))
    }

    function focusFirst() {
        var start = focusTarget(initialFocus)
        if (start && start.visible && start.enabled) {
            start.forceActiveFocus()
            return
        }
        var all = FocusCycle.focusables(body, [])
        if (all.length > 0)
            focusTarget(all[0]).forceActiveFocus()
        else
            root.forceActiveFocus()
    }

    Rectangle {
        id: scrim
        anchors.fill: parent
        objectName: "sheetScrim"
        color: pal.scrim
        // In dark a card and the page are close greys, so the page is dimmed harder, which also separates
        // a question from the sheet it sits over (both are this frame, each with its own scrim).
        opacity: pal.dark ? 0.6 : 0.32
        TapHandler {
            id: scrimTap
            // A picker's list is a non-modal popup, so a tap on it also reaches the scrim. A row can hang
            // outside the card, so it is the press that says whether the tap began on an open list.
            property bool onPopup: false
            property bool secondClick: false
            onPressedChanged: {
                if (pressed) {
                    onPopup = root.popupHolds(point.scenePressPosition)
                    secondClick = root.guardDoubleClick && justShown.running
                }
            }
            onTapped: (eventPoint) => {
                if (onPopup || secondClick)
                    return
                var p = scrim.mapToItem(card, eventPoint.position.x, eventPoint.position.y)
                if (p.x < 0 || p.x >= card.width || p.y < 0 || p.y >= card.height)
                    root.closeRequested()
            }
        }
    }
    Rectangle {
        id: card
        objectName: "sheetCard"
        z: 1
        width: root.cardWidth
        height: Math.min(root.height - (root.bottomSheet ? 24 : 48), root.chrome + body.implicitHeight)
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: root.bottomSheet ? undefined : parent.verticalCenter
        anchors.bottom: root.bottomSheet ? parent.bottom : undefined
        color: pal.dialogSurface
        radius: pal.cornerFor(24)
        // A bottom sheet is square where it meets the screen edge.
        Rectangle {
            visible: root.bottomSheet
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: 28
            color: parent.color
        }
        border.width: root.highContrast ? 1.5 : (pal.dark ? 1 : 0)
        border.color: root.highContrast ? pal.outline : pal.outlineVariant
        // Takes the clicks so the scrim's tap handler does not see them.
        TapHandler { }

        Rectangle {
            visible: root.bottomSheet
            x: (parent.width - 32) / 2
            y: 12
            width: 32
            height: 4
            radius: 2
            color: pal.outline
        }
        Text {
            id: titleText
            objectName: "sheetTitle"
            x: root.margin
            y: root.bottomSheet ? 32 : 24
            width: card.width - 2 * root.margin
            text: root.heading
            color: pal.inkSurface
            font.family: M3Font.family
            font.pixelSize: M3Font.px(24)
            font.weight: 400
            wrapMode: Text.WordWrap
        }
        Flickable {
            id: scroller
            objectName: "sheetBody"
            // Four wider each side than the text column: the ring of a focused field sits 4px outside
            // it, and the title, the body, the cards and the fields all start at the margin.
            x: root.margin - 4
            y: titleText.y + titleText.height + 16
            width: card.width - 2 * root.margin + 8
            height: card.height - y - 16 - footer.height - 24
            contentWidth: width
            contentHeight: body.implicitHeight
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            // A sheet taller than the window scrolls; the bar in the card's margin, always shown while
            // there is more below, is how a student sees there is more to reach.
            ScrollBar.vertical: ScrollBar {
                id: scrollCue
                objectName: "sheetScrollBar"
                parent: scroller.parent
                x: scroller.x + scroller.width + 4
                y: scroller.y
                height: scroller.height
                width: 8
                policy: scroller.contentHeight > scroller.height + 1 ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff
                interactive: true
                contentItem: Rectangle {
                    implicitWidth: 6
                    radius: 3
                    color: root.highContrast ? pal.outline : pal.inkMuted
                    opacity: scrollCue.pressed ? 0.9 : 0.6
                }
                background: Rectangle {
                    radius: 3
                    color: pal.surfaceContainerHighest
                }
            }
            // The ring of a focused field sits 4px outside it; the padding keeps it from being cut.
            Column {
                id: body
                x: 4
                width: scroller.width - 8
                spacing: 16
            }
        }
        Item {
            id: footer
            objectName: "sheetFooter"
            x: root.margin
            width: card.width - 2 * root.margin
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 24
            height: root.stacked ? trailingRow.y + trailingRow.height : 40
            // Hidden until the first fit has run, so the sheet never shows one frame of buttons laid side
            // by side that are about to stack (the fit waits a turn for the buttons' widths).
            property bool fitted: false
            opacity: fitted ? 1 : 0
            function natural(grid) {
                var total = 0
                var count = 0
                for (var i = 0; i < grid.children.length; i++) {
                    var kid = grid.children[i]
                    var wide = kid.implicitWidth > 0 ? kid.implicitWidth : kid.width
                    if (!kid.visible || !(wide > 0))
                        continue
                    total += wide
                    count++
                }
                return count > 0 ? total + 8 * (count - 1) : 0
            }
            function fit() {
                var lead = natural(leadingRow)
                var trail = natural(trailingRow)
                root.stacked = lead + trail + (lead > 0 && trail > 0 ? 8 : 0) > footer.width
                fitted = true
            }
            onWidthChanged: Qt.callLater(fit)
            Component.onCompleted: Qt.callLater(fit)
            // One row while the buttons fit. When they do not, one column, right-aligned, in the order
            // they are written: Cancel on top and the main choice at the bottom.
            Grid {
                id: leadingRow
                x: root.stacked ? footer.width - width : 0
                columns: root.stacked ? 1 : 100
                horizontalItemAlignment: Grid.AlignRight
                spacing: 8
                onChildrenChanged: Qt.callLater(footer.fit)
            }
            Grid {
                id: trailingRow
                x: footer.width - width
                y: root.stacked && leadingRow.height > 0 ? leadingRow.height + 8 : 0
                columns: root.stacked ? 1 : 100
                horizontalItemAlignment: Grid.AlignRight
                spacing: 8
                onChildrenChanged: Qt.callLater(footer.fit)
            }
        }
    }

    Accessible.role: Accessible.Dialog
    Accessible.name: accessName !== "" ? accessName : heading
    // BeforeItem: TextInput swallows Tab, and the window's tab chain leaves the sheet on Backtab.
    Keys.priority: Keys.BeforeItem
    Keys.onTabPressed: (event) => {
        root.cycle(1)
        event.accepted = true
    }
    Keys.onBacktabPressed: (event) => {
        root.cycle(-1)
        event.accepted = true
    }
}
