import QtQuick
import QtQuick.Layouts
import components 1.0
import "views"
import "account"
import "focus"
import "sheets"

Item {
    id: root
    objectName: "materialShell"
    // Set before the shell is created. A context property was null by the time these bindings ran.
    property var bridge
    readonly property bool phone: width < 768
    // FlexWeek draws its own window bar (the switch in Settings is off). Chosen when the window was built.
    readonly property bool ownBar: bridge ? bridge.ownBar : false
    // Focus and the sign-in layer have no header, so they get a slim strip with the same buttons.
    readonly property bool slimBar: focusOpen || accountLayer.active
    readonly property var theme: bridge ? bridge.theme : ({})
    readonly property string density: bridge ? bridge.density : "comfortable"
    readonly property bool reduceMotion: bridge ? bridge.reduceMotion : false
    readonly property bool highContrast: bridge ? bridge.highContrast : false
    readonly property int enterMs: Motion.fade(300, false)
    Binding { target: Motion; property: "pace"; value: root.bridge ? root.bridge.motionPace : 1 }
    Binding { target: Motion; property: "reach"; value: root.bridge ? root.bridge.motionReach : 1 }
    Binding {
        target: M3Font
        property: "scale"
        value: root.theme && root.theme.typeScale ? root.theme.typeScale : 1
    }
    Binding {
        target: M3Font
        property: "bodyName"
        value: root.theme && root.theme.fontFamily ? root.theme.fontFamily : "Inter"
    }
    Binding {
        target: M3Font
        property: "headingName"
        value: root.theme && root.theme.headingFamily ? root.theme.headingFamily : "Inter"
    }
    Binding {
        target: WeekStart
        property: "firstDay"
        value: root.bridge ? root.bridge.firstWeekday : 0
    }
    readonly property bool typing: sheetHost.active || _field(Window.activeFocusItem)
    // The Focus screen covers the window. The number keys, Z and Esc belong to it while it is open.
    readonly property bool focusOpen: bridge ? bridge.focus.open : false
    readonly property bool settingsPromptOpen: bridge && bridge.screen === "settings" && bridge.settingsBridge
        ? bridge.settingsBridge.promptOpen : false
    // Set by the window while one of its own dialogs (Help) is up over this one: its keys are not ours,
    // and a Shortcut here still fires with that dialog active, so Esc never reached it.
    property bool widgetsDialogOpen: false
    // A Week or Day block menu, or a block held by the mouse: a view change or a new week under it left the
    // menu open on a block no longer shown, and a held block carried to another week.
    readonly property bool gridHeld: bridge !== undefined && bridge !== null
        && ((bridge.screen === "week" && (weekView.menuOpen || weekView.handing))
            || (bridge.screen === "day" && (dayView.menuOpen || dayView.handing)))
    // An alarm is ringing: Material's ring screen is over everything.
    readonly property bool ringOpen: bridge !== undefined && bridge !== null && bridge.ring !== undefined && bridge.ring.open
    readonly property bool modalActive: typing || focusOpen || accountLayer.active || settingsPromptOpen
        || widgetsDialogOpen || datePicker.open || gridHeld || ringOpen || addMenu.open

    function _field(item) {
        while (item) {
            if (item instanceof TextInput || item instanceof TextEdit)
                return true
            item = item.parent
        }
        return false
    }

    function focusDestination() {
        var item = navWeekRail
        if (bridge.screen === "day")
            item = phone ? navDayBar : navDayRail
        else if (bridge.screen === "week")
            item = phone ? navWeekBar : navWeekRail
        else if (bridge.screen === "month")
            item = phone ? navMonthPhone : navMonthRail
        else if (bridge.screen === "myday")
            item = phone ? navMyDayBar : navMyDayRail
        else
            item = phone ? navSettingsBar : navSettingsRail
        item.forceActiveFocus()
    }

    // After Plan, an Undo, a redo or the notice's Undo the keyboard returns to the screen the student
    // is on: the block acted on when it still exists, else the screen itself, never the stage.
    // "kept" means the block the keyboard was on before it left the hours (the notice's Undo).
    function keyboardBackToScreen(blockId) {
        if (!bridge)
            return
        if (bridge.screen === "week")
            weekView.focusWeek(blockId === "kept" ? weekView.keptBlockId() : blockId)
        else if (bridge.screen === "day")
            dayView.focusDay(blockId === "kept" ? dayView.keptBlockId() : blockId)
        else
            title.forceActiveFocus()
    }

    // T: today in the view you are on (Week, Day, Month); My day and Settings open Day, which opens on today.
    function goToday() {
        if (bridge.screen === "week")
            bridge.week.today()
        else if (bridge.screen === "day")
            bridge.day.today()
        else if (bridge.screen === "month")
            bridge.month.today()
        else
            bridge.showPage("day")
    }

    // J and K: the next or previous week, day or month, whichever is shown.
    function step(direction) {
        if (bridge.screen === "week")
            direction > 0 ? bridge.week.next() : bridge.week.previous()
        else if (bridge.screen === "day")
            direction > 0 ? bridge.day.nextDay() : bridge.day.previousDay()
        else if (bridge.screen === "month")
            direction > 0 ? bridge.month.nextMonth() : bridge.month.previousMonth()
    }

    function toggleAddMenu(fab) {
        addMenu.fab = fab
        addMenu.cursor = 0
        addMenu.open = !addMenu.open
        if (addMenu.open)
            addMenu.forceActiveFocus()
    }

    // The letter keys, behind Letter keys. True when `key` is one of them and did its work.
    function letterKey(key) {
        if (key === Qt.Key_T)
            goToday()
        else if (key === Qt.Key_D)
            bridge.showPage("day")
        else if (key === Qt.Key_W)
            bridge.showPage("week")
        else if (key === Qt.Key_M)
            bridge.showPage("month")
        else if (key === Qt.Key_J)
            step(1)
        else if (key === Qt.Key_K)
            step(-1)
        else if (key === Qt.Key_C)
            bridge.addHomework()
        else if (key === Qt.Key_P)
            bridge.plan()
        else if (key === Qt.Key_Z)
            bridge.undo()
        else if (key === Qt.Key_F)
            bridge.focus.show()
        else
            return false
        return true
    }

    function takeKey(event) {
        if (modalActive)
            return
        var key = event.key
        // A letter key is the bare key: with Shift, Ctrl, Alt or Meta it is another shortcut.
        var bare = !(event.modifiers & (Qt.ShiftModifier | Qt.ControlModifier | Qt.MetaModifier | Qt.AltModifier))
        // 1 to 5 and the letters answer to their own Settings switches.
        var numbers = bridge.shortcuts !== false
        var letters = bridge.letterKeys === true
        if (letters && bare && letterKey(key)) {
            event.accepted = true
            return
        }
        if (numbers && key === Qt.Key_1)
            bridge.showPage("day")
        else if (numbers && key === Qt.Key_2)
            bridge.showPage("week")
        else if (numbers && key === Qt.Key_3)
            bridge.showPage("month")
        else if (numbers && key === Qt.Key_4)
            bridge.showPage("myday")
        else if (numbers && key === Qt.Key_5)
            bridge.showPage("settings")
        else if (numbers && key === Qt.Key_Escape)
            focusDestination()
        else
            return
        event.accepted = true
    }

    focus: true
    Keys.onPressed: (event) => takeKey(event)

    Rectangle {
        anchors.fill: parent
        color: root.theme.surface
    }

    onFocusOpenChanged: {
        if (focusOpen)
            return
        if (!insideShellRow(Window.activeFocusItem))
            focusDestination()
    }

    readonly property bool sheetOpen: sheetHost.active
    // A block tells the shell where it was clicked, so the second click of a double-click goes nowhere.
    function holdAt(scenePoint) { sheetHost.holdAt(scenePoint) }
    onSheetOpenChanged: {
        if (sheetOpen)
            return
        Qt.callLater(function () {
            if (sheetHost.active || root.focusOpen)
                return
            if (!insideShellRow(Window.activeFocusItem))
                focusDestination()
        })
    }

    function insideShellRow(item) {
        while (item) {
            if (item === shellRow)
                return true
            item = item.parent
        }
        return false
    }

    Row {
        id: shellRow
        anchors.fill: parent
        spacing: 0
        visible: !accountLayer.active
        enabled: !root.focusOpen && !sheetHost.active

        NavRail {
            id: rail
            objectName: root.phone ? "" : "materialRail"
            visible: !root.phone
            enabled: !root.settingsPromptOpen
            width: root.phone ? 0 : 80
            height: parent.height
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            headerHeight: root.ownBar ? 64 : 0
            header: Item {
                id: logoCorner
                objectName: "materialLogo"
                anchors.fill: parent
                activeFocusOnTab: true
                Accessible.role: Accessible.Button
                Accessible.name: "About FlexWeek"
                Accessible.focusable: true
                Accessible.onPressAction: root.bridge.sheets.openAbout()
                Keys.onPressed: (event) => {
                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter || event.key === Qt.Key_Space) {
                        root.bridge.sheets.openAbout()
                        event.accepted = true
                    }
                }
                M3Palette { id: logoPalette; theme: root.theme }
                M3FocusRing {
                    anchors.centerIn: parent
                    width: 48
                    height: 48
                    ring: logoPalette.focusRing
                    ringRadius: 12
                }
                Image {
                    anchors.centerIn: parent
                    width: 32
                    height: 32
                    source: Qt.resolvedUrl("icons/logo.png")
                    sourceSize.width: 64
                    sourceSize.height: 64
                    smooth: true
                    asynchronous: false
                }
                HoverHandler { cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: root.bridge.sheets.openAbout() }
                DragHandler {
                    target: null
                    onActiveChanged: if (active) root.bridge.moveWindow()
                }
            }

            Fab {
                id: railFab
                objectName: root.phone ? "" : "materialFab"
                visible: !root.phone
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "add"
                accessName: "Add"
                onClicked: root.toggleAddMenu(railFab)
            }

            NavDestination {
                id: navDayRail
                objectName: root.phone ? "" : "navDay"
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "calendar_view_day"
                label: "Day"
                accessName: "Day"
                selected: bridge.screen === "day"
                onActivated: bridge.showPage("day")
            }

            NavDestination {
                id: navWeekRail
                objectName: root.phone ? "" : "navWeek"
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "calendar_view_week"
                label: "Week"
                accessName: "Week"
                selected: bridge.screen === "week"
                onActivated: bridge.showPage("week")
            }

            NavDestination {
                id: navMonthRail
                objectName: root.phone ? "" : "navMonth"
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "calendar_month"
                label: "Month"
                accessName: "Month"
                selected: bridge.screen === "month"
                onActivated: bridge.showPage("month")
            }

            NavDestination {
                id: navMyDayRail
                objectName: root.phone ? "" : "navMyDay"
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "task_alt"
                label: "My day"
                accessName: "My day"
                selected: bridge.screen === "myday"
                onActivated: bridge.showPage("myday")
            }

            NavDestination {
                id: navSettingsRail
                objectName: root.phone ? "" : "navSettings"
                pinned: true
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "settings"
                label: "Settings"
                accessName: "Settings"
                selected: bridge.screen === "settings"
                onActivated: bridge.showPage("settings")
            }
        }

        Item {
            id: body
            width: parent.width - (root.phone ? 0 : rail.width)
            height: parent.height

            Rectangle {
                id: topBar
                objectName: "materialTop"
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                height: 64
                color: topPalette.surface
                M3Palette { id: topPalette; theme: root.theme }

                Rectangle {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    height: root.highContrast ? 1.5 : 1
                    color: topPalette.outlineVariant
                }

                Text {
                    id: title
                    objectName: "materialTitle"
                    anchors.left: parent.left
                    anchors.leftMargin: 20
                    anchors.verticalCenter: parent.verticalCenter
                    // With the own bar the title is only as wide as its words, so the empty stretch after
                    // them can move the window; with the system bar it reaches the tools as before.
                    width: root.ownBar ? Math.min(implicitWidth, Math.max(0, tools.x - 12 - x))
                                       : Math.max(0, tools.x - 12 - x)
                    text: bridge.title
                    color: topPalette.inkSurface
                    font.family: M3Font.heading
                    font.pixelSize: M3Font.px(22)
                    font.weight: 600
                    elide: Text.ElideRight
                    verticalAlignment: Text.AlignVCenter
                    // Week and Month titles open the Go to date month, so they are Tab stops. Day and My day
                    // hand keyboard focus here when the item holding it goes away (the Now card), so focus
                    // stays on the page and the next Tab moves on from the top.
                    readonly property bool pickable: bridge.screen === "week" || bridge.screen === "month"
                    activeFocusOnTab: pickable
                    Accessible.role: pickable ? Accessible.Button : Accessible.Heading
                    Accessible.name: text
                    Accessible.description: pickable ? "Opens a month to go to a date" : ""
                    Accessible.focusable: true
                    Accessible.onPressAction: if (pickable) title.openPicker()

                    function openPicker() {
                        var source = bridge.screen === "week" ? bridge.week : bridge.month
                        if (source)
                            datePicker.show(source.pickerAnchor(), source.todayIso())
                    }

                    HoverHandler {
                        enabled: title.pickable
                        cursorShape: Qt.PointingHandCursor
                    }
                    TapHandler {
                        enabled: title.pickable
                        gesturePolicy: TapHandler.WithinBounds
                        onTapped: title.openPicker()
                    }
                    Keys.onPressed: (event) => {
                        if (title.pickable && (event.key === Qt.Key_Return || event.key === Qt.Key_Enter
                                               || event.key === Qt.Key_Space)) {
                            title.openPicker()
                            event.accepted = true
                        }
                    }
                    // Qt moves on with Tab only from a Tab stop; from here it would start over at the rail.
                    Keys.onTabPressed: (event) => {
                        var next = title.nextItemInFocusChain(true)
                        if (next)
                            next.forceActiveFocus(Qt.TabFocusReason)
                        event.accepted = true
                    }
                    Keys.onBacktabPressed: (event) => {
                        var previous = title.nextItemInFocusChain(false)
                        if (previous)
                            previous.forceActiveFocus(Qt.BacktabFocusReason)
                        event.accepted = true
                    }

                    M3Palette { id: titlePalette; theme: root.theme }
                    M3FocusRing {
                        x: -8
                        anchors.verticalCenter: parent.verticalCenter
                        width: Math.min(title.paintedWidth, title.width) + 16
                        height: title.paintedHeight + 12
                        ring: titlePalette.focusRing
                        ringRadius: 8
                    }
                }

                Row {
                    id: tools
                    anchors.right: parent.right
                    anchors.rightMargin: 12 + (root.ownBar ? chrome.width : 0)
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6
                    enabled: !root.settingsPromptOpen

                    Rectangle {
                        id: weekNavCapsule
                        objectName: "weekNavCapsule"
                        visible: bridge.screen === "week"
                        anchors.verticalCenter: parent.verticalCenter
                        height: 36
                        width: weekNavRow.implicitWidth + 8
                        radius: topPalette.cornerFor(18)
                        color: topPalette.cardSurface
                        border.width: root.highContrast ? 1.5 : 1
                        border.color: root.highContrast ? topPalette.outline : topPalette.outlineVariant

                        Row {
                            id: weekNavRow
                            anchors.centerIn: parent
                            spacing: 0

                            IconButton {
                                objectName: "weekPrevious"
                                visible: bridge.screen === "week"
                                small: true
                                anchors.verticalCenter: parent.verticalCenter
                                theme: root.theme
                                density: root.density
                                reduceMotion: root.reduceMotion
                                highContrast: root.highContrast
                                icon: "chevron_left"
                                accessName: "Previous week"
                                onClicked: bridge.week.previous()
                            }

                            Button {
                                objectName: "weekToday"
                                visible: bridge.screen === "week"
                                height: 32
                                anchors.verticalCenter: parent.verticalCenter
                                theme: root.theme
                                density: root.density
                                reduceMotion: root.reduceMotion
                                highContrast: root.highContrast
                                kind: "text"
                                text: "Today"
                                accessName: "Go to today"
                                onClicked: bridge.week.today()
                            }

                            IconButton {
                                objectName: "weekNext"
                                visible: bridge.screen === "week"
                                small: true
                                anchors.verticalCenter: parent.verticalCenter
                                theme: root.theme
                                density: root.density
                                reduceMotion: root.reduceMotion
                                highContrast: root.highContrast
                                icon: "chevron_right"
                                accessName: "Next week"
                                onClicked: bridge.week.next()
                            }
                        }
                    }

                    Rectangle {
                        id: clockPill
                        objectName: "materialClockPill"
                        // The own bar's buttons fill the header at the smallest window width.
                        visible: !root.ownBar || root.width >= 900
                        anchors.verticalCenter: parent.verticalCenter
                        height: 36
                        width: clockText.implicitWidth + 24
                        radius: topPalette.cornerFor(18)
                        color: topPalette.cardSurface
                        border.width: root.highContrast ? 1.5 : 1
                        border.color: root.highContrast ? topPalette.outline : topPalette.outlineVariant

                        Text {
                            id: clockText
                            objectName: "materialClock"
                            anchors.centerIn: parent
                            text: bridge.clockText
                            color: topPalette.inkSurface
                            font.family: M3Font.family
                            font.pixelSize: M3Font.px(14)
                            font.weight: 600
                        }
                    }

                    IconButton {
                        id: navMonthPhone
                        objectName: root.phone ? "navMonth" : ""
                        visible: root.phone
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        icon: "calendar_month"
                        accessName: "Month"
                        onClicked: bridge.showPage("month")
                    }

                    Button {
                        objectName: "materialRetrySave"
                        visible: bridge.retryShown
                        enabled: bridge.retryEnabled && !root.settingsPromptOpen
                        anchors.verticalCenter: parent.verticalCenter
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        kind: "tonal"
                        text: "Retry save"
                        accessName: "Retry save"
                        onClicked: bridge.retrySave()
                    }

                    IconButton {
                        objectName: "materialUndo"
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        icon: "undo"
                        accessName: "Undo"
                        enabled: bridge.canUndo && !root.settingsPromptOpen
                        onClicked: bridge.undo()
                    }

                    IconButton {
                        objectName: "materialRedo"
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        icon: "redo"
                        accessName: "Redo"
                        enabled: bridge.canRedo && !root.settingsPromptOpen
                        onClicked: bridge.redo()
                    }

                    IconButton {
                        objectName: "materialMore"
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        icon: "more_vert"
                        accessName: "More"
                        enabled: !root.settingsPromptOpen
                        onClicked: bridge.openMore()
                    }
                }
            }

            Item {
                id: stage
                objectName: "materialStage"
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: topBar.bottom
                anchors.bottom: root.phone ? bar.top : parent.bottom
                // The resize zones own the outer 5 px, so no page control sits under them.
                anchors.rightMargin: root.ownBar ? resizeEdges.edge : 0
                anchors.bottomMargin: root.ownBar && !root.phone ? resizeEdges.edge : 0
                opacity: 1

                StackLayout {
                    id: pages
                    anchors.fill: parent
                    currentIndex: bridge.pageIndex

                    DayView {
                        id: dayView
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        bridge: root.bridge
                        phone: root.phone
                        pageHeading: title
                    }
                    WeekView {
                        id: weekView
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        bridge: root.bridge
                        phone: root.phone
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                    }
                    MonthView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        bridge: root.bridge
                        phone: root.phone
                    }
                    MyDayView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        bridge: root.bridge
                        phone: root.phone
                        pageHeading: title
                    }
                    SettingsView { Layout.fillWidth: true; Layout.fillHeight: true; bridge: root.bridge }
                }

                NumberAnimation {
                    id: enter
                    target: stage
                    property: "opacity"
                    from: 0
                    to: 1
                    duration: root.enterMs
                    easing.type: Easing.BezierSpline
                    easing.bezierCurve: [0.2, 0, 0, 1, 1, 1]
                }
            }

            NavBar {
                id: bar
                objectName: root.phone ? "materialBar" : ""
                visible: root.phone
                enabled: !root.settingsPromptOpen
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                width: parent.width
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast

                NavDestination {
                    id: navDayBar
                    objectName: root.phone ? "navDay" : ""
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    icon: "calendar_view_day"
                    label: "Today"
                    accessName: "Day"
                    selected: bridge.screen === "day"
                    onActivated: bridge.showPage("day")
                }

                NavDestination {
                    id: navWeekBar
                    objectName: root.phone ? "navWeek" : ""
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    icon: "calendar_view_week"
                    label: "Week"
                    accessName: "Week"
                    selected: bridge.screen === "week"
                    onActivated: bridge.showPage("week")
                }

                NavDestination {
                    id: navMyDayBar
                    objectName: root.phone ? "navMyDay" : ""
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    icon: "task_alt"
                    label: "My day"
                    accessName: "My day"
                    selected: bridge.screen === "myday"
                    onActivated: bridge.showPage("myday")
                }

                NavDestination {
                    id: navSettingsBar
                    objectName: root.phone ? "navSettings" : ""
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    icon: "settings"
                    label: "Settings"
                    accessName: "Settings"
                    selected: bridge.screen === "settings"
                    onActivated: bridge.showPage("settings")
                }
            }

            Fab {
                id: phoneFab
                objectName: root.phone ? "materialFab" : ""
                visible: root.phone
                enabled: !root.settingsPromptOpen
                z: 2
                anchors.right: parent.right
                anchors.rightMargin: 16
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 96
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                icon: "add"
                accessName: "Add"
                onClicked: root.toggleAddMenu(phoneFab)
            }

            // Add homework or Add fixed time, from the Add button on every screen.
            Menu {
                id: addMenu
                objectName: "addMenu"
                open: false
                z: 4
                accessName: "Add"
                property Item fab: null
                entries: [
                    { label: "Add homework", icon: "add" },
                    { label: "Add fixed time", icon: "schedule" }
                ]
                x: root.phone ? parent.width - width - 16 : 88
                y: {
                    if (!fab)
                        return 0
                    var spot = fab.mapToItem(parent, 0, 0)
                    return root.phone ? Math.max(8, spot.y - height - 8) : spot.y + fab.height + 8
                }
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                onChosen: (index, label) => {
                    var fabItem = addMenu.fab
                    open = false
                    if (fabItem)
                        fabItem.forceActiveFocus()
                    if (index === 0)
                        bridge.addHomework()
                    else
                        bridge.addFixedTime()
                }
                onDismissed: if (fab) fab.forceActiveFocus()
                onActiveFocusChanged: if (!activeFocus && open) open = false
            }

            // Go to date: a month under the Week or Month title.
            DatePicker {
                id: datePicker
                objectName: "datePicker"
                z: 5
                anchors.fill: parent
                anchors.topMargin: topBar.height
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                onPicked: (iso) => {
                    if (bridge.screen === "week")
                        bridge.week.goToDate(iso)
                    else
                        bridge.month.goToDate(iso)
                }
                onClosed: title.forceActiveFocus()
                readonly property string screenShown: bridge.screen
                onScreenShownChanged: open = false
            }

            Rectangle {
                id: alertStrip
                objectName: "materialAlertStrip"
                visible: bridge.alertText !== ""
                z: 3
                // Above the snackbar, so it never covers the day names or the top bar.
                // Just above the notice while it shows (it grows with wrapped lines), else where the notice sits.
                anchors.bottom: parent.bottom
                anchors.bottomMargin: (root.phone ? 96 : 24)
                    + (materialSnackbar.visible ? materialSnackbar.height + 12 : 48 + 12)
                anchors.horizontalCenter: parent.horizontalCenter
                width: Math.min(parent.width - 32, 560)
                height: stripRow.implicitHeight + 24
                radius: 12
                color: stripPalette.secondaryContainer
                border.width: 1
                border.color: stripPalette.outlineVariant
                M3Palette { id: stripPalette; theme: root.theme }
                Row {
                    id: stripRow
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.margins: 16
                    spacing: 12
                    Text {
                        id: stripText
                        objectName: "alertStripText"
                        width: parent.width - gotIt.width - parent.spacing
                        anchors.verticalCenter: parent.verticalCenter
                        text: bridge.alertText
                        color: stripPalette.inkSecondaryContainer
                        font.family: M3Font.family
                        font.pixelSize: M3Font.px(14)
                        wrapMode: Text.WordWrap
                        Accessible.role: Accessible.StaticText
                        Accessible.name: text
                    }
                    Button {
                        id: gotIt
                        objectName: "alertStripDismiss"
                        anchors.verticalCenter: parent.verticalCenter
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        kind: "filled"
                        text: "Got it"
                        accessName: "Got it"
                        onClicked: bridge.dismissAlert()
                    }
                }
            }

            // Reminders kept on screen, newest on top, above the focus strip and the notices. On a computer
            // they sit in the bottom right corner, so the days and hours they remind about stay in view.
            Column {
                id: reminderCards
                objectName: "materialReminderCards"
                z: 3
                visible: cardRepeater.count > 0
                anchors.bottom: parent.bottom
                anchors.bottomMargin: (root.phone ? 96 : 16)
                    + (materialSnackbar.visible ? materialSnackbar.height + 12 : 0)
                    + (bridge.sheets && bridge.sheets.notice ? 64 + 12 : 0)
                    + (alertStrip.visible ? alertStrip.height + 12 : 0)
                // Centred on a phone; on a computer 16 px in from the right edge.
                x: root.phone ? (parent.width - width) / 2 : parent.width - width - 16
                spacing: 12
                Repeater {
                    id: cardRepeater
                    model: bridge.reminderCards
                    ReminderCard {
                        required property var modelData
                        objectName: "reminderCard"
                        maxWidth: root.phone ? reminderCards.parent.width - 32 : 288
                        theme: root.theme
                        density: root.density
                        reduceMotion: root.reduceMotion
                        highContrast: root.highContrast
                        title: modelData.title
                        body: modelData.body
                        onSnoozed: bridge.snoozeReminder(modelData.key)
                        onClosed: bridge.closeReminder(modelData.key)
                    }
                }
            }

            Snackbar {
                id: materialSnackbar
                // Never wider than the page; long or several-line notices wrap and the bar grows.
                maxWidth: Math.max(240, parent.width - 48)
                objectName: "materialSnackbar"
                // The Focus screen covers this one; it shows the notice itself while it is open.
                visible: bridge.snackText !== "" && !root.focusOpen
                z: 3
                message: bridge.snackText
                // Undo shows the seconds left; a screen reader says "UNDO" and no number.
                actionText: bridge.snackAction === "UNDO" ? "Undo " + bridge.snackSeconds : bridge.snackAction
                accessActionText: bridge.snackAction
                fraction: bridge.snackFraction
                onActionClicked: if (bridge.snackAction !== "") bridge.snackActed()
                // Undo pressed by keyboard: the keyboard returns to the week it undid, not to nothing.
                onFocusReleased: root.keyboardBackToScreen("kept")
                onPauseRequested: if (bridge) bridge.pauseSnack()
                onResumeRequested: if (bridge) bridge.resumeSnack()
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                anchors.bottomMargin: root.phone ? 96 : 24
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
            }

            Connections {
                target: bridge && bridge.week ? bridge.week : null
                function onPlanFinished() {
                    Qt.callLater(function() {
                        // The week, not the snackbar or Plan: its Undo is a Tab away, and Ctrl+Z works from
                        // the week. Plan places several blocks, so no single one takes the keyboard.
                        root.keyboardBackToScreen("")
                    })
                }
            }
        }
    }

    FocusScreen {
        id: focusOverlay
        anchors.fill: parent
        bridge: root.bridge
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
    }

    SheetHost {
        id: sheetHost
        z: 30
        bridge: root.bridge
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        phone: root.phone
        onRestoreFocus: root.focusDestination()
    }

    RingScreen {
        id: ringScreen
        z: 40
        bridge: root.bridge
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        phone: root.phone
        onRestoreFocus: root.focusDestination()
    }

    // A clock tick also emits changed. The enter animation follows the screen only.
    property string shownScreen: bridge.screen
    onShownScreenChanged: enter.restart()

    Shortcut {
        sequence: "1"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.shortcuts !== false
        onActivated: bridge.showPage("day")
    }
    Shortcut {
        sequence: "2"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.shortcuts !== false
        onActivated: bridge.showPage("week")
    }
    Shortcut {
        sequence: "3"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.shortcuts !== false
        onActivated: bridge.showPage("month")
    }
    Shortcut {
        sequence: "4"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.shortcuts !== false
        onActivated: bridge.showPage("myday")
    }
    Shortcut {
        sequence: "5"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.shortcuts !== false
        onActivated: bridge.showPage("settings")
    }
    component LetterShortcut: Shortcut {
        required property int letter
        context: Qt.WindowShortcut
        enabled: !root.modalActive && root.bridge.letterKeys === true
        onActivated: root.letterKey(letter)
    }
    LetterShortcut { sequence: "T"; letter: Qt.Key_T }
    LetterShortcut { sequence: "D"; letter: Qt.Key_D }
    LetterShortcut { sequence: "W"; letter: Qt.Key_W }
    LetterShortcut { sequence: "M"; letter: Qt.Key_M }
    LetterShortcut { sequence: "J"; letter: Qt.Key_J }
    LetterShortcut { sequence: "K"; letter: Qt.Key_K }
    LetterShortcut { sequence: "C"; letter: Qt.Key_C }
    LetterShortcut { sequence: "P"; letter: Qt.Key_P }
    LetterShortcut { sequence: "Z"; letter: Qt.Key_Z }
    LetterShortcut { sequence: "F"; letter: Qt.Key_F }
    // Ctrl chords are not one-letter shortcuts, so neither Settings switch touches them. They end in the
    // same bridge.undo() and bridge.redo() as the snackbar's UNDO and the top bar. A text field or a
    // sheet (`typing`), Focus, sign-in and the Settings prompt keep their own keys through modalActive.
    Shortcut {
        sequence: "Ctrl+Z"
        context: Qt.WindowShortcut
        enabled: !modalActive
        onActivated: bridge.undo()
    }
    Shortcut {
        sequences: ["Ctrl+Shift+Z", "Ctrl+Y"]
        context: Qt.WindowShortcut
        enabled: !modalActive
        onActivated: bridge.redo()
    }
    // New homework and Help, as in the plain look. Not in a field, a sheet, Focus or sign-in (modalActive).
    Shortcut {
        sequence: "Ctrl+N"
        context: Qt.WindowShortcut
        enabled: !modalActive && bridge.screen !== "settings"
        onActivated: bridge.addHomework()
    }
    Shortcut {
        sequence: "F1"
        context: Qt.WindowShortcut
        enabled: !modalActive
        onActivated: bridge.openHelp()
    }
    // Quick focus, the same as the Quick focus row in More. A Ctrl chord, so neither Settings switch
    // touches it. Ctrl+F is left free for search.
    Shortcut {
        sequence: "Ctrl+Shift+F"
        context: Qt.WindowShortcut
        enabled: !modalActive
        onActivated: bridge.focus.show()
    }
    // The week as a list, the same as More's row. The Widgets key of the same name is off while Material shows.
    Shortcut {
        sequence: "Ctrl+Shift+L"
        context: Qt.WindowShortcut
        enabled: !modalActive
        onActivated: bridge.openWeekList()
    }
    Shortcut {
        sequence: "Ctrl+="
        context: Qt.WindowShortcut
        enabled: !modalActive && ((bridge.screen === "week" && !weekView.menuOpen) || (bridge.screen === "day" && !dayView.menuOpen))
        onActivated: bridge.screen === "day" ? dayView.zoomFromKeys(1) : weekView.zoomFromKeys(1)
    }
    Shortcut {
        sequence: "Ctrl++"
        context: Qt.WindowShortcut
        enabled: !modalActive && ((bridge.screen === "week" && !weekView.menuOpen) || (bridge.screen === "day" && !dayView.menuOpen))
        onActivated: bridge.screen === "day" ? dayView.zoomFromKeys(1) : weekView.zoomFromKeys(1)
    }
    Shortcut {
        sequence: "Ctrl+-"
        context: Qt.WindowShortcut
        enabled: !modalActive && ((bridge.screen === "week" && !weekView.menuOpen) || (bridge.screen === "day" && !dayView.menuOpen))
        onActivated: bridge.screen === "day" ? dayView.zoomFromKeys(-1) : weekView.zoomFromKeys(-1)
    }
    Shortcut {
        sequence: "Ctrl+0"
        context: Qt.WindowShortcut
        enabled: !modalActive && ((bridge.screen === "week" && !weekView.menuOpen) || (bridge.screen === "day" && !dayView.menuOpen))
        onActivated: bridge.screen === "day" ? dayView.resetZoomFromKeys() : weekView.resetZoomFromKeys()
    }
    Shortcut {
        sequence: "Escape"
        context: Qt.WindowShortcut
        // An open Week or Day menu and Month's date bar take their own Escape, so they can close and give the
        // focus back.
        enabled: !accountLayer.active && !focusOverlay.ending && !sheetHost.active && !settingsPromptOpen && !ringOpen
                 && !widgetsDialogOpen && !datePicker.open && !addMenu.open
                 && !(bridge.screen === "week" && (weekView.menuOpen || weekView.handing))
                 && !(bridge.screen === "day" && (dayView.menuOpen || dayView.handing))
                 && !(bridge.screen === "month" && bridge.month && bridge.month.barOpen)
        onActivated: {
            if (bridge && bridge.settingsBridge && bridge.settingsBridge.page === "advanced")
                bridge.settingsBridge.closeAdvanced()
            else if (focusOpen)
                bridge.focus.back()
            else
                focusDestination()
        }
    }
    // Paste what Copy in a block's menu put on the clipboard, as the plain look's Ctrl+V does: into the day
    // on view in Day, into today in Week.
    Shortcut {
        sequence: "Ctrl+V"
        context: Qt.WindowShortcut
        enabled: !modalActive && (bridge.screen === "week" || bridge.screen === "day")
                 && !(bridge.screen === "week" && (weekView.menuOpen || weekView.handing))
                 && !(bridge.screen === "day" && (dayView.menuOpen || dayView.handing))
        onActivated: bridge.week.pasteCopied()
    }

    // Sign in, recovery codes and first-run setup cover the shell until the student is in.
    Loader {
        id: accountLayer
        objectName: "accountLayer"
        anchors.fill: parent
        // The slim strip is a row of its own, so no sign-in or setup control sits under the buttons.
        anchors.topMargin: root.ownBar ? 40 : 0
        z: 100
        active: root.bridge ? root.bridge.account.phase !== "app" : false
        sourceComponent: AccountFlow {
            bridge: root.bridge.account
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
        }
    }
    Rectangle {
        objectName: "materialSlimBackdrop"
        z: 99
        visible: root.ownBar && accountLayer.active
        width: parent.width
        height: 40
        color: chromePalette.surface
    }
    // The window bar's own parts sit above every sheet, dialog and scrim so they always work.
    DragArea {
        id: dragStrip
        objectName: "materialDragArea"
        z: 200
        visible: root.ownBar
        bridge: root.bridge
        y: 0
        height: root.slimBar ? 40 : 64
        // On Focus the strip starts after the Back button so a press on Back never turns into a window move.
        x: root.slimBar ? (accountLayer.active ? 0 : 72) : rail.width + title.x + title.width
        width: Math.max(0, (root.slimBar ? root.width : rail.width + tools.x) - x - (root.slimBar ? chrome.width : 0))
    }
    WindowButtons {
        id: chrome
        objectName: "materialWindowButtons"
        z: 201
        visible: root.ownBar
        anchors.right: parent.right
        y: ((root.slimBar ? 40 : 64) - height) / 2
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        bridge: root.bridge
    }
    ResizeEdges {
        id: resizeEdges
        objectName: "materialResizeEdges"
        z: 202
        anchors.fill: parent
        on: root.ownBar
        bridge: root.bridge
    }
    M3Palette { id: chromePalette; theme: root.theme }
    Rectangle {
        objectName: "materialFrameOutline"
        z: 203
        visible: root.ownBar && !(Window.window && Window.window.visibility === Window.Maximized)
        anchors.fill: parent
        color: "transparent"
        border.width: 1
        border.color: root.highContrast ? chromePalette.outline : chromePalette.outlineVariant
    }
}
