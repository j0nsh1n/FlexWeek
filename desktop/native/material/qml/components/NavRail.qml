import QtQuick

Item {
    id: root
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    default property alias destinations: slots.data
    // The corner above the destinations (the logo when FlexWeek draws its own window bar). Stays out of place().
    property alias header: headerSlot.data
    property int headerHeight: 0

    implicitWidth: 80
    implicitHeight: 320
    width: 80

    M3Palette { id: palette; theme: root.theme }

    Rectangle {
        anchors.fill: parent
        color: palette.panelSurface
    }
    Rectangle {
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: root.highContrast ? 1.5 : 1
        color: palette.outlineVariant
    }

    Item {
        id: headerSlot
        width: parent.width
        height: root.headerHeight
        visible: root.headerHeight > 0
    }

    Item {
        id: slots
        anchors.fill: parent
        onChildrenChanged: root.place()
    }

    function place() {
        var rest = []
        var pinned = []
        for (var i = 0; i < slots.children.length; i++) {
            var child = slots.children[i]
            if (child.pinned)
                pinned.push(child)
            else
                rest.push(child)
        }
        var y = 12 + root.headerHeight
        for (var r = 0; r < rest.length; r++) {
            var item = rest[r]
            item.x = (width - item.width) / 2
            item.y = y
            y += item.height + (item.railGap !== undefined ? item.railGap : 4)
        }
        var bottom = height - 12
        for (var p = pinned.length - 1; p >= 0; p--) {
            var foot = pinned[p]
            foot.x = (width - foot.width) / 2
            bottom -= foot.height
            foot.y = bottom
            bottom -= 4
        }
    }

    // A larger text size makes each destination taller.
    Connections {
        target: M3Font
        function onScaleChanged() { Qt.callLater(root.place) }
    }
    onHeaderHeightChanged: place()
    onWidthChanged: place()
    onHeightChanged: place()
    Component.onCompleted: place()
}
