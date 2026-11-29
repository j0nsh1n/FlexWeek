import QtQuick
import QtQuick.Layouts
import components 1.0
import "../account"

// How homework gets a time: the planning style, and a card for when it may be planned. The card that opens
// the detailed controls adds the drag step and the hours for each day.
Column {
    id: page
    objectName: "setupHomeworkPage"
    property var bridge
    property var theme
    property string density: "comfortable"
    property bool reduceMotion: false
    property bool highContrast: false
    property bool phone: false
    // The 10 PM note under the cards makes the pinned footer taller; 4 px between cards keeps the last
    // row above it at 1280x800.
    spacing: 4

    M3Palette { id: m3Palette; theme: page.theme }

    Repeater {
        model: bridge ? bridge.planningChoices : []
        ChoiceCard {
            required property var modelData
            width: page.width
            objectName: "setupPlanning-" + modelData.value
            theme: page.theme
            density: page.density
            reduceMotion: page.reduceMotion
            highContrast: page.highContrast
            title: modelData.label
            note: modelData.note
            tag: modelData.value === "suggest" ? "Recommended" : ""
            selected: page.bridge.planning === modelData.value
            onChosen: page.bridge.setPlanning(modelData.value)
        }
    }

    SectionTitle { theme: page.theme; text: "Study hours" }
    GridLayout {
        id: studyGrid
        width: parent.width
        columns: width >= 440 ? 2 : 1
        columnSpacing: 12
        rowSpacing: 4
        Repeater {
            model: bridge ? bridge.studyCards : []
            ChoiceCard {
                required property var modelData
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 1
                objectName: "setupStudy-" + modelData.value
                theme: page.theme
                density: page.density
                reduceMotion: page.reduceMotion
                highContrast: page.highContrast
                title: modelData.title
                note: modelData.note
                tag: modelData.tag
                selected: modelData.selected
                onChosen: page.bridge.setStudyPreset(modelData.value)
            }
        }
    }

    Column {
        id: details
        objectName: "setupHomeworkDetails"
        visible: bridge ? bridge.power : false
        width: parent.width
        spacing: 12

        SectionTitle { theme: page.theme; text: bridge ? bridge.dragQuestion : "" }
        ChipRow {
            width: parent.width
            theme: page.theme
            density: page.density
            reduceMotion: page.reduceMotion
            highContrast: page.highContrast
            prefix: "setupDragStep"
            accessPrefix: "Drag step "
            choices: bridge ? bridge.dragChoices : []
            current: bridge ? bridge.dragStep : 5
            onPicked: (value) => page.bridge.setDragStep(value)
        }

        SectionTitle { theme: page.theme; text: "When may FlexWeek plan homework?" }
        HelpText {
            objectName: "setupWorkMessage"
            theme: page.theme
            width: parent.width
            text: bridge ? bridge.workMessage : ""
        }
        HelpText { theme: page.theme; width: parent.width; text: bridge ? bridge.workPresetsNote : "" }
        Flow {
            width: parent.width
            spacing: 8
            Repeater {
                model: bridge ? bridge.workPresets : []
                Button {
                    required property var modelData
                    objectName: modelData.objectName
                    theme: page.theme
                    density: page.density
                    reduceMotion: page.reduceMotion
                    highContrast: page.highContrast
                    kind: "tonal"
                    text: modelData.name
                    enabled: page.bridge.canAddWindow
                    onClicked: page.bridge.addWorkPreset(modelData.name)
                }
            }
            Button {
                objectName: "workWindowCustom"
                theme: page.theme
                density: page.density
                reduceMotion: page.reduceMotion
                highContrast: page.highContrast
                kind: "text"
                text: "Add other hours"
                enabled: bridge ? bridge.canAddWindow : false
                onClicked: page.bridge.addWorkCustom()
            }
        }
        HelpText {
            objectName: "setupWorkLimit"
            theme: page.theme
            width: parent.width
            visible: text !== ""
            text: bridge ? bridge.workLimit : ""
        }
        Repeater {
            model: bridge ? bridge.workModel : null
            Rectangle {
                id: win
                required property var row
                required property int index
                width: page.width
                implicitHeight: inner.implicitHeight + 32
                height: implicitHeight
                radius: m3Palette.cornerFor(16)
                color: m3Palette.cardSurface
                border.width: page.highContrast ? 1.5 : 1
                border.color: m3Palette.outlineVariant
                Column {
                    id: inner
                    x: 16
                    y: 16
                    width: parent.width - 32
                    spacing: 12
                    DayChips {
                        width: parent.width
                        theme: page.theme
                        density: page.density
                        reduceMotion: page.reduceMotion
                        highContrast: page.highContrast
                        prefix: "setupWorkDay" + win.index + "-"
                        accessPrefix: "Homework hours on "
                        names: page.bridge.dayNames
                        days: win.row.days
                        onToggled: (day) => page.bridge.toggleWorkDay(win.index, day)
                    }
                    Flow {
                        width: parent.width
                        spacing: 12
                        AccountField {
                            objectName: "setupWorkStart" + win.index
                            width: 132
                            theme: page.theme
                            density: page.density
                            reduceMotion: page.reduceMotion
                            highContrast: page.highContrast
                            label: "From"
                            accessName: "Homework hours start"
                            text: win.row.start
                            onCommitted: (value) => page.bridge.setWorkStart(win.index, value)
                        }
                        AccountField {
                            objectName: "setupWorkEnd" + win.index
                            width: 132
                            theme: page.theme
                            density: page.density
                            reduceMotion: page.reduceMotion
                            highContrast: page.highContrast
                            label: "To"
                            accessName: "Homework hours end"
                            text: win.row.end
                            onCommitted: (value) => page.bridge.setWorkEnd(win.index, value)
                        }
                        AccountField {
                            objectName: "setupWorkSubject" + win.index
                            width: 200
                            theme: page.theme
                            density: page.density
                            reduceMotion: page.reduceMotion
                            highContrast: page.highContrast
                            label: "Only for (optional)"
                            accessName: "Only for this subject"
                            text: win.row.subject
                            onCommitted: (value) => page.bridge.setWorkSubject(win.index, value)
                        }
                        Button {
                            objectName: "setupWorkRemove" + win.index
                            theme: page.theme
                            density: page.density
                            reduceMotion: page.reduceMotion
                            highContrast: page.highContrast
                            kind: "text"
                            text: "Remove"
                            accessName: "Remove these hours"
                            onClicked: page.bridge.removeWorkWindow(win.index)
                        }
                    }
                }
            }
        }
    }
}
