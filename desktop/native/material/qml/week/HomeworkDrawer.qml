import QtQuick
import components 1.0

// Homework that has no time yet: count, Plan my homework, cards, and the empty state.
Rectangle {
    id: drawer
    // A card's menu is open: keys that would change the week behind it wait (J21 zoom).
    readonly property bool menuOpen: cardMenu.open
    property var bridge
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    property bool phone: false
    property bool passive: false
    signal cardMoved(point scene)
    signal cardDropped(string blockId, point scene)
    signal cardDragStarted(string title)

    readonly property int count: bridge ? bridge.week.homeworkCount : 0
    readonly property int listed: bridge ? bridge.week.listedCount : 0
    readonly property bool allTimed: bridge ? bridge.week.allTimed : true
    readonly property string leftover: bridge ? bridge.week.leftoverWords : ""
    property alias planButton: planButton

    M3Palette { id: m3; theme: drawer.theme }

    color: m3.panelSurface
    radius: drawer.phone ? 0 : m3.cornerFor(16)
    border.width: drawer.phone ? 0 : (drawer.highContrast ? 1.5 : 1)
    border.color: drawer.highContrast ? m3.outline : m3.outlineVariant
    clip: true
    implicitHeight: header.implicitHeight + (count > 0 ? list.contentHeight + 44 : empty.implicitHeight + 64)

    Rectangle {
        visible: drawer.phone
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: drawer.highContrast ? 1.5 : 1
        color: drawer.highContrast ? m3.outline : m3.outlineVariant
    }

    Column {
        id: header
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 16
        spacing: 12

        Row {
            width: parent.width
            spacing: 8
            Text {
                objectName: "homeworkHeading"
                width: parent.width - badge.width - parent.spacing
                anchors.verticalCenter: parent.verticalCenter
                text: "No time yet · drag onto a day"
                color: m3.inkSurface
                wrapMode: Text.WordWrap
                font.family: M3Font.family
                font.pixelSize: M3Font.px(15)
                font.weight: 600
            }
            Rectangle {
                id: badge
                objectName: "homeworkBadge"
                anchors.verticalCenter: parent.verticalCenter
                width: Math.max(24, countText.implicitWidth + 12)
                height: 24
                radius: 12
                color: m3.primaryContainer
                Text {
                    id: countText
                    objectName: "homeworkCount"
                    anchors.centerIn: parent
                    text: String(drawer.listed)
                    color: m3.inkPrimaryContainer
                    font.family: M3Font.family
                    font.pixelSize: M3Font.px(12)
                    font.weight: 600
                }
                Accessible.role: Accessible.StaticText
                Accessible.name: drawer.listed === 1 ? "1 homework needs a time" : drawer.listed + " homework need a time"
            }
        }

        Button {
            id: planButton
            objectName: "planHomework"
            width: parent.width
            theme: drawer.theme
            density: drawer.density
            reduceMotion: drawer.reduceMotion
            highContrast: drawer.highContrast
            kind: enabled ? "filled" : "text"
            mutedWhenDisabled: true
            icon: "auto_awesome"
            text: drawer.bridge ? drawer.bridge.week.planLabel : "Plan my homework"
            accessName: text
            enabled: drawer.bridge ? drawer.bridge.week.canPlan : false
            activeFocusOnTab: enabled && !drawer.passive
            onClicked: drawer.bridge.week.plan()
        }
    }

    Flickable {
        id: scroller
        objectName: "homeworkScroller"
        visible: drawer.count > 0
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: header.bottom
        anchors.bottom: parent.bottom
        anchors.margins: 16
        anchors.topMargin: 12
        contentHeight: list.contentHeight
        clip: true
        boundsBehavior: Flickable.StopAtBounds

        function reveal(itemY, itemHeight) {
            if (itemY < contentY)
                contentY = itemY
            else if (itemY + itemHeight > contentY + height)
                contentY = itemY + itemHeight - height
        }

        Column {
            id: list
            readonly property real contentHeight: implicitHeight
            width: scroller.width
            spacing: 8

            Repeater {
                id: homeworkRows
                objectName: "homeworkRows"
                model: drawer.bridge ? drawer.bridge.week.homework : 0

                HomeworkCard {
                    id: homeworkCard
                    objectName: "homeworkCard"
                    passive: drawer.passive
                    width: list.width
                    theme: drawer.theme
                    density: drawer.density
                    reduceMotion: drawer.reduceMotion
                    highContrast: drawer.highContrast
                    title: model.title
                    detail: model.detail
                    focused: model.focused
                    tag: model.tag
                    tagKind: model.tagKind
                    reason: model.reason
                    onDragStarted: drawer.cardDragStarted(model.title)
                    onDragMoved: (scene) => drawer.cardMoved(scene)
                    onDropped: (scene) => drawer.cardDropped(model.blockId, scene)
                    onOpened: if (drawer.bridge && drawer.bridge.sheets) drawer.bridge.sheets.editHomework(model.assignmentId)
                    onMenuAsked: (mx, my) => drawer.openCardMenu(homeworkCard, model, mx, my)
                    onActivated: drawer.bridge.week.planOne(model.assignmentId)
                    onActiveFocusChanged: if (activeFocus) scroller.reveal(y, height)
                }
            }

            Text {
                objectName: "homeworkLeftover"
                visible: text !== ""
                width: list.width
                text: drawer.leftover
                color: m3.inkMuted
                wrapMode: Text.WordWrap
                font.family: M3Font.family
                font.pixelSize: M3Font.px(13)
                font.weight: 400
            }
        }
    }

    Column {
        id: empty
        objectName: "homeworkEmpty"
        visible: drawer.count === 0
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: header.bottom
        anchors.margins: 16
        anchors.topMargin: 32
        spacing: 8
        M3Icon {
            objectName: "homeworkEmptyIcon"
            visible: drawer.allTimed && drawer.leftover === ""
            anchors.horizontalCenter: parent.horizontalCenter
            name: "task_alt"
            width: 36
            height: 36
            color: m3.primary
        }
        Text {
            objectName: "homeworkEmptyText"
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            text: drawer.leftover !== "" ? drawer.leftover : (drawer.bridge ? drawer.bridge.week.timeWords : "Everything has a time.")
            color: m3.inkMuted
            font.family: M3Font.family
            font.pixelSize: M3Font.px(14)
            font.weight: 400
        }
    }

    property Item menuOriginItem: null
    property var menuTargetModel: null

    function openCardMenu(item, cardModel, mx, my) {
        menuOriginItem = item
        menuTargetModel = {
            blockId: cardModel.blockId,
            assignmentId: cardModel.assignmentId
        }
        var mapped = item.mapToItem(drawer, mx, my)
        var menuX = Math.max(8, Math.min(mapped.x, drawer.width - cardMenu.width - 8))
        var menuY = Math.max(8, Math.min(mapped.y, drawer.height - cardMenu.height - 8))
        cardMenu.x = menuX
        cardMenu.y = menuY
        cardMenu.entries = [
            { label: "Edit", icon: "edit_note" },
            { label: "Place now", icon: "schedule" },
            { label: "Mark finished", icon: "check" },
            { label: "Delete", icon: "close" }
        ]
        cardMenu.cursor = 0
        cardMenu.open = true
        cardMenu.forceActiveFocus()
    }

    function closeCardMenu() {
        if (!cardMenu.open && !menuOriginItem && !menuTargetModel)
            return
        cardMenu.open = false
        var origin = menuOriginItem
        menuOriginItem = null
        menuTargetModel = null
        if (origin && origin.visible)
            origin.forceActiveFocus()
    }

    FocusScope {
        id: cardMenuOverlay
        anchors.fill: parent
        z: 50
        visible: cardMenu.open
        enabled: cardMenu.open

        Rectangle {
            id: cardMenuDim
            anchors.fill: parent
            color: "transparent"
            // Takes the tap, so a click outside the menu only closes it: the card under it does not open.
            TapHandler {
                enabled: cardMenu.open
                gesturePolicy: TapHandler.WithinBounds
                onTapped: drawer.closeCardMenu()
            }
        }

        Menu {
            id: cardMenu
            objectName: "cardMenu"
            open: false
            focus: true
            activeFocusOnTab: activeFocus || (open && !drawer.passive)
            onActiveFocusChanged: {
                if (!activeFocus && open)
                    drawer.closeCardMenu()
            }
            theme: drawer.theme
            density: drawer.density
            reduceMotion: drawer.reduceMotion
            highContrast: drawer.highContrast
            onChosen: (index, label) => {
                var target = drawer.menuTargetModel
                drawer.closeCardMenu()
                if (!drawer.bridge || !target)
                    return
                if (label === "Edit") {
                    if (drawer.bridge.sheets)
                        drawer.bridge.sheets.editHomework(target.assignmentId)
                } else if (label === "Place now") {
                    drawer.bridge.week.planOne(target.assignmentId)
                } else if (label === "Mark finished") {
                    drawer.bridge.week.toggleDone(target.assignmentId)
                } else if (label === "Delete") {
                    if (drawer.bridge.sheets) {
                        if (drawer.bridge.sheets.askDeleteHomework)
                            drawer.bridge.sheets.askDeleteHomework(target.assignmentId)
                        else
                            drawer.bridge.sheets.askDeleteUnfinished(target.assignmentId)
                    }
                }
            }
            onDismissed: drawer.closeCardMenu()
        }
    }
}
