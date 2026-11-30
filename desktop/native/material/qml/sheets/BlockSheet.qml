import QtQuick
import components 1.0

// Add fixed time (What, When, Category) and Edit fixed time (one page).
SheetFrame {
    id: root
    property var sheets
    readonly property var f: sheets ? sheets.form : ({})
    readonly property int step: f.step === undefined ? 0 : f.step
    function shows(n) { return step < 0 || step === n }
    heading: f.heading ? f.heading : ""
    objectName: "blockSheet"
    initialFocus: titleField
    guardDoubleClick: step < 0
    onCloseRequested: sheets.closeSheet()
    M3Palette { id: pal; theme: root.theme }

    // A refused Next or Save moves the keyboard to the first bad field. The form counts the refusals, so
    // a second refusal of the same field moves it again. The wait lets a step that was shown again appear.
    // Only a refusal that happens while the sheet is open counts: a kept draft reopens with its old count,
    // which is taken as the starting point once the sheet is built.
    readonly property int refusals: f.focusSeq === undefined ? 0 : f.focusSeq
    property int seenRefusals: -1
    Component.onCompleted: seenRefusals = refusals
    onRefusalsChanged: {
        var raised = seenRefusals >= 0 && refusals > seenRefusals
        seenRefusals = refusals
        if (raised)
            Qt.callLater(root.focusRefused)
    }
    function focusRefused() {
        var fields = { title: titleField, days: dayChips.itemAt(0), until: untilButton, start: startField, end: endField }
        var target = fields[f.focusField]
        if (target && target.visible && target.enabled)
            root.focusTarget(target).forceActiveFocus()
    }

    Row {
        visible: root.step >= 0
        width: parent.width
        spacing: 8
        Repeater {
            model: root.f.crumbs ? root.f.crumbs : []
            delegate: Item {
                id: crumb
                objectName: "blockCrumb" + index
                readonly property bool reachable: modelData.done
                width: crumbText.implicitWidth + 24
                height: 32
                activeFocusOnTab: reachable
                Accessible.role: Accessible.Button
                Accessible.name: modelData.label + (modelData.summary ? ", " + modelData.summary : "")
                Accessible.onPressAction: if (reachable) root.sheets.goto(index)
                Rectangle {
                    anchors.fill: parent
                    radius: height / 2
                    color: modelData.on ? pal.secondaryContainer : "transparent"
                    border.width: 0
                    border.color: pal.outline
                }
                Text {
                    id: crumbText
                    anchors.centerIn: parent
                    text: modelData.label
                    color: modelData.on ? pal.inkSecondaryContainer : pal.inkMuted
                    font.family: M3Font.family
                    font.pixelSize: M3Font.px(14)
                    font.weight: 500
                }
                M3FocusRing { anchors.fill: parent; anchors.margins: -4; ring: pal.focusRing; ringRadius: parent.height / 2 + 4 }
                TapHandler { enabled: crumb.reachable; onTapped: root.sheets.goto(index) }
                Keys.onPressed: (event) => {
                    if (crumb.reachable && (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter)) {
                        root.sheets.goto(index)
                        event.accepted = true
                    }
                }
            }
        }
    }
    Text {
        objectName: "blockPrompt"
        visible: root.step >= 0
        width: parent.width
        text: root.f.prompt ? root.f.prompt : ""
        color: pal.inkSurface
        font.family: M3Font.family
        font.pixelSize: M3Font.px(14)
    }

    // What
    Column {
        visible: root.shows(0)
        width: parent.width
        spacing: 4
        SyncField {
            id: titleField
            objectName: "blockTitle"
            width: parent.width
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            label: "Title"
            problem: !!root.f.titleProblem
            wanted: root.f.title ? root.f.title : ""
            onTextEdited: (value) => root.sheets.setText("title", value)
            Keys.onReturnPressed: root.sheets.next()
            Keys.onEnterPressed: root.sheets.next()
        }
        FieldNote { objectName: "blockTitleProblem"; theme: root.theme; problem: true; text: root.f.titleProblem ? root.f.titleProblem : "" }
    }

    // When
    Column {
        visible: root.shows(1)
        width: parent.width
        spacing: 12
        Column {
            visible: !!root.f.showScope
            width: parent.width
            spacing: 6
            Text { text: "Apply to"; color: pal.inkMuted; font.family: M3Font.family; font.pixelSize: M3Font.px(12) }
            SegmentedButton {
                objectName: "editScope"
                theme: root.theme
                density: root.density
                reduceMotion: root.reduceMotion
                highContrast: root.highContrast
                accessName: "Apply to"
                choices: root.f.scopeChoices ? root.f.scopeChoices : []
                current: root.f.scope ? root.f.scope : "series"
                onSelected: (v) => root.sheets.setText("scope", v)
            }
        }
        Column {
            width: parent.width
            spacing: 6
            Text { objectName: "blockDaysLabel"; text: "Days"; color: root.f.daysProblem ? pal.error : pal.inkMuted; font.family: M3Font.family; font.pixelSize: M3Font.px(12) }
            Flow {
                objectName: "blockDays"
                width: parent.width
                spacing: 8
                Repeater {
                    id: dayChips
                    model: root.f.days ? root.f.days : []
                    delegate: Item {
                        id: day
                        objectName: "blockDay" + index
                        width: 52
                        height: 40
                        enabled: !root.f.daysLocked
                        activeFocusOnTab: true
                        Accessible.role: Accessible.CheckBox
                        Accessible.name: (modelData.movedTo ? modelData.movedTo : modelData.label + " " + modelData.date) + (modelData.movedFrom ? ", moved from " + modelData.movedFrom : "")
                        Accessible.checkable: true
                        Accessible.checked: modelData.on
                        Accessible.onPressAction: root.sheets.toggleDay(index)
                        Rectangle {
                            anchors.fill: parent
                            radius: 12
                            color: modelData.on ? pal.secondaryContainer : "transparent"
                            border.width: modelData.on ? 0 : 1
                            border.color: !day.enabled ? pal.disabledInk : (root.f.daysProblem ? pal.error : pal.outline)
                        }
                        Text {
                            anchors.centerIn: parent
                            horizontalAlignment: Text.AlignHCenter
                            text: modelData.label + "\n" + modelData.date
                            color: !day.enabled ? pal.disabledInk : (modelData.on ? pal.inkSecondaryContainer : pal.inkSurface)
                            font.family: M3Font.family
                            font.pixelSize: M3Font.px(11)
                            font.weight: 500
                            lineHeight: 0.9
                        }
                        M3StateLayer {
                            anchors.fill: parent
                            radius: 12
                            color: pal.inkSurface
                            hovered: dayHover.hovered && day.enabled
                            reduceMotion: root.reduceMotion
                        }
                        M3FocusRing { anchors.fill: parent; anchors.margins: -4; ring: pal.focusRing; ringRadius: 16 }
                        Rectangle {
                            visible: modelData.moved ? true : false
                            width: 12
                            height: 12
                            radius: 6
                            color: pal.primary
                            anchors.left: parent.left
                            anchors.top: parent.top
                            anchors.margins: -4
                        }
                        HoverHandler { id: dayHover }
                        TapHandler { enabled: day.enabled; onTapped: root.sheets.toggleDay(index) }
                        Keys.onPressed: (event) => {
                            if (day.enabled && (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter)) {
                                root.sheets.toggleDay(index)
                                event.accepted = true
                            }
                        }
                    }
                }
            }
            FieldNote { theme: root.theme; text: root.f.repeatNote ? root.f.repeatNote : "" }
            FieldNote { objectName: "blockMovedNote"; theme: root.theme; text: root.f.movedNote ? root.f.movedNote : "" }
            FieldNote { objectName: "blockDaysProblem"; theme: root.theme; problem: true; text: root.f.daysProblem ? root.f.daysProblem : "" }
            FieldNote { theme: root.theme; text: root.f.seriesNote ? root.f.seriesNote : "" }
        }
        // A weekly fixed time: the switch, and its Until. Setup's own blocks never show it.
        Column {
            objectName: "blockRepeatGroup"
            visible: !!root.f.showRepeat
            width: parent.width
            spacing: 4
            // Lined up with the fields above and below: the label at their left edge, the switch at their right.
            Item {
                width: parent.width
                // As tall as the switch, like the "I missed it" row, so the sheet keeps its row spacing.
                height: Math.max(repeatLabel.implicitHeight, repeatSwitch.height)
                Text {
                    id: repeatLabel
                    anchors.left: parent.left
                    anchors.right: repeatSwitch.left
                    anchors.rightMargin: 16
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Repeats every week"
                    color: pal.inkSurface
                    font.family: M3Font.family
                    font.pixelSize: M3Font.px(16)
                    elide: Text.ElideRight
                }
                Switch {
                    id: repeatSwitch
                    objectName: "blockRepeat"
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    accessName: "Repeats every week"
                    checked: !!root.f.repeat
                    onToggled: (on) => root.sheets.setFlag("repeat", on)
                }
            }
            Row {
                objectName: "blockUntilRow"
                visible: !!root.f.repeat
                spacing: 12
                Text {
                    objectName: "blockUntilLabel"
                    text: "Until"
                    anchors.verticalCenter: parent.verticalCenter
                    color: root.f.untilProblem ? pal.error : pal.inkMuted
                    font.family: M3Font.family
                    font.pixelSize: M3Font.px(12)
                }
                Button {
                    id: untilButton
                    objectName: "blockUntil"
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    kind: "tonal"
                    problem: !!root.f.untilProblem
                    text: root.f.untilLabel ? root.f.untilLabel : "No end"
                    accessName: "Until, " + text
                    onClicked: untilPicker.show(root.f.until ? root.f.until : root.f.todayIso, root.f.todayIso)
                }
                Button {
                    objectName: "blockUntilClear"
                    visible: !!root.f.until
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    kind: "text"
                    text: "No end"
                    accessName: "No end"
                    onClicked: root.sheets.setText("until", "")
                }
            }
            FieldNote { objectName: "blockUntilProblem"; theme: root.theme; problem: true; text: root.f.untilProblem ? root.f.untilProblem : "" }
        }
        Row {
            width: parent.width
            spacing: 12
            Column {
                width: (parent.width - 12) / 2
                spacing: 4
                PickerField {
                    id: startField
                    objectName: "blockStart"
                    width: parent.width
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    label: "Start"
                    problem: !!root.f.startProblem
                    options: root.f.startOptions ? root.f.startOptions : []
                    value: root.f.start
                    onPicked: (v) => root.sheets.setText("start", v)
                }
                FieldNote { objectName: "blockStartProblem"; theme: root.theme; problem: true; text: root.f.startProblem ? root.f.startProblem : "" }
            }
            Column {
                width: (parent.width - 12) / 2
                spacing: 4
                PickerField {
                    id: endField
                    objectName: "blockEnd"
                    width: parent.width
                    theme: root.theme
                    density: root.density
                    reduceMotion: root.reduceMotion
                    highContrast: root.highContrast
                    label: "End"
                    problem: !!root.f.endProblem
                    options: root.f.endOptions ? root.f.endOptions : []
                    value: root.f.end
                    onPicked: (v) => root.sheets.setNumber("end", v)
                }
                FieldNote { objectName: "blockEndProblem"; theme: root.theme; problem: true; text: root.f.endProblem ? root.f.endProblem : "" }
            }
        }
        Row {
            visible: !!root.f.durationLine
            spacing: 8
            Text { text: "Duration"; color: pal.inkMuted; font.family: M3Font.family; font.pixelSize: M3Font.px(12); anchors.verticalCenter: parent.verticalCenter }
            Text {
                objectName: "blockDurationLine"
                text: root.f.durationLine ? root.f.durationLine : ""
                color: pal.inkSurface
                font.family: M3Font.family
                font.pixelSize: M3Font.px(14)
                font.weight: 500
                anchors.verticalCenter: parent.verticalCenter
                Accessible.role: Accessible.StaticText
                Accessible.name: text
            }
        }
        FieldNote { objectName: "blockClash"; theme: root.theme; text: root.f.clash ? root.f.clash : "" }
    }

    // Category
    PickerField {
        objectName: "blockCategory"
        visible: root.shows(2)
        width: parent.width
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        label: "Category"
        options: root.f.categoryOptions ? root.f.categoryOptions : []
        value: root.f.category
        onPicked: (v) => root.sheets.setText("category", v)
    }
    Row {
        visible: !!root.f.showMissed && root.step < 0
        width: parent.width
        spacing: 16
        Text {
            width: parent.width - 52 - 16
            anchors.verticalCenter: parent.verticalCenter
            text: root.f.missedLabel ? root.f.missedLabel : ""
            color: pal.inkSurface
            font.family: M3Font.family
            font.pixelSize: M3Font.px(16)
            wrapMode: Text.WordWrap
        }
        Switch {
            objectName: "blockMissed"
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            accessName: root.f.missedLabel ? root.f.missedLabel : "I missed it"
            checked: !!root.f.missed
            onToggled: (on) => root.sheets.setFlag("missed", on)
        }
    }
    FieldNote { objectName: "blockError"; theme: root.theme; problem: true; text: root.f.error ? root.f.error : "" }

    // The month the Until is picked from; it sits over the sheet.
    DatePicker {
        id: untilPicker
        objectName: "blockUntilPicker"
        parent: root
        anchors.fill: parent
        z: 10
        theme: root.theme
        density: root.density
        reduceMotion: root.reduceMotion
        highContrast: root.highContrast
        onPicked: (iso) => root.sheets.setText("until", iso)
    }

    leading: [
        Button {
            objectName: "deleteBlock"
            visible: !!root.f.canDelete
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            kind: "text"
            text: "Delete"
            accessName: "Delete fixed time"
            onClicked: root.sheets.remove()
        },
        Button {
            objectName: "blockBack"
            visible: !!root.f.canBack
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            kind: "text"
            text: "Back"
            accessName: "Back"
            onClicked: root.sheets.back()
        }
    ]
    trailing: [
        Button {
            objectName: "blockCancel"
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            kind: "text"
            text: "Cancel"
            accessName: "Cancel"
            onClicked: root.sheets.closeSheet()
        },
        Button {
            objectName: "blockNext"
            theme: root.theme
            density: root.density
            reduceMotion: root.reduceMotion
            highContrast: root.highContrast
            kind: "filled"
            text: root.f.primary ? root.f.primary : "Next"
            accessName: text
            held: !!root.f.blocked
            enabled: root.f.primary === "Next" || (root.sheets && root.sheets.canSave)
            onClicked: root.sheets.next()
        }
    ]
}
