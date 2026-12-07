# FlexWeek

## Problem
Students plan by guilt, not by constraints: a to-do list has no idea that school
runs 08:00–14:30, practice takes the evening, and a three-hour paper is due
tomorrow. FlexWeek takes a student's fixed week (school, sport, commute, sleep)
plus their assignments, places the assignments in the gaps with a constraint
solver, and explains in plain English every time something could not be placed
or had to move. Built as a Congressional App Challenge 2026 entry. Working title
was *Reslot*; the public name is **FlexWeek**. The original Sep 6 contest brief
is in git history (`docs/cac-build-plan.md`). Living schedule and remaining work live
in `roadmap.md`.

## Intended Users
High-school students using individual accounts through the FlexWeek desktop app
for Windows and Linux. New accounts start with an empty week; no anonymous demo
mode or sample-data fallback. Secondary audience: CAC judges, who create an
account and can inspect the GitHub repository.

Scope revision approved 2026-09-06: accounts, shared persistence, and light and
dark themes first. Desktop delivery, calendar interaction, cascade,
slack, focus timers and alarms later shipped under that approval. Visual
redesign and audits remain deferred. The previous Oct 3 feature freeze is
superseded by the expanded roadmap.

## Required Behavior
Contract for the finished app:

- A week is a set of `TimeBlock`s: `locked` blocks have a fixed `start`;
  `flexible` blocks are work sessions with a `duration_min` that the solver
  places.
- Homework is an account-owned assignment that outlives any one week: `title`,
  an exact `due` (naive local `YYYY-MM-DDTHH:MM`, any minute), `estimate_min`,
  progress (`focus_minutes`, `focus_sessions`) and completion (`completed`,
  `completed_at`), with its own revision. A work session points at its
  assignment with `assignment_id` and takes its title, deadline, priority,
  energy, course, category and Spotify link from it. One assignment can have
  sessions in several weeks. Details live in `docs/stage1-contract.md`.
- The solver stays day-index pure. Before solving, the backend turns an
  assignment's `due` into the week's bound: a due time inside the week bounds
  that day, a due date after the week adds no bound, and a due date before the
  week leaves the session unplaced with `DEADLINE_PASSED`.
- Focus minutes never complete anything. Finishing an assignment, or adding time
  to it, is the student's explicit choice when a session ends.
- Old weekday deadlines (`latest`, `"Thursday 21:00"` or `"21:00"`) migrate once
  into assignments on start and are still accepted on saves. A save that uses
  them never changes an existing assignment.
- Optional block fields the API and storage keep: `assignment_id`, `category`,
  `completed`, `completed_day`, `missed_days`, `removed_days`, `spotify_url`, `focus_sessions`,
  `focus_minutes`, and pomodoro split fields (`pomodoro_parent_id`,
  `pomodoro_role`, `pomodoro_index`). `completed_day` is only valid on a
  completed flexible block that has a `start` on one of its candidate days.
  `missed_days` is only valid on a locked block, and every missed day must be one
  of that block's `days`. `removed_days` holds the days School or an activity was
  deleted from this week ("This day only" or "This week only"): only on a timed standing block, each one of its `days`
  and none of its `missed_days`. Removed days are not shown or counted as busy,
  and the standing week does not bring them back; missed days still show as missed.
- A week has unique block ids. A pomodoro parent cannot be stored in the same
  week as the chunks split from it.
- The solver places every flexible block on the 15-minute grid (Mon–Sun,
  00:00–24:00), inside the account's work windows, without overlapping any
  locked block or any other placed block. A block at any minute takes every
  quarter hour it touches: one from 17:37 to 18:22 leaves no homework between
  17:30 and 18:30.
- Search order respects priority (1 = test, 2 = quiz, 3 = homework,
  4 = reading); a higher-priority block wins a contested slot.
- Energy windows (`high` / `medium` / `low`) are a soft preference on value
  order, never a hard constraint.
- Every unplaced block and every move carries a machine reason code, rendered as
  a plain-English sentence: `LOCKED_OVERLAP`, `DEADLINE_MISS`, `DEADLINE_PASSED`,
  `NO_SLOT_LEFT`, `PRIORITY_PREEMPT`, `ENERGY_MISMATCH` (soft), `SLEEP_GUARD`,
  `WORK_WINDOW_MISS`, `NO_STUDY_TIME_TODAY`, `RESHUFFLE_AFTER_MISS`.
  `DEADLINE_PASSED`: not even 15 minutes can start before the due time on an
  otherwise empty day, so the due time has already gone (a due date before the
  week included). `NO_STUDY_TIME_TODAY`: due today, and today's remaining work
  windows have no 15-minute slot left, though the session would fit in the open
  day. `DEADLINE_MISS`: the deadline has not gone, but the time before it is too
  short (T5).
- Work windows bound where the planner places homework. Until the student sets
  any, the whole day is open, and the planner ranks the night (23:00–06:00)
  last, so it is used only when the rest of the day is full. Placing a block by
  hand at any hour is always allowed.
- Solving is capped at 150 ms. On timeout the app returns the best partial
  placement plus reasons for what is unplaced. It never hangs and never
  returns nothing.
- Cascade: marking a locked occurrence as missed re-solves remaining flexible
  blocks and lists the resulting diffs as moves. Sleep stays intact. Details
  live in `docs/scheduling-recovery.md`.
- Plans are stored: an accepted plan saves each session's start and day on the
  week. After any edit, only homework whose time no longer works (a fixed
  commitment over it, a deadline moved earlier, or outside planning hours)
  loses its time. The app names it, says why and offers "Find a new time" for
  just that work. Every other session keeps its time.
- Deadline slack is shown as ok / tight / danger.
- Edge cases: an unsolvable week returns `complete: false` with reasons rather
  than an error; a homework estimate that is not a positive multiple of 15 is
  rejected in both the app's editor and the API, while a block's start and
  length may be any minute. Files exported by earlier builds, including
  the retired browser client, import into a signed-in account; invalid data
  stays untouched and never loads a demo.
- Copy, paste, duplicate and copy-day use an in-memory clipboard that clears on
  sign-out, session expiry and account deletion. Fixed-time conflicts are previewed and must be resolved;
  pasted homework keeps the same assignment identity, stays flexible and never
  exceeds its remaining unplanned minutes.
- Account-owned weekly routines contain fixed commitments only. Applying one
  to a Monday-keyed destination week previews every occurrence and lets the
  student omit or adjust one-week exceptions without changing the routine.
- School, Setup's activities and the student's weekly fixed times make the
  account's standing week: one row per block, keyed by its id (Setup's ids, or
  `weekly-<id>` for a fixed time made to repeat with "Repeats every week") and
  the week it stands from, so every week shows them. A weekly fixed time may end
  on an Until date, its last day inclusive. Weeks are cut at that date when they
  are read; nothing is stored cut. An account holds at most 200 standing blocks
  at once. The store refuses one more with "FlexWeek keeps at most 200 weekly
  blocks (School, activities and weekly fixed times) in one account. Stop one
  before adding another." A new weekly fixed time that later saved weeks already
  hold by hand is added beside them, and FlexWeek names those weeks. It shows
  twice there; nothing is removed. Setup's re-run leaves weekly fixed times as
  they are. A saved week holds its own copy, and what that week changed itself
  (a skipped, deleted or moved day, a one-week name or time) is that week's own.
  A change to them is sent as what it changes, from a date (`repeats` in
  `/api/changes`), never as a copy of a week. Deleting School or an
  activity asks once, naming the days: "This day only" (when opened from one
  day), "This week only" or "This week and later"; this week is the week on
  screen, and from a week that does not start on Monday a change from this week
  on stands from the next Monday while the days of the week on screen before it
  take it as that week's own; earlier weeks keep it, and
  this week and later reaches the saved later weeks in the same save, except
  what a later week changed itself, which stays and is named in a notice
  ("The week of 16 Nov keeps its own change: no School on Wednesday."). Before
  that save, when a later week has its own change, FlexWeek asks. All weeks
  replaces those edits. Except edited, the default, leaves them (what the notice
  names). From today on leaves the shown week that holds today, and every earlier
  week, as they are, edited or not, including days of that week that sit in
  the next stored Monday. The change starts the day after that week and from
  then on replaces every week's own edit. Cancel saves nothing, and on Setup's
  week page it stays there with the times, the day cutoff and the week start
  still as they were typed. With no such later week it asks nothing. An
  ended activity stays ended when it is changed from an earlier week. Deleting
  School or an activity this week and later, and saving a weekly fixed time
  from this week on, makes a restore point just before the save. The notice's
  Undo puts that point back and says that anything changed after it goes too
  ("Undo also takes back anything changed after it."). Restore points and
  account exports carry the standing rows.
- The Add and Edit fixed time sheet has "Repeats every week", except on Setup's
  own blocks and on a sheet opened for one day. With it on, Until offers a date
  or "No end". Turning it on for an existing fixed time makes that block the
  repeat from this week on. Turning it off ends the repeat after this week and
  keeps this week's as a one-off. Saving another change to a weekly fixed time
  asks "This week only" or "This week and every week after", except when only
  the switch or Until changed (this week and later) or the sheet was opened for
  one day (this week only). A change from this week on is built from the repeat,
  never from a week's copy. Copy last week's fixed times leaves weekly fixed
  times out, as it does Setup's.
- A later week reviews unfinished homework using the original assignment ID,
  exact deadline and progress. Repeated planning and request retries cannot
  duplicate or over-plan it. Homework left unfinished in an earlier week, and
  homework past its deadline, shows under More > Unfinished with its reason,
  "Overdue" or "Left from last week". Above the week a line says "N overdue · N
  left from last week" with Plan into this week and Mark as finished; Plan opens
  "Before planning" with the same two choices and Not now. Mark as finished says
  "Marked <title> finished." and offers Undo.
- Account-owned restore points snapshot weeks and assignments. Clear week,
  routine application, restore and every assistant (MCP) change preserve the
  replaced schedule first; a stale restore preview returns 409 and no failure stores partial state. The UI
  labels backups as data on this computer.
- New accounts receive eight one-time recovery codes, shown once. A forgotten
  password is recovered with a username, an unused code and a new password, not
  email. Signed-in students can replace leftover codes, change the password or
  delete the account; those writes need the current password. Delete removes
  every row for that user. The username may be registered again.
- `GET /api/storage-info` (a window request, answered in the app's process) reports `mode` "local", a
  student-facing `label`, the signed-in `username` and `transfer_limit_bytes` (262144). It never returns a
  filesystem path.
- Moving an account to another computer is a password-gated format-3 export and a previewed
  import of weeks, assignments, preferences and routines. Import takes a Stage 3
  restore point of the destination weeks and assignments first. Sync between
  this computer and a paired phone is described under Device sync; moving an
  account is still a one-time import and export. Export returns 413 when the
  compact import apply envelope would exceed the 256 KiB write cap.
- Device sync (1.0.0):
  - A phone pairs with the desktop once. The phone app is package
    `com.flexweek.app`. A removed phone is refused from then on.
  - Pairing: Settings > This computer > Devices > Pair a phone shows an 8-digit
    code in two groups of four. It lasts 5 minutes, three wrong tries end it,
    and a code works once. The phone types it; the 1.0.0 phone app has no
    camera scanner.
  - Transport: the two devices talk over iroh. The desktop tries the same
    Wi-Fi first and otherwise uses the public relay run by n0. The Devices card
    says so: "When your computer is not on the same Wi-Fi, FlexWeek uses a
    public relay run by n0. It sees that two devices are talking, not what they
    send."
  - The sync service starts only once a phone is paired, or when Pair a phone
    is pressed. With no phone paired, FlexWeek opens no network endpoint and
    contacts no relay. The desktop must be open for any sync.
  - What syncs: homework, fixed times and blocks for each week, the standing
    week, routines, reminders, alarms, timer settings and availability, the
    account's username and password hash, and used recovery codes. Each change
    carries a timestamp and the newest one wins, per record.
  - What stays on each device: the look, the theme, the text size, the 12- or
    24-hour clock, the first day of the week, the default Spotify link and the
    look file.
  - Clock guard: a change stamped more than 24 hours ahead of this computer's
    clock is set aside and reported as "your phone's clock looks wrong".
  - Known limitation: running Plan on two devices before they have synced can
    give the same homework two placements.
  - Verified on 2026-10-13 with a real Android phone: pairing and two-way sync
    over the relay on mobile data. Same-Wi-Fi sync between two real devices is
    not separately verified.
- The week starts on the day chosen on this computer (any of the seven, Monday
  unless changed; kept in `week-start.json`, not on the account). Week, Month,
  the small months and the date pickers start on it, and Week shows the seven
  days from it, each named from its date; with Show weekends off, Material's
  Week hides Saturday and Sunday wherever they fall. Plan my homework, Replan
  all and Find a time plan that week, homework added without a date is due at
  the end of its last day, and the assistant helper's week and month follow the
  computer's start day as it is now (read live on each call; `--week-starts-on`
  overrides it). The phone keeps Monday to Sunday.
- Day and Week show the whole day, 00:00 to 24:00. Hours scroll, and the
  student can zoom: Ctrl and the wheel, Ctrl with =, - and 0, or two buttons
  beside the hours. Each surface's level is remembered per device in the look
  file. Material's shared hours pane moves a block with the pointer in the
  student's step, 5 minutes or 15 (the `drag_step_min` preference, 15 unless
  chosen otherwise in setup or Settings > Planning), with its times beside it
  while held; a typed time keeps any minute; an end drags to resize;
  empty time opens Add for that range; overlaps are allowed and each is named:
  the later block lies over the earlier with an offset, each at its own time,
  and the covered item's name shows above, below or beside the one on top. A
  block moved by hand is pinned; a refusal leaves the block where it was and
  says why before it is let go.
- Day view lists one date: homework due soon, that day's work sessions and fixed
  commitments, one next action, and a workload summary that separates scheduled
  time (work that has a time), recorded focus time and time still free before
  midnight, with a breakdown by category. Due soon is open homework due that day or the next, plus anything
  already overdue. Below 800px Day is the default view and Week stays one control
  away. Quick Add homework asks only for title, due date and estimated time, with
  "Choose a time myself" for anything more. "Plan my homework" places
  homework that has no time yet, and a session of this week whose time has
  passed unfinished (its end is at or before the current minute), and keeps
  every other time already planned; "Replan
  all my homework", under More and in the plan review, plans every unfinished
  session again, one whose time has passed unfinished included. A session
  that passed gets a time from now on in either, or none when no
  room is left before its due, and only the minutes still needed after done
  time are planned. A homework's done time is the larger of its focus minutes
  and the minutes of its sessions ticked done in any week, never their sum, and
  every count of what a homework still needs takes it off. A session on now, a pinned
  one and a finished one stay, and nothing is placed before now. The
  `planning_style` preference says when new homework gets a
  time: `suggest` (the default) waits for Plan my homework, `auto` plans each
  new homework as it is saved, in the same Undo step, and `manual` leaves it to
  the student, with the button reading Suggest times. Homework dragged onto a
  time, or given one with Choose a time, is `pinned`: every plan, Replan all
  included, keeps it where the student put it, even beside a fixed block. The
  planner places homework at the earliest times that fit and never shortens a
  homework's length. Work due within the coming week (due at most seven days
  after today) is never split: Plan places as much of it as fits in what is
  left of this week. Work due later gets a fair share of this week: its minutes
  left divided by the plannable days up to its due date, where this week counts
  only the days still left with study hours, and today only while a study
  window still has a free 15 minutes after now. An "In one go" homework is
  never shared out: it gets one gap of its full length before it is due, or
  stays in Not placed yet with "Doesn't fit in one go before Wed 21. Allow
  splitting?". The sessions Allow splitting makes are all placed this week
  where they fit, without a fair share, by the first plan that includes
  them and is saved; later plans share them out as usual. Whatever is not
  placed stays time that needs a place: the placed part keeps its session
  and the rest is a second open session of the same homework. Before
  placing anything in a week, Plan and Replan give that week one session
  for each open homework with time still needed that is due on or after
  that week's Monday and has no open session there; unplaced time left in
  an earlier week moves into it in the same save. Until placed it shows in Not
  placed yet with its amount ("History · 1 h left"). One engine count of the
  time still needed (this week, an earlier week, a later week) feeds
  the plan review, the message after Plan, Not placed yet and More; "All your
  homework already has a time" and "Everything has a time" show only when it is
  0. In that count a session in any week holds its time when it is ticked done
  or its time is still ahead of now; only a session whose time passed
  unfinished needs a new one, and a pinned one that passed stays where it is
  with its undone minutes still needed: it holds none of them on any screen, and Plan
  gives them a new session. The
  plan review hides when the week changes. The review says what was placed
  ("History: 1 h this week (Sun), 1 h left for next week"), or with nothing
  placed: "No homework time left this week. History, Math and Bio are due next
  week; plan them there." After a plan, the review
  names each day with more than 3 hours of homework on it ("Thursday has
  5 h 30 min of homework.") and moves nothing itself. A time already past is
  refused for homework wherever a time is chosen (a drag, Choose a time, Do it
  at): "That's in the past."; fixed time may start in the past. Details live in
  `docs/stage2-contract.md`.
- Running late is a solve preview of a 15, 30 or 60 minute delay from a
  15-minute cutoff on one day of the open week. Fixed commitments and sleep stay
  put, and work that no longer fits stays unplaced rather than being dropped.
  Accepting it stores one locked "Running late" block and the previewed times in
  one save through `/api/changes`, without planning again, so reload and
  one-step Undo act on a real saved change. Details
  live in `docs/stage4-contract.md`.
- Spreading a project previews flexible sessions of a chosen length across the
  dates from a start date through the due date. It writes nothing until the
  student confirms, and each session is an ordinary session of the same
  assignment, not a pomodoro split.
- An assignment carries optional `notes` (at most 4000 characters), up to 20
  `links` (`http` or `https` only) and a checklist of up to 40 items. Ticking
  checklist items never completes the assignment, and focus minutes still
  complete nothing.
- Preferences carry availability: up to 21 `protected` windows (downtime,
  commute or meal, each with an optional `title` of up to 40 characters that
  its chip shows in place of the kind), up to 21 `work_windows` (one list,
  shown as Study hours: the hours the planner may use, set in Setup and in
  Availability; `work_windows_defaulted` marks an account that has not chosen
  any, whose whole day is open), and an optional `day_cutoff` that flexible
  work must finish by. A study window may name one `subject`: the solver tries
  a session in its own subject's windows first, then in windows for any
  subject. Preferred study hours saved by builds before 0.18.3
  (`study_windows`) are read once into `work_windows` and never written again.
  `POST /api/solve` loads them for the signed-in account, so the client never
  re-sends occupancy.
- Comfort preferences persist per account: `alert_volume` (0-100), `end_chime`,
  `tray_notifications`, `start_at_login`, `preferred_view` (`week`, `day`,
  `month` or `myday`), `sidebar_collapsed` and `sidebar_width_px` (200-640).
  One `alarm_tone` (`chime`, `soft`, `bright`, `low`, `glass`, or `spotify`,
  which plays `default_spotify_url` in the student's own Spotify app, for alarms
  only) rings reminders, the end of a focus session and new alarms. An alarm is
  never silent: until Spotify is heard playing, the tone rings. `setup` records
  where first-run setup stands: its `step`, and `finished_at` once it is
  finished or skipped. Defaults stay omitted from stored JSON so older clients
  keep working, and timer rounding to the 15-minute grid is previewed and
  explained rather than silent. Details live in `docs/stage5-contract.md`.
- Appearance preferences persist per account beside `theme`: `theme_pack`
  (`system`, `light-frost`, `dark-frost`, `nocturne`, `slate`), `accent`
  (`default`, `sky`, `gold`, `sea`, `sand`), `accent_chips`, and `motion`
  (`off`, `normal`, `extra`, `reduce`; `extra` is shown as More). Material's
  preset and mode are kept on this computer instead of reading `theme` or
  `theme_pack`; those fields and their pack-axis validation remain on the API
  for existing clients. Omitted `motion` means the account has never stored a
  level and Material runs at Normal. An explicit `"normal"` stays on the wire
  so a second device cannot treat it as unset. Details live in
  `docs/stage8-appearance-contract.md`.
- The rest of the look is kept on each computer, in the look file
  (`flexweek-look.json` in the app's data folder), and never sent to the
  account. Its `material` object holds the preset (Slate, Blue, Sea, Forest,
  Gold, Rose, Plum, High contrast, Paper, Ink or Terminal), `mode` (`system`,
  `light`, `dark`), `contrast` (`std`, `high`), `density` (`comfortable`,
  `compact`), the advanced controls, the number and letter key switches, and
  optional `font` (`sans`, `serif`, `mono`), saved Material looks and `lookTier`
  (`simple`, `more`, `all`). A Material look file has kind
  `"FlexWeek material look"`, version 1. `desktop/native/material/theme.py` is
  the reference.
- Month view shows one calendar month of deadlines, projects, overdue homework
  and study time, planned and completed, and any date opens Day view. A session
  pins to a date only when that date is certain: the day it was completed, or
  the day its saved plan gives it. Open work with no time yet is reported as an
  unscheduled total instead of being painted across its candidate days. Each
  date lists its timed blocks as chips that start with their time ("09:00
  History essay"), from the month reply's per-date `blocks`; the open week, and
  any week left with unsaved changes, are drawn from what the student has now.
  A chip can be dragged to another visible date and keeps its time; one
  occurrence of a repeating block moves alone; a drop the deadline refuses
  leaves the chip where it was and says why. Homework due that day is listed
  first. Details live in `docs/stage7-contract.md`.

## User Experience
Native desktop app, one Material 3 window, designed at 1280px and usable down
to 800px. Under 768px the navigation rail becomes a bottom bar. The interface is
Qt Quick/QML hosted from Python; the window's requests are answered by the Rust
service in the same process, with no server and no network port (2.0.0, P2).
There is no HTML, CSS, npm or web build step. There is no browser
client: the web app was retired in September 2026 and `frontend/` deleted.

First paint with no session is Material's Sign in card, with Create account
offered as a text button that switches the same card over. Its heading is "Sign
in" on the first launch and every later one. The page follows this computer's
light or dark setting and keeps this computer's Material contrast, not the last
account's preset. The card offers "Keep me signed in on this computer", on by
default. A kept session opens the week at the next launch until it ends
(30 days after its last use) or the student logs out.
A new account must acknowledge its eight recovery codes, shown in Inter with
figures of one width, with Copy and Save…, then goes to first-run setup: School
hours, Study hours, and Look & alerts. Each step has multiple-choice cards and a
live week preview containing only what the student picked. Cards cover the usual
school days, planning style, study hours, reminder lead, colour preset, light or
dark, and row size. Detailed controls appear only after a card that means them,
such as "Different times, sports, or a job…" or "Custom…". The default school
card is Monday to Friday, 08:00–15:00. The last button is Open my week; there
is no first-homework or summary page. Every step can be skipped and is kept when
the student leaves it, so a quit resumes on the same page. Finishing or skipping
is stored in `setup`, and setup never returns unless the student picks Run setup
again in Settings. School hours stays for later in Settings > Planning; no day
ticked takes School off the calendar. School hours, and setup run again, show
the usual week, not the open week's copy, with a line naming what the open week
does differently ("This week: no School on Wednesday."), and change it from
this week on.

Material's rail opens Day, Week, Month, My day and Settings; under 768px it is
a bottom bar. The top bar has the week's arrows, Today and title, Undo, Redo,
More and Settings. Add offers Add homework and Add fixed time. Week's homework
drawer holds work that still needs a time and Plan my homework. More holds the
planning and account actions, including Copy day, Copy last week's fixed times,
Copies of this week and Reload this week. Help, About, Update, Manage account,
Copies of this week, confirmations and the alarm ring are Material sheets or
screens. There is no Ctrl+K command bar.
Everything FlexWeek says after an action is one snackbar, with Undo when the
step can be undone and Retry save when a save failed. It stays at least 10
seconds when it offers Undo, and waits while the pointer or keyboard is on it.
A message about a change that changed nothing (Plan my homework finding nothing
new, Place now finding the same time) offers no Undo.
Material's Week drawer also offers Place now on a homework card (its menu;
Enter on the card opens Edit): that homework goes at the earliest free time from now that
fits all of it, inside Study hours and around fixed time and the usual gaps, on
the next day with room when today has none. The message names the day and time
("Placed Math worksheet on Thu 5:45 PM."). With no free time left this week, in
the week that holds today and for homework not due before next week starts, it
asks "No time left this week. Place it next week?" (Cancel, Place next week).
Showing the question changes nothing. Yes places it in next week, stays on the
open week and is one Undo step; a pinned session that already passed stays and
next week gets a copy. A full next week says "No free time next week for
Math worksheet either." and changes nothing. Otherwise it says there is no free
time this week. Ctrl+N starts a new homework and F1 opens Help. Ctrl+C, Ctrl+D and Delete
copy, duplicate and delete the block with keyboard focus; Delete asks first and
can be undone. Ctrl+Z undoes and Ctrl+Shift+Z or Ctrl+Y redoes. Number keys
(1 to 5, on by default) and letter keys (T, D, W, M, J, K, C, P, Z and F, off
by default) have separate switches. They do not act while a field has the
keyboard, a sheet, Focus, Help, the Go to date month or a Week or Day block
menu is open, or a block is held by the mouse. Ctrl+Shift+F starts Quick focus
and Ctrl+Shift+L opens Week as a list whatever those switches say, with the same
modal guards. Esc closes the list and returns the keyboard to where it was.
Month opens with the student's week as its first row. A new account with no
homework sees "Nothing here yet." and one "Add your first homework" button in
place of empty hours. A focus timer has a screen of its own (Start focus, Quick
focus, Ctrl+Shift+F or F): the countdown in a ring, the homework, Pause, Skip
and Finish; Esc goes back and the timer keeps running.

The week calendar is a painted timeline: dragging a block moves it with the
pointer in the student's 5- or 15-minute step and across days, its top or bottom
edge resizes it, and dragging or clicking empty time opens Add for that range.
A click on a block opens it; a right-click offers its Material menu. Homework is
deleted from its editor, from its row under Unfinished or from that menu, after
a question: the server removes it and its sessions from every week (`DELETE` in
`/api/changes`) and says which it removed, so one Undo writes the homework and
each of those sessions back. Hours have no half-hour rules; the now line and its
time are in the accent, today's date is an accent chip, and Week washes today's
column with 3 % of the text colour. After a plan, blocks slide to their new
places unless Animations is Off or Reduce. Blocks may overlap, each marked: Material lays
the later one over the earlier with an offset, the covered one's name above,
below or beside it. A drop is refused only outside the day's hours or when
homework would end after it is due. Dragging one day of a repeating block moves
that day only, and its notice says so and where every week is changed ("Only
this Wednesday changed. To change every week, open School hours."). The drop
says the day, the time and any block it would sit beside, in the same words.

Downloads from GitHub Releases:

- **Download for Windows.** `FlexWeek-Windows-x64-Setup.exe`
- **Download for Linux.** `FlexWeek-Linux-x86_64.tar.gz`

Windows: `FlexWeek-Windows-x64-Setup.exe` installs for the student's account
without an administrator; `FlexWeek-Windows-x64.msi` installs for every account
on a PC, for schools and IT. Until the app is code-signed, SmartScreen is More
info, then Run anyway.
Linux: 64-bit desktop (GNOME, KDE Plasma, Cinnamon, Xfce), glibc 2.38 or
newer, OpenGL or EGL. The X11 cursor helper is inside the archive. A shippable
Linux tarball is built on Ubuntu 24.04, not on a newer-glibc Fedora host.
Chromebooks are not supported: there is no web version.

Run locally:

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-desktop.txt
pip install ./engine/py    # builds the Rust engine; needs Rust (rustup)
python -m desktop.main    # starts the backend inside the app; nothing to open in a browser
```

Current account/API contract:

| Method | Path | Behavior |
|---|---|---|
| POST | `/api/auth/register` | Create username/password account, session and eight one-time recovery codes |
| POST | `/api/auth/login` | Authenticate and rotate session |
| POST | `/api/auth/logout` | Revoke current session |
| GET | `/api/auth/me` | Current account; 401 when absent/expired |
| POST | `/api/auth/recover` | Username, unused recovery code and new password; throttled like login |
| GET | `/api/auth/recovery-status` | Unused recovery-code count |
| POST | `/api/auth/recovery-codes` | Password-gated replacement of unused codes |
| POST | `/api/auth/password` | Change password; keep this session and drop the others |
| DELETE | `/api/auth/account` | Password-gated deletion of this account and its rows |
| GET/PUT | `/api/week` | One dated week of the account, with revision-checked saves |
| GET | `/api/weeks` | The `week_start` dates this account has saved, ascending |
| GET | `/api/day` | One date's agenda: due-soon homework, that day's sessions and fixed blocks, a next action and the workload split |
| GET | `/api/month` | Month grid of deadlines, projects, overdue work, planned and completed study time, and an unscheduled total; rows start on `first_day` (0 Monday to 6 Sunday, Monday when absent) |
| GET | `/api/assignments` | Open assignments with planned and unplanned minutes for a `week_start`; completed ones only when asked |
| PUT/DELETE | `/api/assignments/{id}` | Revision-checked create, update and delete; delete removes its sessions from every week |
| POST | `/api/assignments/{id}/spread` | Preview sessions of a chosen length from a start date through the due date; writes nothing |
| POST | `/api/changes` | Several week and assignment writes, all or nothing; optional operation ID and pre-change recovery point |
| POST | `/api/repeat-edits` | Which later weeks a repeat change would reach that have their own edit; writes nothing |
| GET/PUT | `/api/preferences` | Theme, appearance pack, accent, motion, reminders, timers, alarms, alarm sound, Spotify default, planning style, setup progress, availability windows and comfort settings |
| GET | `/api/timer-presets` | Named timer presets on the 15-minute grid |
| GET | `/api/reminder-limits` | The reminder ceilings the settings dialog explains |
| POST | `/api/timer-split-preview` | Explain how a timer splits and rounds before it is saved |
| GET/PUT/DELETE | `/api/routines[/{id}]` | Account-owned, revision-checked fixed-time routine templates |
| GET/POST | `/api/restore-points[/{id}/preview or /restore]` | Create/list restore points, preview a state-tokened diff, and restore transactionally |
| GET | `/api/storage-info` | Authenticated mode, label, username, origin and 256 KiB transfer limit; no filesystem path |
| POST | `/api/account-export` | Password-gated format-3 snapshot of weeks, assignments, preferences and routines |
| POST | `/api/account-import/preview` | State-tokened diff of a format-3 snapshot against this account |
| POST | `/api/account-import` | Previewed replace of weeks, assignments, preferences and routines |
| POST | `/api/solve` | Authenticated week and its `week_start` in, SolveTrace out; no storage mutation |
| GET | `/api/health` | Public health response |

`POST /api/solve` accepts `{ "blocks": [...], "week_start": "YYYY-MM-DD" }` and
either an optional `recover` object for a missed locked occurrence or an
optional `running_late` object for a delayed start, never both. `week_start` is
required when any block carries `assignment_id`. The solve trace contains `placed`,
`unplaced`, `moves`, `explanations`, `failed_constraints`, `solve_ms`,
`complete`. Demo endpoints are removed. Test-only seed JSON remains.
Writes require `X-FlexWeek-Request: 1`; the request `Origin` must match the
API's origin. Clients send `X-FlexWeek-Account` so a request made before an
account change is rejected after it. No CORS is enabled.

Registration: normalized case-insensitive ASCII username (3–32 letters, digits,
underscores), password 12–128 characters. New accounts have an empty week, eight
one-time recovery codes (hashes only in SQLite) and a theme that follows the
device's light or dark setting. Duplicate usernames return 409, invalid input
422, expired or missing sessions 401, stale changed writes 409, throttled auth
429, oversized requests 413, transient database failures 503. Identical week
retries return success without duplicate blocks or another revision increment.
Wrong username and wrong recovery code share one 401 sentence. Account export
and import apply use the same 256 KiB write cap; export 413s when the compact
`{snapshot, state_token, operation_id}` envelope would not fit. Details live in
`docs/stage6-contract.md`.

A week is identified by `(account, week_start)`, where `week_start` is a naive
local ISO date that is always a Monday. An account holds as many dated weeks as
it saves, each with its own revision. A never-saved week reads as empty at
revision 0 rather than 404, and a `week_start` that is malformed, out of
2000-01-01..2099-12-31, or not a Monday is rejected with 422 rather than snapped
to the nearest Monday, so a client and the server cannot disagree about which
week is open while both believe they succeeded. The one exception is a week on
screen that starts on another day: `GET /api/week`, `POST /api/changes` and
`POST /api/solve` take that day's date instead of a Monday. Such a week covers
the two stored weeks it falls in, carries both their revisions, first week
first, and both stored weeks as saved (`stored`, so Undo can put back the days
the screen cannot see), and a save splits it back into them; a block waiting for
a time is stored in one of them. Where a save changes only some of a stored
block's days, that stored week keeps the changed days as a second block named
after the first with the week's first day (`school@20261111`); School hours,
Setup, the delete question, repeat changes, the standing week and the assistant
helper read it as that block. Stored weeks stay keyed by their Monday, and a Monday
`week_start` reads and writes as it always did. Blocks keep their `days` index
(counted from the week's first day) and derive their calendar date, so the
solver stays day-index pure.
A week has at most 100 uniquely identified blocks; titles 1–80,
course names at most 40, block durations any positive number of minutes up to
7140, and unique day indices. Explicit starts are any minute from 00:00 and end
by 24:00 (a block ending at midnight is stored as the next date at 00:00).
Homework estimates, spread sessions, running-late starts, split lengths,
`day_cutoff` and work, study and protected windows stay on the 15-minute grid.
An assignment's `due` is a naive local `YYYY-MM-DD`, due by the end of that day,
or `YYYY-MM-DDTHH:MM` for work due at a set time that day, between
2000-01-01 and 2099-12-31; `earliest` bounds and legacy `latest` values use a
full English weekday plus HH:MM, or HH:MM. An account holds at most 1000
assignments. API write bodies are capped at 256 KiB.

Preferences store `theme` as `system`, `slate` or `nocturne` for the light/dark
axis of existing clients. Material draws every screen from
`desktop/native/material/theme.py` and `tokens.json`. Its default Slate accent
is FlexWeek's blue (`#3d6fc4` on light, `#7fa8ff` on dark), which Sky, Gold,
Sea or Sand can replace. The presets are Slate, Blue, Sea, Forest, Gold, Rose,
Plum, High contrast, Paper, Ink and Terminal. High contrast is dark, keeps its
yellow accent (`#ffd400`) whatever swatch is picked, and has text at 7 to 1 or
more. Paper is light; Ink and Terminal are dark. Those four one-mode presets do
not follow the Mode choice. The other presets follow System, Light or Dark.
The app ships Inter, Newsreader and JetBrains Mono. Font is Sans (Inter), Serif
(Newsreader headings over Inter) or Mono (JetBrains Mono); Paper and Ink start
with Serif, and Terminal with Mono and sharp corners, until the student chooses.
The categories are one family worked out in OKLCH, every fill at one lightness
and every mark at another, so no category outweighs the rest. Homework's mark is
darker, so it stays apart from Exercise for a student who cannot tell red from
green, and homework carries a book. On a dark look a block is its category sunk
into the card, written in the look's text colour. `clock_24h` chooses 16:00 or
4:00 PM for every time written on screen; times are still sent and saved as
HH:MM. Setup's detailed controls offer it, with 12-hour chosen; a new account is
12-hour (`clock_24h` false), and accounts from before 0.18.5 that never chose
were stamped 24-hour once. Text size is the student's own setting on this
computer; a preset never changes it.
Dates have one short form ("Thu 1 Oct") and one long form ("Thursday 1
October"), both made by the engine; the year shows only outside the current
year, a week across New Year puts it on its end date ("28 Dec – 3 Jan 2027"),
and a month title always has it. Week-grid column heads and weekday-only labels
keep their own form.
Settings is a Material page with Look, Planning, Focus, Alerts and This
computer. Sheets have at most one filled button. Signed-out screens follow the
device's light or dark setting and keep this computer's Material contrast;
signing out does not change an account's saved choice. Preferences also store
reminder enable/lead/sound, `reminder_dnd_override`, pomodoro lengths,
`auto_split_pomodoro`, `default_spotify_url`, and a list of alarms. Reminders
are on unless the student turns them off; an account from before 0.15 had them
turned on once (`prefs_version` 1), and a later choice stands. A block reminds
from the moment its lead begins until it starts, once, so a block saved inside
its lead reminds at once. When the computer shows no pop-ups (no tray, or a
tray that cannot show messages) or "Leave reminders on screen" is on, a
reminder stays on screen as a card with Snooze and Close until its block
starts. Snooze waits five minutes, or until the start when fewer than five
minutes remain. At the start the card goes and "starts now" takes over. A moved or deleted block takes its card with it, and a renamed block
renames the card. The engine holds this timing (`desk/remind.rs`). Other kept
notices, such as focus notices, keep the strip with Got it. A block with its
own Spotify link plays it at its start, as an alarm plays its song, with the
same Dismiss and Snooze. On desktop, `reminder_dnd_override` is the preference
behind "Leave reminders on screen".

Settings > Look > Advanced settings has a Simple, More and All switch. Simple
holds the preset, mode, corner shape, block style, row size and text size. More
adds the layout and grid dials; All adds the colour codes and readability check.
Changing tier never changes a value, and the choice is kept as
`material.lookTier` on this computer. It starts on Simple, or All after a setup
that used the detailed controls when no tier was chosen yet. Every tier edits
the same draft: Done applies it and Back drops it. Named Material looks can be
saved, applied and deleted, and the Advanced page exports and imports them as
JSON.

Material's Animations choice has four levels. Off runs no animation. Reduce
keeps short fades and moves nothing. Normal uses the ordinary durations and
distances. More (`extra`) takes 2.5 times Normal's durations and travels four
thirds of Normal's distances. Advanced settings also lists a local Speed
choice: Slower multiplies durations by 1.5, Faster by 0.6, and Off stops
animation. `desktop/native/motion.py` only applies Qt's menu and tooltip
effects; Material's Qt Quick window paces its own animations. Nothing loops.

## Architecture
- Language/runtime: **Python 3.14**. PINNED. Verified against the local
  interpreter (3.14.7) and `.github/workflows/verify.yml` (`python-version: '3.14'`).
  Never downgrade.
- Current languages: Python, Rust, QML and SQL for account storage. The client
  is Material 3 in Qt Quick/QML hosted from Python; see DESKTOP.md.
- Material 3 is the only student interface. `desktop/native/material/host.py`
  defines `MaterialPage`, a `QQuickView` owned by the QObject controller
  `NativeWindow` in `desktop/native/window.py`. The controller owns the session,
  sync, reminders, alarms, tray, updates, local look file and drawing-error
  page. `QQuickView` paces frames to the screen; two five-second checks on a
  360 Hz screen measured 360.0 and 349.1 frames a second. The old
  `QQuickWidget` page, its 60 Hz Widgets clock and the page fades are gone.
  `desktop/native/motion.py` now only applies Qt's menu and tooltip effects.
  There is no Widgets/Material switch.
- If Material cannot be drawn with the graphics card, FlexWeek saves unsaved
  edits and starts one new copy with `QT_QUICK_BACKEND=software`. The look file
  keeps `cpu_drawing_version`: that app version starts on the CPU, and a newer
  version tries the graphics card again. The first Material screen after the
  relaunch says once that FlexWeek is drawing without the graphics card. If
  software drawing fails too, a plain page shows the problem, app version, Quit
  and Try again; Try again clears the saved version and starts normally.
- The engine (`engine/`, contract in `docs/engine/contract.md`) is Rust: the
  backend's logic and storage and the desktop's Qt-free logic. It is built
  into the Python module `flexweek_engine` by maturin (pinned in
  `requirements-dev.txt`), with the toolchain pinned in `rust-toolchain.toml`
  and the crates in `engine/Cargo.lock`. The Python modules that held that
  logic are adapters: they turn arguments into JSON text, call the engine and
  turn the answer back. New logic for them is written in Rust, not Python.
  Code that imports Qt and its tests stay Python until the full rewrite. The
  window's requests reach the Rust service through the session in Rust
  (`flexweek_engine.NativeCore`, P4); the local FastAPI server and `backend/app.py`
  are gone (P2).
- Frameworks, pinned in `requirements.txt`: pytest 9.1.1, ruff 0.16.6, mypy 2.3.1. Pydantic left with P4.
- Storage: SQLite, in the user data folder for the app (or the file named by
  `--database`), with users,
  sessions, weeks keyed `(user_id, week_start)`, assignments keyed
  `(user_id, id)`, preferences, routines, restore points, hashed recovery codes,
  bounded idempotency records and short-lived auth-attempt counters. Schema
  creation is additive on startup; related writes use transactions. The
  pre-dated single-week table migrates on first start inside one explicit
  transaction, stamping the existing row with the Monday of that day; it is
  idempotent and never drops a row. A preferences table from
  before the System theme is rebuilt once on start in one transaction: stored
  `slate` and `nocturne` are kept and any other value becomes `system`. Flexible
  blocks without `assignment_id`, and pomodoro chunk groups, migrate once on
  start into assignments with deterministic ids, inside one transaction and
  without changing week revisions (`docs/stage1-contract.md`). Browser
  localStorage is read only for explicit legacy import, then removed on success.
- Major components:
  - `engine/service` and its `desk_requests`. The window's requests by method and `/api/` path:
    authentication/ownership, the account rules, saves and `/api/solve`, answered in the app's process.
    No placement logic.
  - `engine/engine`. The pure core: placement, the day's and month's logic,
    explanations, and the desktop's Qt-free logic (`desk/`). No files, clock,
    network or database; it takes them as arguments.
  - `engine/store`. SQLite: schema, start-up migrations, transactions, password
    hashing, sessions and throttling. It does almost all database writes; the
    sync crate (`engine/sync`) also writes what a paired device sends through
    its own connection, and the Android bindings (`engine/ffi`) save the
    phone's preferences through theirs. The desktop opens the database only
    read-only, to notice another program's changes and to check for a linked
    phone.
  - `engine/py`. The `flexweek_engine` module that Python imports.
  - `engine/mcp`. The `flexweek-mcp` binary (from 1.1): a Model Context
    Protocol server over stdio, built on the Rust SDK `rmcp` (pinned
    `=3.5.1`), that lets an assistant the student runs on this computer read
    and change the signed-in account's schedule. Its rules come from the
    engine and the store; its Plan follows the same steps as the phone's
    `plan_week`. It opens the database file,
    not the HTTP API, and listens on no port. The open desktop app notices
    its changes within a few seconds and shows them without a restart,
    keeping any edits the student has not saved.
  - `backend/storage.py`. Adapter to the engine's store; `connect()` yields
    the store's connection.
  - `backend/data/demo_*.json`. Test-only anonymized seed weeks.
  - `backend/tests/`. Pytest suite; the source of truth for solver behavior.
  - `desktop/native/`. The client: `window.py` (the small application shell),
    `controller.py` (session, saves, solve, focus and alarms), `material/`
    (the QML host, Python bridges, theme and `qml/` screens, settings and
    sheets), `tokens.py` (colour maths), `weekmodel.py`, `pomodoro.py`,
    `tones.py` and `sound.py`. The client owns interaction and explanation
    display and **never reimplements placement**.
  - `desktop/`. PySide6 window, packaging scripts and assets.
- Time model: local `HH:MM` strings and Mon–Sun day indices, plus naive local
  `YYYY-MM-DDTHH:MM` assignment deadlines, assumed America/Los_Angeles. No
  timezone conversion math anywhere in v1.
- Slot grid: Mon–Sun 00:00–24:00, 15-minute slots, 96/day × 7 = 672/week.
  The planner works in these slots; a block may start and end at any minute
  and takes every slot it touches.
  Overlap uses half-open ranges `[start, end)`. One `overlaps()` helper. There
  is no duplicate date math.
- External APIs/services: the public relay run by n0 (iroh), used only after a
  phone is paired and only when it cannot be reached on the same Wi-Fi. It sees
  that two devices are talking, not what they send. GitHub Releases
  (`github.com/j0nsh1n/FlexWeek`): the desktop app, and the phone app from 1.1,
  ask for the latest release at most once a day (the student can turn it off, or
  press Check now) and download it only when the student presses the button.
  GitHub sees the request, nothing from the student's week. No OAuth, no
  calendar sync, no LLM at runtime: FlexWeek contains no language model and
  contacts none. An assistant the student runs on their own computer may start
  `flexweek-mcp` and call it; FlexWeek never calls the assistant.
- Android: the phone app, package `com.flexweek.app`, minimum Android 8.0
  (minSdk 26), target and compile SDK 36, for arm64-v8a and x86_64. Release
  builds include today's agenda, reminders, pairing and settings, plus adding
  homework, Plan, Running late and the week. The APK is built and signed on the
  maintainer's machine with a keystore kept outside the repo; CI does not build
  it. From 1.1 the app updates itself from GitHub Releases: it checks the
  download's `.sha256`, its package name, version and signing key, then hands it
  to Android's installer.
- Deployment: the desktop client is the product; there is no web client. The
  Windows and Linux builds are Qt Quick/QML hosted from Python and ask the Rust
  service in their own process, so they need no server, open no network port
  (phone sync, once a phone is paired, listens for it) and need no Python
  install; the database sits in the user data directory. There is no hosted
  deployment (D4, 2026-11-21). The Windows installers are built on GitHub
  Actions (`.github/workflows/release-windows.yml`), which installs, opens and
  uninstalls each one; the Linux downloads by
  `.github/workflows/release-linux.yml`. Both start when a release is published. A run started by hand without a tag
  builds and tests everything but uploads nothing; running the installers on a
  real PC is unverified here.
- CI: every workflow runs on GitHub Actions (on Depot CI from 2026-11-24 to
  2026-11-29). `.github/workflows/verify.yml`
  is the source gate (mypy, not pyright). Its jobs are `engine`, `verify-engine`, `verify-python`, `desktop`,
  `screens`, `rig`, `mutate`, `mutate-python` and `android` (the phone app's unit tests). `screens` runs the screen tests
  written in Rust (`engine/testkit/tests`) against the Python app through the
  test door. `rig` runs once for Material Day and once
  for Material Week with a real pointer on a hidden display (Xvfb, Openbox,
  xdotool) and uploads the frames and results; CI has no ffmpeg, so there is no
  video. `.github/workflows/codeql.yml` runs CodeQL on Python on GitHub Actions
  (its action needs a GitHub run). `.github/workflows/dev-build.yml` publishes the
  developer build.
  The generic kit `ci.yml` is not installed: it ran pyright and looked for
  `tests/` at the repo root. Dependabot stays off.

## Security & Privacy
- No secrets in source. All credentials via environment variables. The app
  uses account session credentials generated at runtime.
- Dependencies must be pinned and reproducible. Updates are manual:
  **Dependabot is deliberately not used in this repo**. Do not add
  `.github/dependabot.yml` or re-enable it.
- Account-owned schedules are sent to the backend and stored in SQLite.
- Passwords use scrypt, N=32768, r=8, p=3, random 16-byte salt, 32-byte
  derived key; comparison is constant-time. The engine's store computes it
  with the `scrypt` crate; hashes made by Python/OpenSSL before 0.18.0 verify
  unchanged.
- Opaque random sessions expire 7 days after their last use, or 30 days when
  Keep me signed in was ticked; only SHA-256 token hashes are
  stored. Cookies are HttpOnly, SameSite=Strict, Secure on HTTPS deployments.
  Sign-out revokes the current session. Expired sessions are rejected on reads
  and cleaned when new sessions are created.
- Keep me signed in stores the session token for one database in a file only
  that user can read, in the app's data folder. It is kept once a new account's
  recovery codes are acknowledged, replaced when the password changes, and
  removed by Log out, account deletion, or the server ending the session.
- The MCP server (`flexweek-mcp`) acts as the account kept signed in on this
  computer. It reads the kept session file, refuses a file readable by anyone
  but its owner, checks the session in the database on every call and refuses
  an expired or ended one. It is given no password. It can add, edit, move,
  finish and delete homework and fixed time (breaks, meals, rest, events),
  change School and activities (this week, or from this week on), run Plan
  and restore a restore point. Before every change it saves a restore point;
  it keeps at most 10 of its own and never drops the student's points to keep
  its own; only when the student alone has 20 does a change drop their
  oldest, as any save in the app does. It cannot change the password, read or
  replace recovery codes, delete the account, export or import an account,
  pair or remove a phone, or change preferences, and it never returns a
  session token, a password hash or a recovery-code hash. It
  listens on no port and logs only tool names and outcomes.
- Device sync keeps a private key on this computer, in a file with mode 0600
  in `sync/` beside the database; a file readable by others is refused. Its
  public part is the device's identity. Traffic between paired devices is
  end-to-end encrypted, so the relay sees that two devices are talking, not
  what they send. The pairing endpoint's id is published while a code is
  shown, so someone who copies it could guess the code offline; each guess
  costs one scrypt run (N=32768, r=8, p=32: about a second on a desktop CPU),
  which leaves about 300 guesses in a code's 5 minutes out of 100 million
  codes.
- Writes use custom-header/origin CSRF checks; endpoints derive ownership from
  the session. Queries are parameterized. No credentials or schedule payloads
  are logged; validation responses omit submitted input.
- Auth attempts are bounded per username (10) and source address (30) per
  five-minute window, persisted in SQLite and expired during auth requests.
- Production needs HTTPS, deployment backups and deployment-specific proxy
  setup. Stage 3 restore points cover student recovery inside one account.
  Stage 6 recovery codes, password change, account deletion and previewed
  format-3 transfer are the supported access flows (`docs/stage6-contract.md`).
  Advanced hardening and audits remain later release work.
- The week saves itself shortly after each change. A failed save keeps its
  payload and operation id and is retried automatically, so a retry writes the
  same change once; Retry save appears while one is pending. A save that comes
  back 409 because another window changed the week is never written over:
  saving stops and the student is asked to reload the saved week, which
  discards the unsaved change. Stale revisions never silently overwrite newer
  data. Session loss hides all private content. Opening another week parks an
  unsaved week as a draft for that account. A running focus timer is kept in
  memory per account with ids and times only, never assignment text; undo
  history lives in memory and clears on sign-out, session expiry or account
  deletion.
- The Stage 3 clipboard also lives only in memory and clears on sign-out,
  session expiry and account deletion. Routine, restore and transfer routes derive
  ownership from the session; another account's opaque ID is treated as not
  found. Restore and import previews use a state token so a later edit cannot
  be overwritten silently. Password-gated export, code replacement, password
  change and deletion are not enough from a stolen session cookie alone.
- Demo data is anonymized: no real student names, schools, or addresses, and no
  copyrighted syllabus PDFs in the repo.
- License is **GPL-3.0** (`LICENSE`); the README and the page footer must agree
  with it. Chosen deliberately: copyleft means anyone who redistributes a
  modified FlexWeek has to publish their source, so the scheduler cannot be
  quietly repackaged into a closed product that students cannot inspect.
- AI assistance is disclosed in the README and the CAC form; the solver is
  handwritten.

## Validation & Tooling
The full source gate runs from the repo root through the Rust test harness
`fwtest` (contract in `docs/tooling/fwtest.md`), with `.venv/bin/python`
unless `--python` or `FWTEST_PYTHON` names another interpreter. Build it with
`cargo build --release` in `tools/fwtest`; the binary is
`tools/fwtest/target/release/fwtest`. The gate is:

```
tools/fwtest/target/release/fwtest gate
```

`--backend-only` omits desktop tests and reports desktop as unverified.
Before the test step the gate checks that every case in `scripts/mutations/`
still finds its `old` text exactly once in its file, and fails naming any that
do not.
While working, run only what the change touches (Testing structure rule 7):
`fwtest gate --touched` runs the gate's steps on the tests the changed paths
select, plus `cargo test` for the selected engine or fwtest packages, and
`fwtest run --touched -- .venv/bin/python -m pytest -q` adds the selected test
paths to a pytest command. `fwtest select` prints what a change selects (areas,
pytest paths, cargo packages, mutation cases, picture areas) without running
anything. The changed paths are the differences from the merge base with
`origin/main` plus untracked files; `--base REF` or `--paths-from FILE` give
others. The map from paths to areas is `tools/fwtest/areas.toml`; a path it
does not know selects every area. A full local gate is not required before a
push.
A test that fails in a gate or a pytest `fwtest run` is rerun alone once (when
more than ten fail, none is: that is a real break). A pass alone is logged as
flaky (`~/.flexweek-ui-harness/scratch/fwtest/flaky.jsonl`, or
`$FWTEST_FLAKY_LOG`) and does not fail the run; a second failure does.
`fwtest flaky` lists the logged tests, most frequent first. A test logged as
flaky is fixed or reported, not left.
`fwtest mutate [SPEC]` runs the mutation specs in `scripts/mutations/`,
`fwtest rig ...` runs `scripts/rig/drive.py`, `fwtest run -- CMD` runs any
other suite or script, and `fwtest clean` stops what a killed run left.
Run every local suite, mutation run and rig through `fwtest` rather than
bare Python, so runs queue behind each other and leave nothing running.
`.github/workflows/verify.yml` runs on GitHub Actions on every push and pull request (Python 3.14, Rust stable, `contents: read`) and
is the gate: everything runs there except pictures. An `engine` job builds the engine wheel and fwtest once;
`verify-python`, `desktop`, `rig` and `mutate-python` install them. `verify-python` runs `fwtest gate --backend-only`
(lint, types, mutation patterns, the port ledger, backend tests, diff checks). `desktop` runs every test file under `desktop/tests`,
`scripts/rig` and `scripts/pictures` offscreen over four shards, and leaves out the opt-in regression suites
(regress184 and regress190, which run only with `FLEXWEEK_REGRESS=1`); a test still running after 300 s prints every
thread's stack. `verify-engine` runs the harness's and the engine's cargo checks. `rig` runs the real-pointer rig for
the Day and Week tabs under Xvfb (without ffmpeg: the rig keeps its frames and skips the video). On pull requests and
by hand, `mutate` builds its own engine module and runs the mutation cases under `engine/` over four shards, and
`mutate-python` runs the rest over six. `verify-python` and `desktop` set `FLEXWEEK_SILENT=1` and upload their flaky
log as an artifact. `.github/workflows/dev-build.yml`, started by hand (`scripts/dev-release.sh`), builds the Linux
tarball from `main` as `<version>.<UTC date and minute>` and publishes it as the `dev` pre-release titled `Developer
build <version> (<commit7>)`. The build it replaces is kept first as a pre-release tagged `dev-<its commit7>` and
titled `Developer build <its version> (<its commit7>)`; the kept tag points at the new run's commit, and the old
commit is named in its tag, title and notes. `dev` is deleted only once that copy is published with both files. None
of these is ever marked latest, and the updater never offers the kept copies.

The commands it runs, each of which must exit 0:

- Lint: `ruff check .`. Configured in `ruff.toml` (target `py314`, line length
  110). The `DTZ` (timezone-aware datetime) rules are deliberately not selected
  because of the naive-local-time model above; the reason is written into
  `ruff.toml`. Do not add timezone math to satisfy a linter.
- Types: `mypy backend`. This repo's type checker is mypy. Do not install
  pyright.
- Tests: `pytest -q`. Run from the repo root so `backend` imports resolve.
  `--backend-only` limits pytest to `backend/tests`.
- Desktop behavior tests are part of the pytest suite and run offscreen against
  the real Rust service. Window layout on a real display needs a separate
  manual check.
- Preserve existing solver fixture coverage; include account isolation, expiry,
  CSRF, atomic saves, revision conflict and import/retry tests.
- Solver tests are the source of truth: `solve()` stays synchronous and pure so
  pytest can exercise it without HTTP.
- The Rust test harness in `tools/fwtest` (Rust approved for it on 2026-09-28;
  contract in `docs/tooling/fwtest.md`) has its own checks, run from
  `tools/fwtest`, each of which must exit 0: `cargo fmt --check`,
  `cargo clippy --all-targets -- -D warnings` and `cargo test`. The Rust version is the one
  `rustup` installs as stable; the crate uses the 2024 edition.
- The engine in `engine/` (Rust approved for it on 2026-09-30) has its own
  checks, run from `engine/`, each of which must exit 0: `cargo fmt --check`,
  `cargo clippy --workspace --all-targets -- -D warnings` and `cargo test --workspace`.
  The workspace includes the sync crate (`engine/sync`), the Android
  bindings (`engine/ffi`) and the MCP server (`engine/mcp`, approved
  2026-10-19). The MCP server's tests start the built `flexweek-mcp` over
  stdio against a temporary database made by the store and check each tool,
  the session rules, that a retried write lands once and that a write
  reaches the sync ledger.
- The 2.0.0 desktop crates (Rust approved for the rewrite on 2026-11-21) are members of the engine
  workspace and covered by its checks: `engine/service` (the account and save rules `backend/app.py`'s
  routes hold), `engine/app` (the session and each screen's state; no window toolkit),
  `engine/platform` (the operating-system pieces) and `engine/testkit` (test support). New desktop logic
  is written in these crates, not in Python. Only `engine/platform` reads the clock: the other three
  carry a `clippy.toml` that refuses `SystemTime::now`, `Instant::now`, `chrono::Local::now` and
  `chrono::Utc::now` and the other ways of reading the clock, so their tests set the time. A Python
  test file (`test_*.py` or `*_test.py` under `backend/tests/`, `desktop/tests/`, `scripts/rig/` or
  `scripts/pictures/`) is deleted only with a row in
  `tools/fwtest/port-ledger.toml` naming the Rust tests that replace it and how they were seen to
  fail; `fwtest gate` refuses a deleted one without a row.
- Android (approved for 1.0.0): from `android/`, `./gradlew testDebugUnitTest`
  must exit 0. It needs the JDK and Android SDK on the machine.
  The Python suites need the module built into the checkout's `.venv` first,
  and again after the engine changes:
  `.venv/bin/maturin develop --release --manifest-path engine/py/Cargo.toml --features audit`
  (`audit` adds functions only the tests call; release builds leave it out).

### Testing structure (approved 2026-11-06)
Every rule below applies to new tests now and to each product area as it moves (see roadmap R3).

1. What tests check. Code tests check behaviour: what happens on a click, key, drag, save, undo or sync, the state
   that results, and accessible names. They do not assert colours, pixel positions or sizes. Looks are judged in
   visual review (rule 6), not asserted in tests or mutation cases.
2. One clock. Every test runs on the shared fake clock, which starts at a fixed moment (a Thursday at 19:00 in a fixed
   week) and moves only when a test moves it. A test that reads the real clock fails.
3. Clean state. Every test starts with no look file, default preferences and the 24-hour clock. Waiting is done with
   the shared wait helper on the app's own signals; fixed sleeps are not used.
4. Layers.
   - Engine logic (planner, dates, slots, solver, estimates) is tested in Rust in `engine/`; Python tests of logic
     that lives in the engine move there.
   - Screen behaviour tests use the light app: the real windows and QML with seeded data, no server and no sign-in.
   - A small end-to-end set keeps the real sign-in and the answers from worker threads, as the app runs:
     accounts, sync, and save and undo round trips.
5. Layout. Tests are grouped by product area (week, day, month, my day, focus, settings, sheets, setup, account,
   sync, updater, planner) and named after the behaviour they check, not after the PR or audit that added them.
6. Visual review. Testing and review are separate: tests are automated pass or fail on behaviour, and review is
   judgement. A look is never asserted in a test or in a mutation case, and there are no pictures in CI or on pull
   requests.
   - The review is done on this computer by a reviewer model that is blind: it is not told who changed what.
   - It works in one live session of the app (the rig's live mode: `fwtest rig --play` with `"live": true`; step
     files go in, answers and PNGs come out), within a time limit.
   - It reports what it finds as bugs. A finding's cause is investigated only after the report, with Jonathan's
     approval.
   - Material 3 is reviewed first, the other styles later.
   - What a removed look check covered is listed for the reviewer.
   - The picture renderer (`scripts/pictures`, `fwtest pictures`) stays as a local aid, not a gate. Video from the
     real-display rig stays available for motion.
7. Where tests run. Locally, only the tests for the area a change touches (picked by `fwtest` from the changed
   paths). CI runs everything except pictures (Python, Rust, mutations, the rig) and is the gate; a full local run is
   not required before a push.
8. Tools. Test selection by changed paths and the flaky-test log are Rust, in `tools/fwtest`; so are the picture
   comparer and the review page, which stay there as local aids (approved by Jonathan 2026-11-06). App tests stay
   Python.

## Branches and Storage
Decided by Jonathan on 2026-10-08, so old worktrees and their build output do
not pile up again.

- Besides `main`, at most two working branches exist at a time, counting local
  and remote together (for example the release branch and one lane). Each has
  at most one worktree. A third does not start until one is merged or deleted.
- Two releases are kept: the current one and the one before it. When a release
  is pushed, everything belonging to older releases is deleted: their merged
  branches (local and remote) and worktrees, their test environments
  (`~/.flexweek-ui-harness/venv-*`), and their rig runs and scratch folders
  under `~/.flexweek-ui-harness/scratch/`.
- Before deleting, the agent lists what will go, with sizes, and Jonathan
  approves the list. A branch with work that is not in `main` is never deleted
  without his word, and worktree records made from Windows are not pruned from
  Linux.

### Resources
The numbers the Machine Resources rules in AGENTS.md use for this project.
- Test queue: `fwtest`. Every desktop suite, gate, mutation run and rig goes
  through it, because they share `~/.qttest` and the hidden KWin session. Cargo
  and Gradle runs share neither, so they skip it but keep the caps below.
- Workers: the gate's default of 8, never more (14 broke the animation-timing
  tests). A whole gate peaked at about 9.4 GB of memory.
- Caps for heavy jobs: `systemd-run --user -p MemoryMax=10G -p CPUQuota=800%`
  for a gate, 6 GB for a video export; long gates run as their own
  `systemd-run` unit so a harness restart does not kill them.
- Watcher: until `fwtest` has one, check `free` and the load before a heavy job
  and keep watching while it runs; warn below 6 GB available or when swap
  climbs, stop the job below 3 GB.
- Runs only in CI: CodeQL, the Windows and Linux packaging and installer checks
  (`release-windows.yml` and `release-linux.yml` on GitHub Actions), the whole desktop suite, every mutation case and the
  rig. Locally, `fwtest gate --touched` runs the touched areas; a full local
  gate or rig run before a push is not required (Testing structure rule 7).
- Scratch folder: `~/.flexweek-ui-harness/scratch`.
- Silent switch for tests: `FLEXWEEK_SILENT=1`.
- Names `fwtest` watches for (do not reuse for helpers): `mutate.py`,
  `verify.py`, `drive.py`.
- Review limits: CodeRabbit skips pull requests over 100 files and needs a
  "@coderabbitai review" comment on this repo.
- After an engine change, rebuild the engine in the venv the desktop tests use
  (`maturin develop --release --manifest-path engine/py/Cargo.toml --features
  audit`), or they test the old one.
- The Windows git checkouts (`D:/` worktrees) touch this repo: never prune them
  from Linux, and leave Windows' line-ending noise alone.
- Android release key: `~/.config/flexweek-android/`, outside the repo and
  backed up; every APK is signed with it.

## Releases
Decided by Jonathan on 2026-10-20. These add to the Releases rules in AGENTS.md.

- Every Linux release package (the tar.gz and the AppImage) bundles the MCP
  helper `flexweek-mcp`, built in release mode from the same commit as the app.
  The Windows installers and the Android app do not carry it yet; they will
  when a helper applies there.
- The helper can be started from the installed package (for example
  `flexweek.appimage --mcp`, or a documented path inside it), and the release
  notes or docs say how.
- A release is not done until a smoke test confirms the packaged helper starts
  and answers a read-only request.
- CHANGELOG.md notes the MCP changes in each release.
- External tools such as Bori point at the packaged helper, never at
  `engine/target`.

## Acceptance Criteria
- [ ] Only-locked week solves to an identity schedule with 0 moves (T1).
- [ ] A single homework block with room to spare is placed, energy-matched where
      possible (T2).
- [ ] Test vs. reading contending for one slot: test placed, reading unplaced
      with `PRIORITY_PREEMPT` (T3).
- [ ] 6h of homework into 2h of free time: remainder unplaced with
      `NO_SLOT_LEFT` (T4).
- [ ] Deadline before the only free window: unplaced with `DEADLINE_MISS` (T5).
- [ ] A flexible block's domain excludes slots covered by a sport block (T6).
- [ ] The packed fixture reports `solve_ms < 150` (T7).
- [ ] A malformed, oversized or newer-version import file is refused without
      touching the account week.
- [ ] Two accounts independently create, solve, save and reload weeks.
- [ ] Sign-out hides private data; expired sessions cannot read/write/solve.
- [ ] A new account follows the device's light or dark setting, and a chosen
      Light or Dark theme is saved per account and returns after logging in.
- [ ] Failed saves preserve drafts; stale saves return a recoverable conflict.
- [ ] No output block overlaps another, and no flexible block starts after its
      deadline (property tests).
- [ ] First paint with no session is Sign in, with creating an account offered
      under it.
- [ ] A pomodoro parent cannot be stored with the chunks split from it.
- [ ] Marking a locked occurrence missed reshuffles remaining flexible work and
      leaves sleep intact.
- [ ] A student enters homework due next Tuesday at 11:59 p.m., works on it
      this week and next, ends a focus session without completing it, switches
      weeks without losing the timer, and undoes an accidental delete or replan.
- [ ] A student copies one practice occurrence, applies a fixed-time routine to
      next week with one holiday exception, carries unfinished homework once,
      and previews and restores an account-owned recovery point.
- [ ] A student recovers a forgotten password with a one-time code, sees which
      account and origin they are using, and previews a format-3 account file
      onto another signed-in account without exposing it to a third account.
- [ ] A new student can see what is due tomorrow, add homework, plan it, start
      it and mark it finished at 800px and 1280px, without a context menu or
      reading scheduling documentation.
- [ ] A student who is running late previews a 30-minute delay, accepts it, and
      undoes it in one step; spreading a project adds sessions only after a
      preview.
- [ ] Protected downtime, study hours and a day cutoff change where
      the solver places work without the client re-sending occupancy.
- [ ] A student opens Month, sees deadlines with planned and completed study
      time, and clicks a date to open Day view.
- [ ] A student drags a Month chip to another date and the block moves there
      with its time; dragging it past its due date is refused in words.
- [ ] A new account skips or finishes setup, and setup does not come back;
      quitting mid-way resumes on the same page.
- [ ] In Material, a student drags homework and blocks to a time on any day, a
      drop on another block's time is allowed and both show overlapped with an
      offset, and the drop refuses what the week calendar refuses, in the same
      words.
- [ ] Download names are `FlexWeek-Windows-x64-Setup.exe` (with
      `FlexWeek-Windows-x64.msi` for schools) and
      `FlexWeek-Linux-x86_64.tar.gz`.
- [ ] A judge can install the Windows or Linux download and follow the README.
- [ ] `fwtest gate` exits 0 (`ruff check .`, `mypy backend`, and
      `pytest -q` included).
- [ ] CHANGELOG.md updated for user-visible changes.
