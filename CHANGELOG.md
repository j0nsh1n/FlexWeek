# Changelog

All notable changes to FlexWeek are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- When Place now finds no free time left in this week, it asks "No time left this week. Place it next week?". Place next week puts the homework there, says the day and time, and stays on the week you are on. Undo takes it back. A session you pinned to a time that has passed stays where it is, and next week gets a copy. If next week is full too, it says so and changes nothing. It does not ask for homework due before next week starts, or when you are looking at another week.
- A running focus timer survives closing FlexWeek: reopen and sign in, and it carries on, with work or a break that ran out while closed handled as before.
- Settings > This computer has a Sign out row under Account, with who is signed in. Account now reads "Name, password, recovery codes and your files."
- Settings > Phone & sync is now its own section under This computer, with a single colored sync status word (Synced, Syncing, Not synced or Not linked), separate clock-warning and problem lines, linked phones with red-outlined Remove buttons, and a summary of what syncs vs what stays on each device.
- Pair a phone opens a centered pop-up with a computer-and-phone graphic, two large 4-character code tiles, a live 5-minute countdown bar, tries left, Copy code, Start a new code, three numbered steps, and the n0 relay note.
- Settings > Computer has Report a problem. It opens a short form in your browser with your FlexWeek version and computer already filled in.
- The phone's Settings has Report a problem. It opens an online form with your app version and phone model filled in.

### Changed
- Material 3 desktop redesign across every main screen, using a 5-step tonal surface hierarchy, consistent rounded corners, and Material Symbols icons:
  - Week frames the hour grid in an elevated card beside a tonal homework panel with urgency-striped cards whose menu places them now, softens the overdue banner, and shows category icons on blocks where titles fit without cutting off.
  - Day shows a full-height hour timeline on the left and the Now card above the collapsible mini-month on the right, separated by a draggable and keyboard-resizable divider whose width is remembered between launches.
  - My day combines the progress ring and Now card into a horizontal hero banner on desktop and places Up next and Done side by side in matching cards.
  - Settings adds icons to every section, group headers to every card (including This computer), and a draggable and keyboard-resizable section list that collapses to icons when narrow and is remembered between launches.
  - Sign in splits desktop windows into a left welcome panel that cycles smoothly through five theme-drawn FlexWeek scenes (pausing on hover and showing one static picture under Reduce motion or Animations Off) beside the sign-in form on the right.
  - First-run setup uses a top step bar, 2x2 grids of choice cards beside the live week preview, and a pinned bottom bar so cards are never cut off above the buttons.
  - Update opens as a centered floating pop-up with a tinted version card and green safety strip on the left and release notes and download progress on the right.
- The app icon is the dumbbell on a lime square, with no light square around it, so it no longer shows as a white box on dark taskbars or in About. On the phone it takes your launcher's icon shape.
- FlexWeek no longer runs a small web server on your computer. The app reads and saves your week itself and opens no network port (phone sync, once you pair a phone, still listens for it).
- When signing in or creating an account gets no answer for 30 seconds, FlexWeek says "FlexWeek stopped responding. Close FlexWeek, open it again, then sign in." It used to say it couldn't reach its server, which it no longer has.

- When Study hours or protected time can't be saved because a day or time is wrong, the status line says "Check the days and times of your study hours and protected time." instead of a technical error ("1 validation error for ProtectedWindow ...").

### Removed
- The FLEXWEEK_ORIGIN and FLEXWEEK_DESKTOP_ORIGIN settings, which pointed the app at a hosted FlexWeek server. The app always uses the data saved on this computer.

### Fixed
- Deleting School or another weekly fixed time for this week, or for one day, frees up those days in the calendar and planner. Days marked missed stay marked missed, and Undo brings the deleted days back.
- An update that is ready to install saves your week first. If the save fails, the update waits and the app says why.
- Mark finished on a focus timer from another week takes one press: it opens that week and finishes the homework once the week has loaded.
- Flipping two Settings switches quickly keeps both; a change that fails to save goes back and says so, and later changes still save.
- Dragging one day of School says to open School hours to change every week (it pointed to Setup).
- Signing out while Settings is open no longer brings the next account back to Settings with the old account's unsaved changes.
- Plan notices count sessions without calling every Study task homework. Setup's Spotify test says only that FlexWeek opened the link, phone contact stays "Last seen on", and the Delete retry, task-splitting, unfinished-drawer, saved-copy, sign-in and assistant date wording matches what each action does.
- Settings > Alerts: the reminder notes now say "if the track doesn't play" and "until it's handled", in the app's usual wording.

## [1.5.0] - 2026-11-20

### Added
- When FlexWeek cannot draw its window at all, the error page offers a new version when one is found ("FlexWeek 1.5.1 is ready" with Update now), with the same download and install as the update sheet.
- Material Settings has every setting the other styles had. Alerts: the reminder sound and tone with a test play, a Spotify link, volume, the end chime, tray notices, letting reminders through Do not disturb, and muting alerts while a focus session runs. Focus: Short, Standard, Long or Custom timer lengths, with a slider for each length under Custom, splitting long homework into focus sessions, and marking homework finished when its session ends. Planning: Study hours and School hours, which you can change any time. Look: an accent colour on top of the preset ("Same as preset" by default) and a font choice (Sans, Serif or Mono).
- Material Settings: Open on (Week, Day, Month or My day, the screen FlexWeek starts on after you sign in) and Planning style (plan it for me, suggest a time, or I'll drag it) are in Planning; Animations (Off, Reduce, Normal, More) is in Look and replaces the Reduce motion switch, so a saved More or Off is no longer overwritten.
- Material Settings > This computer lists each linked phone with when it last synced and a Remove button that asks first, plus Sync now, the sync status, the clock warning, the sync problem line and the relay note. Alerts shows the reminder limits and the Spotify block-start note, and the reminder time takes any minute from 0 to 120.
- Material: the Add button asks Add homework or Add fixed time, a failed save offers Retry save in the top bar and the message, and Ctrl+Shift+L opens the week as a list.
- High contrast, Paper, Ink and Terminal are Material colour presets.
- Alarms in Material: add, edit and delete them under Settings → Alerts, and a Material screen with Dismiss and Snooze when one rings.
- Material keys: Ctrl+N starts a new homework, F1 opens Help, and Ctrl+C, Ctrl+D and Delete copy, duplicate and delete the block that has keyboard focus (Delete asks first and can be undone). None of them act while you are typing.
- More → Planning in Material has Copy day, Copy last week's fixed times, Reload this week, Copies of this week and, when you have set a link, Open Spotify link.

- Setup is three steps of multiple-choice cards, with your week drawn beside them as you pick: School hours, Study hours, and Look & alerts. Cards for the usual school days, when homework may be planned, how long before things start to remind you, the colour preset, light or dark, and row size. The detailed controls (sports and jobs, the clock, the week start, the evening cutoff, the drag step, hours for each day, the alarm sound and Spotify link) show only after you pick a card that means them, such as "Different times, sports, or a job…". The week only shows what you have picked.
- Settings > Look > Advanced settings has a Simple, More and All switch: Simple is the preset, mode, corner shape, block style, row size and text size; More adds the layout and grid dials; All adds the colour codes and the readability check. Switching never changes a value, the choice is kept on this computer, and it starts on All after a setup where you opened the detailed controls.
- A fixed time can repeat every week: "Repeats every week" on the Add and Edit fixed time sheet, with an optional Until date. Changing one asks "This week only" or "This week and every week after".
- Saving a weekly fixed time from this week on, or deleting School or an activity this week and later, can now be undone; the notice says later changes are undone with it.
- Reminders stay on screen as a card with Snooze and Close when your computer shows no pop-ups, or when "Leave reminders on screen" is on.

### Changed
- An account can hold up to 200 repeating blocks (was School and eight activities).
- The days hint on the fixed time sheet says "Pick every day it happens."
- In My day's Up next and Done lists, free time shows a sofa instead of the clock that exercise and activities use.
- Setup no longer asks for first homework or ends on a summary page; the last step has Open my week. Setup that was left on one of those pages resumes on Look & alerts.
- The default school hours in setup are Mon-Fri 8:00 AM to 3:00 PM (they were 8:00 AM to 2:30 PM).
- A new School made in Settings starts at 8:00 AM to 3:00 PM, the same as setup, instead of 8:00 AM to 2:30 PM.
- The recovery codes page says "Turn on “I have saved these codes” to continue." under the switch.
- FlexWeek's desktop app has one style, Material 3. Every start opens it, including for anyone who had picked another style; setup starts at Your week.
- Help, About, Update, the Sign out question, Manage account and Copies of this week open as Material sheets.
- Deleting one day of School or an activity, and the question about edited weeks, show their choices as cards: the choice you can undo is picked first, each card says what it keeps and whether it can be undone, and Delete or Save confirms the picked one. Up and Down move the pick, Enter confirms and Esc cancels.
- If FlexWeek cannot draw with the graphics card, it starts again drawing without it and says so once, instead of switching to another style. If that fails too, a page says what happened, with Quit and Try again.
- The Focus page's single 25/5 switch is replaced by the timer choice; a saved 25/5 timer shows as Custom.
- In Material, the notice at the bottom of the window says what Copy, Copy day, Undo, Redo, Reload this week, a refused action ("Select a block before copying it."), Plan with nothing to place, a commitment that lands over planned homework ("Find a new time"), a reminder, and School hours saved for every week each say. Its Undo button reads "Undo 8" with a thin line along the bottom that shrinks as the time runs out (no moving line with Animations Off or Reduce, and the number still counts), the notice is read out once to a screen reader, and its clock waits while the window is hidden, minimised or not in front, or while the pointer or keyboard is on it.
- In Material, Plan's question about overdue or left-over homework is a Material question, Paste and Duplicate show their preview in a Material sheet (untick a row, change its day, start or minutes, then choose Paste or Duplicate; the line above says "Nothing changes until you choose Paste."), and Save on the recovery codes asks first, in a Material question, what the file is.
- In Material, Plan's button reads Suggest times when you place homework by hand.
- In Material, replacing a running focus timer asks on a Material question (Keep current timer or Replace timer); in a question with choice cards, a choice that cannot be undone is marked in red when picked and only then is the confirm button red; a long notice wraps inside the window; and after Plan or an Undo the keyboard returns to the screen you are on.
- In Material, the answers that delete something or cannot be taken back (Delete, This week and later, Replace week, Restore, Discard, Sign out) are drawn in the error colour in every question and sheet, in light and dark.
- The phone app has a new look matching the computer's Material style: the same Blue colours in light and dark, real icons, and an agenda-style Today with an Up next card, a single Add homework form, a Week list with each session's time and arrows for other weeks, and Settings grouped as This phone, Your computer and Help.

### Fixed
- Ctrl+scroll zooms the Week and Day hours again on KDE Plasma's Wayland, where the mouse is reported as a touchpad.
- In Material's Paste and Duplicate preview and the Unfinished list, each row has a thin edge like the choice cards, so its fields no longer look out of line with the sheet.
- In Material, Duplicate's preview is titled Preview duplicate, and a pasted or duplicated row at a taken time says both will show one slightly over the other, as the week draws them.
- In Material, a reminder strip moves up above a notice that grew to several lines, so Got it stays reachable; the notice's Undo gives the keyboard back to the block it came from.
- In Material's Edited weeks question, All weeks and From today on, which cannot be undone, are red when picked.
- In the Terminal look, the notice's Undo text is darker so it reads at 4.6 to 1.
- In Material's dark theme, the "Ctrl+Z" hint on the notice's Undo is easier to read.
- In Material's questions and sheets, the title, the words, the choice cards and the fields all start at the same left edge.
- Week as a list in Material says each block's length and "Placed by Plan" for homework Plan placed, and "Fixed time" for fixed blocks, as the earlier styles' list did.
- In Material, a new text size keeps the same time at the top of the Week instead of scrolling back to now.
- In Material, the keyboard stays on the week after Plan, Undo, redo and dropping a block (on the block you acted on when it is still there), instead of landing on the notice or on nothing. The notice's Undo is still a Tab away.
- When a deadline passes while FlexWeek is open, Material's overdue row and its words update at once.
- The Unfinished sheet has a Start focus button on overdue and left-over homework, as the earlier styles' list did.
- Week as a list says when a block is overdue (with the day it was due), left from last week, or pinned.
- My day's card and ring count homework due tonight that has no time yet and name it, instead of calling the day free.
- Animations and Motion speed now change what moves: Off has no animation, Reduce keeps short fades and moves nothing, More is slower and travels further than Normal, and Look > Advanced > Motion speed (Slower, Normal, Faster) stretches or shortens every duration. Before, More moved like Normal and Off like Reduce, and the speed was saved but did nothing.
- A dialog's buttons no longer run out of the dialog when they do not fit side by side (for example deleting one day of School at Large text); they stack one per line.
- Copies of this week shows how many weeks each copy holds, instead of "0 weeks", and says "1 week" for one.
- On the phone, ticking a session marks that session done for that day only; the homework's other sessions stay planned. The widget tick does the same.
- On the phone, a session that ends at midnight no longer crashes Today, the widget or Running late, and shows as 12 AM.
- On the phone, ending a focus session early now counts the whole minutes you worked toward the homework, the same as the dialog says and the computer does.
- On the phone, a focus timer saved for a homework that was deleted is cleared when the app opens, instead of stopping it from opening at every launch.
- On the phone, Plan, Accept, Running late's Move it, Start focus and Sync now now say why when they cannot act (nothing to place, the week changed on another device, the homework is gone, the sync failed), instead of an empty "Placed 0 of 0" sheet or nothing at all.
- On the phone, the Running late sheet names the homework you are late for (not "Running late is running late"), says when that homework now ends, and shows each moved session as from and to ("4 PM → 4:30 PM").
- On the phone, Add homework no longer says "FlexWeek picks the time"; it says Save puts the homework in No time yet and Plan gives it a time.
- On the phone, Settings no longer says "No computer linked" at the top while the Your computer card shows a paired computer. Both read from one answer, and a computer that is off says "Your computer isn't reachable" with the last sync time. "Reachable" replaces "on the same Wi-Fi", which the phone cannot know.
- On the phone, a failed sync or pairing says what went wrong: the computer is off or not reachable, it needs an update, or another problem. "That code didn't match" now appears only for a wrong code.
- On the phone, the Week tab refreshes after every sync and rolls over to the new week on Monday, instead of keeping the old week until the app is restarted.
- On the phone, Today follows the real date when a new day starts, instead of staying on the day you last tapped, and the jump back to Today shows when you are on the same weekday of another week.
- On the phone, the notification banner asks Android whether notifications are allowed (it goes when they are, and comes back a few days after "Not now" if they are still off), Allow sends you to Android's own switch once Android will not ask again, and the On-time reminders switch reads on only when Android allows exact alarms and re-plans reminders when you allow them.
- On the phone, Plan, each Running late slider step, saving a homework and the Week tab no longer make the screen wait on the planner or a sync; they run in the background and show their result when ready.
- On the phone, Add homework on a Thursday or a Sunday no longer shows a second "Pick a day" chip that set the due date to Monday.
- On the phone, Back closes an open sheet, then goes to Today, and only then leaves the app. Rotating the phone keeps the tab, an open sheet and a half-typed Add homework, and after Unpair a rotation no longer brings the main screens back.
- On the phone, pausing or finishing the focus timer from the notification now shows on the open Today card, and a paused timer is never counted as a full session.
- On the phone, a sync after an edit no longer cancels a sync that is already running, background syncs get the same 45 seconds as the computer's, a computer that is off is asked less and less often while the app is open, and the sync after an edit can start on Android 11 and older.
- On the phone, the Week tab's "X h of homework" total and the "heavy" tag count only the time still planned, not sessions you already finished, the same way the computer's planned line keeps planned and done apart.
- On the phone, a failed update check (for example offline) no longer counts as today's check, so the next daily check is not blocked for 24 hours (it waits an hour before trying again), and the updater no longer keeps the old screen after you rotate the phone.
- On the phone, Settings no longer shows a Sound row that had no control, and the sample reminder shows what a real reminder says (the homework's name, then its start and length).
- A change made on the phone while it cannot reach your computer keeps the time you made it. Before, it took the time of the next sync, so an older phone edit could undo a newer change on the computer (an old due date came back) or bring back homework you had deleted there.
- A change from your computer that the phone could not use (an older phone app, or a phone clock far off) is no longer lost. Each sync, on the phone and on your computer, tries it again, so it arrives after the update, and the phone's sync line says how many changes are waiting and what to do. Changes that no update or clock fix can help are not counted there.

### Removed
- The Widgets styles and their designs (Today's app, Timeline, Mission control, Bento, Retro desktop, Clay deck, Day dial, One thing) can no longer be chosen, and the switch between them and Material 3 is gone.
- The Ctrl+K command bar and the older focus screen.

## [1.4.0] - 2026-11-17

### Added
- In the Material style, a block's menu in Week and Day (right-click, Shift+F10, the Menu key) has Duplicate, Move to day... and Copy, for fixed times and homework. Duplicate and Copy work as in the Widgets styles; Move to day... opens a list of the week's days with today marked, and the block goes to that day at the same time, with Undo. Ctrl+V pastes what Copy took, into today in Week or the day on view in Day.
- In the Material style, Week and Day blocks can be dragged: press and drag a block to move it to another time (and, in Week, another day), or drag its top or bottom edge to change its start or end, for fixed times and homework alike. It lands on your Dragging step (every 5 minutes or every quarter hour) and an edge never leaves a block shorter than one step; it saves the way the Widgets styles' drag does, and shows the Undo notice; Esc during the drag puts the block back and saves nothing.
- Material Settings → Planning has a Dragging step choice, 5 min or 15 min. It is the same setting as Dragging in Widgets Settings and the planning page of Setup, so a pick in one shows in the others.
- In the Material style, a right-click on free time in Week and Day opens the same menu a click does, "Add homework here" and "Add fixed time here".
- In the Material style, that free-time menu has "Paste here" while something is copied: it shows the paste preview for the copy on that day. A copied fixed time starts on the mark of your Dragging step nearest where you clicked (11:45 PM at the latest) and keeps its length; copied homework goes onto that day with no time yet, and a day copied in a Widgets style keeps each block's own time, as there. With nothing copied, or while a save is under way, the entry is not there.
- The week can start on any of the seven days. Widgets Settings, Material Settings and Setup in both looks offer them in a drop-down list, Monday to Sunday; the choice is still kept on this computer. Month, Day's small month, the date pickers, the Day rail's month, the study hours strip and the dial's row of days start on it, and so does Week.
- Material Settings → Planning starts with Your week: Week starts on. It is the same setting as Week starts on in Widgets Settings and Setup, so a pick in one shows in the others.

### Changed
- Replan all my homework now moves a homework session whose time has passed and that you did not finish. A session has passed once its end is at or before the minute on the clock, so one you are in the middle of stays. It gets a new time from now on, by the same rules as any other session, or no time, counted in "still needs a time", when there is no room before it is due. The minutes it comes back for are what the homework still needs after its focus timer time and its other sessions this week, shared out in time order when several have passed, and never more than the session's own length. A session on now, one you put at a time by hand (pinned) and a finished one stay where they are, and nothing is ever placed in the past. Plan my homework keeps the other times already planned (it now also moves this week's session that passed unfinished, when you did not pin it; see below), and "Everything has a time" no longer shows while a session's time has passed unfinished: the status line and the plan review say how long it still needs. This replaces "Plan and Replan all leave past time alone" in an earlier release, which kept a missed session for good.
- School hours shows your usual School (the days and times of every week), not the week you have open, with a line such as "This week: no School on Wednesday." when the open week has its own change. Run setup again does the same in both looks: its week page shows your usual School and activities, with the same line.
- When you change School or an activity from this week on and a later week has its own change (a skipped day, a day moved to another time, another name), that later week keeps it, and FlexWeek says which week and what, for example "School changed from this week on. The week of 16 Nov keeps its own change: no School on Wednesday." It shows in the toast in the Widgets styles and the snackbar in Material, without Undo.
- Dragging or resizing one day of School or an activity, or Move to day... on one in Material, still changes that day only, and its notice now says so: "Only this Wednesday changed. To change every week, open School hours." (run setup again from Settings, for an activity or in Material). Undo works as before.
- Material's P, Z and F keys (plan, undo, Focus) have their own switch, Letter keys, in Settings → This computer, and it starts off, so none of them fires by accident. The 1 to 5 view keys keep their switch, now called Number keys, which stays on. Ctrl+Z, Ctrl+Shift+Z, Ctrl+Y and the zoom keys work whatever either switch says.
- One key set in both looks. The plain look has the same two switches as Material, Number keys and Letter keys, in Settings → This computer, saved in the same place, so a switch turned over in one look is turned over in the other. With Number keys on (the default), 1 to 5 open Day, Week, Month, My day and Settings in both looks. With Letter keys on (it starts off), T goes to today, D, W and M open Day, Week and Month, J and K step to the next and previous week, day or month, C adds homework, and P, Z and F plan, undo and open Focus, in both looks. In the plain look D, W, M, T and F no longer work without Letter keys, and T goes to today instead of opening My day (4 does that). No key of the set works while you type or while a sheet is open, and Help lists only the keys that work.
- Ctrl+Shift+F starts Quick focus in both looks, the same as the Quick focus button. It does nothing while you type or while a sheet or dialog is open, and Ctrl+F does nothing for now. Help lists it.
- Quick focus offers your homework. When a homework is on now, or is the next one today, the Quick focus screen names it in both looks and the session counts toward it, with a Just a timer choice beside Start that starts a timer tied to nothing. With no homework left today it stays a plain timer.
- Add fixed time and Edit fixed time accept a start that has already passed, today or on an earlier day of the week, in both looks, and a fixed time can be dragged to an earlier time today or an earlier day. The assistant helper follows the same rule. Homework still cannot be planned or pinned into the past.
- Material Week and Day zoom in two levels closer, to 192 and 256 px an hour. The far end (32) and the default (56) are unchanged, and a zoom you saved before keeps its size.
- Material Month entries have the same coloured left strip a block or homework has in Week and Day, in the same colour, instead of only the due-date chips having one.
- In the Material style, clicking the Week or Month title opens a small month to go to a date: a day jumps to that day's week (Week) or month (Month). The title takes Tab, Enter or Space opens it, the arrows move in the month, Page Up and Page Down change month, Enter picks and Esc closes and goes back to the title.
- In the Material style, Esc on a new Add fixed time or Add homework sheet with something typed closes it at once, and the next Add of the same kind opens with what you typed. Cancel and a tap on the dimmed area still ask "Discard your changes?", Edit sheets are unchanged, and the typing is forgotten after a Save, a Discard or when the app closes.
- In the Widgets styles, Esc on a new Add fixed time or Add homework sheet with something typed or picked closes it at once, and the next Add fixed time or Add homework (the Add button, Ctrl+N, C with Letter keys on) opens with it, as Material does. Cancel and the close button still ask "Discard what you typed?", and Edit sheets still ask on Esc. A time you never touched is not kept: the next sheet offers its own for the moment it opens, so a pin time or a start from earlier is never brought back by itself, and a pin time you did choose comes back as you chose it. The typing is forgotten after a Save, a Discard, a sign-out or when the app closes.
- In the Widgets styles, a sheet that opens with kept words puts the cursor after them, so typing carries on instead of replacing them.
- In the Material style, pressing and dragging the mouse no longer pans the Day and Week grid, so it cannot fight dragging across free time to add something. The wheel, a touchpad, the scroll bar, the keyboard and a touchscreen still scroll it.
- In the Material style, Week and Day show the current time in the hour column at the now line's height, in the line's colour, in your 12- or 24-hour clock. A screen reader says "Current time, 12:17 PM". An hour number the label lands on is hidden while it does.
- In the Material style, drawing or clicking on empty time in Week and Day lands on the Dragging step you chose (every 5 minutes or every quarter hour) instead of always on a quarter hour.
- In the Material style, the start and end time lists in Add and Edit fixed time, and the due time and Pinned time lists in Add and Edit homework, follow the Dragging step: every 5 minutes on 5, quarter hours on 15. A time already on the block stays listed, and today still hides times already over.
- In the Widgets style, clicking or right-clicking free time, and pressing to draw a new block, land on the Dragging step you chose instead of always on a quarter hour.
- An account that never chose a Dragging step now uses 15 minutes, new accounts included: setup shows 15 picked, and skipping setup keeps 15. 5 minutes is one pick away in Settings → Planning. An account already on 5 minutes moves to 15 once with this update, because saving any setting used to write 5 down whether or not you picked it; pick 5 again in Settings → Planning and it stays.
- Day buttons (the days of a block, School, activities, homework hours, routines and alarms) start on the day the week starts on. Each still means its own weekday.
- A new first day of the week shows at once on the screens already open, in both looks: Month, Day's small month and the date pickers redraw without leaving and coming back.
- Week in both looks shows the seven days from the day the week starts on, each named from its date, in Material and in every Widgets design: from Wednesday it runs Wednesday to Tuesday. Previous and Next move a week at a time, Today opens the week that holds today, and a change on a day after that week's Monday is saved with the week it belongs to, with Undo and Retry as before. With Show weekends off, Material hides Saturday and Sunday wherever they fall. Sheets, notices, the dial's row of days and the day buttons of a block, homework and Choose a time name the days the same way, and Setup's School and activity days reorder as soon as a first day is picked.
- Plan my homework, Replan all and Find a time plan the week on screen when it starts on another day than Monday: each day gets its own weekday's work and study hours and protected time, Keep weekends homework-free keeps Saturday and Sunday free wherever they fall, homework can go on every day of that week up to its due date, and homework added with no due date is due at 11:59 PM on the week's last day (a Tuesday for a week from Wednesday). Changing School or an activity from this week on in such a week changes it from that week on, and the days before the week keep it as it was; the "This week:" line and the one-day notice name the right weekday. Routines keep their weekdays wherever they are saved or copied. The assistant helper starts with the computer's first day of the week (or `--week-starts-on`), says it in whoami, and shows its week and month from that day.
- Setup in both looks and Widgets Settings no longer say "The Week view always runs Monday to Sunday.", and Help's line for Week says it shows seven days from the day your week starts on.
- In the Widgets designs Classic, Timeline, Bento and Retro, an empty Saturday and Sunday take less of the Week's width wherever they fall: from Wednesday they are the fourth and fifth columns, and Monday and Tuesday at the end keep a full day's width.
- The assistant helper checks your "Week starts on" setting on every tool call (so changing it in Settings reaches a running helper without restarting it, while `--week-starts-on` still overrides it), names `week_starts_on` on every reply that names a week, and accepts the week as shown (`week_start`, `0..=6` days from it, and `[first_revision, second_revision]` across the two stored weeks) in its block, completion, and `plan_homework` tools while keeping Monday stored weeks working too.
- Deleting School or an activity from this week on asks the same question when a later week has its own change. Except edited leaves that week's copy. All weeks on a week that does not start on Monday puts the new times on the right days. From today on, opened from a later week, still starts the day after the week that holds today. In the Widgets styles the Except edited button is the filled one.
- Changing School or an activity from this week on asks first when a later week has its own change, in both looks. All weeks replaces that change. Except edited, the default, leaves it. From today on leaves the week you see today (from the day your week starts on, so a Wednesday week keeps its Monday and Tuesday too) and every earlier week as they are, and from the next day on replaces those changes. Cancel saves nothing: on Setup's week page you stay there, with the times, the day cutoff and the week start still as you typed them. With no later week that has its own change, it saves as before and does not ask.
- When a new first day of the week moves a ticked day to another date, the move is easy to spot in both looks: in the Widgets styles the moved pill carries a ring, in Material the moved chip a dot, with a line under the day row naming the move ("Monday 2 isn't in this week any more, so it moved to Monday 9"), and a screen reader hears the line and the moved day's name. The mark and the line clear as soon as you touch the row, and on apply or close. This covers the routines sheet and Add fixed time and Add homework sheets reopened with typing kept after Esc.
- When a week-start switch moves a ticked day into another month, the note under the days names the month on both sides: "Monday 30 November isn't in this week any more, so it moved to Monday 7 December." A move inside one month reads as before, and in a note with several days each pair is judged on its own dates. The moved day's spoken name says the same.
- A sheet kept with Esc and opened again after the week start changed carries over only the days you ticked, each on its weekday, with the moved mark and note. A day still as FlexWeek put it when the sheet first opened is picked again for the new week, as a fresh sheet would, with no mark or note. This holds for Add fixed time, Add homework's pinned day and the Routines sheet, in both looks.
- A screen reader says the moved-day note ("Monday 2 isn't in this week any more, so it moved to Monday 9.") when it appears or changes in a sheet that is already open, once and politely, for example in the Routines sheet when the first day of the week is switched. A sheet that opens with the note is read with it, and a note that clears is not said.
- Plan my homework now also moves a session of this week whose time has passed and that you did not finish (its end is at or before the current minute) to a time still ahead, as Replan all my homework does, with the same notice. A pinned session, a finished one, one on now and one later today stay where they are, and every other planned time stays. The assistant helper's Plan and the phone's Plan do the same. If no room is left before it is due, it is left with no time rather than put in the past. The Help text for planning says so.

### Fixed
- In the Widgets styles, a new Add fixed time sheet says its length ("1 h") under the times again; it could say "End moved to 8:15 PM to keep it 1 h." although nothing had been moved.
- A homework session whose time passed without being finished, and that still needs time, is no longer shown as done. Day dial tags it "Missed" instead of "Done" and draws it like work still to do; Material Week no longer dims it, Material Day keeps it under Up next, and the Material homework list says how long still needs a time instead of "Everything has a time." Every look asks the planner which sessions are missed, so one whose time the focus timer already covers still reads Done. A pinned session that passed unfinished stays where you put it and its minutes still count as needing a time (see below).
- In a week that is over, a session that passed unfinished is named as missed, not as time that still needs a time there: the Material homework list says "History essay · 1 h missed", the homework list beside the week in the Widgets styles says the same, and the status line says "1 h missed". To give it a time this week, use "Plan into this week", which the window offers when Plan has nothing to place. This week reads as before.
- Plan for unfinished homework and pasting a homework count a missed session the way the homework list does: when a missed session comes back for less than its homework still needs, the few minutes no session holds are said ("History essay has 5 min left, less than the 15 minutes Plan places.") instead of "That homework is already fully planned."
- Skipping School on one day and then changing School hours no longer removes that day from every later week, and a change to School hours no longer turns a one-week name ("School trip") or start into your usual School.
- A day you deleted or moved in a later week no longer comes back, or shows twice, after School hours or Setup change School from an earlier week.
- An activity you ended "this week and later" stays ended when its time is changed from an earlier week.
- Running setup again in a week where you deleted School for that week only no longer brings it back that week.
- Removing an activity in Setup no longer gives the activity after it the removed one's number, so each activity keeps its own skipped days in later weeks. New activities get an id of their own.
- When a homework time has already passed, the message names the next time on your Dragging step: on 5 minutes at 7:02 PM it says "Choose 7:05 PM or later today" instead of 7:15 PM.
- In the Material style with Letter keys on, T goes to today in the view you are on: Day shows today again and Month shows this month, as Week already did.
- In the Material style, the now line in Week runs through today's column only and is drawn over the blocks, with its dot on today's left edge; Day draws it the same way. Today brings the line back into view when this week is already open and was scrolled away, and when you come back from another week, and the line moves to the current time as soon as the app comes back to the front.
- In the Material style, a fixed block has a menu with Edit and Delete on right-click, Shift+F10 and the Menu key, in Week and in Day. Delete asks the same question as the Edit fixed time sheet.
- Edit fixed time, and the Pinned time in Edit homework, show a time that is not on a quarter hour (for example 4:55 PM from a 5-minute drag) instead of a blank field, and Up and Down step from it in time order instead of jumping to midnight.
- In the Material style, tapping a row of an open list that hangs outside a sheet (a due date, for example) picks it instead of asking "Discard your changes?".
- Help opened from Material now works from the keyboard: Esc closes it, Tab reaches the Close button with a focus ring, Space presses it, the keyboard goes back to Material afterwards, and Material's own keys no longer change the screen behind it. Its keyboard list shows the keys Material answers to (1 to 5 only while Number keys is on, P, Z and F only while Letter keys is on) instead of the Widgets styles' D, W and M.
- The assistant helper keeps the right time while it stays open: once your session runs out it refuses the next call, "today" follows the date, a restore point carries the time of its change, and past-time checks and Plan use the current time, instead of the minute the helper started.
- In the Material style, the first menu on a block opened near the bottom of the window no longer runs off the bottom edge.
- In the Material style, the Duplicate and paste preview that opens over Material now takes the keyboard: Esc closes it and adds nothing, and the number keys no longer change the screen behind it. Every other window of the Widgets kind that opens over Material (the same pattern as Help) holds Material's keys the same way.
- Plan my homework says what it did, and the minutes it could not place are no longer lost. A homework with a few minutes that do not fill a quarter hour (for example a 60-minute essay with a session you shortened to 5 minutes) was planned for 50 of its 60 minutes and the other 10 appeared nowhere. Now the notice and the status line say what was placed and name the homework with minutes left: the plain look says "Placed 1 homework block. History essay still has 10 min with no time." and Material says "Placed 1 of 1. History essay still has 10 min with no time." (its "of" counts the homework Plan tried, so a plan that places nothing says "Placed 0 of 1", not "0 of 0"). A homework that also has a session still waiting is named with all it still needs, for example "Science fair poster still has 9 h 55 min with no time.". The Material drawer lists "History essay · 10 min with no time" for the minutes no session holds, under the cards that show the sessions still waiting, and the More count and "time still needed" include the 10 minutes. The count no longer shows a wrong line for a moment after a change in the open week is saved, and stays right when the app then cannot reach the server or an Undo or Redo cannot be saved, and it is right straight after a session is moved into or out of another week, without waiting for the app to read the numbers from the server. It no longer offers Plan for homework that is already over-planned after an unsaved shortening. Plan still places only whole quarter hours and never lengthens, merges or moves a session you shaped by hand.
- The notice after Plan no longer says "1 with no time yet" (the plain look) or "Placed 1 of 2" (Material) for homework that was just given a time. The count is worked out after the plan, not from the numbers read before it, on the 15-minute step as well as the 5-minute one. When Plan finds nothing to place, the line now counts a leftover under 15 minutes ("10 min still needs a time") instead of saying "Everything has a time."
- After Allow splitting, if the plan it starts cannot reach FlexWeek, or a save of the new sessions or of that plan does not go through, the next Plan (after Retry, where a save failed) still gives every session Allow splitting made a time this week where they fit, instead of holding part of the homework back for next week.
- Plan on the phone and through the assistant helper now gives homework set to "Spread over days" and due more than a week away its share of this week when its session is already saved without a time; it was given no time this week. On the computer, such homework whose session waited in an earlier week is no longer shared out as if it were twice as long, and Plan right after you shorten a session places the minutes you cut, even before the app has read its numbers back from the server.
- Homework past its deadline with fewer than 15 minutes left (for example 5 minutes after a 25-minute timer on a 30-minute homework) now stays in Overdue and Left from last week, and a leftover of 20 minutes is listed as 20, not 15. Pasting or duplicating a homework session with less than a quarter hour left, or a copy shorter than 15 minutes, now says so in minutes instead of "No unplanned time remains for this homework."
- With the week starting on Sunday, Month showed nothing on a date of its first row before that row's Monday (Sunday 29 November in December 2026). It now shows that date's homework and blocks, and so does any other first day of the week.
- With the week starting on a day other than Monday, FlexWeek no longer reloads the week again and again as if another program had changed it. It kept the window busy and slow whenever anything was saved, by the app itself or by a linked phone's sync, and could wipe a change made just before.
- Homework you delete while another week is open no longer comes back when you return to a week with unsaved changes, and the week is no longer shown as changed by another program.
- The assistant helper's delete of School or an activity "from this week on" now also removes a later week's own changed copy of it, as All weeks does in the app. Weeks before the one it was asked from, and earlier days of that week, are left alone.
- Homework you add or edit through the assistant helper with "spread over days" now works as the Spread over days choice in the app: it is saved as Spread over days and cut into sessions of an hour (or what is left) on different days from today up to the due date (as in the app, only for 60 minutes or more and when the homework is not already in several sessions in this week; otherwise it is saved as In one go and keeps its times), replacing the time it had before (sessions you ticked done stay and count as done), so Plan places each one on its day. Before, it was saved as In one go and Plan placed it whole. In one go and leaving the choice out are unchanged, and an edit that leaves it out keeps what was saved. Sending the same edit again with the choice added or removed is refused as changed data instead of repeating the first answer.
- Time you have done now counts wherever FlexWeek counts what a homework still needs: "left from last week", the homework that needs a time, Plan, Day's due-soon list and next step, Month's deadlines, the homework list, and Spread over days in both looks, on the phone and through the assistant helper. Editing a homework keeps it too. Done time is whichever is more, the focus timer minutes or the minutes of sessions you ticked done in any week, never both added together, because the timer is kept per homework and a session you both timed and ticked would count twice. A 2-hour homework with an hour ticked done needs 1 hour, not 2, one whose only session you ticked done last week needs nothing, and 30 minutes timed plus the same 30-minute session ticked still counts as 30. The phone counts the same way. "Left from last week" no longer lists homework whose time is already planned: a project that runs over two weeks with the rest of its time placed this week used to show "1 left from last week" every week and Plan into this week answered "That homework already has a time." The line now shows only the minutes that still have no time, a session whose time passed unfinished counts as needing one, and Plan into this week places those minutes.
- Plan into this week now moves a homework session that was planned for a time that has passed and not finished (and not pinned), when "left from last week" counts its minutes. It used to leave the session at its old time and answer "That homework already has a time." The Plan into this week button on a single homework in the Overdue and left from last week panel gives a session that is waiting for a time its time, instead of saying the homework is fully planned.
- Undo of a homework delete no longer loses minutes when you had shortened its session and the app had not yet read the numbers back from the server: a 60-minute essay with a session cut to 5 minutes, deleted and brought back, shows 55 minutes with no time again, not 0.
- In the Material style, the Plan my homework button is on whenever Plan can place something: a session waiting for a time, a session of this week that passed unfinished, or minutes no session holds that make a whole quarter hour (for example a 60-minute essay with its session cut to 5 minutes). It stays off when only a few minutes under a quarter hour are left.
- Spread over days gives the minutes a homework still needs a day with no session of it first. A session of the homework that already has a time no longer gets a second share on its day while another day before the due date is free; a day with one is used only when every day has a share.
- Help now says a planned homework keeps its time unless that time has passed, the work isn't finished and you didn't pin it, which is when Plan moves it. The assistant helper's Plan description says the same.
- A homework saved In one go is no longer cut into two sessions by Plan when Split long tasks is on. The setting splits only long tasks that are not homework; homework follows its own In one go or Spread over days choice (Spread over days already cuts it into sessions of an hour or less).
- Opening next week after planning this one no longer lists homework as "1 h left" or says "3 h still needs a time" when every minute already has a time later this week. A planned session in any week holds its time while that time is still ahead; only one that passed unfinished needs a new time.
- The notice after you add, move or place a block names the day from the week on screen: in a week that starts on Wednesday, dropping Science poster on Friday says "Placed Science poster on Fri 4:30 PM", not "Wed".
- In the Widgets styles, the week notices time passing by itself: when a day ends, the header marks the new day as today, and when a planned session's time passes unfinished, the homework list stops saying "Everything has a time." without you pressing anything.
- Ending a focus session early now keeps the minutes you had worked. They count toward the homework, as the End question says, instead of being lost, so the homework no longer asks for time you already spent. Nothing is marked finished by ending early.
- In the Material style, "Add fixed time here" and "Add homework here" on free time in Week and Day now open with the words kept by an earlier Esc, the same as the + button does. The day and time you clicked are the ones the sheet shows.
- In the Material style, an open drop-down list (Week starts on in Settings, and the date and time lists in Add and Edit homework and fixed time) now moves with Up and Down and picks with Enter; before, the arrow keys and Enter did nothing while the list was open.
- In the Material style, the number beside "No time yet" in the homework drawer counts each homework the drawer lists once, whether it is a card, a line for minutes that have no session ("Science poster · 1 h with no time"), or both, so it no longer says 0 beside them and matches "N homework need a time".
- In the Material style, Week has a line above the grid when homework is overdue or left from last week, saying "1 overdue · 1 left from last week" as the Widgets styles do, with Plan into this week and Mark as finished, which do what the Widgets buttons do. It is not there when nothing is left over.
- Plan my homework and Replan all no longer give a homework twice its time when the week starts on another day than Monday. A 1-hour homework now gets 1 hour, on screen and as saved.
- Homework you add today in a week that does not start on Monday no longer shows as "left from last week", and Plan my homework no longer asks "Before planning" about it. A session that passed unfinished before the week on screen still shows as left from last week, also when it was on the days just before the week's first day.
- The assistant's day and month readings now count homework planned later this week the same way the week screens do: a homework whose session is still ahead of now needs no time, and one whose session passed unfinished still does. They said it still needed the full time while next week was asked for.
- A "no longer fits" note in a week that starts on another day than Monday now names the right day.
- In the Material style, Plan my homework now places the minutes no session holds when it is on without a card in the drawer. It did nothing when pressed.
- The assistant's day and month readings no longer count a session that passed unfinished earlier in the week asked about as planned time. A homework missed on Tuesday now shows as still needing its time, and the next step is to plan it.
- Plan my homework no longer gives a homework due in more than a week less time than its share because of a session that already passed unfinished. A session that passed holds none of the week's share.
- When the assistant plans a homework whose passed session cannot fit before its due time, it now saves that the session has no time. The passed time used to stay on the week.
- The count beside Plan my homework now goes up at the moment a planned session passes unfinished, with no other click. It stayed at zero while the side panel already listed the homework.
- In the Material style, an Add homework sheet kept with Esc now checks a time you pick later against the time it is then, not the time when you first opened it. A time that has already passed is no longer accepted.
- Pressing End on a focus session after opening another week now counts the minutes worked toward the homework. They were lost, and the End question said 0 min.
- A homework session you placed by hand whose time passed unfinished now still needs its time on every screen: the week, the side panel, Plan's count, the day, the month, the assistant and the phone. It stays where you put it, and Plan my homework gives its minutes a new session.
- Plan my homework now places everything in one press when a homework has a session waiting for a time and another pinned session that passed unfinished. It placed only the waiting session and needed a second press for the passed session's hour.
- In a week that is over, a session you pinned that passed unfinished now reads "pinned, in the past" in the homework list, the status line and the side panel, in both looks, where an unpinned one reads "missed". Its minutes still count as needing a time.
- Plan my homework no longer fails with "Check the required fields, dates, times and lengths" after you move a new session it made onto a time by hand and that time passes too, or when such a session is still waiting while more time is needed (after you raise the estimate): the minutes get one more new session of their own, and a session you placed keeps its time.
- In the Material style, Place now on a homework card waiting for a time places that session, instead of picking a session of the homework whose time has passed and showing "Check the required fields...".

## [1.3.0] - 2026-11-10

### Added
- The assistant helper (`FlexWeek --mcp`) can plan a day: `plan_homework` runs FlexWeek's own Plan my homework for a week or one day and says what it placed and what it could not; `add_block` and `edit_block` add and change breaks, meals, events and other fixed time; `skip_block_day` takes a day off one block. School and activities may now be moved, changed, skipped or deleted for this week, or from this week on.
- Every change the assistant makes saves a restore point first ("Before assistant ..."), and `restore_point` brings the schedule back to one in a single step, as Restore in the app does. The assistant keeps at most 10 of the 20 restore points and never drops the student's to keep its own (only when the student alone has 20 does a change drop their oldest, as any save does), and a refused change, or a restore repeated with the same operation id, leaves every restore point as it was.
- Material Week zooms the hour grid like Widgets: Ctrl+= and Ctrl++ zoom in, Ctrl+- zoom out, Ctrl+0 restores the density height, Ctrl+wheel zooms about the pointer, and a − + pill sits in the corner above the hour labels.
- Dragging across empty time on the Material Week grid draws a snapped range and opens Add homework pinned to that day and time.
- Settings → Computer has Get developer builds: this copy also gets developer test builds, and still moves to each official release when it is newer.
- Widgets Settings → This computer also has the Get developer builds switch, under Updates; it shows and saves the same setting as Material's.
- Developer builds: `scripts/dev-release.sh` starts a GitHub build of main that replaces the `dev` pre-release with a Linux tarball (never marked latest).
- A seed colour can build a Material scheme: six palette styles, light or dark, and a contrast from low to high. Dynamic color uses the desktop's accent when the platform supplies one.
- Material 3 is a style choice beside the existing ones. Choosing it opens a Material window on the real week, and choosing a Widgets style swaps back, with no restart. Today's app stays the default. The Material window has Day, Week, Month, My day, and Settings, and the week's homework list sits on the right.
- Settings → Look shows a live preview of the main view and the day screen as you change a style, its options, or the look, including the accent, with Fit and Actual size as in My Look.
- Planner settings are stored and used: weekends homework-free, a 15- or 30-minute buffer, urgent deadlines first, splitting a task longer than an hour, and showing weekends. The study cutoff stays the existing day cutoff. Defaults leave an existing week where it is.
- Material's Focus screen covers the window: phase, task, timer, Pause or Resume, Skip, Finish and Back, on the same timer Widgets uses. Rain, Lo-Fi and White noise play while you focus and pause with the timer; Spotify still opens the Settings link. Auto-mute holds reminders during a focus work phase. Auto-complete, off by default, finishes only that session's block.

### Changed
- The assistant's `set_homework_done` and `set_block_done` take an optional `expected_revision`, checked like the other writes when it is given. Clients that leave it out work as before.
- Developer builds are titled with their commit after the version number, for example "Developer build 1.2.0.202611071200 (4b3e1cd)".
- A developer build that is replaced stays on GitHub tagged by its commit (dev-<commit>), and the updater also reads a developer build title that names its commit after the number.
- Material Month's "Show study time per date" now fills each date from the bottom, full at three hours: the homework tint is planned time and a deeper homework colour is time done. The old 3 px line was too faint to see.
- On a wide Widgets Settings window, Look's live preview sits beside the cards (about 60% of the stage) and stays put while they scroll; below 1000 px wide it stays the strip on top.
- Material Day shows the day's hours in one wide column, with the same blocks, now line and zoom as Week, remembering its own height under material.day.
- The One thing day shows the current task's title large (28 px) with the time left under it; during homework, Homework finished is the one filled button and Focus, Running late and Back are text buttons.
- The "New in 1.0.0" notice is a plain card with readable words, one Choose a look button and a close button; Esc closes it and Tab reaches it.
- Settings → Look shows each look as a 160 px card with a Current chip on the one you wear, and Material 3 is one of the cards. Current stays only when Material actually opened, and choosing the card again retries a failed open.
- With the Retro layout, the top bar and the Settings page take Retro's colours for backgrounds, text and controls too.
- "Plenty of time" is no longer shown for homework due within 24 hours, in the Widgets styles and in Material's Week and Day; it says "Tight" instead. Date-only and 23:59 deadlines use the same end of that day as the rest of FlexWeek, including after this week's Sunday, and Day uses the real clock when you look at another day.
- The Add homework sheet uses the same words in every style: the last step's button says "Save", the one-hour chip says "60 min", and the estimate shows "min" after the number. Material Settings → Planning offers the same seven study cutoffs as the Widgets styles, written in the 12- or 24-hour clock you chose, wrapping so every choice stays reachable down to the window's minimum width.
- The focus card, the compact focus rail and the focus screen name the same homework. The compact rail elides a long name so the time left stays in the rail at Large text. Pause and Resume no longer shift the buttons beside them, and the Timeline week keeps a one-hour block's title without writing below a short block.
- In the Material style, clicking a homework block, a homework card or a Day row opens it for editing; marking it finished has its own round button, and right-click or Shift+F10 opens Edit, Mark finished and Delete.
- Spread-over-days homework sits on different days when it can, and the plan toast says so when two parts have to share a day.
- The planner uses earlier free days before the due date instead of stacking everything on that last day.
- A new or unset account leaves 15 minutes after events and between tasks. Choosing None keeps no gap.
- Material Day and My day show leftover counts, the free-time Now card, Up next and Done, and a homework check with Undo.
- Spotify for blocks is one link in Settings. Add and edit no longer ask for a link on a block or on homework. Open Spotify link and Focus set to Spotify use that link. A block starts with it only when the alarm sound is Spotify. A link already saved on a block stays in your data.
- Refined the look of the existing styles: surfaces separate more clearly, calendar blocks carry a one-pixel shadow, and planning moves ease over 220 ms.

### Fixed
- When a save you started with a button (Retry save, Plan and others) fails, FlexWeek now waits the full six seconds before it tries again by itself, instead of trying again half a second later and taking Retry save away.
- Get developer builds shows only on the Linux tarball install, in Settings for both designs. Windows and AppImage installs have no developer builds, so the switch is hidden there and a saved setting no longer asks for one.
- On Material My day, the done tick on each Up next homework row sits in the same round outline as the done circle on Week and Day blocks (same size rule, light and dark colours, focus ring and pointer), with the same click target and name.
- A time on a Material Week or Day block is never cut part-way. When the whole range does not fit (a narrow block in a stack of three, or a narrow window at larger text) the line shows the start alone, such as "4:45 PM", and when even that does not fit the line is left out; the time is still read out and shown in Edit.
- Material Add and Edit homework: the Pinned time list for today starts at the earliest time still allowed (the one the note under it names) instead of offering times that have passed. Other days keep the whole list, and a past time the homework already has stays.
- Material menus: choosing a row with the mouse, such as Place now on a drawer card, no longer also opens the card or block under the menu, and a click outside the card menu only closes it.
- Material Day opens with the block that is on now shown whole: its top, its done circle and the hour label at its start are no longer cut or hidden behind the zoom buttons (unless the block began hours ago).
- Material Week and Day: the hour rows grow with Text size also after you have zoomed the hours. Before, a zoomed row stayed the same at Large and Larger, so one-hour blocks kept cut titles and no time line. Zoom still steps through its own levels; the row is drawn that level times the text size (1.3 at Large, 1.6 at Larger).
- Material Settings: row help lines wrap instead of being cut off, so the keyboard shortcuts line shows Ctrl+Y.
- Material Add homework at Larger text: a long due date such as "Tomorrow · Fri 6 Nov" wraps to two lines instead of being cut off.
- Material: leaving a sheet you changed asks "Discard your changes?" (it said "Discard what you typed?" even after only picking a time or a date).
- Material Week: dropping a homework card on a time that has passed says "That time has passed..." in the snackbar instead of doing nothing.
- Material Add/Edit homework: ticking "finished" clears the "That time has passed" message, since a finished task is not held to the clock.
- Material Settings > Planning: Study window cutoff now has a "No limit" choice, so the current setting is always marked. A saved cutoff that is not one of the usual times (for example 10:15 PM) is shown as itself in Settings and kept when Setup is run again, instead of showing "No limit" or being reset.
- Material Edit and Add homework: a pinned time that has already passed today shows "That time has passed. Choose ... or later today, or another day." as soon as it is picked, and Save still refuses it.
- In Material, Esc closes the "Replace timer" question like Keep current timer: nothing changes and you stay where you were.
- While a focus timer runs, Material's Now card on Day and My day names it with its time left ("History essay", "13 min left") and its button reads "Back to History essay", opening that timer. Starting focus on the homework whose timer is already running opens that timer instead of asking to replace it with itself.
- When a focus timer runs out, Material's Now card on Day and My day keeps the homework's title with "Session finished" and two buttons until you choose: Mark finished marks that homework done and clears the timer, and Start again starts a new timer on the same homework without asking to replace the finished one. A finished Quick focus is named "Quick focus" and has no Mark finished. After either button, or when the timer is cleared another way, the card goes back to its usual text.
- On Material's Now card, pressing Mark finished from the keyboard moves focus to the card's other button instead of leaving it on the button that just disappeared.
- When the Now card goes away while it holds keyboard focus because nothing else is on today (Mark finished on the day's last homework, by key or click, or OK on a finished session), focus goes to the page's title at the top of Day and My day, with the focus ring after a key, and the next Tab moves on to the top bar's buttons instead of starting over at the + button.
- When a focus session ends on homework that is already done (for example finishing homework automatically marked it), Material's Now card says "Finished" with one OK button that clears the timer, then goes back to its usual text. It no longer offers Start again or Mark finished.
- Pressing the Now card's button on Material Day or My day leaves keyboard focus on that button, so after the screen or question it opens closes (Esc on the "Replace timer" question included) focus comes back to it instead of the rail's Day button.
- Material: Ctrl+Z now undoes the last change, so it takes back Place now, a drag, an add, a delete and a finish, just as the Undo button does; Ctrl+Shift+Z and Ctrl+Y redo. They stay off while you type in a field or have a sheet open. In Material, when Place now or Plan my homework finds nothing to change, its message no longer offers Undo, which would have undone an earlier change.
- Material: Place now, and Enter on a homework card, puts the homework at the first free time from now that fits all of it, inside Study hours and around fixed time and the usual gaps, on the next day that has room when today has none. The message says where: "Placed Math worksheet on Thu 5:45 PM." When there is no room anywhere this week it says so, with no Undo. Where Plan my homework puts homework is unchanged. Material Settings lists Ctrl+Z, Ctrl+Shift+Z and Ctrl+Y beside the one-letter shortcuts.
- Material Week drawer: a homework length such as "1 h" or "30 min" stays on one line, so "h" is never left alone on the last line at Large and Larger text.
- Material buttons with an icon, such as "Plan my homework": the icon grows with the text size and is centred on the label.
- Every Material picker opens with the chosen value in view and selected instead of at the top of the list (a 7:00 PM time no longer opens at 12:00 AM); on a closed picker Up and Down move to the previous or next value (a quarter hour on a time picker), and Space, Enter and Alt+Down open the list.
- The open app shows an assistant's change (made through `FlexWeek --mcp`) within a few seconds instead of after a restart. Unsaved edits are kept and the week is marked as changed elsewhere (More > Reload this week shows the change), an open sheet holds the reload until it closes, and the app's own saves never reload it.
- Several changes an assistant sends at once all apply. Before, some came back as a conflict until they were sent again one at a time. A change made against homework or a week the student has changed since is still refused.
- Material Day's month panel is as wide as the mini month, so no weekday column is cut off at Larger text.
- Material Day and Week hide an hour label that would be only partly shown at the top of the hours pane, Day's zoom control never covers an hour label, and Day leaves a small gap between the Now card and the hours.
- A click or a drag over empty time on Material Week and Day opens a small menu at that spot, Add homework here and Add fixed time here, each opening its sheet with that day and time (a click gives an hour from the nearest quarter hour); before, a click did nothing and the fixed-time sheet could not be reached. Clicking the snackbar over the grid no longer opens that menu, Esc closes it and gives the focus back, and a card that takes the focus while it is open keeps it.
- A short block on Material Week and Day keeps its words inside its border: a title that would push the time out shows on one line, and when even that does not fit, the time line is left out.
- Material Week and Day widen the hour column to fit its labels at Large and Larger text, so "10:00 AM" no longer loses its first digits, and the Week shows the time now again after the text size or density changes.
- Material Week and Day draw blocks that share time overlapped and offset, so a homework pinned over Soccer shows and opens instead of hiding under it: the earlier block keeps the whole width of the day, the later one lies on it, shifted right, and every block sits at its own time. The covered block's name shows where it can be seen: above the block on top when that starts a line or more later, below it when it ends a line or more earlier, and otherwise up the covered block's left strip, turned on its side, with the strip widened to fit it. Its time shows only where it fits whole. The block on top has a light shadow in light themes and a thin outline in dark ones, where a shadow does not show. With three or more, each steps further, and a deep stack stays inside its day. Every one opens with a click (the covered one on its name or its left edge) and takes Tab in time order, and a covered block comes to the front while it has the keyboard. A covered homework's done circle shows whole beside its name, or not at all.
- Material Week: School, activities and breaks open on click and with Enter, and take Tab, as they do in Day; before, only homework did.
- Material Week: a homework card dropped on the grid lands at the time under the pointer, on the student's drag step (5 or 15 minutes); before, it went to the start of that hour, so a drop at 4:15 PM landed at 4:00 PM.
- The Material fixed-time sheet says "Soccer is at that time too. Both will show, one slightly over the other." for a time that overlaps another, as Material draws it; the classic styles keep "side by side".
- On Material Week and Day, every homework block keeps its whole title and its done circle: when the circle on the title row would cut the title short, it sits in the block's bottom-right corner instead, never over the title or the time line. Where it sits beside the time line and the whole range does not fit beside it, the line shows its start alone ("18:45", never "18:45–..."); the whole range is still read out and shown in Edit. That holds whether or not the block shares time: a block narrower than about 78 px (over another block in a narrow window, deep in a stack of three or more, at larger text, or in a Day lane), or one alone whose title is too long to fit beside the circle, such as an ordinary one-hour homework in Week. The corner circle grows with the text and is never under 20 px, and it clicks and takes Tab like the one on the title row. Only a block too short for it below its title (a 30-minute block, for example), too narrow for it (a few pixels wide, deep in a stack), or so narrow that even the start would be cut beside it (at normal text size, a one-hour homework under about 92 px wide on the 12-hour clock, which is a window under about 1,150 px, or under about 76 px on the 24-hour clock) hides it, and there the time line takes the whole width; Edit, the right-click menu and Shift+F10 still finish the homework. A title too long for such a narrow block breaks inside its words and ends in "..." instead of being cut off by the block's edge.
- Material Focus: Esc and the Back arrow leave the screen with the timer still running; only Finish asks "End this session?".
- Material: Running late and Unfinished, opened from the More menu, take the keyboard, so Tab moves through their controls and the focus ring shows.
- Material Day and My day: the Now card says the free time and what comes next, for example "Free for 20 min" and "Next: Soccer at 4:00 PM". It names a homework only while that homework is happening, with its time left, and its button names the homework it starts ("Start History essay"). While a fixed block such as Soccer or School is on, it says what is on and until when, then what comes next ("Soccer until 5:30 PM", "Next: History essay at 6:45 PM"), with no Start button; where two fixed blocks overlap, it names the one that ends last. Before, the card was gone then.
- Material text fields (the add and edit sheets, Running late, Settings and sign-in) show focus the Material 3 way: their own border turns the accent and thicker, with no second outline, and nothing runs through the field's label.
- Material: Large and Larger text now reach every screen, including Settings, Month, Focus, the add and edit sheets, block times, the Now card, the mini month and section labels; rows, month cells and the hour labels grow to fit.
- Autosave waits for you to stop changing things by elapsed time, so setting the computer's clock back no longer holds a change unsaved until the clock catches up.
- Material Day keeps its blocks when the clock ticks, still shows Saturday and Sunday when Week hides weekends, only jumps to now when opening a date, and leaves 16 px so the now line shows past the blocks. Every Day block opens with a click, Tab, or Enter; Space marks homework finished.
- Material Month due chips use the homework class tint and icon instead of purple, overdue chips use the overdue tint, Settings → Look's Widgets styles control is a text button, and the Week now-line passes behind blocks.
- Material controls follow the B3a3 shapes: 8 px corners on cards, sheets and dialogs, 6 px on buttons, fields and the add button, and pills only for chips. Each screen has one filled button; the others are text buttons. The add button is a plain card-coloured button with a blue plus, a choice row shows the picked option as a chip, and the selected rail item is a light tint with a blue icon. The focus ring shows after a key press and hides after a mouse press, so clicking or opening a sheet with the mouse leaves no ring while Tab and Esc still show one, and a focused field draws one border.
- Material Week and Day blocks wear their class colour as a left bar on a faint tint with dark text (no purple). Past blocks fade only their fill and bar, and their words stay readable. Status chips show an icon with the word (Plenty of time, Tight, Cutting it close), and Plan my homework turns into a quiet text button when nothing is waiting.
- Material has a new default colour preset, Slate (the B3a3 design): a light grey page, white cards with a faint edge, dark text and a blue accent, or the matching dark colours. Every preset now uses these neutral page and card colours instead of a lavender tint, and only its accent differs. Material text uses Inter instead of Roboto Flex. Week blocks get class colours: School blue, Sports green, Activity teal, Homework amber, Study rose, and grey for meals, sleep and free time.
- In Material, a choice row (homework length, When, Sessions, Settings choices, the preview's Fit or Actual size) keeps its tick on the value really in use: typing a length after clicking a chip no longer leaves the old chip ticked.
- The Undo notice stays at least 10 seconds, waits while the pointer is over it or it has keyboard focus, and shows Ctrl+Z. Material Settings → Look has a Text size choice that applies at once and makes Week and Day rows bigger, up to 1.6x. Disabled buttons are skipped by Tab, a focused Week block scrolls into view, Month dates use the shared focus ring, and focus lands on the Undo notice or Plan after planning and returns to where Focus mode was started.
- In Material and Widgets, pressing Escape closes the Manage account and Advanced settings sheets/dialogs and returns keyboard focus to the opening row or control.
- Widgets Add and Edit fixed time dialogs prompt before discarding unsaved changes on Escape or Cancel, and Look editor reaches Done within five Tab presses.
- Widgets Settings and the More menu include a Back to Material button and menu entry when switching back to Material 3.
- Material Day returns to today when opened from the rail or bottom bar, and scheduled fixed-time blocks in progress stay in Up next until their end time.
- The Settings → Look preview grows with the window (about 40% of the page, never below 240 px) instead of holding a fixed strip, so the fitted picture stays readable on a large window.
- In Material sheets, only Esc, Cancel or clicking the scrim asks to discard typed homework, the prompt is modal, and Keep editing returns focus to the exact field.
- Linux tarball updates replace the whole FlexWeek folder instead of nesting it inside `app/`, refuse a folder that holds your data, and AppImage login entries point at the AppImage.
- Material Settings Look labels and choices update legibly when switching between light and dark.
- Pressing Return in Material setup commits and formats School times consistently.
- Keyboard and accessibility actions inside Material settings previews leave live planner navigation and homework unchanged.
- Bento's drag instruction stays above the floating Undo notice.
- Tab and Backtab on a Material sheet or Settings prompt move between the open controls and wrap both ways, including from the last button back to the title field. The week, rail and Add button behind a sheet do not take the keyboard until the sheet closes.
- Saving a second Material homework edit while the first save is still going no longer throws the second edit away. Save stays off and the draft stays until that save finishes. A fixed-time save or delete, and ticking homework finished on Day, wait the same way.
- Tab stays on the Focus screen and its End dialog, not on the Add button or the rail underneath.
- Number keys, Z, F and P do not change the page while a Settings look prompt is open, and Undo, Redo and More in the top bar do not act. Digits still type in the prompt's field.
- My day still shows today's work after you browse another week or a month date.
- If Material setup cannot open, finishing from the Widgets pages keeps the Widgets step and does not apply the abandoned Material style.
- Material Find a time for homework that is not overdue shows the same preview Widgets uses. Nothing is saved until Accept; Cancel leaves the week unchanged.
- Material Routines and discard prompts use the same words as the Widgets sheets.
- Material Settings shows a saved reminder lead that is not Off, 5, 10 or 15 minutes, and does not change it just by opening Settings.
- A failed Material weekend-setting save shows an actionless error, so it cannot undo an earlier schedule change.
- Opening another window in the same session no longer crashes while menus take or drop their shadow.
- Overdue count announcements use the visible More control, with a window fallback while Settings is open.
- Material keeps an unsent Settings change across a swap back, shows a visible fallback when it cannot open, and does not retry that version at start-up until the student chooses Material again or the app version changes. Its clock keeps moving, More lists only actions that work on Material, and Add homework works from the keyboard.
- Signing out waits for an unsent Settings change. When that save does not land, FlexWeek stays open and the change stays on screen.
- A split task is saved as both halves, and the second half keeps the original deadline. A buffer no longer pulls the study cutoff earlier. Splitting the same task again, or into an id that is already used, does not happen. Opening a paired phone that is still on the migration defaults does not erase planner settings chosen on the desktop.
- Saving planner settings back to the defaults before the first sync keeps that choice when an older device still has other values. The phone plan review shows every half of a split task, including one that is still waiting.
- Planning that splits a long task into focus chunks keeps the times just chosen for other homework, and does not put a pin back on homework the planner left unplaced.
- The sign-in field's focus ring stays readable on a pale accent, and still uses the default blue when that blue already reads.
- After you save a new block in Bento, the keyboard stays on that block even if the week refreshed while the editor was closing.
- Settings Month preview stays current after save, Undo, and Plan, clears loading on every early return of the current request, rejects late replies, places Retry above the input shield as a focusable button, and reduces passive preview Tab stops to 3 or fewer.

### Removed
- "Save this week now" in the Widgets More menu and "Save" in Material's More menu: FlexWeek saves after every change. Ctrl+S still saves at once, including in Material.

## [1.2.0] - 2026-10-26

### Changed
- Simplified the planner with a quieter Plan button, rail sections separated by type and spacing, and more calendar space after removing the repeated status row.
- Moved Week as a list to More while preserving Ctrl+Shift+L and keyboard focus return.
- Moved the phone sync indicator into the top bar beside More and Settings.
- Linux downloads continue to include the MCP assistant helper; its tools are unchanged in this release.

### Fixed
- Settings no longer draws a blurred strip above its footer while scrolling.
- At 1024 x 640 with Large text, Unfinished moves action buttons under long words and scrolls its rows when space is short, keeping Hide visible.
- A background calendar refresh keeps the keyboard's place when you return to FlexWeek.

## [1.1.1] - 2026-10-20

### Added
- The Linux download and its AppImage carry the assistant helper, so an assistant starts it from the installed package with `FlexWeek --mcp --read-only`; Windows does not ship the helper.
- The assistant helper has a read-only mode (`flexweek-mcp --read-only`) that offers only the read tools, for an assistant that should see the schedule but never change it.
- An assistant on this computer can now change the signed-in schedule: add, edit, finish and delete homework, mark a block done, and move or delete a block. A retried request changes things once, a request made on an out-of-date week changes nothing, and school and activities still change only in the app. Its changes reach a paired phone like any other.

### Changed
- Reading the schedule through the assistant helper no longer extends Keep me signed in; only using FlexWeek, or a change the assistant makes, does. An assistant that only reads cannot keep you signed in for ever.

### Fixed
- The assistant helper no longer creates an empty FlexWeek database when the kept session file outlives it; it says "Please sign in" instead.
- The assistant helper finds FlexWeek's data where the desktop keeps it when `XDG_DATA_HOME` is set.
- Assistant schedule writes use the same local date and time, including on computers outside UTC.

## [1.1.0] - 2026-10-20

### Added
- An assistant on this computer can read the signed-in schedule: today, the week, the month, homework, routines and restore points. It uses FlexWeek's session file, opens no network port, and on Windows it stops until it can check that the file stays private.
- Phone: an "Up next" home-screen widget shows what is now or next and the two things after it, counts down to the next start, and opens Today when tapped; tick a homework on it to mark it finished.
- Phone: a running focus session shows on the lock screen with its countdown, Pause and Finish; you hear when it ends even with the app closed, and the minutes are added once. A phone restart keeps the timer.
- Phone: focus from Today. Start focus on a homework, watch the time in Today's card, pause or finish it; a session that runs its full length adds its minutes to the homework, and your computer sees them after the next sync.
- Phone: the Week tab reads like a planner, one row per day with its homework and activities by name, how much homework it holds ("4 h 30 · heavy") and when you are free ("free after 2:30").
- Phone: Week, Add homework, Plan and Running late are in the released app, not only in test builds, with Add on every tab.
- Phone: FlexWeek updates itself. Settings has an Updates card that checks GitHub Releases once a day (on by default, can be turned off) or when you press Check now, and shows the new version's size and the first two lines of what's new. Nothing downloads or installs until you press the button; the download is checked against its published checksum, its name, version and signing key before Android's own Install dialog opens, and "See the steps" walks through allowing installs from FlexWeek. A test build says it can't update itself and points to the release page.

### Fixed
- Before planning overdue homework, choose Plan into this week, Mark as finished or Not now, in that order, with no extra close button.
- After saving your recovery codes, you land on today's week, with the Agenda and My day ready for today.
- Dragging one day of a repeating class moves only that day. The other days stay, and a time that has already passed is refused in the same words on the computer and the phone.
- Phone: homework on Today is drawn in the homework colour again instead of grey.
- Phone: Add homework offers due days from today (Tomorrow, the next Friday and Monday, or pick a day), with your recent homework titles to tap; Plan says when each piece goes ("Mon 4 PM") and why something has no time yet, in the same words as your computer.
- Phone: Running late opens on a real week. The sheet names the block ("History essay is running late"), a slider picks 5 to 60 minutes in steps of 5, and each move says where it came from ("moves from 4 PM") and why. A fixed time stays put, and a block pushed past one is named in red. If the phone cannot preview, the sheet says why instead of not opening.
- At 1024 x 640 with Large text, Start focus in the rail's Next card sits under the name instead of cutting it and itself, and the Plan result's buttons move under its heading instead of overlapping it.
- The rail's "doesn't fit in one go" message wraps in phrases with Allow splitting under it, instead of one word per line at Large text.
- Sign in, Create account and Reset fit a 1024 x 640 window at Large text: the page scrolls there instead of holding the window taller than the screen. Larger windows look as before.
- Replace timer and Restore ask in FlexWeek's own sheet, like Before planning, with the safe answer chosen by default.
- Phone: the app follows the phone's dark mode; it stayed light for everyone in 1.0.0, and every screen now sits on the theme's page colour.
- Phone: "Not now" on the notifications banner hides it, and it stays hidden the next time the app opens; "Allow" no longer hides the banner when permission is refused.
- Phone: two reminders with the same title both show instead of one replacing the other, and reminders set by 1.0.0 are cleared after an update instead of firing twice.

## [1.0.0] - 2026-10-14

### Added
- Each design has its own looks: pick the design first, then one of its looks, in setup's style step (round swatches under each style) and in Settings > Look. Every design's list has High contrast and a dark look, and the look's colours reach the whole app, the design's page, Day and My day. A design with no look saved keeps the account's own look.
- Existing accounts see a one-time notice, "New in 1.0.0: each design has its own looks.", with Choose a look and Not now.
- The week can start on Sunday: asked in setup and in Settings, it changes Month, the date pickers and the My day strip on this computer. The Week view stays Monday to Sunday.
- "You're set" at the end of setup shows a picture of your week.
- The Devices card says when a phone's clock looks wrong and how many changes were held back.
- The Android app is signed for release and offered as a download.
- Android phone app (Android 8.0 or newer): today's agenda, reminders, pairing, and background sync. The phone runs the same engine as your computer and syncs your real homework both ways. Add homework, Plan, Running late and the week colour bars are in debug builds only.
- Settings > This computer > Devices: link a phone with an 8-digit code (shown as two groups of four), see each linked phone and when it last synced, remove a phone, and press Sync now. The code lasts 5 minutes, three wrong tries end it, and a code works once. The phone types the code; there is no camera scan in this build. A status dot in the bottom strip shows that a linked phone is there. The card says "When your computer isn't on the same Wi-Fi, FlexWeek uses a public relay run by n0. It sees that two devices are talking, not what they send."
- Blocks can show small tags: Overdue, Left from last week, and Placed by Plan on unfinished homework that Plan placed. A tag only appears when it fits beside the time; otherwise the words show when the pointer rests on the block, or when the keyboard is on it.
- Closing a form you have changed, with Esc, Cancel or the close button, asks "Discard what you typed?" Keep editing keeps you on the same step with your words.

### Changed
- Settings > Look: Text size, then the main design and its looks, then Colours to fine-tune them, then the day screen and Every screen.
- Pair a phone shows only the 8-digit code, large, and its countdown. The phone names the desktop path Settings > This computer > Devices > Pair a phone.
- Plan's "Before planning" question and Restore points open as sheets like the rest; Running late shows Preview first, then Accept in its place.
- Finished steps in Add homework and Add fixed time read "✓ What" and "✓ When", with the answer in the tooltip.
- Setup's page dots are small plain dots, and the first-homework page has more room between its fields.
- Account cards say "Add 1 more character" at 11 letters, hint "3 to 32 letters, numbers or underscores." and "At least 12 characters.", Manage account "Wrong password. Try again.", Reset "Type a recovery code.", and the try limit "Too many tries. Wait 5 minutes, then try again."
- "Too many tries. Wait 5 minutes, then try again." is shown under Password on Sign in and Create account, and under the recovery code on Reset, matching the server.
- Keep me signed in lasts 30 days; unticked lasts 7. Using FlexWeek renews that length. An expired session says "Your session ended. Sign in again."
- Month opens on its first row with this week banded. Clicking a date fills the date pane; Open Day opens that day. A cell shows at most three chips and "and N more". A chip keeps its time whole and shortens its title to fit one line. Sunday stays clear of the scroll bar. Month uses the same 28 px status strip as Week for the overdue count, not a second line under the grid. The date pane has "Show study time per date" and becomes a drawer under 1150 px.
- The overdue and left-from-last-week chip hides while Unfinished is open, then returns when Unfinished closes.
- Add homework asks What, When, How long. Add fixed time asks What, When, and What category is it? Answers show as clickable crumbs. Enter goes to the next question. Edit homework and Edit event stay one page. The two When choices stack so the form keeps its gap.
- Sheets, row forms and account cards share one form look: a caption above each field, a problem line as wide as that field or row, and buttons that keep their words and stack when the row is too narrow. Sign in, Create account and Reset password show one problem at a time, send the keyboard to that field, and keep the card's heading still.
- Create account and Reset password fit a 768 px screen at Large text while keeping their captions and full-size words.
- Week planning uses one bar. Plan shows how many homework items still need a time. Click the week title to open a mini month.
- A 28 px strip under the bar says what is next (or Nothing more today), how many items are overdue, and Week as a list · Ctrl+Shift+L. The list row stays 28 px at Large text.
- The left rail is a fixed Agenda: Next, with Start focus on homework; No time yet chips to drag onto a day; and Due this week. The mini month is not a block in the rail.
- At Large text, each day header puts the date under the day name.
- More > Unfinished keeps the words Unfinished with N left for homework that still needs a time. Each leftover row shows its due date and whether it is overdue or left from last week. When homework is overdue but already has a time, that row stays pressable and reads None left, so you can start focus. The overdue count sits in the strip, not on More.
- Day, Week, Month and My day are one group of choices, so Tab reaches the group once and the arrow keys move between them.
- The desktop starts its sync service only after a phone is linked or Pair a phone is pressed. With no phone, FlexWeek opens no network connection and contacts no relay.
- Study hours is the one name for the availability card, its button, the sheet title and the More list.
- When you add homework you choose who sets the time: "FlexWeek picks the time" or "Pin to a time". Undoing an unpin names the homework.
- In Settings > Look, the look you are wearing shows a check badge and "Wearing". Cards move with the arrow keys, Home and End. The card you reach by keyboard gets a clear ring. A screen reader hears the name, selected, and its place, like "High contrast, selected, 3 of 10".
- My day: One thing shows a ring, Later today, a Then list and day letters. Day dial is a list beside its ring. The not-placed strip shows the count only.
- Empty days and empty weeks say "Nothing planned" (capital N, no full stop). FlexWeek's own sentences use contractions (it's, isn't, doesn't, can't).
- On the leave-the-look-editor sheet, Discard sits on the far left, away from Save. Save is the default. Esc stays in the editor.
- The look editor warns that changes you haven't saved will be lost.
- High contrast says "High contrast is easiest to read with Large text." Its button says "Use Large text" and announces when the text size changes.
- Before importing a backup, FlexWeek says whose weeks it adds, replaces or deletes, and any homework that isn't in the backup and will be deleted.
- Edit homework says when the homework is planned and when it is due, like "Planned Fri 16 · due Wed 21".
- Plan's share details say what is saved for next week. After planning, the message says how many items have no time yet. When Plan explains why homework was placed first, the reason says what to do next.
- A past time is refused with the next quarter hour ("4:00 PM or later"), or "That time has passed. The day is over, so choose another day." on an earlier day.
- The original green dumbbell logo is back, in place of the blue square that 0.16 drew. The Android app shows it as its launcher icon instead of Android's stock robot.

### Fixed
- "Left from last week" is shown only for homework that had a session in an earlier saved week, not for every homework once an older week exists.
- Month opens at its full size with every date while its data loads, instead of growing a moment later; the open week's month is fetched ahead.
- The Agenda rail keeps Start focus and the weekdays whole; long titles end in "…". Month shows Next once, and its chips stay on one line.
- The top bar no longer refits itself on every turn when it is tight, which held a CPU while a sheet opened.
- A device sync no longer leaves a Qt object behind for good, and memory is only tidied on the window's thread.
- Leaving Retro after the Unfinished list was rebuilt no longer raises an error; Mission keeps a short block's start time; Timeline's page arrows clear Thursday's heading.
- Clay fits a 1024 by 640 window at Large text, and the overdue card's buttons move under its words rather than being cut.
- The empty-title problem shows under its field; a sheet opened on a hidden window comes out at its own size.
- Next takes no room when nothing is left for now or later today. The strip says "Nothing more today". Next keeps the keyboard as minutes pass, and the strip shortens a long title.
- The app no longer crashes now and then while drawing a week (most often in Mission control): tidying up memory now happens only on the window's own thread, never on the built-in server's.
- A block always shows its time range before its name. When a block is too short for its whole name, the name is cut first; the time is never cut part-way. A block too narrow for its range shows its start time alone. Keyboard focus shows the dropped title.
- Category icons stay inside their block, and Sunday's homework total stays whole at 810 px at Large text, including with the Agenda rail.
- Empty-week card height follows its text at Large text, not a fixed 200 px.
- Hour lines are drawn as one crisp line at 125% display scale, not two pale lines.
- Plan keeps one row at Large text. Day, Week, Month and My day sit level with the rest of the top bar. The top bar no longer cuts "My day" at the narrowest window width.
- The status strip with Next and the overdue count shows on Month again; only the Week as a list row stays Week-only.
- Today and Add are no longer cut off on the top bar at narrow widths and at Large text.
- My day no longer keeps a tall window from shrinking back to a laptop screen at Large text.
- Month fits 1024 x 640 with the Unfinished card open.
- The Devices card's status lines wrap, so Settings no longer scrolls sideways.
- AM and PM stay with the time they belong to, including in the Running late preview. A homework title that contains AM or PM (like "PM club") keeps its normal spacing.
- Pressing Tab leaves the due-date field as one step. The quick homework-length choices work as one set of radio choices.
- The three-step form's step tabs fit their words.
- In sheets, each answer keeps the width its words need, and a problem about the start time shows under the Start and End pair, not on top of it.
- When Save flags a time in the past, the whole time is highlighted, not just the hour.
- The message that spreads homework over several days names the homework first. If the time you need is next week, Choose a time says to close it and pick a day there.
- In Settings, pressing Tab brings each control fully into view above the fixed footer. Setup's clock choices show a clear ring on keyboard focus, and Home and End pick 12-hour or 24-hour. Setup's style dots work as one radio choice and say their place. A Setup step you haven't reached yet is easy to read.
- In the Retro look, letters no longer join together (as in "fi"); other looks are unchanged.
- The show-password eye button's focus ring is clearly visible in every look. The look preview's step buttons have borders that read clearly. The Poster look preview uses the week's rule colour.
- Homework outlines use the class colour, never error red. Plan's label and block time lines stay easy to read in every look.
- Waiting chips stay inside the Agenda rail after a look change.
- Running late moves blocks that already have a time and never places waiting homework.
- Overdue and left-from-last-week minutes are estimate minus focus minus sessions ticked done, never below 0. A block with no duration counts as 0 minutes.
- Plan puts overdue homework into the earliest free slot. Overdue homework that already has a time is not counted as still needing a time. Start focus on overdue homework credits it.
- If quitting cannot save, the message says what to do next. A week or day file that will not import says what it is and where to go. "Still saving" and "changed in another window" say what to press.
- "Every week" changes only the block it names.
- A block stretched to midnight says how long it became.
- The week list has one name, Week as a list, and its shortcut is in Help. The mini month names its week in the app's date order.
- Leftover buttons read "Plan into this week" and "Mark as finished".
- The page no longer blanks while a sheet's dim fades in; the page stays visible underneath.
- The look editor no longer flashes stray windows while it opens.
- The Undo message no longer pauses after a second Plan.

## [0.19.2] - 2026-10-11

### Fixed
- On the 12-hour clock, an end time typed without AM or PM is read as the one after its start: School from 8:30 AM to "3:15" ends at 3:15 PM, not 3:15 AM. An end at or before its start is said under End ("End needs to be later than Start (8:30 AM)."), and in Setup and School hours it offers the other half ("Did you mean 3:15 PM?" with Use 3:15 PM). Next and Save keep the keyboard on End until it is right.
- Skip in Setup no longer throws away School or an activity you changed without asking. It asks to fix times that don't work, or to keep what you entered and go on ("Keep School and go on"), and Esc never throws anything away. A skipped step is marked Skipped in the side list instead of with a tick, and the last page says "Your week: skipped". When Next can't go on, the keyboard goes to the time that needs fixing, with its problem under it.
- Plan's Undo message no longer goes early: it stays while the pointer rests anywhere on it and pauses while FlexWeek is minimised or in the background. Undo shows the seconds left ("Undo · 8 s"), also with reduced motion, is the first Tab stop after the week, and Replan all my homework now ends with Undo too, even when it waits for a save.
- Running late moves a block already under way by the delay you chose, keeping its length, and never moves anything to a time already past. Its preview names the day and the whole before and after times ("Mon 4:45–5:45 PM → Mon 5:15–6:15 PM"), says which block is under way, and counts in plain words ("1 task moves").
- A time range that ends at midnight on the 12-hour clock keeps both AM/PM marks: "9 AM–12 AM", not "9–12 AM".
- A week, a backup file or a restore point that gives two blocks the same id is refused with a message that names it, and nothing is saved.
- Chips, the off switch and Retro's fields are easier to see: chip edges and their keyboard focus ring reach 3:1 in every look, the off switch is an outlined track with a knob you can see in dark looks, and a focused field in Retro shows its focus ring.
- Light, Dark and System can be reached with Tab while one of the More looks is worn.
- Setup's Sports or Activity choice is read out by its name, not by its current value.
- The recovery codes are cleared from FlexWeek once you press Continue to my week, instead of staying in a hidden page.
- A problem with what you typed now appears on its own line right under the field, pushing what is below it down instead of covering it, in the error colour and as wide as the field. The field's hint steps aside while it shows. Typing never moves the cursor to another field; only Sign in, Create account or Save does. An unreadable time stays as you typed it. Add and Edit homework say "That's in the past." and Title problems under their field the same way, read out once, with the cursor on the field when you press Save.
- Deleting a repeating block asks once, starting from the day you opened it on, and names the days ("Delete Soccer on every Tue and Thu this week?"). For School and Setup activities the choices are "This day only", "This week only" and "This week and later"; earlier weeks keep it, and "This week and later" says it can't be undone.
- Plan no longer loses homework time. Work due within a week is never cut into a share; work due later gets a share of the days you can still study this week; an "In one go" homework is never cut, and if it does not fit before it is due it waits in Not placed yet with "Allow splitting?". What does not fit this week stays as time that still needs a place and moves into the next week you plan, and the plan message, Not placed yet and More all count the same time still needed. The plan details say what was actually placed.
- The Running late preview shows each change once, with the homework's title, the day and both times ("History essay: Thu 7–8 PM → Thu 7:30–8:30 PM"), and homework placed by the move reads "Math worksheet, placed Fri 3:30 PM". "3 tasks move" shows once as a normal line, not as a red error, and the card's buttons line up.
- Tabbing through the week no longer makes the grid jump. The list of this week's blocks for keyboard and screen-reader users now opens from a fixed "Week as a list · Ctrl+Shift+L" row before the grid, in a panel over the week, and Esc closes it and puts you back where you were.
- The "Week as a list · Ctrl+Shift+L" row above the week shows its words whole in every look and text size (28 px tall, 32 at Large text).
- Pressing Enter in any box of Sign in, Create account or Reset password submits it, the same as the button, and the keyboard goes to the first problem. Not placed yet shows each part of a split homework with its own time (1 h and 30 min, not 1 h 30 min twice). The due date in Add homework steps a day with Up and Down and a week with Page Up and Page Down, past the end of this week.
- Question boxes (Skip this step, Delete a block) show every button's words in full and stack the buttons when there is no room for them side by side. Skip, then "Fix them" or Esc, puts the keyboard back on the time to fix with it selected. A time problem under a box sits on its own line under the row and no longer stretches the box or covers the fields below. The Setup side list says "skipped" in its spoken name.
- Long homework names in the "Start a focus timer" list wrap in a row tall enough for them instead of printing over the next row.
- Sign in, Create account and Reset password keep the last text size and High contrast you used on this computer, so Large text and High contrast no longer drop back to the default look when you sign out. Colours, accent and theme are not carried over.

### Changed
- The "Unfinished homework" bar above the week is gone. More shows a small count of the homework that still needs a time, the same count as Not placed yet; More > Unfinished shows it too and opens that list. The count coming or going never moves the week.

## [0.19.1] - 2026-10-10

### Fixed
- Add fixed time opens at once: the dimmed window and the sheet appear together. Before, the window dimmed first and the sheet followed a moment later. The same goes for adding one from the add menu, Ctrl+K, a free spot's menu and a range drawn on the hours.
- With Large text, the window fits a 1366x768 laptop screen in every design again. In Retro it could not get shorter than 782 px after signing in.
- Month fits a 1024x640 window with "Unfinished homework from earlier weeks" open, with no scroll bar and the last week whole.

## [0.19.0] - 2026-10-10

### Added
- Before the week grid there is a list of this week's blocks for screen readers and keyboard users. It stays folded until the keyboard reaches it (Tab, or Ctrl+Shift+L), so it takes no room on the page.

### Changed
- School and your Setup activities now stand in every week, so next week has school and Plan keeps homework out of it. Before, next week had none. Removing one asks "Just this week" or "Every week".
- Plan gives work due after this Sunday a fair share of this week, and its details say how much is left for next week, such as "Science project: 1 h this week, 1 h left for next week." The earliest work is still placed first.
- Choosing a time, Do it at, or dropping a block onto a time that has already passed is refused with "That's in the past." A block already under way can still be lengthened.
- Choosing a time on an empty week says "No time left this week. Choose a day in next week." instead of a generic message.
- Plan's Undo message stays up while the pointer or the keyboard is on it, and shows how long is left. A second Plan with nothing new no longer replaces it. After Plan, the keyboard goes to the week.
- Text size is your own setting in every look. Large text stays Large when you pass through High contrast, Terminal or another look, and after a restart. High contrast now suggests Large with a Use button instead of switching it.
- Restore points keep the standing week. Restoring one brings back the School and activity times that stood when it was made; points from before 0.19.0 leave the current times as they are.
- Wording is plainer: the Priority field is now Type (Test prep, Quiz prep, Everyday homework, Reading), a pinned time reads "Pinned to Thu at 5:00 PM. Plan won't move it." with an Unpin button, and Export and Import account are now Export and Import backup file.
- Segmented choices, such as the look picker and "Let FlexWeek pick a time" in Add homework, are radio buttons for screen readers. Each group is one Tab stop; arrow keys, Home and End move and choose, and a focus ring shows the group.
- Account and recovery errors sit beside their fields, the field that needs attention gets focus, and a screen reader announces the message at once.
- Linux: the download and the AppImage include libxkbcommon and libxkbcommon-x11, so the window opens on desktops that lack them.
- AppImage: if libEGL is missing, FlexWeek stops with one line that names the library and the install command for Ubuntu, Mint, Debian and Fedora, instead of the loader's error. It starts when it cannot read the library list.
- If PySide6 or the engine fails to load, FlexWeek shows one plain message instead of a Python traceback. On Windows the message appears in a message box.

### Fixed
- Homework left unfinished in an earlier week now shows in More > Unfinished ("1 left") and after Plan, as "N unfinished from last week" with "Plan them" and "I did these". Before, it read "None left" and Plan said everything had a time.
- Quit and closing the window save unsaved changes first. If a save fails, FlexWeek stays open and says so.
- Focus minutes earned while a save is under way are kept. Before, the save could replace them and they were lost.
- Changing the timer length during a focus session no longer changes that session's credit or its progress ring. The change applies to the next work phase.
- A setting that failed to save, such as while offline, is sent again when Settings closes. Before, it was taken for saved and the old value came back on the next start.
- A restore point named the same as an earlier one in the same sitting now saves the week as it is now. Before, it returned the old point, so a later restore brought back the old week.
- Importing a changed version of a week file gives the changed homework its own entry instead of attaching it to the old one. Importing homework that is new to the account saves.
- A block whose length is not whole quarter hours, such as 17 minutes, stays a block. Before, it became homework that the app then refused at start-up, and account export failed.
- Signing in with an old password while it is being reset or changed no longer opens a session after everyone else was signed out.
- A file that is not a FlexWeek export is refused with a message that says it is not recognized. Before, the import failed with no message.
- Downloaded updates are deleted once they are installed or fail to install. Before, each one stayed in the temp folder, and hundreds of megabytes could pile up.
- Control edges and focused fields have enough contrast in every look, and a focused field no longer grows by 2 px.
- In Retro, segmented choices keep their raised look. "Please sign in again" after a session ends shows under the form, not on the Username box.
- The sign-in card keeps keyboard focus when it measures itself, and Skip setup puts a 24-hour clock you tried back on the Week step.

## [0.18.5] - 2026-10-10

### Added
- Setup's "Your week" page asks for a 12-hour or 24-hour clock. New accounts start on 12-hour; accounts made before this keep 24-hour.
- The Day dial names its arcs: a block's name runs along its arc, free time still ahead reads "Free until 22:00", and free time already gone reads "Earlier today". A "Reading the ring" key sits above the list. Words too long for their arc are left off.
- The plan list adds a line for each day whose homework adds up to more than 3 hours, such as "Thursday has 5 h 30 min of homework.", and opens by itself when it has one. The plan still places the earliest work first.

### Changed
- Dates are written one way across the app. Short is "Thu 1 Oct" and long is "Thursday 1 October"; the year shows only when it is not this year, as in "28 Dec – 3 Jan 2027". Week-grid column heads are unchanged.
- The look editor's Start from is a grid of look pictures, with your own look last, instead of a drop-down. Arrow keys move between them, Enter chooses and Esc keeps the look you had.
- The sign-in pages have one "Sign in" heading, a card in the same place on all three pages, hints under their fields, and a clearer password eye. With nobody signed in the window wears this computer's own look, and the card's shadow is no longer cut off.
- Block icons are 16 px and read better on their blocks in the hours, Clay and Mission. School's block shows a school building, and "Replan all my homework" has its own calendar icon.
- Every design's hours end with a label at the bottom: "24:00", or "12:00 AM" on the 12-hour clock. Today's app used to leave it off.
- One thing's empty state has a quiet ring, "Free until 22:00" in the centre before 22:00, and a labelled day bar with hour marks and "Now" over the current time.
- Moving between Week or Day and Month or My day slides the page sideways, as Retro's Month does. The title changes at once. Month's rows shrink to fit while the plan or Unfinished panel is open, so the last row is no longer cut off.
- Month keeps the last month on screen while the next one loads. Motion "Off" stops every motion, including Settings' section changes, and "More" is slower: its standard ease takes 450 ms, against Normal's 180 ms.
- The Undo message stays when you switch between Day, Week, Month, My day or a design. It goes when the week changes, when it times out, or when you use it.
- Settings' Hide, Preview and Save restore point are outlined buttons. Close stays plain, and Restore stays the one filled button.
- A keyboard-focused button in the top bar or a view switch gets a 2 px accent ring with a gap, in every look.
- Placeholder text in fields, and the look editor's Changed chip, are darker or lighter so they read on their backgrounds. The look editor's warnings are reworded, and its Fix aims at the hardest check first.
- Month's done and held chips keep their words at full strength; only the fill is lighter.
- Homework's red dots and bar on the rail are lighter in the dark looks, so they read on dark cards.
- After a zoom stops at the smallest or largest level, a line under the zoom buttons says so for 3 seconds. The zoom buttons have larger click areas.
- Clay names a block too short or too narrow for its own words, beside it, over it or by its start time. Side cards keep their size.
- Empty Saturdays and Sundays are narrower in Retro, Bento and Timeline, as they already were in Today's app, so weekday names are no longer cut.
- Paper and Ink cards have a warm edge, and timer digits keep a steady width.
- "Look" is the name of Settings' first section and of the command bar's entry, and the editor is "Edit look…". "Study times" is now "Study hours". Retro's description reads "a retro desktop window".
- The README has a numbered first-run section, a contributors list (j0nsh1n and maruzenskymambo for ideas), and an AI disclosure that names every assistant that helped.

### Fixed
- The keyboard's place on the week follows the pointer. A click on the hours moves it to the slot or block pressed and hides the ring; closing the sheet that click opened leaves it there, so Shift+F10 asks about what was clicked, and a block saved from a sheet gets the keyboard. Only that block shows as chosen. In Today's app, Timeline, Mission, Bento and Retro.
- Buttons no longer cut their words ("Accept late start" read "ccept late sta"). Every button in a sheet and in the top bar is at least its words plus 20 px at each side and 36 px tall (40 at Large text), and buttons measure again when the text size or the look changes while a sheet or Settings is open. Running late's answers go under Preview when the row has no room, and This computer's three buttons are no longer a fixed width. At Large text the top bar keeps one row in a
  window about 1190 px wide or more, and goes to two rows below that.
- The block editor's End follows Start only once Start is settled (Enter, Tab or leaving the box), not on each key, and never after End was typed in that sheet. It stops at 24:00 instead of wrapping to the morning, and says "End moved to 17:30" (screen readers hear it). The End-before-Start message now reads "End needs to be later than Start (16:00)." in every sheet that shows it.
- Time boxes: the first click into one selects the whole time, as Tab does, and Ctrl+A selects the whole text. Enter keeps a typed time in every time zone; it moved by the computer's UTC offset before. A time that cannot be read stays in the box with a red outline, a warning icon and "Type a time like 17:30." (or "5:30 PM." on the 12-hour clock), which a screen reader says; it is no longer swapped for the old time. Save, Enter and Add do not
  save while a box shows that line; the keyboard goes back to the box.
- Tab leaves the Notes box in Add homework and the other multi-line boxes in sheets and Settings; Shift+Tab goes back. Tab no longer types a tab character into them.
- Setup's Tab order follows the screen: a new activity or first-homework row is reached before Next, not after it. Removing an activity keeps focus in the list and says "Activity removed" to a screen reader.
- Text size is always on screen: the first card of Settings > Look, above Colours. It is no longer hidden behind "Show shape, spacing and type".
- Plan offers every day up to a due date after this Sunday, weekend included, not only Monday to Friday.
- Screen readers name each field in the homework, event and Setup forms by its label, not by its current value or its hint.
- The ringing alarm's dialog shows its time on the clock you chose. It always showed 24-hour before, even on a 12-hour clock.
- A long homework name stays whole in the Focus list on the 12-hour clock; the time moves to its own line under it.
- The bar that appears after Plan is placed under the top bar and slides down into view again; since
  0.18.2 an error in its layout left it where it was first drawn.

## [0.18.4] - 2026-10-09

### Changed
- Motion is smoother. Pages, views, sheets and slides move as still pictures
  on a clock that follows the screen's refresh rate, so fast displays keep
  up. Typing or clicking in a sheet while it fades shows the sheet at once.
- A sheet's dim starts at the click. The sheet is built behind the dim, so
  the window darkens at once instead of after the sheet is ready.
- Clay: a change of day moves each card as sharp pictures at its start and
  end sizes, with a short crossfade. The text is not stretched, no card
  doubles up on Day, and nothing jumps when the move lands.
- Retro desktop: Month slides in over the dimmed desk the way Settings does,
  and slides away when you go back. Its contents appear as soon as they load.

### Fixed
- Timeline at 1280 px wide, with the fold at 6 | 1: notes no longer run past
  the right page's edge, and the hour tracks stop short of the scroll bar.
- A sheet closed while it is still fading in is freed again.
- The hours zoom no longer reports an error during a Clay slide.

## [0.18.3] - 2026-10-08

### Added
- A style's feel reaches every page. With Night owl, Dashboard or Retro as the
  main view, Settings, the sheets, Setup and sign-in take its fonts, shapes
  and chrome: Night owl's serif headings and paper edge, Dashboard's title on
  a coloured tile with rounder cards, Retro's pixel type, bevels and Windows
  98 title bars. Setup shows each style's feel as it is picked, and sign-in
  wears the style this computer used last. Plain calendar and the other
  designs look as before, and the week and day pages keep their own design.
- Timeline's fold moves: drag the "‹ 3 | 4 ›" handle in the day-name row,
  click its arrows, or use Left and Right, from 1 | 6 to 6 | 1. It is also in
  Settings as "Days on the left page", and the page footers reflow to fit.
- Protected time can have a name, up to 40 characters ("e.g. Piano"), which
  its chip shows.
- Clay: a sideways drag on a neighbouring day or the space between the cards
  moves to that day.
- Manage account's password boxes have the show-password eye.

### Changed
- Study hours are one list. Preferred study hours and planning hours are
  merged into Study hours, set in Setup and in Availability; hours saved the
  old way are carried into it.
- Availability shows the week as a strip, then Study hours, Protected and
  Cut-off as tabs, one row of chips per day with a + to add.
- Setup's Style page shows one style at a time, large, with the neighbours
  dimmed at the sides; Plain calendar is chosen and previewed from the start.
  Every Setup page's column starts at the same place, and the pages fade
  under the footer instead of being cut by it.
- Settings: the worn look is marked inside its card ("Wearing"), the look and
  design grids stretch to the row, controls on Focus, Alerts and This
  computer share one width and one label column, the timer preset comes
  first on Focus, and sections fade under a floating footer.
- Add and Edit homework: due starts tomorrow; the multiple-of-15 hint shows
  only for a wrong length; Edit says where the homework is placed; "In one go"
  or "Spread over days" from 60 minutes up, and Save with Spread writes the
  spread times straight away.
- The sheets: the plan panel says "Placed"; Choose a time picks one day and a
  length; "New event" is "Add fixed time", with its Spotify link under More
  details; Running late is greyed on another week ("Open this week to use
  Running late."); Help, Routines, About and School hours are tidied.
- The focus screen: the ring is the accent before Start; Skip and Finish sit
  beside Pause; Finish asks "End this session?"; the buttons no longer move
  the ring when they change.
- Clay's neighbouring days are dimmed and stay still while the front day
  scrolls.
- At Large text, homework names in the rail and the focus list wrap onto two
  lines before they are cut, and the week's date keeps 16 px from the view
  switcher.
- A wrong password shows as a red line under the password box, with a link
  explaining why.

### Fixed
- The rail's focus list shows all its rows instead of a small scrolling box.
- At Large text the top bar could leave Plan on a second row until the next
  change.

## [0.18.2] - 2026-10-04

### Added
- An empty week shows a card over the hours offering "Copy last week's fixed
  times" and "Use a routine". The hours round it can still be clicked and
  dragged on, and the card goes once something is added. An empty Routines
  list says "No routines saved yet."
- F1 opens Help and Ctrl+N opens Add homework from the week. Both are listed
  in Help and in Ctrl+K.
- Ctrl+K lists Alerts, This computer and Choose a time…. Choose a time with
  nothing waiting says "All your homework already has a time."
- Plan gives two new reasons. A deadline that has already passed says "That
  time has already passed.", and homework due today with no study time left
  says "Due today and no study time is left today."
- The alarm list in Settings › Alerts shows which alarm has the keyboard and
  which is selected.

### Changed
- A short block shows its name, then its start, in every design. A time range
  stays on one line ("08:30–14:15", "8:30 AM–2:15 PM"), the title is cut
  before the time, and a length reads "2h 15m" at every width.
- The line for now runs on under a block's words and icon instead of stopping
  short of them.
- Timeline writes a deadline as "due Sun 4 Oct" and a placed block as "placed
  Fri 15:30". Unfinished lists only homework whose deadline has passed, and is
  greyed when there is none. After its first showing in a session the
  Unfinished card folds into a one-line badge that opens it again.
- Mission control keeps a block's bar and icon down to 8 px wide, the title
  cut first, and draws a tick only below that.
- "Planned" means placed homework time in every design. Bento says "Nothing
  free now" after the last study hour, Clay's "Free until" leaves out
  everything still ahead, and lines that said the same thing twice say it
  once.
- While a timer runs, Today's app shows the one-line strip the other designs
  show ("Session · 29:42 left · Focus screen").
- The block menu and the free-time menu are the same width and style. The
  block menu has Copy and one Delete, which for homework with more than one
  time asks whether to delete this time or the whole homework.
- Below 1100 px wide, "Not placed yet · 1" is a chip with the book icon and a
  chevron. A click opens the homework waiting for a time on a row under it,
  ready to drag onto the hours, and no longer widens the window.
- The top bar shortens in one order at every width and text size: the date,
  then More to its icon, then "Plan my homework" to "Plan homework", then
  "Plan".
- Plan's review panel slides in over the week, drawn whole, instead of popping
  in and pushing the week down.
- Settings opens without a pause: the page stays built between opens and
  shows what the signed-in account holds.
- Offline, Plan says "Can't reach FlexWeek, so nothing was planned. Try
  again." and Save says "Not saved: FlexWeek can't be reached. Your changes
  are still here. Choose Retry save." Plan that places nothing says "Nothing
  placed. 1 still needs a time."
- About, Manage account, Create account and Sign out say the same thing about
  where the week is kept: on this computer (or the server), under this
  account.
- More's Undo is on whenever the toast offers Undo. Save, Restore and Reload
  are "Save this week now", "Copies of this week…" and "Reload this week as it
  is saved".
- A new row in Setup's "Sports, clubs and jobs" named after a common sport
  (soccer, swim, track, tennis and others) starts as Sports; anything else,
  such as "Piano practice", starts as Activity. Either can still be changed.

### Fixed
- A block dropped on a past day is refused with "That's in the past." and goes
  back. The drag ghost takes the block's colour, writes the whole name when it
  fits, and the placed block keeps its icon.
- The sign-in card's message clears when the card changes to another page.
- Homework blocks in Timeline, Mission control, Bento, Retro, Clay and One
  thing had no time line or edge, and the hours stopped painting after the
  first one.
- Add homework's past-deadline check took the date and the time of day from
  different clocks.
- Going back a week after Copy last week's fixed times could stop the app.
- Bento's now pill sat inside today's column, Mission's names beside a block
  were crossed by the line for now, Mission's 00:00 label sat 6 px left of the
  hours, Clay's Day card had no hours while it slid in, Bento's header read
  "F 2", and 12-hour times were cut in Clay's Day summary and Retro's
  deadlines at Large text and 810 px.

## [0.18.1] - 2026-10-03

### Added
- Add and Edit homework have a "When" choice under Due: "Let FlexWeek pick a
  time" or "Do it at", with a day and a time. Do it at places the homework
  there and Plan works round it; dragging a homework block on the hours does
  the same, and reopening it shows Do it at with that day and time. Choosing
  Let FlexWeek pick a time hands it back to Plan. A planned homework block has
  a dashed edge and one placed by hand a solid edge, in Today's app, Timeline
  and Mission control.
- The Week grid is one Tab stop. Inside it the arrow keys move a quarter hour
  up and down and a day left and right, onto a block when one is there. Enter
  opens the block or the free-time menu, Shift+F10 or the Menu key opens the
  menu for the slot in focus, Delete deletes the block in focus, and Esc goes
  back to the top bar. The slot or block in focus has a ring.

### Changed
- "At a set time" in Add and Edit homework is now "Due by", on the Due row,
  with "FlexWeek plans it before this time." under it. A deadline that has
  already passed is refused with "That time has already passed."
- Every time box takes typing like a text box. Typing replaces what is
  selected, Backspace clears, and "1515", "15:15", "3:15 pm" and "315p" all
  mean 15:15 on either clock. Text that is not a time puts back the time from
  before. The arrow keys and the wheel step a quarter hour.
- An End of 00:00 means the end of the day and is written 24:00 (12:00 AM on
  the 12-hour clock), in the block editor, Setup's school and activity hours,
  the School hours sheet and study hours. It was refused as "End must be after
  Start".
- New event and Choose a time open on the next quarter hour still ahead, not
  on a time that has passed. Running late starts from the next quarter hour.
- A click, a right-click and the start of a new block on the hours land on
  the nearest quarter hour, and the free-time menu names that time.
- Availability, Plan unfinished homework, the "Any colour" picker, Leave the
  look editor, Manage account, Save recovery codes and every question the app
  asks (Sign out, deleting an account, homework, an event or a look) open as
  sheets inside the window, not as separate windows. The colour picker is a
  grid of swatches with a box for a colour code. Recovery codes save to
  Documents by default, with a line to keep the file somewhere private.
- Sheets have one filled main button and an outlined Cancel. "Plan here" is a
  tinted button and "Delete" an outlined one in the Unfinished panel, both at
  least 36 px tall. A main button that cannot be pressed yet writes its words
  in the text colour and has a line under it saying why.
- Choose a time's warning that something else is at that time is a tinted row
  with a mark, not plain text.
- Duplicate, paste, copy day and apply routine no longer stop on an overlap.
  The preview shows "... is at that time too. Both will show, side by side."
  on that row and Save stays on, as a drag already did.
- A block that starts plays its own Spotify link, or the Settings link when
  the sound is Spotify. The field is "Default Spotify link". Reminders before
  a block and the end of a focus session still play Chime. A start caught a
  few minutes late still plays, for as long as the reminder lead.
- The reminder lead starts at 5 minutes everywhere; Setup used to set 10.
  "No homework after" offers the same times in Setup and in Availability.
- The app says "Sign in" and "Sign out" everywhere.

### Fixed
- Undo after Plan, when one save had changed a fixed block and homework
  together, no longer ends in "Not saved" with an empty week. If an Undo or
  Redo is refused, the saved week is loaded again and Undo is offered again.
- Plan takes one click: more clicks while it is planning do nothing.
- A notice with two lines is no longer cut at the top and bottom of its pill.
- Mission control opens with the time now in view late in the evening, and
  its focus minutes count while a session runs.
- Right-clicking free time in Week opens its menu every time; it used to miss
  when the pointer moved a few pixels between press and release.
- After Plan, Undo, Redo, leaving Focus, dropping a block or closing a sheet,
  the keyboard goes back to the week instead of the previous-week arrow.
- Ctrl+Z and Ctrl+Y undo the week from any box on its page that has nothing
  typed in it.
- The first and last hour on screen in Week are always labelled.
- Settings slides in smoothly. The page was painted again for every frame of
  the slide; a picture of it slides now, and the page is painted once it lands.
- Manage account no longer draws New password over Current password, and its
  delete action shows in full.
- Add homework no longer scrolls inside itself when the due time is on; the
  sheet grows to the window first, and Save and Cancel stay at its foot.
- Setup's First homework calendar draws its days, and starts on the next
  school day rather than Sunday.
- Typing a due date without a year means the next time that date comes.

### Removed
- The tests that compared the engine with the frozen copies of the original
  Python, and those copies (`desk_ref/`, `backend/tests/engine_ref/`).

## [0.18.0] - 2026-10-02

### Changed
- The planner, the day's and month's logic, storage and the desktop's logic
  that does not draw are rewritten in Rust (`engine/`, contract in
  `docs/engine/contract.md`) and built into the app as the `flexweek_engine`
  module. Nothing a student sees changes: the same plans, the same words, the
  same files. A week that took the old planner 2.9 ms to place takes about
  1 ms, and while the window is busy on its own thread, as it is in the
  running app, 1 ms where it took 8. Drawing a frame of the hours takes about
  as long as before: about 10 ms, where 0.17.2 took 9.
- An existing account opens as it is. The database keeps its format, and
  passwords, sessions and recovery codes made by earlier versions still work.
- Storage has one owner: only the engine opens the database. The server's
  routes ask it for rows instead of writing SQL themselves.
- Building from source needs Rust as well as Python (`pip install ./engine/py`;
  see the README). The downloads need nothing new.
- `fwtest` starts and stops the rig's hidden desktop itself (it was a Python
  script), and an interrupted run leaves nothing running.

### Fixed
- Minute snapping preserves Python's rounding and the 15-minute grid at large values.
- Restore previews display unusual stored titles as Python did, including `True` and `None`.
- Startup and request connections use the same database settings and treat `file:` as a literal filename.
- Theme migration stops on an unreadable column instead of silently omitting it.
- A database operation's crash keeps its original error through cleanup and rolls back pending writes.
- A homework session saved with an empty start counts as not placed yet, so its Day page opens and Month lists it as unscheduled.
- A custom look's Fix for the accent checks the calendar grid as well as the page and cards.
- A study window whose start uses digits from another script, such as Arabic-Indic, is read at its real time.
- Tests draw text the same way in every worker, so the date picker's test no
  longer fails on machines with subpixel text.
- A look saved with a category hue of exactly 0 or -360 is written as 0.0,
  not -0.0, and the update check reads a checksum file with unusual line
  breaks the way it did before the engine.
- The release workflow stops a Windows installer or smoke test that hangs
  after ten minutes instead of waiting out the runner.

## [0.17.2] - 2026-09-30

### Added
- Right-clicking free time in the hours, in Today's app and in every design,
  offers Add fixed time at that time, Add homework due that day, and Paste
  (greyed, saying why, until something is copied). Each opens its sheet with
  the day and time filled in. With the hours focused, Shift+F10 or the Menu
  key opens the same menu at the first free time of the chosen block's day,
  or today's.

### Changed
- Mission control's lanes open showing the evening: through 22:00, or the end
  of the day's last block if that is later, scrolled there rather than zoomed
  out. Names written beside a block stay inside what shows, so "History" is
  no longer cut to "Histor" at the right edge; the morning is a scroll to the
  left. The time now always shows when it is in the week or day shown: if
  the lanes cannot show both now and the evening's end, they open with now 45
  minutes from the left edge and the evening is a scroll.
- Mission control's pill for the time now no longer lies over an hour label
  when the lanes are zoomed out: the label it would cover is left out.
- Timeline fills every block with its category's colour, as the other designs
  do, in every colourway: School, Dinner and the rest were the page's colour
  in an outlined card. The ink outline and the category tab stay, and
  homework is as it was.
- Timeline's two pages meet at a fold line only: the grey shade either side of
  it is gone.
- Choose a time and Spread, which open from the homework editor, are sheets
  inside the window like the editors: centred over the dimmed week, with their
  title and a close button at the top and each label above its field. They
  were windows of their own with title bars.
- Every block carries a small picture of its category, as homework carries
  its book: a house for School, a pencil for Study, a target for Sports,
  sparkles for an Activity, a clock for Meals, a moon for Sleep. Free time
  has none. The picture is drawn in its category's own colour, darkened or
  lightened only as far as it takes to show at 3 to 1 on the block, in every
  look and block style. Where a block is too small for all three, it keeps its name, then its
  start time, and leaves the picture out: a half-hour Dinner says "Dinner
  18:30".
- The category colours are spread further apart, so School, Study and Sleep
  no longer look alike, and Sleep is darker than the rest.
- Paper is a cream planner page with an ink-blue accent, serif words and
  figures, and no shadows. Pastel has tinted cards and fuller block colours.
- The Sand accent is a clay brown, so it no longer looks like Gold.
- In Dark, the chosen view (Day, Week, Month, My day) is a lighter chip with
  a ring round it.
- Setup's sports, clubs and jobs each say whether they are Sports or an
  Activity, and keep it when setup is opened again. The example week's
  Soccer is Sports.
- The line for now and the ring round a chosen block use the accent itself,
  darkened or lightened only as far as it takes to show on every category's
  colour (3 to 1, the bar for lines rather than text), so in Light the blue
  stays close to the one picked. The accent stays as picked, and the time on
  the pill keeps its own 4.5 to 1.
- Setup's planning-hours choices (After school, Evenings, Weekend mornings)
  are pills like the day picker's, and Send a test reminder and Add custom
  hours are outlined buttons, so none reads as plain text. The example
  homework is greyed "e.g. History essay" in the muted colour; it is only
  words in an empty box, so leaving it adds nothing and Done says "None yet".
- Setup's School now sits in a card like each sport, club or job, with the
  Sports or Activity choice beside the name, so the times line up down the page.
- Setup names each design as Settings does: "Today's app", not "Calendar ·
  Today's app", on its cards, day screens and the Done page.
- Sign in says the name once, in the wordmark; the heading is "Welcome" (and
  "Welcome back"). Creating an account is the stronger link under Sign in and
  Forgot password the lighter. A link under the pointer or reached by the
  keyboard turns a darker shade of the accent and is underlined, where it went
  near-black, and showed nothing at all by keyboard.
- On Today's app's Week, a Saturday or Sunday with nothing on it is narrower
  than the other days (60 % of one, and never under 96 pixels, so a block
  dropped there still reads), and the days with something in them share the
  rest equally. It widens as soon as something is put on it.
- Blocks that share a time no longer carry a black dot at their corner: they
  already sit side by side, and the dot covered the end of the name. Each half
  keeps two pixels more room for its words. Clay and Retro had kept theirs;
  those are gone too.
- Retro's and Bento's Week at the narrowest window (810 pixels) names each
  block and says when it starts, "Sch…" over "08:00", as Today's app's Week
  does: Retro's blocks said nothing and Bento's said "Sc…" alone. A name is cut
  short only when it does not fit, and the picture before it goes before the
  name drops below three letters.
- Changing pages no longer dips through a blank moment: the old page fades
  steadily and the new one comes in just behind it, so the window is never
  empty, and the page's title fades with it instead of changing first.
  Reduce cross-fades without sliding, so it is visibly calmer than Normal.
- The top bar's buttons grey only once FlexWeek has been busy a moment (a
  plan takes milliseconds), but they take no clicks, keys or shortcuts
  from the first moment. After a plan the hours ease to the first placed
  homework instead of jumping, and stay put when it already shows; the
  plan's words are said once, with Undo, instead of plain first and then
  rewrapped.
- Ctrl+K rises further over a longer moment, so its rise is seen after the
  window dims, and a notice said while it is open goes under the dimming.
- On the focus screen, the ring before Start is drawn between the track
  and the accent, so it reads as set, not finished.
- Actions that are not a page's answer are outlined buttons, words inside
  a hairline: Settings' Availability…, Manage account…, Run setup again,
  Check for updates and Add alarm, recovery codes' Copy and Save…, More
  details, Routines' Close, Reset this layout's options and the look
  editor's Save as new. As plain words none of them read as a button, and
  the filled button stays the one answer.
- Settings' Appearance page opens on Colours, with the look's fine-tuning
  inside it, then the designs. The switches read "Show shape, spacing and
  type" and "Show more options for this design", and Customise's row is
  "Your own look", not "Customise" twice.
- Ctrl+K has a Settings group: Look and colours, Customise look…, and each
  Settings page.
- While a timer runs, one line over the week says its name, its time and
  a way to the Focus screen: Now and Next, Quick focus and the sentence on
  what to do no longer stack three strips. What to do next is the time's
  tip while it runs, and said once it ends. The Focus screen button is
  outlined, no longer louder than Add.
- More looks is a grid of small weeks drawn in each look's own colours and
  corners, each with its name; one click, or Space or Enter, wears it.
  Looks you saved follow under "Your looks", the worn look's picture is
  marked, and while Light, Dark or System shows no choice because one of
  your own is worn, the line under the pictures names it ("Wearing …").
- The Settings footer keeps its one sentence, "Changes are saved as you
  make them.": a routine's "Saving preferences…" and "Saved preferences."
  no longer replace it, while anything that needs reading still does. Each
  page lines its labels up in one column.
- Settings' design cards sit in one grid whose rows are full, the ones
  still being tried tagged "Experimental" on their card, instead of those
  under a heading of their own with a last card standing alone.
- Every sheet starts with its title and a close button, and stacks each
  label above its field, so every field starts at one edge: Add and Edit
  said nothing about what they were. Form sheets are 440 pixels wide and
  list sheets 600, where the two editors were different widths, and Start
  and End sit side by side under their labels, which keeps the block
  editor inside the window at 1280x800. The block editor picks its days
  with the pills setup already had, not tick boxes.
- Routines, Help, About, Running late and School hours open as sheets
  inside the window, centred, each with its title and a close button.
  They were windows of their own with title bars, Running late off to one
  side. Routines is one card with two headed parts, its lists a fixed
  height and its name beside Save, so it fits 1280x800. Help puts its
  four screens two by two above one column of shortcuts, each key on one
  line with its words beside it. Running late's summary waits for the
  preview, and a greyed main button in any sheet or dialog keeps its pale
  accent fill but writes its words in the text colour, so Accept late
  start can be read.
- Days are picked with pills everywhere: the alarm editor in Settings >
  Alerts, the work-hours rows used by setup's Homework time step and by
  Availability, and the block editor, Routines and School hours. The
  alarm's days sit on one row under a "Days" label; as tick boxes they
  wrapped into two rows.
- Every date in a sheet (homework's Due, Routines' Week of, Spread's
  Starting, and setup's first homework) opens a month drawn in your look:
  Monday first, the days named by one letter with Saturday and Sunday in
  the same colour as the rest, the picked day a round dot in the accent,
  today ringed, other months' days faint, and chevron arrows. The stock
  calendar drew weekends red and the picked day as a square.
- Numbers in sheets, setup and Settings (a homework's length, setup's
  first homework and reminder lead, Focus's lengths and long-break count,
  the reminder lead and the volume) sit between a minus and a plus big
  enough to hit, which stop at their ends, grey with the box, and repeat
  while held. A homework's length has 15, 30, 45, 60 and 90 as pills
  under it, the one matching the value lit.
- Every clock time (a block's Start and End, a due time, Choose a time,
  study windows, a new alarm, setup's times) is typed with no arrows
  inside the box; they were too small to hit and took a quarter of it.
  The volume reads "80%", Focus's Timer preset is as wide as the fields
  around it, and sheets grow with Large text so their fields fit.

### Fixed
- Today's app's hours end at 23:00: the "24:00" label under them is gone, in
  Day and Week.
- In the rail, a homework's title is cut only when the row has no room for it:
  "Math worksheet" beside "Today 16:15" is now said whole.
- The line for now crosses a block over its colour and stops a few pixels
  short of the block's words and picture, in every design, so it shows how far
  into the block you are without crossing its name out. Timeline's and Clay
  deck's pills with the time sit beside the hours instead of on the block.
- Timeline's pill with the time is beside the hour labels, in place of the
  one it is nearest, or for a day on the right page in that page's margin at
  the fold. It lay on the day before and covered its blocks.
- In the Look editor, Readability lists each place a pale accent of your own
  is used as words (Plan, today's name, the line for now) with a Fix, and the
  app draws those words darker until then. The stock accents are not listed.
  The line for now is listed only when it would not show (under 3 to 1), not
  when it is merely too pale for text.
- Terminal's Next card wraps the time left instead of cutting it off.
- The look pictures in Settings widen with the text, so at Large text, as in
  High contrast, each name stays on one line.
- Day keeps Now on the hours grid rather than between agenda rows. Week titles, time labels, recovery codes and category tick/action spacing are clearer at narrow widths.
- On a week that runs into a new month, Month and the mini month show the month
  that holds today, so today is no longer faded like last month's days. Month
  to Day opens the day you picked, and My day's title names the day.
- Day, Week and every design keep the hours where you scrolled them when you
  switch views, open the focus screen or Settings, or change the look. They
  open at now when FlexWeek starts, when you press Today, and when you come
  back to this week; the week you pressed Today from stays where you left it.
- Help and the other scrolling sheets use the app's thin scroll bar, as Ctrl+K and Settings do, instead of a thick one that took width from the words.
- At a narrow window Week's day header shows a day's homework as "1 h 30" when "1 h 30 min" would be cut off.
- Setup's style and look cards fit a narrow window: they run one to a row when
  two would not fit, instead of running off the right edge at 810 pixels.
- Clay deck's side days are whole and say what is in them: on Week the day
  two away was cut by the window's edge, and on Day both neighbours ran
  past it, so a neighbour's homework was a pink bar whose name was drawn
  off screen. A side card now narrows to the room beside the card in
  front, and a card the edge would cut waits wholly past it until the row
  slides it in. Each side card also labels its hours down its left, so it
  no longer reads as a day of its own, and the shading at the row's ends
  stays off the cards in view.
- In Bento's Week, a column too narrow for a block's whole time says when
  it starts, "School 08:00", instead of the name alone: at the window's
  usual width "08:00-14:30" had no room, so School, Soccer practice and
  the rest said their names with no times. A wide column keeps the range.
- Bento's Due soon says "left · due Thursday 1" (or "due at 21:00", "due
  by the end of today") rather than "until Thursday 1", and both Bento
  and Retro write a placed time as "placed Wed 19:00", the word Mission
  control already uses, so a time the homework sits at is not read as its
  deadline.
- Bento's Due soon rows keep the placed time whole in a narrow tile: they
  say the length and where it is placed while every row has room, and
  otherwise all say where it is placed, instead of cutting the time off
  or one row dropping its length while the rest kept theirs.
- The hours keep their place when a design lays its page out again after
  a drop and there is briefly less to scroll: Retro's hours jumped back a
  little instead.
- Clay deck's Day opens at the day's first block, not at now: while the
  open card was still sliding in, its hours had no width, and a time
  asked for then was kept for a showing that never came. Hours asked for
  a time while they have no room now go there once room returns.
- Mission control's Focus minutes say "Focusing now", "Focus paused" or
  "On a break" while a session runs, instead of "None yet this week"; the
  minutes stay those already credited.
- School hours' note "No school days picked means no school on the
  calendar" shows only when no day is picked, not under a week of picked
  days.
- In Ctrl+K, the row Enter will run is tinted with the accent (a row
  under the pointer keeps its grey), the list shows every row while the
  window has room — it stopped at ten and showed a scroll bar beside a
  list that fit — and each key hint is drawn as a keycap, with "+" plain
  between them.
- The More menu's groups each sit under a heading: Planning, Edit, Help
  and info and Account; only Planning had one. A greyed Unfinished with
  nothing under it says "None left" on its row, not only in its tooltip.
- In Settings > Alerts, a new alarm's time starts at 07:00 rather than
  00:00, its Spotify field is labelled "Spotify link" (its hint says
  "Optional"), and Remove alarm shows only while there is an alarm to
  remove.
- A notice in Retro desktop no longer covers the taskbar's tray (the bell
  and the clock): it keeps above the bar, as in every other design.
- With the 12-hour clock, the hour labels and the pill for the time now show
  whole in Today's app, Timeline, Bento, Retro and Clay, at any text size and
  zoom. They were cut off on the left, so 9:00 AM read ":00 AM". Changing the
  clock in Settings fits them at once. Mission control's hours no longer run
  together when its lanes are zoomed out.

## [0.17.1] - 2026-09-29

### Changed
- Mission control's cards under the lanes (Up next, Free time left, and
  another day's list) end with "and N more" when some rows have no room,
  instead of leaving them out without a word.
- One thing's countdown ring eases down each minute rather than jumping, as
  the mock-up's does. Under Reduce and Off it moves at once, and a new
  countdown fills the ring at once.
- The plan review opens downward as it fades in, so the page below it moves
  with it instead of jumping in one frame.

### Fixed
- Holding a block at the edge of the hours scrolls about two hours a second
  at any zoom. In Clay deck it raced through the day at about 16 hours a
  second.
- A block partly scrolled out of view writes its name in the part that
  shows, instead of having words cut by the edge of the view.
- Short blocks on Clay deck's side cards keep their names, shortened at a
  word where they must, instead of showing as bare colour.
- A block's times and length read at 4.5 to 1 in every look. Terminal's were
  3.95 to 1.
- Homework not placed yet keeps one order (due, then title) from one plan to
  the next.

## [0.17.0] - 2026-09-29

### Added
- Newsreader and JetBrains Mono ship with the app, as Inter does, in four
  weights each. The Serif font sets headings in Newsreader over Inter; the Mono
  font is JetBrains Mono throughout.
- Ink, Paper's night counterpart: a charcoal page with warm ivory text and
  serif headings, whatever the account's look.
- Looks of your own. Customise… under Look in Settings opens the look editor
  over Settings. Start from any look, or from one you saved, and change the
  accent (a swatch or any colour), the page, card, text and line colours, each
  category's colour (a hue on the family, or an exact colour), the corners,
  spacing, shadows, the body and heading fonts, the text size, how blocks are
  drawn (the edge's width, and whether times and lengths show), the hour lines,
  today's highlight, the now line and the motion. The window wears each change
  at once, and the right of the editor shows the week as the look dresses it,
  fitted or at its real size. Readability lists every pair of colours under 4.5
  to 1, each with a Fix that moves that colour's lightness until it reads, and
  Fix all. Each section says when it has changed and has its own Reset; Reset
  all goes back to the look as you last saved it, or as it was when you
  started. The editor itself stays in the look you started from, so a colour
  that does not read never hides its controls.
- Looks you keep. The editor's header says whether the look is saved. Done
  saves it under its name, and a new look never replaces a saved one: it is
  numbered, as "My look 2". Back or Esc with changes not saved asks once: Save,
  Keep without saving, or Discard changes, which goes back to the look as
  saved, or takes a look never saved off. A look kept without saving shows in
  More looks as "My look (not saved)". Saved looks are listed under "Your
  looks" at the end of More looks, can be renamed, duplicated and deleted, and
  are kept on this computer. Export writes a look to a small file to share, and
  Import reads one and says plainly what was wrong with a file that is not a
  look.
- Animations has a fourth level, Reduce, between More and Off: every fade
  stays, and nothing slides, rises, drifts, zooms or lifts. Settings shows the
  look's own level until you pick one, so Paper, or a look of your own, starts
  where the look says. The look editor's Motion has the same four levels and
  Play it on the preview.
- The focus screen counts down in a ring: the time left as an arc in the
  accent, from the top clockwise, with the minutes large in the middle. One
  thing's Countdown draws the same ring.
- Ctrl+K groups what it offers under Add, Go to and Homework, with an icon on
  every row and the key on the right for Day, Week, Month, My day and the focus
  screen. The group with the best match comes first, so Enter runs it.
- Menus have an icon on every row. The right-click menu shows Enter, Ctrl+D and
  Del beside what they do, and sets Delete and Delete homework apart, in red.

### Changed
- Every screen is drawn in one system: one accent, neutral pages and cards, one
  type scale, set spacing and corners, two shadows, Lucide's icons, one family
  of category colours, and red only for a problem. Ten looks are drawn in it:
  Light, Dark, High contrast, Slate, Nocturne, Paper, Ink, Terminal, Poster and
  Pastel, with System following the computer between Light and Dark.
- Slate, Nocturne, Paper, Terminal, Poster and Pastel are redrawn as the 0.17
  mock-up draws them, each in the one accent: Slate cool grey-blue, Nocturne
  midnight, Paper ink on off-white with serif headings and quieter category
  fills, Terminal GitHub-dark in JetBrains Mono, Poster black lines and bolder
  fills on cream, Pastel lavender. A look saved in 0.16 opens as its new self.
  Paper starts at the Reduce motion level when no level was chosen.
- The accent's words always read at 4.5 to 1: on a tinted page that needs it,
  as Slate's and Pastel's, the accent is its own shade a little darker.
- The knobs are renamed as they are drawn: Surface Flat or Layered, Corners
  Soft (6 and 10), Sharp (0 and 2) or Round (10 and 16), Shadows None, Soft or
  Bold, Blocks Edge, Filled or Outline. Saved choices keep their meaning.
- Today's app has a rail on the left of Day and Week in place of the side
  panel on the right: a small month with this week banded, today in the accent
  and a dot on each day homework is due; what is next and what follows it;
  homework not placed yet, as chips with the book and the length at the right;
  and the homework to start a focus timer on, in time order with the time at
  the right. A running timer is its first card. The month folds away from a
  control on its header and stays folded after a restart. The week takes the
  rest of the width, and each day's header says its hours of homework.
- Day lists the day beside its hours: each thing's times and length, the time
  now as a line, and a summary with a bar and a dot for each kind of thing. It
  no longer puts what is next in a band above the hours.
- Blocks have a 3-pixel edge in their category's colour, with Edge the default
  block style. Titles are at 600 and times muted, blocks back to back are 3
  pixels apart, no line ends in a dot, homework carries a book, and 12-hour
  times are short ("4–5:30 PM"). A block says its title on up to two lines,
  then its times and length, then "Dinner 18:30" on one line; a title gives way
  at a space only when nothing else fits, and a block with no room for three
  letters shows its colour alone.
- Today's date is an accent chip in its header on Week and Day.
- Day and Week open at the time now, in the middle of what shows, each time
  they are shown: switched to, back from Settings or the focus screen, and in a
  new look. After Plan they scroll to the first homework it placed.
- Month's rows are as tall as their busiest date, up to six chips, this week
  is banded, and its day names are in sentence case.
- The plan result is one slim bar: "Placed 2 · 1 without a time", Details,
  Replan as text and Got it filled.
- One accent: FlexWeek's blue, the icon's (`#3d6fc4` on light looks, `#7fa8ff`
  on dark ones), in every look but High contrast, which keeps its yellow
  (`#ffd400`) whatever swatch is picked. Sky, Sea, Gold and Sand still replace
  it. The accent marks controls only: it no longer washes today's column or the
  setup cards.
- Light and Dark are neutral: a `#f7f8fa` page with white cards, and a
  `#111315` page with `#1a1d21` cards. Light frost and Dark frost load as these,
  and System follows the computer between them.
- The categories are one family: every fill at one lightness and every mark at
  another, worked out from OKLCH, so no category shouts over the others. On a
  dark look a block is its category sunk into the card, written in the look's
  own text colour. Homework's mark is darker than the rest, so it stays apart
  from Sports for a student who cannot tell red from green.
- Soft corners (0.16's Round) are 6 pixels on controls and 10 on cards; the
  toast and the command bar take a sheet's 16.
- Today's column is washed with 3 % of the text colour on Week and not at all
  on Day. The now line and its time are in the accent: red is for what cannot
  be.
- High contrast: text at 7 to 1 or more, the grid's rules and the hairlines at
  40 % white instead of full white. Day, Week, Month and My day, and every
  choice of two or three in Settings, read in white on black with the chosen
  one filled yellow, where the view control was yellow on light grey.
- Sign in: the FlexWeek wordmark sits on the page above one centred card,
  rounded as a sheet and lifted with the large shadow, under one heading
  ("Welcome to FlexWeek", or "Welcome back"). The password box has an eye
  inside it that shows and hides the password, in place of a Show button that
  made the box narrower than the username's; logging out hides it again.
  Creating an account hides Forgot password, and Forgot password turns the card
  into Reset your password, with its own one filled button. The card widens
  with Large text, so no line on it is cut.
- The recovery codes are in Inter with figures of one width, on a quiet panel,
  instead of a second, heavier fixed-width face.
- Setup: each page and its Back, Skip and Next buttons are centred up to 880
  pixels wide, where they were pinned to the left. The rail marks each step
  with its number in a ring and a finished one with a tick. Next is the only
  filled button: Add custom hours and Send a test reminder are plain. The line
  about no school days shows only when no school day is picked. Play is an
  icon. Its titles and headings are on the type scale. The style cards'
  pictures are drawn by the designs themselves, so they show the new designs.
- Help: the shortcuts are drawn as keys, the words fade out at a scroll edge
  with more past it, and the line saying a tutorial is coming is gone. About
  shows the FlexWeek logo beside the version.
- Add homework and Edit event open inside the window: a card with rounded
  corners and a soft shadow over the week, which dims behind it. Every other
  dialog stays a window of its own.
- In every dialog the form sits on one card, with no pale box inside it. Each
  label sits on the same line as the words in its field, and every time box,
  date, number box and dropdown in a dialog is as wide as the others of its
  kind rather than as wide as the row.
- Edit event asks "Apply to: This day only | Every selected day" under the
  days, and only for a block that repeats, instead of two round buttons above
  the title.
- Account is three cards: Password, Recovery codes and Your data, each with its
  own buttons; Delete account is red words at the end of Your data.
- A button that cannot be pressed yet, such as Accept late start before
  Preview, keeps its colour at 40 % instead of turning into a grey slab.
- Routines and a homework's checklist tick their rows with the same boxes as
  every other check box.
- Settings: the cards stand in a column centred in the page, up to 960 pixels;
  each section has its icon in the list and the open one a bar in the accent;
  Look is "Light | Dark | System" with every other look under More looks;
  Accent is a row of colour swatches; every number box and dropdown on a page
  is one width; and a hairline ends the page above Done. Customise… under Look
  opens the look editor. An alarm's time and sound are on lines of their own,
  and the drag step's question is said above its choice.
- The focus screen wears the look. Pause, Start or Finished is the one filled
  button; Skip, Finish and Take a break are words beside it, and Back has a
  chevron.
- Quick focus opens the focus screen ready, as F does: nothing starts until
  Start.
- The toast is dark with light words, 16-pixel corners and a small shadow, and
  Undo is in the accent's light shade with its arrow. It sits bottom right of
  the page, and goes when the student leaves the page it was said on: "Planned
  2 homework blocks." no longer stays over the focus screen.
- Ctrl+K dims the window by 40 % and fades in, and its box is a sheet with the
  large shadow and a borderless search field.
- Menus take the look's colours, with the large shadow where the look has
  depth and a quiet tint on the row under the pointer instead of the accent.
  Log out sits after a line of its own, and Advanced is now "Undo, copy and
  save", for what it holds.
- One type scale: captions 11 pt, body text 13, headings 15, titles 20 and
  display numbers 28 at Normal text, which Small and Large scale together. Two
  weights, regular and semibold; bold only for the focus screen's countdown.
  Body text is a point larger than before, and titles, headings and the grid's
  small words each have one size wherever they appear.
- The top bar, as the 0.17 mock-up draws it: the arrows and Today come before
  the title, so they no longer move when the title's width changes; the arrows,
  the gear, Add's arrow, More's arrow and the zoom are Lucide's icons in the
  text colour instead of text glyphs; Add is one pill with a line between Add
  and its arrow; Plan my homework is accent words on a tint of the accent;
  More is in the text colour; the chosen view is raised on its track by a small
  shadow.
- Every button has the same states: 6 % of the text colour on hover, 10 % when
  pressed, a 2-pixel ring when reached with the keyboard (not after a click),
  and 40 % when it cannot be pressed.
- The week, Day, Month, Settings and the focus list scroll under a thin scroll
  bar laid over their edge, which widens under the pointer; the bar no longer
  takes a strip of its own. The zoom is a small "− +" pill.
- One thing counts down to what is next on a ring, as the focus screen does:
  the minutes to go are an arc in the accent from the top, with "Up next", the
  name and its times inside and the minutes large. What comes after is listed
  under Then with its times, category dots and lengths. Running late is the
  one filled button unless homework is on, and the words are in sentence case
  instead of capitals. A long title takes two lines and is shortened past
  that, with the whole name when the pointer rests on it. The day bar stays,
  for dragging blocks later.
- Day dial draws the whole day as a 24-hour ring, midnight at the bottom and
  noon at the top: each block is a segment in its category's colour, 2
  degrees from the next, and paler once it is over. The hour marks sit outside
  the ring, the hand stops at its inner edge, and the time sits under the hub
  with the free time left before 22:00. Beside the dial are Up next, with what
  follows it, and the day's list in columns (start, title and length), a past
  row marked Done rather than struck through. The week's small dials run along
  the bottom.
- Timeline is a paper planner opened flat. Monday to Wednesday are on the left
  page and Thursday to Sunday on the right, each day a column of the whole
  day's hours, with blocks as cards outlined in ink with their category's tab
  and homework filled in its colour with the book. At the foot of the left page
  are the week in figures and what is next; at the foot of the right, sticky
  notes of what is not placed yet and what is due this week. A day's name opens
  it. Day opens the planner at that day: its hours on the left page, and on the
  right its summary, what is next, what is due and the notes.
- Mission control is an ops board. Four figures run across the top: homework
  planned today, homework due this week, the free time left today until 22:00,
  and the focus minutes on this week's homework. Under them the days are lanes
  of hours from 08:00 to 22:00, today's edged in the accent, and beside them a
  table of deadlines, the soonest first, with what each homework needs, the
  time left ("Past due" in red), how much of it is placed and where. Homework
  not placed yet is dragged from its row onto a lane. Blocks of 30 minutes or
  less are ticks in their colour, named when the pointer rests on them. Day is
  the day as one wide lane, with Up next and the free time left today under it.
  Figures are in JetBrains Mono.
- Bento has "Hero: Week | Today" in its settings, Week first. With Week, the
  week's hours are the big tile, with Next, Due soon, the week's homework load
  and Not placed yet around it. With Today, today's hours are the big tile,
  beside what is next, the week at a glance and Not placed yet, and the other
  six days are small tiles with their first item, their load and their
  homework. A day tile lifts when the pointer is on it and offers "Show Friday
  here"; a click shows that day in the big tile, or on Day opens it.
- Clay deck is a row of cards, one day at a time. Today's card is in the middle
  at full size with its hours, the days either side peek at 70 %, and the round
  arrows beside the card, or the wheel over the days either side, slide it a
  day. The wheel over the card in front scrolls its hours. Not placed yet rests
  in a dish under the row. A block goes to the next day by a drop on its card,
  and further by resting on an arrow while it is held. Day opens the card
  wider, with the day's hours by kind and, today, what is left of it.
- Retro desktop is Windows 98 as it was drawn: two-pixel bevels, square corners
  and navy-to-blue title bars. Week.exe holds the hours, with a menu bar, day
  names as buttons and a status bar; deadlines.txt is Notepad, with each
  homework under its deadline and when it is placed; Up next is a dialog with
  the clock and what is next; icons run down the left; and the taskbar has
  Start, a button per window and the clock. Minimise, maximise and close work,
  a taskbar button opens its window, brings it to the front, or puts it away
  when it is already in front, the Week.exe and deadlines.txt icons open their
  windows, and Start opens More's menu. Words are in Pixelify Sans and Notepad
  in VT323, both shipped with the app. Day adds a pane beside the hours with
  what is planned, what is still to come and the free time from now. Under High
  contrast it is Windows 98's High Contrast Black.
- Every design uses the top bar's Add, and the small zoom pill every design
  has; Bento's red-orange zoom and the Add buttons some designs drew of their
  own are gone.
- Colourways: One thing's Black and orange is now Poster, the same black page
  in your accent instead of orange. Day dial's Midnight is now Night, navy in
  your accent. Clay deck's Pastel is now Clay, lavender in your accent, and
  every card is one colour instead of a pastel per day. Timeline's Paper is now
  Ruled paper, in FlexWeek's blue whatever your accent, and its Night is blue
  on dark instead of white. Mission control adds Flight deck, blue on dark,
  before Cyan, Amber and Green. On Poster's and Night's dark pages your accent
  keeps its hue and is made only as much lighter as its words need to read at
  4.5 to 1. A colourway chosen before is still chosen, under its new name.
- Every page change fades through: the old page out in 90 ms, then the new one
  in over 120 ms, so two pages are never read on top of each other. Day, Week
  and Month also slide 12 pixels toward the view chosen, and the arrows keep
  their drift. The new page is there at once, so a click never waits for an
  animation.
- A change of view, My day or design changes the top bar and the page in the
  same frame. Parts that did not move, such as the rail between Week and Day,
  neither blink nor drift.
- Settings slides in from the right over the week, which dims by 20 %, in
  200 ms, and slides away again. At Reduce it fades through instead.
- Sheets, dialogs and Ctrl+K fade in and rise 8 pixels, on Wayland too, which
  ignored a window's own fade.
- The top bar's chosen view is a pill that slides to the new view in 160 ms,
  or fades across at Reduce.
- The slide after Plan is seen: scrolling to the first homework it placed cut
  it short. At Reduce a block that moved fades in where it went.
- Each design moves only as far as the level allows: Clay deck's row slides a
  day, a Bento tile lifts, the dial's hand eases to the time in 240 ms, and
  Retro desktop's windows open with Windows 98's zoom rectangle from their
  taskbar button or icon. Nothing loops.
- Animations' "More movement" is now More. Light and Dark start at Normal, as
  every look but Paper does, where 0.16 started them at More, so Light moved
  more than System. A level you chose stays.

### Removed
- Day dial's Hours shown: the ring is always the whole day.
- Timeline's Week strip: the top bar's arrows and the week's day names reach
  every day.
- Mission control's Hours shown, which the design never read, and the deadline
  radar's Show or Hide. The figures across the top can be hidden instead.
- Bento's Supporting tiles: both heroes draw every tile.
- Clay deck's Week cards (Fanned or Straight): the cards no longer fan. Days
  either side (Show or Hide) is its option now.
- A saved choice of any of these is dropped when read, and the rest of the
  design's settings are kept.

### Fixed
- Retro desktop no longer closes FlexWeek when it redraws its day. Its hours
  were kept aside while Week.exe's row still listed them, and the next redraw
  could reach freed memory.
- After Retro desktop, the zoom keys and the rest of the keyboard work again.
  Three of its labels opened for a moment as windows of their own and took
  the keyboard from FlexWeek's window.
- Bento opens its week at now, as every design does. In a narrow window, and
  in the Today hero at any size, Not placed yet stays in view beside the hours,
  so homework can always be dragged onto them; it fell below the window with
  large text.
- Holding a block at the edge of Bento's hours scrolls from the time on
  screen, not from the first block of the day.
- A short block pressed anywhere in its time is picked up, its last pixel
  included, in every design. A press in the gap at its end started a new block
  over it.
- In Mission control, blocks that share their time in one lane each get a whole
  row, so a short one reads rather than shrinking to a sliver, and the cards
  under the lanes show whole rows only.
- Setup's pictures of the designs are taken once each has finished laying out,
  at the size the designs were drawn at: Mission control's showed a scroll bar
  beside a half-drawn table, and Timeline's short day names sat over the wrong
  hours.
- A look of your own draws its text on blocks in the colour you chose, and
  Readability says when that is hard to read on a category's colour, with a Fix.
  Blocks swapped the text to black or white instead, so the warning never
  showed. The Look editor's type follows the Text knob as every screen does.
- While a look of your own is worn, Settings shows the accent and Fine-tune
  choices it sets, and they cannot be changed there: a line under each says
  the look sets them and to open Customise…. They looked live and changed
  nothing. Choosing a built-in look gives them back as they were.
- A switch whose words wrap, as at Large text, shows every line. The last line
  fell below the switch's foot.
- In the homework editor, Enter saves. It pressed More details, the first
  button after the title, because Save was made the default before it was in
  the dialog.
- The plan bar counts what the toast counts, the homework the plan gave a time
  and the homework it could not. It counted every block with a time, School
  included, and said 2 placed under a toast that said 0.
- An hour label the edge of the hours would cut is left out, not moved off its
  rule.
- Changing the look with the week open, to High contrast above all, no longer
  runs the words of the Not placed yet chips off their edge, and the focus
  list beside the week no longer grows a sideways scroll bar or hides a row: a
  long name gives up its middle and keeps its time.
- The top bar, the window's frame, dialogs and Today's app always wear your
  look and accent. A design's own colourway colours only the design's page, and
  every design starts in Match my look; its signature colourways are still
  there to pick, and one saved before still loads. Look and Accent stay in
  Settings whatever the design, since they dress the window in every one.
- Red means a problem. Month's deadlines are quiet chips led by a bold "Due",
  whose flag turns red only once the date has gone without the homework being
  finished; the red outlined boxes are gone. Dates outside the month are
  white like the rest, told apart by their dimmed numbers. Homework waiting for
  a time is edged in homework's colour, not red, and Account says how many
  recovery codes are left in the muted colour, in red only when none are.
- Month draws each block in its category's fill, as the week does, rather than
  the strong colour washed over the date. So do Clay deck and Mission control,
  whose blocks were their category's mark lightened or darkened: pale on light
  cards and sunk into dark ones, with words that read on them.

## [0.16.0] - 2026-09-26

### Added
- Homework can be deleted: with Delete at the bottom left of its editor, with
  Delete beside each homework under Unfinished, or with Delete homework on its
  right-click menu, which is also how homework with no time yet goes. It asks
  first. Its times go too, in every week, even weeks not open, and one Undo
  brings the homework and all of them back.
- FlexWeek brings its own typeface, Inter, in four weights, so it looks the same
  on every computer. A computer without the files falls back to its own sans.
- The now line carries the time, "15:40", on a small pill where it starts.
- A new account's empty week says "Nothing here yet." with one button, "Add
  your first homework", in place of empty hours on Week and Day. The hours come
  back with the first block or homework. A student who has homework keeps the
  hours on every week.
- A focus screen: Start focus, Quick focus or F shows the timer on its own, the
  countdown large, with the phase, the homework, and Pause, Skip and Finish.
  With no timer running it offers Start. Back or Esc returns to the week and
  the timer keeps running.
- Ctrl+K opens a command bar: type a few letters of Add homework, Add fixed
  time, School hours, Day, Week, Month, My day, Plan my homework, Settings,
  Help, Focus screen or any homework's name, and press Enter. Help lists F and
  Ctrl+K.
- A 12-hour clock. Settings > This computer > Clock offers 24-hour (as before)
  or 12-hour, and every time FlexWeek writes follows it: "4:00 PM" on the
  hours, blocks, Month, due dates, the Next line, reminders, Running late,
  setup and the time boxes. Times are still saved as 16:00.
- Recovery codes have Copy, which puts all eight on the clipboard, and Save…,
  which writes them to a text file, one per line. They are drawn in a
  fixed-width face so 0 and O, 1 and l read apart.
- FlexWeek's own icon: a blue rounded square with three white week blocks,
  drawn by `scripts/brand.py` into `desktop/assets/logo.png` and a
  multi-size `logo.ico` the Windows build now uses. Sign in and the recovery
  codes page show it beside the wordmark.
- Help lists Ctrl+K (Command bar) and F (Focus screen).
- Right-click a block, on the hours, Month or among homework with no time yet,
  for Open, Duplicate, Finished (homework) and Delete. Delete asks first and
  can be undone; Duplicate shows the same preview as Ctrl+D.

### Changed
- Every time is written in figures of one width: the hours, a block's times,
  the Next line and every time box, so a column of times stays straight.
- Cards are padded 16 px, or 8 at Compact spacing, and dialogs 24. Buttons,
  fields, lists and menus keep their size.
- Activity blocks are teal, so they no longer look like homework's coral.
- On a dark look a block is its category's colour sunk into the page, written
  on in white, instead of a pale fill that glared.
- The hours have a rule at each hour and none at the half hour, and the rules
  are stronger on a dark look. Today's column is washed a little more, and its
  name above the week is in the accent with a line under it.
- While a focus timer runs, the strip above the hours shows one line and a
  Focus screen button; Pause, Skip and Reset are on the focus screen.
- Help is two columns over a wide window: the screens as short cards on the
  left, the keyboard shortcuts on the right. At large text it is one column.
- About says "Your plans are saved on this computer." with an Open folder
  button, instead of printing the folder's path.
- Running late's preview says "from 16:00 to 17:30", "placed at 18:00" or
  "moves off 19:00 and is not placed" instead of arrows, and setup's "Choose
  my own look instead" loses its arrow.
- The top bar's Day, Week, Month and My day are one segmented control, the
  chosen view raised in it.
- Add is the top bar's one filled button: a click adds homework, and its arrow
  offers Add fixed time, School hours and the types to drag onto the calendar.
  Adding left the More menu. Plan my homework is a plain button beside it.
- Week has a side, as Day does: the Next line, the homework to start a focus
  timer on, and Not placed yet, beside the hours instead of stacked above
  them. Above the hours only a running focus timer shows. On a window under
  1150 pixels the side folds into one line above the hours, "Next: … · Not
  placed yet: 2" with the chips after it, and blocks show their names only, on
  two lines if they need them, so "Soccer practice" is not cut to "Soccer …".
- One toast carries every notice: what a drag, Plan, Finished or Delete did,
  with its Undo; Find a new time; Open release page; reminders; and anything
  FlexWeek has to say. It floats over the foot of the hours, never below the
  window, lets clicks through to the hours except on its button, and goes
  after 6 seconds (12 with a button) or when the student changes view, week,
  day or design. The status line under the hours is gone, and "Saved." is no
  longer said after every change.
- Month opens with the student's week as its first row, the weeks after it
  filling the view and the weeks before a scroll away. In a month's last week
  the week before stays above it, so two weeks always show.
- The smallest window is 800 pixels wide.
- Settings fills the window in place of the week instead of opening as a
  dialog: the sections on the left, each one's settings in cards on the right,
  and Done or Esc goes back. Changes still show at once and save themselves.
  On or off is a switch; two or three choices sit side by side, such as
  Spacing: Comfortable | Compact. The main view and the day screen are picked
  from pictures of each design.
- Today's app and Timeline are the main views offered first, and Day dial is
  the day screen a new account starts with. Mission control, Bento, Retro
  desktop, Clay deck and One thing are under "Experimental styles" in setup
  and Settings. Looks are System, Light, Dark and High contrast, with Nocturne,
  Slate, Poster, Terminal, Paper, Ink and Pastel under the same heading. Every
  saved choice still opens.
- Each dialog has one filled button, its answer. More details, sign in's
  Show, Cancel, Close, Not now, Snooze, Preview, the Account dialog's other
  actions and Routines' Apply and Delete are plain.
- Routines is two cards, "Save this week as a routine" and "Use a saved
  routine", each saying what it does, and says "No routines saved yet." rather
  than showing an empty box. Running late is a card that says nothing changes
  until you accept, and shows its list of moves once there is a preview. A
  running focus timer is a card with Pause as its one filled button.
- A click on a block opens it; a drag still moves or resizes it, and Enter
  still opens the chosen block. A double-click opens it once, and its second
  click does nothing to the editor the first opened.
- School hours asks what setup asks: the days, and from and to. Ticking no day
  takes School off the calendar. It used to open the Edit event dialog.
- Switching views crossfades the new view in, dialogs ease in, and after Plan
  the blocks that moved slide to their places and new ones fade in. A block
  you drag is simply where you let it go. Animations Off turns all of it off.

### Fixed
- A one-hour block, such as Club at 19:00, shows its name and its times on two
  lines instead of one shortened line.
- The Linux and Windows builds include the icon the window shows. The app looked
  for it beside its code, and no package had ever put it there.
- Finished, after a focus session on homework, finishes the homework. It did
  nothing before.
- Sign in said "Welcome back." on the very first launch. It says "Welcome."
  until someone has signed in on this computer.
- Add homework's Title started as the word "Homework", so typing a title gave
  "HomeworkMath worksheet". It starts empty, with "Homework" as a grey hint.
- Setup's planning-hours presets read as choices that never showed as chosen.
  They are "+ After school", "+ Evenings" and "+ Weekend mornings" buttons
  under "Each adds a row of hours you can change."
- Setup's alarm sounds line up: each Play is level with its sound's name, all
  of them in one column.

## [0.15.0] - 2026-09-25

### Added
- Month names every timed block on a date, so weeks other than the open one
  can show their chips.
- A block with a Spotify link plays it when the block starts, the way an alarm
  plays its song. Dismiss stops it and Snooze plays it again five minutes later.
- Help and About, under More. Help says what Day, Week, Month and My day are
  for, lists the keyboard shortcuts, and says a tutorial and guides are coming.
  About gives the version and the folder your plans are saved in.
- Everything under More and Advanced, Plan my homework or Suggest times, and
  the plan review's two buttons say on hover what they do. A greyed item says
  why, such as "Nothing to undo yet."
- Moving, resizing or making a block by dragging says what changed once it is
  saved, under the hours, with Undo beside it: "Moved History essay to Fri
  18:00.", "History essay now ends at 20:30.", "Placed Math worksheet on Thu
  18:00.", "Added Club on Thu 16:00." Carrying a block to another date on Month
  says so too. Undo takes back that one change and says what it undid.
- Everything under More > Advanced, and its keyboard shortcut, says what it did
  under the top bar once it is done: copied, pasted, duplicated, saved, undid
  or redid what, saved a restore point, restored, or reloaded this week.

### Changed
- The block editor is "New event" or "Edit event". Under the day boxes it says
  "Tick more days to repeat it this week.", and the missed box names its day:
  "I missed it on Thursday". Save is the one filled button. Delete is quiet red
  words at the bottom left, asks first, and a deleted block comes back with
  Undo on the notice under the hours.
- Log out and Delete account ask first, and Delete account names the account.
  Log out's answer is drawn in the usual colour, since nothing is lost.
- Settings > Appearance & layout opens on the main view's design, with a
  sentence on what a design is. Its style rows sit on the page rather than in a
  box, and Animations and Fine-tune come last under "Every screen".
- Settings > Focus says "Long break minutes" and "Long break after 4 focus
  sessions". This computer has "Manage account…" on a row of its own, and
  Availability sits on Planning under the sentence that names it. Buttons in
  Settings that open something else are plain and as wide as their words.
- One word for one thing: the Next line says "in 20 min" and "1 h 30 min" as
  every design does, a finished block or focus session says "Finished", and
  homework without a time is "Not placed yet" in every design. The strip under
  Today's app's Next line says "Start a focus timer:".
- Hover descriptions take the text size chosen in Settings.
- Times are by the minute. A block typed as 17:37 to 18:22 in the block editor,
  in setup or in a routine saves as 17:37 to 18:22. Dragging, resizing and
  drawing a block move in steps of 5 minutes, or of 15 if you choose that in
  setup or in Settings > Planning. Homework is still planned on quarter hours,
  and never over any part of one that a block takes.
- Reminders are on unless you turn them off. New accounts start with them on,
  and an account made before this version has them turned on once; if you turn
  them off afterwards, they stay off.
- A reminder shows in FlexWeek as well as in the tray: for a moment under the
  top bar, and on the status line until something more important replaces it.
- Settings > Alerts puts reminders first, with their switch at the top and their
  settings greyed while it is off. Alarms have their own group, and each alarm
  says when it rings. One sound dropdown instead of two; the volume shows a %
  sign, and "Stay in the tray" and "Keep alerts visible until handled" say what
  they do.
- Retro desktop now shows live, draggable hours in Schedule.exe on Day and a
  seven-day Week.exe grid on Week. The deadlines notepad and main window both
  keep unplaced homework within reach, and the status bar shows the time or a
  refusal while dragging. Each tab remembers its scroll and zoom.
- Bento's Day is a full-day Hero clock, and Week is a seven-column Hero board.
  Both have draggable hours and a "Not placed yet" tray. The supporting tiles
  setting can show deadlines and tonight's work or keep only the hero and tray.
- Timeline's Day is one ruled page of the whole day, with homework as ink cards,
  NOW in red, and homework without a time in the margin to drag onto it. Its
  Week reads down the page: each day's big heading beside a line of hours, and
  blocks move along a line or onto another day's line.
- My day moves blocks as every other screen does: drag one along One thing's
  day bar or round Day dial's face, or One thing's big title onto its bar, and
  the new time, or why it cannot go there, shows before you let go. Escape
  puts it back, and a click still opens it.
- Clay deck has one large, draggable Day card and seven live Week cards fanned
  up to 8 degrees. Homework without a time waits in a draggable dish. Week
  cards can also be laid straight in Appearance & layout.
- Mission control has a horizontal Scope lane on Day and seven Lane ops tracks
  on Week. Blocks can move, resize, and be placed from the "Not placed yet"
  tray on either tab. The deadline radar and daily load remain on Week.
- Homework is due on a date. Tick "At a set time" only when it is due at a
  time that day, such as a 09:00 lesson; otherwise it is due by the end of the
  day. Homework saved before keeps its deadline.
- Setup asks when FlexWeek may plan homework, and the planner keeps to those
  hours. Preferred study times are set in Settings, no longer in setup.
- Today's app's week scrolls through the whole day instead of squeezing
  24 hours onto the screen. Day names stay at the top.
- Day and Week zoom: Ctrl and the mouse wheel, Ctrl with =, - or 0, or the
  two buttons above the hours. Each remembers how close it was on this
  computer. A short block can be picked up from its middle at any zoom.
- Ctrl with =, - or 0 zooms the hours on screen wherever the keyboard is, in
  Today's app and every design, not only after a click on the hours.
- A block made by dragging has no category until you choose one, so it no
  longer counts as School in the Day's summary. A type picked under Add, "Then
  drag on the calendar", is still what the next drag makes.

### Removed
- No side drawer of a day's hours opens while a block is dragged in Timeline,
  Bento, Retro desktop or Clay deck. Each design has its own hours to drop on.

### Fixed
- Scrolling down Settings no longer changes the number boxes, time boxes and
  dropdowns the pointer passes over. A box takes the wheel once clicked into.
- Unfinished works in every design; it did nothing in six of seven. With
  nothing unfinished it is greyed and says why.
- Cancelling Running late after a preview takes its "N tasks move" line off
  the screen.
- Sign in and Create account say what went wrong: an empty username or
  password, a password too short to be right, a username that cannot exist or
  is taken, or FlexWeek not reaching its server. Account says "Your plans are
  saved on this computer." as a sentence.
- Settings says FlexWeek 0.15.0; it said 0.14.3.
- Editing one day of a repeating block no longer also says the change applies
  to every selected day.
- Help at large text no longer cuts its keyboard shortcuts in half, and fits
  the screen.
- Retro desktop's Teal, Plum and Slate colours no longer put white text on
  grey in Settings, the editors and the top bar (1.8 to 1). The window takes
  Retro's grey with black text, as Retro's own windows do.
- A block saved inside its own reminder time, such as one at 18:45 saved at
  18:38 with a 10-minute reminder, now reminds at once instead of never.
- "Saved preferences." no longer replaces a reminder on the status line.
- Play beside the alert sound says what to check when no sound comes out:
  that Volume is above 0 % and the speakers or headphones are connected and
  not muted. It said "No sound card", and at Volume 0 blamed the computer.
- New homework starts with today's due date. Changing its due date runs the
  follow-up controls without an error, and invalid details are explained in
  ordinary words.
- Homework lengths outside 15 minutes to 24 hours are refused with a reason.
  The due-date calendar shows its full month in setup and Add homework.
- Plan and Replan all leave past time alone. A saved plan offers Undo; one Undo
  removes every block that plan placed, and Redo restores them. An automatic
  plan stays in the Add homework Undo step. Plan waits for an earlier failed
  save instead of claiming the next plan was stored.
- Hours no longer jump back to the morning after a save in a design that keeps
  them between redraws, and pressing Tab no longer scrolls them to their middle.
- A block's second line of text is never cut in half; what does not fit is
  shortened with "…". A long block keeps its name in sight on lanes that run
  across, as it does in columns. Text no longer gets smaller from one block to
  the next down a day.
- The words beside a held block stay on screen when hours run across.
- Holding a block at the bottom of Timeline's Week scrolls the page down to the
  days below, as it scrolls the hours along at their right-hand edge.
- FlexWeek no longer crashes as it quits after homework waiting for a time or
  pinned, Settings, Account, or a paste preview was opened.
- A block that cannot go where it is held is drawn in red, never in the accent:
  One thing's two colourways, the High contrast and Poster looks, and Bento's
  Sunset had a danger colour equal or close to their accent.
- Mission control no longer draws an extra initial over the shortened words
  on half-hour blocks in Week. Quarter-hour blocks still show an initial when
  their words do not fit.
- Switching to another view, week or design while holding a block puts it
  back, instead of dropping it on whatever the new view shows there.
- Homework waiting for a time shortens its name to fit the tray at large text.
- A rare hang when Python freed a look picture's leftovers while the window
  was painting.
- The planner no longer puts homework at midnight when an hour between
  06:00 and 23:00 is free. Night is still used when the rest of the day is
  full.
- Saving a week no longer fails when finished work ends at midnight. That
  moment is stored as the next date at 00:00, or 23:59 on 31 December 2099
  when there is no next date.
- Homework due on a date with no time is listed after homework due at a set
  time that same day.
- Undo of a block moved to another week no longer throws away later changes
  to that week. If that week changed in another window, Undo is refused and
  both weeks stay as they are.
- "Next: … (in 23m)" counts down with the clock when no focus timer is running.
- Every design's Day and Week open at the time now, or at the first block of
  the day or week shown, each time you go to another day or week. Mission
  control opened at midnight.
- A homework chip shortens its title and keeps its length whole: "Science
  pos… · 1 h 30 min", not "Science poster · 1 h …".
- The top bar keeps whole words at every window width. Where there is no room,
  the title uses its short form and Plan my homework says Plan.
- Retro desktop's deadlines.txt keeps each date on the page at large text, and
  homework with no time shows once: in the notepad, or under the hours while
  the notepad is closed.
- A short block on hours that run across shows its first letter instead of
  lines of "…", and the hour labels at either edge of the scroll stay whole.
- Today's app's "Needs a time" bar no longer blinks empty each time the week
  saves.

## [0.14.3] - 2026-09-22

### Added
- A block can be moved to a date in another week in one save. Undo puts both
  weeks back.
- First-run setup replaces the first-week card. A new account goes from its
  recovery codes to a page at a time, with a step rail, Back, Skip this step
  and Next: a starting style (Plain calendar, Dashboard, Night owl, Retro,
  each a real picture of the design) or Choose my own look, then colours and
  text size; your week, with school days and hours, any number of sports,
  clubs and jobs each on its own days, and No homework after; how homework
  gets a time, with study times that can be kept for one subject; reminders
  and the alarm sound, with Send a test reminder; up to three first homework;
  and a summary with Change links. Each page is kept when you leave it, so a
  quit resumes on the same step. Finishing or skipping is remembered, and
  Settings > This computer > Run setup again opens it filled in with what you
  have now.
- Settings > Planning chooses how homework gets a time: as it is added (one
  Undo takes back the homework and its time), when Plan my homework is pressed
  (the default, as before), or by dragging it yourself, which turns the button
  into Suggest times.
- Homework that needs a time can be dragged from the chips above the Calendar
  onto a day and time, or given one with Choose a time in the homework editor.
  Homework placed by hand is pinned: every plan, Replan all included, leaves
  it where you put it, and Let FlexWeek move it clears the pin.
- Dragging works in every design, not only Today's app. Anything a design shows
  as a block can be picked up. Mission control's lanes, the Day dial's face and
  One thing's day bar take the drop at the time under the pointer. Timeline,
  Bento, Retro desktop and Clay deck open the day's hours at the side while a
  block is dragged: hold it over another day's name to turn to that day, and
  let go on the hours to put it at that time. A drop anywhere says the day, the
  time and the length, and names any block it would sit beside. Anything placed
  by dragging is pinned.
- A study window can be kept for one subject. Plans try a session in its own
  subject's window first, then in a window for any subject, then anywhere.
- One alarm sound, in Settings > Alerts: Chime, Soft, Bright, Low, Glass, or a
  Spotify song or playlist, each with Play. Reminders ring it; a Spotify sound
  is for alarms only, so a reminder never starts music.
- A Spotify alarm plays in the student's own Spotify app instead of opening a
  browser tab, so whole songs play, free or Premium. On Linux FlexWeek tells
  Spotify to play, names the song in the alarm, rings its own tone until the
  music is heard, and pauses Spotify when the alarm is stopped or snoozed. On
  Windows a track opens and starts in the Spotify app, and the media Stop key
  stops it; a playlist, which Spotify will not start by itself there, rings the
  tone too. Without the Spotify app, the link opens in the browser and the tone
  rings.
- Settings > Appearance & layout > Animations: Normal, More movement or Off.

### Changed
- Scrollbars, dropdowns and their lists, spin and time boxes, check boxes,
  radio buttons, menus, tooltips, the date picker and progress bars take the
  colours of the chosen design.
- The Calendar's week works like Daily Scheduler's timeline. Each block is
  one shape instead of a run of table cells, and dragging moves the block
  itself: it follows the pointer a quarter hour at a time, into another day,
  with its new times written on it. Its top or bottom edge resizes it. Empty
  time lights up under the pointer, and dragging across it adds a block of
  that length. Two blocks at one time are allowed and sit side by side, each
  with a dot so the overlap is not missed; only time outside the day's hours
  and homework ending after it is due are refused. Dragging one day of a
  repeating block, such as Wednesday's School, moves only that day. Homework
  placed by hand stays where it was put even beside a fixed block; homework
  the planner placed still makes way. Escape lets go without moving anything.
- Views and pages cross-fade, and moving to another week, day or month slides
  the old one away in the direction you went. Notices rise into place, setup's
  pages slide in from the side you are heading, its step marker glides between
  steps, and Settings slides between its sections. Nothing waits for an
  animation: the new page is live at once.
- The More menu shows its Adding and Planning headings. Due dates read
  "Sun 27 Sep 2026, 23:59" instead of "2026-09-27 23:59".
- A change to the week no longer restyles the whole window when the look is
  the same, which cost about 26 ms and a full repaint on every change.

### Fixed
- A block dragged or dropped while a save was still under way was put back
  when the save finished. It now moves once the save is done.
- On a dark palette on KDE an unticked box, an unselected radio button and the
  spin arrows could not be seen at all.

## [0.14.2] - 2026-09-21

### Fixed
- The first-week setup card grows with each step so Skip and Next no longer
  cover the sport and homework fields. A new account opens on school hours,
  not the previous account's last step. Homework due is this week's Sunday
  with a calendar, not a typed ISO date.
- Plan my homework writes the chosen times onto the week and saves them, so an
  accepted plan is still on the calendar after Save, a normal exit, and signing
  in again. Finishing one assignment, undoing that, or adding an unrelated
  Saturday event leaves other homework where it was.
- Every week layout and both day screens name homework that is due today and
  still needs a time, instead of saying the day is free. Today's app lists that
  work above the week.
- A commitment that covers planned homework takes only that homework's time,
  names it, and offers Find a new time. The rest of the plan stays put. Plan my
  homework keeps times that already work. Replan all my homework is a separate
  action under More and in the plan review.
- Running late stores the delayed start and the new times in one save, so Undo
  once takes both away.
- Month hides the whole week surface in every layout, not only Bento's board.
- Creating an account shows the username rule and names a username that does
  not match. The password can be shown or hidden.
- An estimate that is not a multiple of 15 minutes is an error, not a repeat of
  the hint under the field.
- Optional homework fields sit behind More details, which opens when those
  fields already have values.
- Today sits beside the week arrows. Fixed activities have a Start and an End,
  with the length underneath. The gear stays on a 1024 px wide window in the
  offscreen tests.
- Marking one day of a repeating commitment missed (Monday's school) no longer
  stops the week from saving. It showed "FlexWeek could not display this
  response", and every save after it failed, so later changes were lost on
  restart. Running late on a week with a missed day failed the same way. The
  replan after a missed day is now kept after a reload.
- The week title shows in full beside its arrows instead of being cut to
  "21 – 27 S" underneath them. When the window is too narrow it shortens the
  month names ("28 Sep – 4 Oct") rather than cutting off the end date.
- Fixed activities are only a Start and an End. The Duration box that could
  disagree with them is gone; the length is worked out and shown as "6 h 30 min",
  or as the problem ("End must be after Start.") in red beside the times.
- A Find a new time or Finished notice is said once, on the notice, not again in
  a pop-up, and names every homework that lost its time.
- If Find a new time cannot place homework either, the reason shown is the new
  one, not the sentence from when its old time was taken.
- Settings and the homework editor keep a readable height when the desktop
  gives them less. On 0.14.1 they could be squeezed to 154 px, their minimum,
  which is what the audit saw.
- Day's summary counts only work with a time, or already done, as planned.
  Homework still waiting for a time was billed to every day it could go ("9 h
  15 min planned"). Month's counts follow the same rule: homework with one
  possible day but no time is in the unscheduled total, not on that day.
- The reason homework has no time says what stopped it, such as "Your fixed
  plans and finished work leave no gap long enough for it before it is due.",
  instead of "That time is already taken" or "Kept out of the sleep window".
  A tight deadline reads "Finishes only 29 min before it is due.", and a move
  after Running late no longer says a day was missed.
- Settings shows Look, Accent, Surface, Corners and Blocks only where they do
  something: Today's app, or a design set to Match my look for Look and Accent.
  Elsewhere a line says where that design's colours are.
- Bento's Up next no longer says "No homework added" twice.
- Check for updates no longer sits on "Checking for updates…" for good. GitHub
  refuses unsigned checks past 60 an hour per address, which a school or phone
  network shares, and the app said nothing when it did. The check now falls back
  to the release page, gives up after 15 seconds of silence, and when it cannot
  check, says so with a button to open the release page. A download that stops
  says so in the update dialog.

### Added
- Keep me signed in on this computer, on the sign-in card and on by default.
  The next launch opens the week without signing in until the session ends
  (seven days after sign-in) or you log out. Log out forgets it.
- School hours under More > Adding, for a student who skipped school at setup.
  It opens their School if they have one, and otherwise School filled in as
  Monday to Friday, 08:00 to 14:30.

### Changed
- After a plan, the status line says how many homework blocks were planned.
- The Main view and Day screen menus say what each view is for first:
  Calendar · Today's app, Agenda · Timeline, Dashboard · Bento, Focus · One
  thing, and so on.
- Deadline tags read Plenty of time, Tight and Cutting it close, not Room,
  Limited room and Very little room.

## [0.14.1] - 2026-09-21

### Changed
- Plan my homework and More stay in the top bar in every design, including My day.
  Designs no longer hide them behind a Tools button, and they no longer draw their
  own Plan my week or Go to my day buttons. Add homework stays on the design.
- Settings opens from a gear at the right of the bar. More holds Adding, Planning,
  Advanced (undo, copy, save, restore, reload) and Log out. Account, Availability
  and Check for updates live in Settings. Look, Main view and Day screen share one
  Appearance & layout page. The separate Layout dialog is gone.
- Labels that counted homework sessions now say how many minutes are planned and
  how many of those are done. One thing says how many minutes are left today.
- Running late puts a notice under the top bar: why it cannot run yet, or the
  locked start and whether anything moved. The status line still says the same
  words. "Is now locked" waits until the save has kept it; if that save fails,
  the notice says so instead.
- Spreading homework across days says how much time is ready to add and when it
  is due ("3 h ready to add before Sun 23:59."), not how many sessions.
- Alarm days sit in two rows, Monday to Thursday and Friday to Sunday.
- Settings applies each change as you make it. There is no OK or Cancel, only
  Close, and a line beside it says when a change is saved. Look and layout change
  the window at once; the rest saves a moment after your last change, and
  closing saves anything still waiting. Turning on focus splitting rounds the
  focus lengths to 15 minutes straight away instead of asking when you press OK.
  A Spotify link that is not a share link is not saved, and Settings says why.
  Account and Availability keep their own Save.

### Fixed
- The first-week sport name is an empty field with a placeholder, not the word
  Soccer sitting in it. Times replace their default when you type. A blank sport
  name is saved as Sport or club.
- Every Settings page fits its window at normal and large text. The Appearance &
  layout page had cut off its dropdown arrows and descriptions, Alerts had cut
  off its Test button, and at large text the list of pages cut its own names
  short. Group titles no longer sit on their frame line.
- A setup time is selected only on the click that enters it, so a second click
  puts the cursor inside "08:00" instead of selecting it all again.
- A notice under the top bar stays on one line when it fits and no longer covers
  the bottom of the Day, Week, Month and My day buttons at large text.

## [0.14.0] - 2026-09-20

### Added
- FlexWeek updates itself (2026-09-20). It checks for a newer release at most
  once a day, says what changed, and installs it when you press Update now.
  Nothing installs on its own. A download that does not match the checksum
  published beside it is discarded rather than run, a directory that cannot be
  written is reported rather than half-written, and a tarball is unpacked beside
  the bundle and swapped in, so a failure part way leaves the working app alone.
  Checking can be turned off and a version can be skipped; both settings live on
  the device. **0.13.0 has no updater, so the step to 0.14.0 is the last one you
  download by hand.**
- Day and Month follow the week layout (2026-09-20). Timeline, Mission, Bento,
  Retro and Clay rebuild those tabs in their own furniture. Today's app keeps
  the clock-order Day list and a Month of named chips instead of "2 due /
  3 sessions". My day is unchanged.
- A dark colourway for every design (2026-09-20). Bento gains Midnight and Clay
  gains Dusk, which were light-only. Every design now offers dark, every dark
  colourway passes the same AA check as the rest, and Match my look carries any
  dark pack or preset into any design.
- The week saves itself (2026-09-20), a second and a half after the last change,
  and retries a failed save on its own. It never writes over a week another
  window changed: that conflict is still yours to answer. Save stays under More
  and on Ctrl+S.
- First-week setup after recovery codes (2026-09-20): school hours, one sport,
  then the first homework. Each step can be skipped. Recovery codes sit in the
  same card as sign-in.

### Changed
- Today's app is one row (2026-09-20). Twenty-three buttons of identical weight
  and no title at all is what made it feel cluttered, so this is hierarchy
  rather than deletion: the week you are on is a heading, Previous and Next are
  arrows, Day/Week/Month/My day are one control, and Plan my homework is the one
  filled button. Adding is the calendar and the Add menu; Layout and Log out are
  under More.
- Settings is a left rail: Appearance, Focus, Alerts, This computer. The seven
  look knobs wait behind Fine-tune. Account actions wrap instead of slicing.

### Fixed
- Opening Day did nothing on a real week (2026-09-20). Two sentinels built with
  object() in different functions could never match, so an opaque value was
  stored as a block's start time and sorting those starts raised. The exception
  took down the redraw before it reached the line that switches view, and Qt
  swallowed it, so the button simply looked dead. **This is in 0.13.0.**
- The first-week card was see-through, and the week was drawn through its own
  text (2026-09-20).
- The packaged README no longer offers a web version that does not exist
  (2026-09-20).

### Security
- The Spotify link check refuses nine ways of putting open.spotify.com where a
  substring check would accept it, each with a test (2026-09-20).

## [0.13.0] - 2026-09-20

### Removed
- The web client (2026-09-19). `frontend/` is gone: 11,677 lines of JavaScript,
  CSS and HTML, and 6,982 lines of Node tests. FlexWeek was two clients over one
  backend, kept at parity by hand, and most of the app's half-built controls
  turned out to be the desktop side of a pair whose web side worked. The backend
  serves the API and nothing else, Node has left CI, and `--web-only` is now
  `--backend-only`. **There is no browser way in: FlexWeek is the desktop app.**
- Retired Qt WebEngine desktop shell (2026-09-19). The Chromium window, Linux
  renderer sandbox helper, and leftover probe tests are gone. The look-concepts
  mock-up opens in the system browser.

### Added
- Alarms that make a sound (2026-09-19). The desktop app stored six sound names,
  a volume and a "Play a sound" box, and had no audio in it at all: every alarm
  was a silent dialog. The five tones are synthesised as PCM and played through
  `QAudioSink`, repeating every 2.5 seconds until the alarm is answered. An alarm
  set to Spotify opens its linked track and falls back to a chime if that does
  not open. Audio is best-effort throughout: a machine with no sound card shows
  the alarm in silence rather than failing.
- The alarm editor reaches all of it (2026-09-19). Sound, days and a per-alarm
  Spotify link, an alarm on no days refused because it could never ring, a bad
  link caught where it is typed, and a **Test** button beside the volume.
- A Spotify link on any block (2026-09-19). Both editors have the field the web
  had, so the Spotify button is no longer limited to the default link.
- Focus splitting on the desktop (2026-09-19). "Split long homework into focus
  sessions" works: the solver is asked to reserve the breaks before it runs, and
  each placed block becomes chunks and breaks laid end to end on the day it
  chose. Off-grid timer lengths are caught in Settings with an offer to round.
- Start FlexWeek at login (2026-09-19) writes a real autostart entry, or a Run
  key on Windows. The box shows what this machine will do, not what the account
  remembers.
- Alerts that stay until handled (2026-09-19). The preference was mislabelled
  "Alert even in Do Not Disturb", which the app cannot promise; it now says what
  the web says and does it, in a strip inside the window.
- Category chips carry their category's colour, or the accent when "Colour chips
  with my accent" is on (2026-09-19).
- A plan review panel (2026-09-19). Solve says what moved and why, in the
  solver's own words, instead of dropping one explanation in the status line.

### Fixed
- Day and Month wear the design you picked (2026-09-20). The design was read off
  whichever widget was on screen, so it dressed the week and nothing else and
  the app looked like two programs. The choice now decides the colours wherever
  you are in the planner.
- Signing in is the sign-in screen (2026-09-20). Create account and Sign in sat
  side by side as equals; making an account is now a line of small print that
  switches the card over, and whichever mode is showing owns Return.
- A squeezed dialog no longer slices text in half (2026-09-20). Fields have a
  minimum height at every text size.
- The ringing alarm is 380px wide with buttons you can hit, not 209 (2026-09-19).
- The end-of-session chime answers to its own setting, and focus phase changes
  announce themselves (2026-09-19).
- "Open on: Day" opens on Day (2026-09-19). It was saved and never read.
- Ten preferences the desktop could not set are settable, so it is a peer of the
  account rather than a subset (2026-09-19).
- The week's actions are grouped instead of spilling across two rows
  (2026-09-19). Six buttons stay out; the rest are under More and Tools, built
  from one table so they cannot drift apart. Nothing was removed.
- Every dialog fits a 1366x768 laptop (2026-09-18).
- Three designs get a narrow arrangement at 1150px instead of a sideways scroll
  (2026-09-18).
- Long blocks repeat their name, the month reveals after layout, the dial's week
  strip stays on screen, and no surface speaks in raw timestamps (2026-09-18).
- Bento's tiles close their gap, Clay's cards elide, and Timeline's bars sit in
  a track (2026-09-18).
- The sign-in page has a card, and chrome buttons stop filling the window
  (2026-09-18).
- The window chrome follows whichever design is on screen (2026-09-18).
- The Linux and Windows packages carry what the alarms need (2026-09-20).
  QtMultimedia arrived with dependencies neither bundle check allowed; both
  lists now name them, and a missing one means a silent alarm rather than an app
  that will not start.
- The week grid opens on the current time, not empty dawn (2026-09-19).
- Retro Week.exe stays on the desk, and Saturday and Sunday scroll into view
  (2026-09-19).
- Mission control names skinny bars and elides radar titles (2026-09-19).
- Card tints stay visible against the page, so Terminal Bento load bars
  no longer vanish into black (2026-09-19).

### Security
- The Spotify link check is proven, not assumed (2026-09-20). Nine bypasses that
  put `open.spotify.com` where a substring check would accept it — in userinfo,
  a path segment, a query parameter, a subdomain, plain http, an explicit port,
  a `javascript:` scheme — each have a test showing they are refused.

## [0.12.0] - 2026-09-19

### Added
- Native desktop layouts (2026-09-18, device-only). A layout is a whole way of
  showing the week, where a look is only its colours. **Layout** in the top bar
  picks a main view to plan in (Today's app, Timeline, Mission control, Bento,
  Retro desktop, Clay deck) and a day screen to watch once the plan is made (One
  thing, Day dial). **My day**, or T, opens the day screen; Back to planning, B
  or Escape leaves it. Each design has its own colourways plus *Match my look*,
  and Fine-tune options behind one checkbox. Risk is shown in the solver's own
  words. A design of its own gets the window: the planning controls move into a
  **Tools** menu. Every layout fits 1366 by 768. See Amendment C of
  `docs/stage8-appearance-contract.md`. The web client has no layouts yet, and
  the choice does not sync to the account until the owner approves the fields.
- Native desktop (`python -m desktop.main`, 2026-09-17). Qt widgets talk to the
  same local Python API with no WebEngine and no JavaScript on the default
  path. Create account, recovery codes, sign-in, a dated week, fixed times,
  homework, Solve and Save work. Week, Day and Month share that week; dragging
  empty time adds a block of the armed type, dragging a one-day block moves or
  resizes it, and a repeating commitment refuses the drag so it is not silently
  retimed. Homework keeps the exact due minute, notes, links, a checklist and
  Finished. Undo and Redo walk the last saved change on the week on screen
  (Ctrl+Z). Copy, paste, duplicate and copy-day stay on an internal clipboard
  (Ctrl+C/V/D). Routines, unfinished homework, missed recovery, running late,
  spread and availability talk to the same Stage 3/4 API. Focus timers credit
  homework once when a work phase ends and forget the timer on sign-out.
  Settings round-trip packs, timers, reminders and alarms. Forgotten-password
  recovery, restore points, week/day files and account transfer use the existing
  account APIs. `--smoke-test` walks a native week without Chromium.
  `--database` points at a file for isolated checks.
- Look knobs and presets (2026-09-18, shared frontend and native Qt). Settings
  Look lists the five account packs and the device presets Terminal, Poster,
  Ink, High contrast, Paper and Pastel. Customize still has Surface, Corners,
  Depth, Font, Calendar blocks and Density. Terminal is true black, phosphor,
  amber, monospace; Poster is yellow, navy and dark red with hard shadows and
  large type; Ink is near-monochrome serif with light and dark maps; High
  contrast is black, white and yellow with outlined blocks and large text, and
  it turns on only from this menu. Paper is a warm cream planner page with
  serif type and a sepia accent; Pastel is pink and lavender with pill corners,
  raised panels and a deep orchid accent. Those two are the soft looks, rounded
  and with depth, where the other four are flat and sharp, and both stay light
  over a dark pack. Knobs you set by hand stay when you change Look. All of it
  stays on this computer until the contract amendment is approved.
- Pill corners keep calendar blocks readable (2026-09-17, shared frontend).
  Chips become capsules; a block's corners stop at 8px so a tall School block
  cannot round its own title away.

### Changed
- Packaged Windows and Linux downloads are the native Qt client (2026-09-19).
  Chromium is not compiled into the bundle. The retired WebEngine shell stays
  in source for leftover probe tests.
- Calendar blocks take their category colour through a stylesheet property
  instead of an inline border colour (2026-09-17, shared frontend), so a look
  can decide whether the colour lands on the edge, the outline or nowhere.
  Nothing changes on screen with the default look.
- Unsaved weeks stay as drafts when another week opens (2026-09-18, native).
  The weekday you were on stays selected. Reminders for today still fire if
  you are looking at another week or another page.
- Large text enlarges the More menu (2026-09-18, web and native). Overflow
  actions on the native window sit under More.

### Fixed
- Native week navigation, undo, focus credit and calendar shortcuts (2026-09-18).
  A failed week load no longer leaves the previous week's blocks under the new
  date. Undo after a conflict keeps live focus minutes. W, D, M, T, Delete and
  Ctrl+C/V/D/Z/Y reach the window from the week grid. T opens My day the way W
  opens the week. Day Previous and Next move one day. Recovery Continue is the
  only path off the recovery codes page.
- Tools keeps Copy, Paste and Duplicate when a layout owns the window (2026-09-18).
  Those three sat only in the planning bar, which a design of its own hides.

## [0.11.0] - 2026-09-17

### Added
- Theme packs, accent and account motion (2026-09-17, shared frontend and
  backend). Settings and the top bar offer System, Light frost, Dark frost,
  Nocturne and Slate. Customize (hidden on a phone) sets Sky, Gold, Sea or Sand
  and can paint category chips with that accent. Motion Off, Normal and Extra
  follow the account, with a copy left on this device for the sign-in screen.
  Normal fades the calendar in when you switch between Week, Day and Month;
  Extra adds a short rise and pops in the work a plan has just placed. A system
  that asks for reduced motion gets none of it whatever is chosen. Nothing
  frosted is animated, so the Windows flicker has no new way in.
- Accepting a late start draws the new block onto the calendar (2026-09-17,
  shared frontend), so you can see the time you just agreed to arrive instead
  of finding it already there. It draws once, at Normal as well as Extra.

### Changed
- A sidebar type chip is now the whole gesture (2026-09-17, shared frontend).
  Picking School, Homework or any other type opens Add with that type already
  chosen, instead of only arming the calendar. Cancelling leaves the type
  armed, so dragging on the calendar still places it by time.
- Solve, Spread and Running late say what they are doing (2026-09-16, shared
  frontend). Each button now reads "Planning…", "Working out sessions…" or
  "Replanning…" while its request is out, and goes back to its own words
  afterwards. A finished Solve still reads "Update my plan".
- Leaving Month keeps the month you were reading (2026-09-16, shared
  frontend). Pressing Week or Day from Month opens a date inside that month
  rather than the week you happened to come from. If that week cannot be
  loaded, the view stays on Month instead of moving to the wrong dates.

## [0.10.1] - 2026-09-16

0.10.1 landed on `main` as a hotfix and is included in the 0.11.0 installers.
There is no separate `v0.10.1` GitHub release.

### Fixed
- Running late no longer looks like it did nothing (2026-09-16, shared
  frontend). Every reason it refuses to open now appears as a toast as well as
  in the status line, the Preview button explains a week that changed while the
  dialog sat open instead of going quiet, and accepting says what happened,
  including "Nothing had to move." If the replan afterwards fails, the toast
  still confirms the late start was saved.
- Setup cannot blank a half-typed assignment name (2026-09-16, shared
  frontend). Opening the first-week setup while it is already open is now
  ignored, rather than resetting every field back to its default.

### Changed
- Larger date numbers in Month (2026-09-16, shared frontend), on both desktop
  and phone widths.
- A month with deadlines but nothing planned yet says so (2026-09-16, shared
  frontend): "Only one thing is due so far. The rest of the month fills in as
  you plan your work." A single assignment no longer reads as a broken month.
- The collapsed list of work that fit is now called "See the rest of your plan"
  instead of "Why the rest fit" (2026-09-16, shared frontend).
- Setup no longer suggests "Sports" as the name of your sport (2026-09-16,
  shared frontend). The example is now "Soccer, band, karate…".
- Week chrome regrouped (2026-09-16, shared frontend). Hide sidebar moved out
  from between the view switch and the date arrows, the sidebar's Add panel is
  separated from the task list by a rule, and the focus-timer hint is shorter.

## [0.10.0] - 2026-09-16

### Fixed
- Blank notes no longer make a project (2026-09-15, backend). Homework whose
  notes are only spaces or newlines stays an ordinary deadline in Month instead
  of being listed as a project.
- The Month saved-only warning is announced (2026-09-15, shared frontend).
  Screen readers hear it when it appears, and redrawing the month does not
  repeat it.
- Day counted finished work more than once (2026-09-15, backend). A session
  completed on one day no longer adds its minutes to every day it could have
  been done on, so a day's scheduled and focus totals match what actually
  happened. Open work still offers every day it could be done.
- Screen reader gaps in Account settings and transfer (2026-09-15, shared
  frontend). The note about how an account is shared and the recovery-code
  status are announced when they change. The account transfer preview is a
  named region that takes focus when it appears, instead of appearing in
  silence. Logging out or deleting an account moves focus to the log-in or
  create-account screen rather than dropping it on the page.
- Lower date boundary (2026-09-15, shared frontend and backend). The week that
  contains January 1 and 2, 2000 now uses its real Monday, December 27, 1999.
  Week and assignment routes accept only that one pre-2000 week start, so every
  supported calendar date can open in Day view without widening date limits.
- Password-gated account writes (2026-09-15, backend). Replacing recovery
  codes, deleting the account and exporting now verify the current password
  inside the same database transaction as the write, so a password changed
  from another session at the same moment can no longer authorize them.
  `GET /api/month` rejects non-ASCII digits in the month label, and a
  completed session counts only on the day it was completed, not on every
  candidate day.
- Account transfer size (2026-09-15, backend and shared frontend). Export
  refuses with 413 when the compact import apply envelope would exceed the
  256 KiB write cap, so a downloaded file can be posted back. Week count is no
  longer a separate 400-week transfer cap. `GET /api/storage-info` includes
  `transfer_limit_bytes`. The page measures that envelope, not the raw file
  size, so pretty-printed files still import when they fit.

### Added
- Planned study time in Month (2026-09-15, backend and shared frontend). Month
  shows work that is still planned as well as work that is finished. A session
  appears on a date when that date is certain: the day it was completed, or its
  only possible day. Each date says how much of its time is already behind you,
  and study sessions that could still land on several days are reported as one
  total under the calendar instead of being drawn on every one of them.
- Month view (2026-09-15, shared browser and desktop frontend). Students can
  scan a Monday-first calendar for due work, completed deadlines and scheduled
  time, then open a date in Day view. Project rows show study dates, checklist
  progress and the presence of notes or links without displaying private
  details. Overdue work stays separate. Phones use chronological full-width
  date rows, and Month leaves saved Day or Week preferences unchanged.
- Month calendar API (2026-09-15, backend). `GET /api/month?month=YYYY-MM`
  returns a complete-week grid of due dates, placed sessions and locked time,
  plus project and overdue lists, so a Month view can open Day view for a
  date without guessing week boundaries. Unplaced candidate days do not paint
  the month. Year view is still later work. Rules are in
  `docs/stage7-contract.md`.
- Account access and transfer UI (2026-09-15, frontend). New accounts must
  acknowledge their eight one-time recovery codes before first-week setup.
  Students can recover a forgotten password, replace codes, change passwords,
  delete an account, and see the signed-in username, storage mode and server
  origin. Full-account transfer uses a password-gated download and shows weeks,
  homework, routines, settings and named removals before replacing the
  destination. Transfer state and displayed codes are cleared on account
  changes; wrong current-password errors do not end a valid session.
- Account recovery, deletion and local-to-hosted transfer (2026-09-14, backend).
  Registering returns eight one-time recovery codes (hashes only in SQLite).
  `POST /api/auth/recover` sets a new password, drops other sessions and signs
  the student in. Signed-in students can change password, replace unused codes,
  or delete the account with the current password. `GET /api/storage-info` now
  includes username and public origin. `POST /api/account-export` and previewed
  `POST /api/account-import` copy weeks, assignments, preferences and routines
  onto another account after a Stage 3 restore point of the destination
  schedule. Automatic sync is still out of scope. Rules are in the approved
  `docs/stage6-contract.md` and the public API table in `spec.md`.
- Comfort settings UI (2026-09-14, frontend). Settings are grouped into
  Appearance, Focus, Notifications and Account. Students can choose a timer
  preset, preview and explicitly accept 15-minute calendar rounding, test an
  alert at the unsaved volume, enable a quiet focus-transition chime, and read
  the web, desktop, Spotify and duplicate-reminder limits. The preferred view,
  collapsed state and keyboard/pointer-resizable sidebar persist per account;
  phones restore a single-column layout even when the desktop sidebar was
  collapsed. Start-at-login and tray preferences are stored for the Qt shell
  follow-up.
- Comfort settings persistence (2026-09-14, backend). Preferences store alert
  volume, an optional end-of-block chime, tray notification and start-at-login
  flags, preferred week or day view, and sidebar collapsed state and width.
  `POST /api/timer-split-preview` snaps timer lengths to the 15-minute grid and
  returns the split plan without writing. `GET /api/timer-presets` and
  `GET /api/reminder-limits` return the Short/Standard/Long presets and the
  web-versus-desktop reminder copy. Auto-split still requires lengths already
  on the grid. Rules are in `docs/stage5-contract.md`.
- Running late, project spread, protected time and project details
  (2026-09-14, frontend). Running late offers 15, 30 or 60 minutes, previews
  moves and unplaced homework, then stores one locked "Running late" interval
  so reload and Undo see a real change. Spread writes extra sessions in one
  save. Assignments keep notes, links and a checklist. Settings hold protected
  downtime, commute and meal windows, preferred study hours and an optional
  day cutoff. Priority and energy labels describe the stored values without
  changing them, and crowded weeks keep a visible cluster of concrete choices.
- Running late, project spread, assignment notes and protected hours
  (2026-09-14, backend). `POST /api/solve` accepts `running_late` (15, 30 or 60
  minutes from a grid cutoff) as a preview that keeps locked blocks and sleep
  put and leaves overflow in `unplaced`. `POST /api/assignments/{id}/spread`
  previews extra sessions of a chosen length on one assignment before the due
  date. Assignments store notes, http(s) links and a small checklist.
  Preferences store protected downtime, commute and meal windows, preferred
  study hours and an optional day cutoff; solve loads them so the frontend
  does not re-send occupancy. Crowded weeks get one extra explanation with
  concrete choices instead of claiming the week was solved. Rules are in
  `docs/stage4-contract.md`.
- Schedule reuse and recovery (2026-09-14, frontend). Copy, paste, duplicate
  and copy-day use visible controls or Ctrl/Cmd shortcuts and preview fixed-time
  collisions before one atomic save; a retried save reuses its operation id so
  it cannot write twice. Weekly routines capture fixed commitments, apply to the
  chosen weekdays of a destination week and allow one-week holiday or time
  exceptions, with a restore point taken first. Later weeks review unfinished
  homework without changing its assignment id, deadline or progress. Settings
  creates, previews and restores account restore points and says whether they
  are stored on this device or on the FlexWeek server.
- Routines, restore points and storage location (2026-09-14, backend). An
  account can save named weekly templates of fixed commitments, snapshot every
  week and assignment, preview a restore against current data, and restore in
  one transaction that first keeps a recovery point of the schedule being
  replaced. `POST /api/changes` accepts an optional operation id so a retried
  Apply routine or Clear week cannot double-write, and an optional snapshot
  label so those writes take a restore point first. `GET /api/storage-info`
  reports whether this process is local or hosted. Rules are in
  `docs/stage3-contract.md`.
- Day agenda and quick Add homework (2026-09-14, frontend). A Day view sits
  beside Week: Due soon (due today, tomorrow or overdue), Homework today, Fixed
  time and one Next action, with no headings for empty lists and Edit, Finished
  and Start focus in each row. At 800px and narrower Day comes first; wider
  windows start on Week. Add homework asks only for title, due date and time,
  and estimated time, with Choose a time myself for the full editor. The Day
  view shows the day's scheduled, focus and free time from `GET /api/day`. Solve
  is now Plan my homework, or Update my plan once the week has a plan. Results
  list unplaced work first and fold what fits into one line, deadlines at risk
  read "due Tuesday" or "9 days left", and Export and Import moved into
  Settings.
- Day agenda API (2026-09-13, backend). `GET /api/day?date=` returns due-soon
  homework, that day's sessions and fixed blocks, one next action, and
  scheduled / focus / available minutes. Rules are in `docs/stage2-contract.md`.
- Assignments (2026-09-13, backend). Homework is account-owned, with an exact
  local due time, a total estimate, focus progress and its own revision. A
  week holds work sessions that point at an assignment. GET/PUT/DELETE
  `/api/assignments` and POST `/api/changes` land with the week save rules in
  `docs/stage1-contract.md`. Old weekday `latest` values migrate on start and
  are still accepted on saves.
- Homework due dates (2026-09-13, frontend). Adding homework asks for a due
  date and time instead of a weekday, and the date may be in a later week.
  Each homework is saved as an assignment together with its session in the
  week, and the card shows the full due date. Focus sessions add their minutes
  to the homework and never mark it done; marking the session done finishes
  the homework. Solve sends the week on screen so due dates become bounds.
- Continuing (2026-09-13, frontend). The sidebar lists homework due this week
  or later that still needs time no session covers, with its due date. Plan
  the rest here adds a session for that time on the days up to the due date,
  and a week that already holds 100 blocks refuses with a plain message.
  Weeks before this one and homework already past due list nothing.
- Focus session choices (2026-09-13, frontend). When a homework focus session
  ends, the student picks Finished (the homework is done and the session keeps
  its slot, saved together), Need more time (adds 15-minute steps to its total
  and starts the break) or Take a break. The timer keeps running across weeks
  and survives a reload of the same account through sessionStorage, which
  holds only ids and times; a session that ran out while the page was closed
  is counted and asks the same question. Starting another timer asks first,
  logging out or signing in as another account clears it, and Quick focus
  times work that is not on the calendar without crediting anything.
- Undo and redo (2026-09-13, frontend). The last 50 changes to weeks and
  homework can be undone and redone with the Undo and Redo buttons beside the
  status line, Ctrl/Cmd+Z, and Ctrl/Cmd+Shift+Z or Ctrl+Y, but not while
  typing in a field. Undo saves through the normal revision checks, never
  takes away focus minutes, and stops at a 409 with the usual reload actions;
  a step for a week another device changed since is skipped. Repeating blocks
  say "Remove Tuesday only" or "Delete all days", deleting homework asks
  whether to remove this session or the whole homework, and Clear week moved
  into a More menu. History is cleared on sign-out and account change.
- Export format 2 (2026-09-13, frontend). Week and day exports, and the
  unsaved-week download, carry the homework their sessions point at. Import
  reads formats 1 and 2. Homework is reused only when its id, title and due all
  match; otherwise it gets the backend migration's id for the destination week,
  so importing a file into the same week twice adds nothing and into another
  week adds separate homework. A format 1 file's weekday deadlines become
  homework when saved, and the week reloads to show it.
- Hybrid frost look (2026-09-10) in light and dark. The page sits on a soft
  gradient; the header, week bar, sidebar, sign-in card and dialogs are frosted
  glass with hairline borders; task cards and forms are more solid; the week
  grid and its blocks stay nearly opaque so they remain easy to scan. Buttons
  and focus rings use a soft blue that is kept apart from the category colors.
- Figtree, a friendly geometric typeface, ships with the app (SIL Open Font
  License, `frontend/fonts/`), so the desktop app needs no internet for fonts.
- Small duotone icons on Settings, Log out, Solve, week navigation, export and
  import, and the sidebar headings.
- First-open downloads (2026-09-10). GitHub Releases and the README lead with
  Download for Windows and Download for Linux. Each archive includes a README
  that names glibc 2.38, a normal desktop with OpenGL or EGL, and SmartScreen
  on Windows. Checksums sit next to the downloads. Chromebooks are pointed at
  the web version when it exists.
- Linux archive extras: README, icon, `.desktop` file, menu-entry script, and
  vendored libxcb-cursor. Unused Qt translations are dropped.
- First-week setup (2026-09-10). A new account is asked for school days and
  hours, one sport or practice, and the first homework, then Solve runs. Every
  step can be skipped. An empty week shows a Set up my week banner.
- Add dialog (2026-09-10). Dragging or clicking empty calendar space opens a
  dialog on that time range instead of adding a block at once. The sidebar now
  holds type chips (School, Homework, Study, Sports and more) with a hint for
  the chosen type, plus Add without dragging.
- Desktop: launching FlexWeek again while it runs brings the open window
  forward instead of starting a second copy (2026-09-10).
- Focus timers. Start a pomodoro on a task the solver has placed, then pause,
  skip or reset it. Sessions and minutes are kept on the task and survive a save.
- Alarms you set yourself, separate from your schedule. They live in
  preferences and pop up until you dismiss or snooze them.
- Spotify share links on blocks and alarms, and a Now / Next line showing what
  is running and what comes after it.
- Linux desktop release archive rebuilt from `f12ea5c`, with the extracted
  executable verified against its bundled health endpoint and web UI
  (2026-09-09).
- Repeatable full-source verification command, web CI workflow, a feature
  coverage guide, generated solver invariants and real calendar/completion
  WebEngine regression checks (2026-09-08).
- Multi-day locked blocks open with Edit this day vs Entire series: occurrence
  edits can remove one weekday or split a changed day into its own block; series
  edits still change every weekday together. Context menu mirrors those choices.
- Start reminders: preferences for enable, lead minutes and sound. While the tab
  is open, FlexWeek polls due starts (Daily Scheduler start-alert math), shows an
  in-app toast, and uses the Notification API when permitted. Desktop system-tray
  alerts are deferred (no new tray dependency in this slice).
- Category chips in the editor and a sidebar legend (School, Study, Homework,
  Sports, Activity, Meals, Sleep, Free) with stronger grid colors.
- Per-block completed flag with form checkbox and context toggle; survives
  save/reload.
- Export current week as JSON (Shift-click for plain text) and import a
  FlexWeek JSON week/day file into the matching week without touching other
  weeks. Context menu can export one day as JSON.
- Week grid drag interactions: empty drag creates a locked block on the 15-minute
  grid, click-empty creates a 60-minute block clipped to the next block, drag body
  moves, edge resize, click selects, double-click opens the editor, and a context
  menu offers Edit/Delete. Changes use the existing dirty/save path.
- Optional activity category with a thin color palette (School, Study, Homework,
  Sports, Activity, Meals, Free); older weeks without a category still load.

### Changed
- The README shows the app (2026-09-11): a solved week in light at the top, and
  the first-week setup and the dark theme under Screenshots. The images in
  `docs/images/` are captured from the real app with a demo week.
- Windows downloads are installers, 0.9.2 (2026-09-11). The zip is gone.
  `FlexWeek-Windows-x64-Setup.exe` (Inno Setup) installs for the current
  account without an administrator, with a Start menu shortcut, an optional
  desktop shortcut and an uninstaller. `FlexWeek-Windows-x64.msi` (WiX)
  installs for every account in Program Files, for schools and IT. The release
  workflow installs each one, opens the app through its Start menu shortcut
  with the setup-Solve smoke test, and uninstalls it before attaching the files.
  Pull requests that touch packaging run the same build and tests.
- Theme now defaults to System (2026-09-10): FlexWeek follows the device's
  light or dark setting and switches when that setting changes. Choosing Light
  or Dark in the header or Settings keeps that theme. New accounts and
  signed-out screens start on System. The menus say System, Light and Dark;
  saved values `slate` and `nocturne` are unchanged, so existing accounts keep
  their choice, and older databases upgrade automatically on start.
- Selection outlines, the Now / Next line, Focus timer controls, slack badges
  and the reminder toast use theme colors instead of fixed yellow, lime and
  amber (2026-09-10).
- When the system asks for reduced transparency or more contrast, or blur is
  unavailable, frosted panels turn solid instead (2026-09-10).
- Create account and Log in are separate screens (2026-09-10). Create account
  is shown first; logging out opens Log in. The app says Log in and Log out.
- Locked and flexible are labeled Fixed time and Flexible, each with a one-line
  explanation (2026-09-10). Repeat days, priority, energy, course, Spotify and
  Completed are under More options. A flexible task states which days Solve
  may use and when it is due.
- School starts at 08:00–14:30 Monday to Friday and homework at 1 hour when
  added without dragging. Time needed is chosen from a list instead of typed
  in minutes (2026-09-10).
- For the current week, a new flexible task may use today onward, not days
  that are already over (2026-09-10).
- After Solve, badges read Tight fit or At risk, and tasks with room to spare
  get none. Results open with a sentence such as "Placed 2 of 3 tasks." The
  Focus timer section appears only once a task has a time. Now / Next is one
  line in the week bar (2026-09-10).

### Fixed
- Windows, 0.9.2 (2026-09-11): the `FlexWeek.lnk` shortcut in the 0.9.0 and
  0.9.1 zip pointed at `C:\dist\zip-stage\FlexWeek\app\FlexWeek.exe`, a folder
  on the build machine, because the workflow created it with a relative path.
  The installers replace it with shortcuts made on the user's PC.
- Desktop, 0.9.1 (2026-09-11): after first-week setup, "Add to my week and
  Solve" could leave a blank white window with no message and no way back.
  That is what Qt shows when the page's renderer process stops, and the window
  did not handle it. FlexWeek now reopens the page with solid panels instead of
  frosted glass, signs back in and runs Solve again, so the placed homework and
  What Solve did return with a status line saying so. If the page stops again
  within a minute, a native panel offers Reload instead of reloading in a loop.
  The exact trigger on the testers' machines was not reproduced here.
- Release checks, 0.9.1 (2026-09-11): `FlexWeek --smoke-test` now walks a
  throwaway account through setup to its first Solve and fails when the window
  grab is blank, on the Linux tarball, the Linux onedir and the Windows build.
  It used to stop at the Create account screen.
- The AppImage checksum named the build machine's path
  (`/home/runner/work/...`), so `sha256sum -c` failed next to the download. It
  now names only the file, like the tarball's, and the release workflow checks
  both (2026-09-11).
- Download notes (2026-09-11): the README and release text say what to do when
  the AppImage will not start for lack of FUSE (`--appimage-extract`, then
  `squashfs-root/AppRun`, or use the tarball). The Windows README, README and
  release text say to double-click the FlexWeek shortcut, not files inside
  `app/`; the old text still said to open FlexWeek.exe.
- The editor no longer saves a task with no days, or a task due before every
  day it may use. It keeps the dialog open and names the problem (2026-09-10).
- Desktop: the tray icon was missing from the packaged app, so closing the
  window left FlexWeek running with no window and no way back. The icon now
  loads, the first close explains that FlexWeek is still in the tray, and
  closing quits when no tray icon is visible (2026-09-10).
- The Keep alerts visible until handled setting now keeps desktop tray alerts
  until you click them. Unchecked alerts still disappear after ten seconds.
- Skip, pause, or a second complete during a focus-session save no longer
  double-counts that cycle.
- Import and week save refuse a pomodoro parent together with the chunks split
  from it, so the same hours cannot hold both the original task and its pieces.
- Cancelled calendar gestures no longer save, and secondary pointers cannot
  finish another pointer's gesture (2026-09-08).
- Signing out clears private reminder alerts. Delayed preference responses and
  file reads cannot change the next account. Today's loaded reminders continue
  while browsing a different week (2026-09-08).
- Signing out also closes live browser notifications, solved flexible tasks can
  trigger reminders, and suspended drafts remain isolated by account (2026-09-09).
- Legacy and day imports validate starts and scheduling bounds before changing
  the week, including the resulting merged size and occurrence-ID collisions.
  Valid unusual IDs survive import, and downloaded drafts use the importable
  export format (2026-09-08).
- Saving an unchanged occurrence keeps its recurring series intact (2026-09-08).
- Completing through the menu or editor retains the task's solved placement
  as spent time without losing its candidate days. Day and text exports follow
  the visible solved placement, and ambiguous day imports cannot duplicate a
  multi-day flexible assignment (2026-09-09).
- Exam preparation wins contested capacity even when a lower-priority reading
  task has fewer possible placements. The solver first looks for a complete
  schedule before exploring optional omissions, avoiding a reproduced timeout
  on a feasible energy-sensitive week (2026-09-09).
- A task you finished but left listed on several possible days no longer blocks
  that hour on every one of them. It was one piece of work done once, and it
  could push three real tasks off the week. A finished task that was actually
  placed on a day still holds that time, because you really did use it.
- When finished work is what fills a slot, FlexWeek says so instead of telling
  you the time is taken by school, sports or sleep.
- A task you have ticked off no longer competes for a slot. Finished work used
  to be scheduled again, so a completed essay could take the last free hour and
  FlexWeek would tell you your real homework did not fit because a
  higher-priority task took the slot. A finished task that already had a time
  keeps it; one that never had a time is simply left alone.
- A damaged or unrecognised export file is refused with a reason, and the week
  on screen is left exactly as it was. Previously the file was written into your
  week and drawn on the grid before the save failed, so a bad file could wipe
  what was there. Files from a newer version of FlexWeek are refused too.
- Dragging a single day of a repeating block no longer silently retimes every
  other day of it. The drag is refused and FlexWeek points you at Edit
  occurrence or Edit series, which is how every other change to a repeating
  block already works. One-off blocks still drag and resize normally.
- Importing a week now stops without changing the open week when the target
  week cannot be loaded. Day-file imports preserve the other occurrences of a
  repeating block, including when the same file is imported again.
- Desktop new-window links no longer leave hidden browser pages running; only
  HTTP(S) external links are sent to the system browser (2026-09-07).
- Desktop users can save an unsaved draft through a native file dialog.

### Added
- Scheduling explanations now use student-facing messages, can highlight the
  affected task, and show ok/tight/danger deadline slack on placed tasks.
- A solved week can recover from one missed weekday occurrence of a locked
  block. FlexWeek keeps the missed occurrence in the saved week, re-solves the
  remaining tasks, lists time and day changes, and lets the user restore it.
- Dated weeks. Your schedule is now kept per calendar week instead of as one
  rolling week, with Previous, Next and Today controls, the date shown on each
  day header, and a picker listing the weeks you have saved. Each week keeps
  its own unsaved edits, so moving between weeks never loses work and never
  copies one week's blocks into another.
- `GET /api/weeks` lists the weeks an account has saved, so a week you did not
  know about is still reachable.
- Windows standalone build script and isolated real-WebEngine account, link and
  offline-draft tests (2026-09-07); Windows execution remains unverified.
- Linux desktop app: a PySide6 web-engine window with the FlexWeek backend
  bundled in, so it runs with no separate server and no Python installed. It
  starts its own backend on a loopback port and keeps its database in your user
  data directory. A persistent profile means a sign-in survives restarting the
  app; there is a retry screen if the backend cannot be reached, and external
  links open in the system browser. Build with `desktop/build_linux.sh`.
  Point it at a hosted deployment with `FLEXWEEK_DESKTOP_ORIGIN`.
- Desktop packaging recommendation: PySide6 web-engine shell around the hosted
  app (`DESKTOP.md`).
- 2026-09-07: Username/password accounts, expiring sessions, account-owned SQLite
  weeks and saved Nocturne/Slate themes adapted from Daily Scheduler.
- Save retry, revision-conflict handling, unsaved draft download and explicit
  import of legacy browser weeks; same-account draft restoration after expiry.
- Basic request protection, authentication throttling and bounded input.
- Account/API and frontend state tests.
- Add / edit / delete forms for locked blocks and flexible tasks.
- Last week saved in the browser; a corrupt save resets to a demo.
- Constraint solver: backtracking with MRV and forward checking, 150 ms cap.
- Solve button and a debug panel (`solve_ms`, placed count, unplaced titles).
- Placed flexible tasks painted on the week grid.
- App logo and favicon, cropped from `FlexWeek.png` (lime phone + dumbbell).
- Partner-style demo weeks: Alex and Jordan each have 4 locked blocks and 8
  flexible tasks.
- 15-minute tick marks on the week grid, duration labels on locked blocks, and
  due/course pills on flexible tasks.

### Changed
- Existing accounts are migrated on first start: the one saved week becomes the
  week containing that day, keeping its blocks and its revision.
- An unsaved-draft download is now named for its week and carries the week in
  its JSON, so drafts from two weeks are no longer indistinguishable files.
- "New week" and the legacy-import confirmation now name the week on screen
  instead of saying "your current week".
- Linux builds preserve previous artifacts and use separate staging directories.
- 2026-09-06: Revise the post-Phase-3 roadmap for accounts, app/web delivery,
  Daily Scheduler interactions and themes, with design and audits deferred.
- Week grid colors follow the logo (paper gray, lime, dark teal) instead of a
  generic dark dashboard.
- Slot starts are the half-open range `[06:00, 23:00)`; `23:00` is not a legal
  start.

### Removed
- `grok-desktop-prompt.md` after the desktop packaging recommendation landed.
- Product demo picker/endpoints and anonymous localStorage saving. Seed schedules
  remain test fixtures.
- `backend/tests/test_models.py`, which still imported the pre-Pydantic
  dataclass API and broke collection.

## [0.1.0] — 2026-09-06

### Added
- Pydantic `TimeBlock`, `Move`, `SolveTrace` in `backend/models.py`.
- 15-minute slot helpers in `backend/slots.py`.
- FastAPI app serving `frontend/` plus `GET /api/demos/{name}` and a stub
  `POST /api/solve`.
- Week grid UI with a demo switcher.
- `PHASES.md` contest calendar.
