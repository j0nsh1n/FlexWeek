import QtQuick

// Thin grab zones on the window's edges and corners. The system does the resizing, so snapping and tiling
// keep working. They disappear while the window is maximized or full screen.
Item {
    id: root
    property var bridge
    property bool on: true
    property int edge: 5
    property int corner: 10
    // The Week grid and the homework drawer reach the bottom edge; the right side keeps an 8 px margin. The
    // bottom zones are thinner so they take little of the last row, and nothing sits within `edge` of the
    // right side where a scroll bar or a block could be dragged.
    property int bottomEdge: 3
    readonly property int visibility: Window.window ? Window.window.visibility : Window.Windowed
    enabled: on && visibility !== Window.Maximized && visibility !== Window.FullScreen
    visible: enabled

    component Zone: Item {
        id: zone
        property var bridge
        property int edges: 0
        property int cursor: Qt.SizeHorCursor
        HoverHandler { cursorShape: zone.cursor }
        DragHandler {
            target: null
            onActiveChanged: if (active && zone.bridge) zone.bridge.resizeWindow(zone.edges)
        }
    }

    Zone {
        bridge: root.bridge
        objectName: "resizeTop"
        edges: Qt.TopEdge; cursor: Qt.SizeVerCursor
        x: root.corner; y: 0; width: root.width - 2 * root.corner; height: root.edge
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeBottom"
        edges: Qt.BottomEdge; cursor: Qt.SizeVerCursor
        x: root.corner; y: root.height - root.bottomEdge; width: root.width - 2 * root.corner; height: root.bottomEdge
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeLeft"
        edges: Qt.LeftEdge; cursor: Qt.SizeHorCursor
        x: 0; y: root.corner; width: root.edge; height: root.height - 2 * root.corner
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeRight"
        edges: Qt.RightEdge; cursor: Qt.SizeHorCursor
        x: root.width - root.edge; y: root.corner; width: root.edge; height: root.height - 2 * root.corner
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeTopLeft"
        edges: Qt.TopEdge | Qt.LeftEdge; cursor: Qt.SizeFDiagCursor
        x: 0; y: 0; width: root.corner; height: root.corner
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeTopRight"
        edges: Qt.TopEdge | Qt.RightEdge; cursor: Qt.SizeBDiagCursor
        x: root.width - root.corner; y: 0; width: root.corner; height: root.corner
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeBottomLeft"
        edges: Qt.BottomEdge | Qt.LeftEdge; cursor: Qt.SizeBDiagCursor
        x: 0; y: root.height - root.bottomEdge; width: root.corner; height: root.bottomEdge
    }
    Zone {
        bridge: root.bridge
        objectName: "resizeBottomRight"
        edges: Qt.BottomEdge | Qt.RightEdge; cursor: Qt.SizeFDiagCursor
        x: root.width - root.corner; y: root.height - root.bottomEdge; width: root.corner; height: root.bottomEdge
    }
}
