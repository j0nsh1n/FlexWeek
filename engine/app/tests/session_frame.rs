//! The session's frame (P4 group 1): requests sent to the service on workers and their answers taken back,
//! as `desktop/native/client.py`'s `NativeClient` does them today. Expected words are the window's own
//! (client.py `_error`); the 30-second limit and the expiry rule are client.py's.

use std::sync::atomic::{AtomicBool, AtomicI64, AtomicU64, Ordering};
use std::sync::mpsc::{Receiver, RecvTimeoutError, Sender, channel};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use flexweek_app::session::frame::{Event, Frame, Host, Identity, Outcome, REQUEST_LIMIT_MS};
use flexweek_app::session::{Session, words};
use flexweek_service::accounts::{self, Entropy};
use flexweek_service::plans::Stopwatch;
use flexweek_testkit::{Counting, TestDb};
use serde_json::{Value, json};

const PASSWORD: &str = "a-long-test-password";

/// The computer as a test sets it: a steady clock moved by hand, the app's clock at Thursday 5 November
/// 2026 19:00, counting randomness, optionally a gate every worker waits at before it answers, and
/// optionally a fault that makes the work panic.
struct TestHost {
    steady: AtomicI64,
    draws: AtomicU64,
    gate: Option<Mutex<Receiver<()>>>,
    /// Told when a worker has started this host's work (just before the gate).
    entered: Option<Mutex<Sender<()>>>,
    broken: AtomicBool,
    /// The thread each request was answered on.
    answered_on: Mutex<Vec<std::thread::ThreadId>>,
}

impl Host for TestHost {
    fn steady_ms(&self) -> i64 {
        self.steady.load(Ordering::SeqCst)
    }
    fn request_clock(&self) -> (i64, String) {
        (1_793_905_200, "2026-11-05T19:00".into())
    }
    fn restore_token(&self) -> String {
        format!("{:016x}", self.draws.fetch_add(1, Ordering::SeqCst))
    }
    fn entropy(&self) -> Box<dyn Entropy + Send> {
        self.answered_on
            .lock()
            .unwrap()
            .push(std::thread::current().id());
        if let Some(entered) = &self.entered {
            let _ = entered.lock().unwrap().send(());
        }
        if let Some(gate) = &self.gate {
            let _ = gate.lock().unwrap().recv();
        }
        if self.broken.load(Ordering::SeqCst) {
            panic!("the test host broke on purpose");
        }
        Box::new(Counting(self.draws.fetch_add(1000, Ordering::SeqCst)))
    }
    fn stopwatch(&self) -> Stopwatch {
        Box::new(|| 0.0)
    }
}

/// Dropped in this order: the gate opens first, so no worker still waits at it once the test is over.
struct Rig {
    release: Option<Sender<()>>,
    frame: Frame,
    host: Arc<TestHost>,
    woken: Receiver<()>,
    _db: TestDb,
}

fn host(gate: Option<Receiver<()>>) -> Arc<TestHost> {
    Arc::new(TestHost {
        steady: AtomicI64::new(1_000),
        draws: AtomicU64::new(1),
        gate: gate.map(Mutex::new),
        entered: None,
        broken: AtomicBool::new(false),
        answered_on: Mutex::new(Vec::new()),
    })
}

fn waker() -> (Arc<dyn Fn() + Send + Sync>, Receiver<()>) {
    let (wake, woken) = channel();
    let wake = Mutex::new(wake);
    (
        Arc::new(move || {
            let _ = wake.lock().unwrap().send(());
        }),
        woken,
    )
}

fn rig(name: &str, gated: bool) -> Rig {
    let db = TestDb::new(name);
    let (release, gate) = channel();
    let host = host(gated.then_some(gate));
    let (wake, woken) = waker();
    let frame = Frame::new(db.path.clone(), host.clone(), wake);
    Rig {
        release: gated.then_some(release),
        frame,
        host,
        woken,
        _db: db,
    }
}

impl Rig {
    fn open_gate(&self, times: usize) {
        for _ in 0..times {
            self.release.as_ref().unwrap().send(()).unwrap();
        }
    }

    /// Waits for `count` answers to be made, then takes every event there is, one at a time.
    fn answers(&mut self, count: usize) -> Vec<Event> {
        for _ in 0..count {
            self.woken
                .recv_timeout(Duration::from_secs(20))
                .expect("a worker to answer");
        }
        std::iter::from_fn(|| self.frame.take_event()).collect()
    }

    fn sign_up(&mut self, name: &str) -> Value {
        let number = self
            .frame
            .request(
                "POST",
                "/api/auth/register",
                Some(&json!({ "username": name, "password": PASSWORD })),
            )
            .unwrap();
        match self.answers(1).as_slice() {
            [
                Event::Answered {
                    number: answered,
                    outcome: Outcome::Ok { status: 201, body },
                },
            ] if *answered == number => body.clone(),
            other => panic!("{other:?}"),
        }
    }

    fn sign_in_as(&mut self, made: &Value) {
        self.frame
            .set_account(Identity {
                id: made["id"].as_i64().unwrap(),
                username: made["username"].as_str().unwrap().into(),
            })
            .unwrap();
    }
}

fn failed(event: &Event) -> (u16, &str) {
    match event {
        Event::Answered {
            outcome: Outcome::Failed { status, message },
            ..
        } => (*status, message.as_str()),
        other => panic!("not a failure: {other:?}"),
    }
}

#[test]
fn a_request_is_answered_by_the_service_and_a_new_session_is_held() {
    let mut rig = rig("frame-answered", false);
    assert_eq!(rig.frame.token(), None);
    let made = rig.sign_up("ana");
    assert_eq!(made["username"], json!("ana"));
    assert_eq!(
        made["recovery_codes"].as_array().map(Vec::len),
        Some(accounts::RECOVERY_CODE_COUNT)
    );
    let token = rig
        .frame
        .token()
        .expect("the session sign-up started")
        .to_string();
    // The next request carries it: the service knows who asks.
    rig.sign_in_as(&made);
    rig.frame.request("GET", "/api/auth/me", None).unwrap();
    match rig.answers(1).as_slice() {
        [
            Event::Answered {
                outcome: Outcome::Ok { status: 200, body },
                ..
            },
        ] => assert_eq!(body["username"], json!("ana")),
        other => panic!("{other:?}"),
    }
    assert_eq!(rig.frame.token(), Some(token.as_str()));
    assert_eq!(rig.frame.waiting(), 0);
}

#[test]
fn signing_out_ends_the_session_held_and_its_empty_answer_reads_as_done() {
    let mut rig = rig("frame-sign-out", false);
    let made = rig.sign_up("ana");
    rig.sign_in_as(&made);
    rig.frame.request("POST", "/api/auth/logout", None).unwrap();
    assert_eq!(
        rig.answers(1),
        vec![Event::Answered {
            number: 2,
            outcome: Outcome::Ok {
                status: 204,
                body: json!({})
            }
        }]
    );
    assert_eq!(rig.frame.token(), None);
}

#[test]
fn an_answer_to_a_request_sent_before_signing_out_is_dropped() {
    let mut rig = rig("frame-dropped", true);
    let number = rig.frame.request("GET", "/api/auth/me", None).unwrap();
    rig.frame.reset();
    rig.open_gate(1);
    assert_eq!(rig.answers(1), vec![Event::Dropped { number }]);
    assert_eq!(rig.frame.waiting(), 0);
}

#[test]
fn a_session_started_by_an_answer_that_no_longer_counts_is_not_held() {
    let mut rig = rig("frame-dropped-token", true);
    rig.frame
        .request(
            "POST",
            "/api/auth/register",
            Some(&json!({ "username": "ana", "password": PASSWORD })),
        )
        .unwrap();
    rig.frame.adopt_session("kept-token-from-an-earlier-launch");
    rig.open_gate(1);
    rig.answers(1);
    assert_eq!(rig.frame.token(), Some("kept-token-from-an-earlier-launch"));
}

#[test]
fn what_the_window_does_with_one_answer_counts_before_the_next_is_read() {
    let mut rig = rig("frame-one-at-a-time", false);
    let first = rig.frame.request("GET", "/api/auth/me", None).unwrap();
    let second = rig.frame.request("GET", "/api/auth/me", None).unwrap();
    for _ in 0..2 {
        rig.woken.recv_timeout(Duration::from_secs(20)).unwrap();
    }
    let taken = rig.frame.take_event().unwrap();
    assert!(matches!(taken, Event::Answered { number, .. } if number == first || number == second));
    // The window signs out on the first answer: the second, sent before, no longer counts.
    rig.frame.reset();
    assert!(matches!(
        rig.frame.take_event(),
        Some(Event::Dropped { .. })
    ));
    assert_eq!(rig.frame.take_event(), None);
}

#[test]
fn a_request_past_its_limit_fails_as_unanswered_and_its_late_answer_is_dropped() {
    let mut rig = rig("frame-limit", true);
    let number = rig.frame.request("GET", "/api/auth/me", None).unwrap();
    assert_eq!(rig.frame.next_deadline(), Some(1_000 + REQUEST_LIMIT_MS));
    rig.host
        .steady
        .fetch_add(REQUEST_LIMIT_MS - 1, Ordering::SeqCst);
    assert_eq!(rig.frame.take_event(), None, "a millisecond early");
    rig.host.steady.fetch_add(1, Ordering::SeqCst);
    assert_eq!(
        rig.frame.take_event(),
        Some(Event::Answered {
            number,
            outcome: Outcome::Failed {
                status: 0,
                message: "FlexWeek didn't answer. Your changes may not have been saved. Try again."
                    .into()
            }
        })
    );
    assert_eq!(rig.frame.next_deadline(), None);
    rig.open_gate(1);
    assert_eq!(rig.answers(1), vec![], "the late answer says nothing");
}

#[test]
fn a_late_answer_starting_a_session_after_the_limit_is_not_held() {
    let mut rig = rig("frame-limit-token", true);
    rig.frame
        .request(
            "POST",
            "/api/auth/register",
            Some(&json!({ "username": "ana", "password": PASSWORD })),
        )
        .unwrap();
    rig.host
        .steady
        .fetch_add(REQUEST_LIMIT_MS, Ordering::SeqCst);
    assert_eq!(failed(&rig.frame.take_event().unwrap()).0, 0);
    rig.open_gate(1);
    rig.answers(1);
    assert_eq!(rig.frame.token(), None);
}

#[test]
fn a_request_past_its_limit_after_signing_out_is_dropped_not_failed() {
    let mut rig = rig("frame-limit-stale", true);
    let number = rig.frame.request("GET", "/api/auth/me", None).unwrap();
    rig.frame.reset();
    rig.host
        .steady
        .fetch_add(REQUEST_LIMIT_MS, Ordering::SeqCst);
    assert_eq!(rig.frame.take_event(), Some(Event::Dropped { number }));
}

#[test]
fn a_401_for_a_signed_in_account_says_the_session_ended_but_a_wrong_answer_does_not() {
    let mut rig = rig("frame-expired", false);
    let made = rig.sign_up("ana");
    let other = rig.sign_up("bea");
    rig.frame.reset();
    // Signed out, a 401 is only a refusal.
    rig.frame.request("GET", "/api/auth/me", None).unwrap();
    let events = rig.answers(1);
    assert_eq!(events.len(), 1, "{events:?}");
    assert_eq!(failed(&events[0]), (401, words::SIGN_IN_AGAIN));
    // Signed in, with no session the service knows: the session ended.
    rig.sign_in_as(&made);
    rig.frame.request("GET", "/api/auth/me", None).unwrap();
    let events = rig.answers(1);
    assert_eq!(events.len(), 2, "{events:?}");
    assert_eq!(failed(&events[0]).0, 401);
    assert_eq!(events[1], Event::Expired);
    // Signed in, a wrong password or recovery code is a wrong answer, not an ended session.
    let wrong = [
        (
            "/api/auth/login",
            json!({ "username": "ana", "password": "not-the-password!" }),
            words::SIGN_IN_WRONG,
        ),
        (
            "/api/auth/recover",
            json!({
                "username": "ana",
                "code": other["recovery_codes"][0],
                "password": "a-new-long-password"
            }),
            words::WRONG_RECOVERY_CODE,
        ),
    ];
    for (path, body, said) in wrong {
        rig.frame.request("POST", path, Some(&body)).unwrap();
        let events = rig.answers(1);
        assert_eq!(events.len(), 1, "{path}: {events:?}");
        assert_eq!(failed(&events[0]), (401, said), "{path}");
    }
    // "Incorrect password" needs a session: changing the password with the wrong current one.
    rig.frame
        .request(
            "POST",
            "/api/auth/login",
            Some(&json!({ "username": "ana", "password": PASSWORD })),
        )
        .unwrap();
    rig.answers(1);
    rig.frame
        .request(
            "POST",
            "/api/auth/password",
            Some(&json!({
                "current_password": "not-the-password!",
                "new_password": "a-new-long-password"
            })),
        )
        .unwrap();
    let events = rig.answers(1);
    assert_eq!(events.len(), 1, "{events:?}");
    assert_eq!(failed(&events[0]), (401, words::WRONG_PASSWORD));
}

#[test]
fn a_session_end_is_not_said_when_the_window_signed_out_on_that_answer() {
    let mut rig = rig("frame-expired-handled", false);
    let made = rig.sign_up("ana");
    rig.frame.reset();
    rig.sign_in_as(&made);
    rig.frame.request("POST", "/api/auth/logout", None).unwrap();
    rig.woken.recv_timeout(Duration::from_secs(20)).unwrap();
    assert_eq!(failed(&rig.frame.take_event().unwrap()).0, 401);
    // Signing out on a failed sign-out, as the window does: the ended session is already handled.
    rig.frame.reset();
    assert_eq!(rig.frame.take_event(), None);
}

/// A window that takes one answer per turn asks right after it whether that answer ended the session: told
/// once, and not after the window signed out on it.
#[test]
fn the_end_of_the_session_can_be_asked_for_with_the_answer_that_said_it() {
    let mut rig = rig("frame-expiry-asked", false);
    let made = rig.sign_up("ana");
    rig.frame.reset();
    rig.sign_in_as(&made);
    for sign_out_first in [false, true] {
        rig.frame.request("POST", "/api/auth/logout", None).unwrap();
        rig.woken.recv_timeout(Duration::from_secs(20)).unwrap();
        assert_eq!(failed(&rig.frame.take_event().unwrap()).0, 401);
        if sign_out_first {
            rig.frame.reset();
            assert!(!rig.frame.take_expiry());
        } else {
            assert!(rig.frame.take_expiry());
            assert!(!rig.frame.take_expiry(), "told twice");
        }
        assert_eq!(rig.frame.take_event(), None, "told again as an event");
        rig.sign_in_as(&made);
    }
}

#[test]
fn a_failure_inside_a_worker_is_a_server_error_and_the_workers_carry_on() {
    let mut rig = rig("frame-panic", false);
    rig.host.broken.store(true, Ordering::SeqCst);
    let broken = flexweek_app::session::frame::WORKERS + 1;
    for _ in 0..broken {
        rig.frame.request("GET", "/api/auth/me", None).unwrap();
    }
    let events = rig.answers(broken);
    assert_eq!(events.len(), broken, "{events:?}");
    for event in &events {
        assert_eq!(
            failed(event),
            (500, "FlexWeek couldn't finish that action. Try again.")
        );
    }
    rig.host.broken.store(false, Ordering::SeqCst);
    rig.sign_up("ana");
}

/// The frame goes while its work is under way: the answer goes nowhere and no one is woken. The waker is
/// let go of once the work ends, so the test hears "disconnected", never a wake.
#[test]
fn a_frame_that_goes_away_while_its_work_is_under_way_wakes_no_one() {
    let db = TestDb::new("frame-gone");
    let (release, gate) = channel();
    let (entered_tx, entered) = channel();
    let host = Arc::new(TestHost {
        steady: AtomicI64::new(1_000),
        draws: AtomicU64::new(1),
        gate: Some(Mutex::new(gate)),
        entered: Some(Mutex::new(entered_tx)),
        broken: AtomicBool::new(false),
        answered_on: Mutex::new(Vec::new()),
    });
    let (wake, woken) = waker();
    let mut frame = Frame::new(db.path.clone(), host, wake);
    frame.request("GET", "/api/auth/me", None).unwrap();
    entered
        .recv_timeout(Duration::from_secs(20))
        .expect("a worker to start the work");
    drop(frame);
    release.send(()).unwrap();
    assert_eq!(
        woken.recv_timeout(Duration::from_secs(20)),
        Err(RecvTimeoutError::Disconnected)
    );
}

#[test]
fn work_not_started_when_the_frame_goes_is_skipped() {
    let db = TestDb::new("frame-skipped");
    let workers = flexweek_app::session::frame::WORKERS;
    let mut holding = rig("frame-skipped-holding", true);
    for _ in 0..workers {
        holding.frame.request("GET", "/api/auth/me", None).unwrap();
    }
    let gone_host = host(None);
    let (wake, woken) = waker();
    let mut gone = Frame::new(db.path.clone(), gone_host.clone(), wake);
    gone.request("GET", "/api/auth/me", None).unwrap();
    let asked = gone_host.draws.load(Ordering::SeqCst);
    drop(gone);
    holding.open_gate(workers);
    holding.answers(workers);
    // Its work was taken from the queue and let go of without waking anyone.
    assert_eq!(
        woken.recv_timeout(Duration::from_secs(20)),
        Err(RecvTimeoutError::Disconnected)
    );
    assert_eq!(
        gone_host.draws.load(Ordering::SeqCst),
        asked,
        "the gone frame's work ran"
    );
}

/// A window whose `wake` fails loses no worker: more such answers than there are workers, then an ordinary
/// request is still answered.
#[test]
fn a_wake_that_fails_loses_no_worker() {
    let db = TestDb::new("frame-wake-fails");
    let woke = Arc::new(AtomicU64::new(0));
    let counted = Arc::clone(&woke);
    let mut frame = Frame::new(
        db.path.clone(),
        host(None),
        Arc::new(move || {
            counted.fetch_add(1, Ordering::SeqCst);
            panic!("the window's wake failed on purpose");
        }),
    );
    let failing = flexweek_app::session::frame::WORKERS + 1;
    for _ in 0..failing {
        frame.request("GET", "/api/auth/me", None).unwrap();
    }
    let mut rig = rig("frame-wake-fails-after", false);
    rig.sign_up("ana");
    // The sign-up waited in the queue behind all five, so at least two workers had already failed their wake
    // and gone on (the fifth and the sign-up each needed a worker that had finished one).
    assert!(
        woke.load(Ordering::SeqCst) >= 2,
        "the wakes did not fail, so the test says nothing"
    );
}

#[test]
fn an_account_needs_an_id_and_a_name_and_signing_in_starts_a_new_epoch() {
    let mut rig = rig("frame-account", false);
    for (id, username) in [(0, "ana"), (-3, "ana"), (4, "")] {
        assert_eq!(
            rig.frame.set_account(Identity {
                id,
                username: username.into()
            }),
            Err("An account needs a valid id and username.".into())
        );
    }
    assert_eq!((rig.frame.epoch(), rig.frame.account()), (0, None));
    rig.frame
        .set_account(Identity {
            id: 4,
            username: "ana".into(),
        })
        .unwrap();
    assert_eq!(rig.frame.epoch(), 1);
    rig.frame.adopt_session("kept");
    assert_eq!(
        (rig.frame.epoch(), rig.frame.account(), rig.frame.token()),
        (2, None, Some("kept"))
    );
    rig.frame.reset();
    assert_eq!((rig.frame.epoch(), rig.frame.token()), (3, None));
}

#[test]
fn answers_come_back_under_their_own_numbers() {
    let mut rig = rig("frame-numbers", false);
    let numbers: Vec<u64> = (0..6)
        .map(|_| rig.frame.request("GET", "/api/auth/me", None).unwrap())
        .collect();
    assert_eq!(numbers, vec![1, 2, 3, 4, 5, 6]);
    let mut answered: Vec<u64> = rig
        .answers(6)
        .into_iter()
        .map(|event| match event {
            Event::Answered { number, .. } => number,
            other => panic!("{other:?}"),
        })
        .collect();
    answered.sort_unstable();
    assert_eq!(answered, numbers);
}

#[test]
fn a_request_the_window_should_never_make_is_refused_and_nothing_is_sent() {
    let mut rig = rig("frame-refused", false);
    for path in [
        "/apix",
        "api/auth/me",
        "http://example.org/api/auth/me",
        "/api/../auth",
        "/api/%2e%2e/auth",
        "/api/.",
        "/api/%2e",
        "/api//auth",
        "/api/a\\b",
        "/api/a%5Cb",
        "/api/a#b",
        "/api/a b",
        "/api/a\u{7f}",
        "/api/a\n",
        "/api/a\t",
        "/api/a\0",
        "/api/%2F/me",
    ] {
        assert_eq!(
            rig.frame.request("GET", path, None),
            Err("Only relative /api/ requests are allowed.".into()),
            "{path:?}"
        );
    }
    assert_eq!(
        rig.frame.request("TRACE", "/api/auth/me", None),
        Err("Unsupported API request method.".into())
    );
    assert_eq!(
        rig.frame
            .request("POST", "/api/auth/login", Some(&json!([1]))),
        Err("API request bodies must be JSON objects.".into())
    );
    assert_eq!(rig.frame.waiting(), 0);
    // The same rules let an ordinary path through, as Python's unquote reads it: a query is not a path,
    // and a `%` without two hex digits is only a `%`.
    for path in [
        "/api/auth/me",
        "/api/week?start=2026-11-02",
        "/api/assignments/a%20b",
        "/api/a?b=..",
        "/api/a?b=c\\d",
        "/api/%",
        "/api/%2",
        "/api/%ZZ",
        "/api/%%2e%2e",
        "/api/%FF",
    ] {
        assert!(rig.frame.request("get", path, None).is_ok(), "{path}");
    }
}

#[test]
fn the_words_for_each_failure_are_the_windows() {
    let cases: [(u16, Value, &str); 12] = [
        (
            0,
            Value::Null,
            "FlexWeek didn't answer. Your changes may not have been saved. Try again.",
        ),
        (
            401,
            json!("Incorrect password"),
            "Wrong password. Try again.",
        ),
        (
            401,
            json!("Incorrect username or password"),
            "Wrong username or password. Try again, or choose Forgot password.",
        ),
        (
            409,
            json!("Username unavailable"),
            "That username is taken. Try another.",
        ),
        (
            401,
            json!("Incorrect username or recovery code"),
            "Wrong username or recovery code. Each code works once; try another one.",
        ),
        (
            401,
            json!("Your session ended. Sign in again."),
            "Your session ended. Sign in again.",
        ),
        (
            401,
            json!("Please sign in"),
            "Sign in again. If you were signing in, check your username and password.",
        ),
        (
            422,
            json!([{ "loc": ["body", "new_password"], "msg": "short" }]),
            "At least 12 characters.",
        ),
        (
            422,
            json!([{ "loc": ["body", "Username"] }]),
            "Use 3 to 32 letters, numbers or underscores, with no spaces.",
        ),
        (
            422,
            json!([{ "loc": ["body", "title"] }]),
            "FlexWeek hit a problem and didn't save that. Try again, and if it keeps happening, use Report a problem in Settings > Computer.",
        ),
        (
            503,
            Value::Null,
            "FlexWeek can't open its saved data right now. Keep your changes and try again in a minute.",
        ),
        (
            418,
            Value::Null,
            "FlexWeek couldn't finish that action. Try again.",
        ),
    ];
    for (status, detail, said) in cases {
        let detail = (!detail.is_null()).then_some(&detail);
        assert_eq!(
            words::error_words(status, detail),
            said,
            "{status} {detail:?}"
        );
    }
}

#[test]
fn the_session_answers_in_json_text() {
    let db = TestDb::new("frame-json");
    let (wake, woken) = waker();
    let mut session = Session::new(db.path.clone(), host(None), wake);
    let sent: Value = serde_json::from_str(&session.send(
        r#"{"cmd":"request","method":"POST","path":"/api/auth/register","body":{"username":"ana","password":"a-long-test-password"}}"#,
    ))
    .unwrap();
    assert_eq!(sent, json!({ "number": 1, "ok": true }));
    let frame: Value = serde_json::from_str(&session.view("frame")).unwrap();
    assert_eq!(frame["waiting"], json!(1));
    assert_eq!(frame["next_deadline"], json!(1_000 + REQUEST_LIMIT_MS));
    for (command, error) in [
        (
            r#"{"cmd":"request","method":"GET","path":"/x"}"#,
            "Only relative /api/ requests are allowed.",
        ),
        (r#"{"cmd":"fly"}"#, "no command called Some(\"fly\")"),
        (r#"{"cmd":"set_account","id":"4"}"#, "id is a whole number"),
    ] {
        let refused: Value = serde_json::from_str(&session.send(command)).unwrap();
        assert_eq!(refused, json!({ "ok": false, "error": error }), "{command}");
    }
    let unreadable: Value = serde_json::from_str(&session.send("{not json")).unwrap();
    assert_eq!(unreadable["ok"], json!(false));
    woken.recv_timeout(Duration::from_secs(20)).unwrap();
    let event: Value = serde_json::from_str(&session.take_event()).unwrap();
    assert_eq!(event["kind"], json!("answer"));
    assert_eq!(event["number"], json!(1));
    assert_eq!(event["ok"], json!(true));
    assert_eq!(event["status"], json!(201));
    assert_eq!(session.take_event(), "null");
    let id = event["body"]["id"].as_i64().unwrap();
    let set: Value = serde_json::from_str(
        &session.send(&json!({ "cmd": "set_account", "id": id, "username": "ana" }).to_string()),
    )
    .unwrap();
    assert_eq!(set, json!({ "ok": true }));
    let frame: Value = serde_json::from_str(&session.view("frame")).unwrap();
    assert_eq!(frame["account"], json!({ "id": id, "username": "ana" }));
    assert_eq!(frame["epoch"], json!(1));
    assert!(frame["token"].is_string());
    assert_eq!(frame["waiting"], json!(0));
    assert_eq!(frame["next_deadline"], Value::Null);
    assert_eq!(
        serde_json::from_str::<Value>(&session.send(r#"{"cmd":"adopt_session","token":"kept"}"#))
            .unwrap(),
        json!({ "ok": true })
    );
    let frame: Value = serde_json::from_str(&session.view("frame")).unwrap();
    assert_eq!(
        (&frame["account"], &frame["token"], &frame["epoch"]),
        (&Value::Null, &json!("kept"), &json!(2))
    );
    session.send(r#"{"cmd":"reset"}"#);
    let frame: Value = serde_json::from_str(&session.view("frame")).unwrap();
    assert_eq!(
        (&frame["token"], &frame["epoch"]),
        (&Value::Null, &json!(3))
    );
    let unknown: Value = serde_json::from_str(&session.view("moon")).unwrap();
    assert_eq!(unknown, json!({ "error": "no view called \"moon\"" }));
}

/// The light app's frame answers each request on the thread that sends it, and still wakes the window (which
/// then takes the answer on its next turn); a worker answers the same request otherwise.
#[test]
fn an_inline_frame_answers_on_the_senders_thread_and_still_wakes() {
    let mut inline = rig("frame-inline", false);
    inline.frame.answer_inline();
    let number = inline
        .frame
        .request(
            "POST",
            "/api/auth/register",
            Some(&json!({ "username": "ana", "password": PASSWORD })),
        )
        .unwrap();
    assert_eq!(
        *inline.host.answered_on.lock().unwrap(),
        vec![std::thread::current().id()]
    );
    assert!(inline.woken.try_recv().is_ok(), "the window was not woken");
    assert!(matches!(
        inline.frame.take_event(),
        Some(Event::Answered { number: answered, outcome: Outcome::Ok { status: 201, .. } }) if answered == number
    ));
    let mut pooled = rig("frame-not-inline", false);
    pooled.sign_up("ana");
    assert_ne!(
        *pooled.host.answered_on.lock().unwrap(),
        vec![std::thread::current().id()]
    );
}

const APP_BUG_WORDS: &str = "FlexWeek hit a problem and didn't save that. Try again, and if it keeps happening, use Report a problem in Settings > Computer.";

#[test]
fn mapped_refusal_reasons_say_plain_student_words() {
    let cases: &[(u16, Value, &str)] = &[
        (
            422,
            json!("New password must be different"),
            "Your new password has to be different from your current one.",
        ),
        (
            422,
            json!("An account holds at most 50 routines"),
            "You can have up to 50 routines. Delete one to add another.",
        ),
        (
            422,
            json!("completed assignments cannot be spread"),
            "This homework is already done, so there's nothing to spread out.",
        ),
        (
            422,
            json!("assignment_id must name an assignment of this account"),
            "This homework was deleted on another device. FlexWeek reloaded your week; try again.",
        ),
        (
            422,
            json!([{ "loc": ["body", "work_windows"], "msg": "bad window" }]),
            "Check the days and times of your study hours and protected time.",
        ),
        (
            422,
            json!([{ "loc": ["body", "protected_windows"], "msg": "bad window" }]),
            "Check the days and times of your study hours and protected time.",
        ),
        (
            422,
            json!("An account holds at most 1000 assignments"),
            "You can have up to 1,000 homework items. Delete one to add another.",
        ),
        (
            422,
            json!(
                "FlexWeek keeps at most 200 weekly blocks (School, activities and weekly fixed times) in one account. Delete one before adding another."
            ),
            "FlexWeek keeps at most 200 weekly blocks (School, activities and weekly fixed times) in one account. Delete one before adding another.",
        ),
        (
            422,
            json!(
                "That change leaves no days, so nothing changed. To remove it, choose Delete instead."
            ),
            "That change leaves no days, so nothing changed. To remove it, choose Delete instead.",
        ),
        (
            422,
            json!("Until can't be before the day this change starts."),
            "Until can't be before the day this change starts.",
        ),
        (
            409,
            json!("This week changed on another device. Reload before saving."),
            "This week changed on another device. Reload before saving.",
        ),
        (
            409,
            json!("This homework changed on another device. Reload before saving."),
            "This homework changed on another device. Reload before saving.",
        ),
        (
            409,
            json!("This routine changed on another device. Reload before saving."),
            "This routine changed on another device. Reload before saving.",
        ),
        (
            409,
            json!("This preview is out of date. Preview the saved copy again before restoring."),
            "This preview is out of date. Preview the saved copy again before restoring.",
        ),
        (
            409,
            json!("This preview is out of date. Preview the file again before importing."),
            "This preview is out of date. Preview the file again before importing.",
        ),
        (
            413,
            json!("This account is larger than the 256 KiB transfer limit."),
            "This account is larger than the 256 KiB transfer limit.",
        ),
    ];
    for (status, detail, expected) in cases {
        assert_eq!(
            words::error_words(*status, Some(detail)),
            *expected,
            "status {status} detail {detail}"
        );
    }
}

#[test]
fn bug_only_refusals_use_the_report_a_problem_fallback() {
    let cases: &[(u16, Value)] = &[
        (
            422,
            json!("Invalid input. Check field lengths, times and required values."),
        ),
        (
            422,
            json!("week_start must be a Monday from 2000-01-03 through 2099-12-28, or 1999-12-27"),
        ),
        (
            422,
            json!("date must be YYYY-MM-DD between 2000-01-01 and 2099-12-31"),
        ),
        (
            422,
            json!("month must be YYYY-MM between 2000-01 and 2099-12"),
        ),
        (422, json!("revision is required")),
        (422, json!("assignment id in the path and body must match")),
        (422, json!("routine id in the path and body must match")),
        // The app's own sentence, never sent by the service: it is not a mapped reason.
        (
            422,
            json!("Check the days and times in Study hours and Protected time."),
        ),
        (422, json!("a Monday week has one revision")),
        (
            422,
            json!(r#"Two blocks in this week share the id "blk-1". Each block needs its own id."#),
        ),
        (
            422,
            json!(
                "A change to a repeating block names School, a Setup activity or a weekly fixed time, a from_date written YYYY-MM-DD, and only title, category, start, duration_min and until to set"
            ),
        ),
        (
            422,
            json!("A new repeating block needs a title, a start, a length and at least one day"),
        ),
        (
            422,
            json!([{ "loc": ["body", "title"], "msg": "title required" }]),
        ),
        (
            409,
            json!("This operation was already used with different data."),
        ),
        (400, json!("unexpected bad request")),
    ];
    for (status, detail) in cases {
        assert_eq!(
            words::error_words(*status, Some(detail)),
            APP_BUG_WORDS,
            "status {status} detail {detail}"
        );
    }
}

#[test]
fn invalid_input_on_auth_routes_says_field_words_not_the_app_bug_line() {
    let invalid = json!("Invalid input. Check field lengths, times and required values.");
    let recovery = "That recovery code isn't the right length. Check it and try again.";
    let username = "Use 3 to 32 letters, numbers or underscores, with no spaces.";
    for (path, expected) in [
        ("/api/auth/recover", recovery),
        ("/api/auth/login", username),
        ("/api/auth/register", username),
    ] {
        assert_eq!(
            words::error_words_for(422, Some(&invalid), Some(path)),
            (expected, false),
            "{path}"
        );
    }
    // Other routes still treat the same sentence as an app bug.
    assert_eq!(
        words::error_words_for(422, Some(&invalid), Some("/api/week")),
        (APP_BUG_WORDS, true)
    );
}

#[test]
fn no_raw_service_detail_ever_reaches_the_words() {
    let sentinel = "RAW_INTERNAL_DETAIL_SENTINEL_7f3a";
    let payloads = [
        json!(sentinel),
        json!({ "reason": sentinel }),
        json!([{ "loc": ["body", "unknown_field"], "msg": sentinel, "input": sentinel }]),
        json!([{ "loc": ["body", "password"], "msg": sentinel, "input": sentinel }]),
        json!([{ "loc": ["body", "username"], "msg": sentinel, "input": sentinel }]),
        json!([{ "loc": ["body", "work_windows"], "msg": sentinel, "input": sentinel }]),
    ];
    for status in [0_u16, 400, 401, 403, 404, 409, 413, 422, 429, 500, 503] {
        for detail in &payloads {
            let said = words::error_words(status, Some(detail));
            assert!(
                !said.contains(sentinel),
                "raw detail leaked for status {status} detail {detail}: {said}"
            );
        }
    }
}

fn expect_failed(frame: &mut Frame, method: &str, path: &str, body: Option<Value>, expected: &str) {
    let number = frame.request(method, path, body.as_ref()).unwrap();
    match frame.take_event() {
        Some(Event::Answered {
            number: answered,
            outcome: Outcome::Failed { message, .. },
        }) if answered == number => assert_eq!(message, expected, "{method} {path}"),
        other => panic!("expected Failed for {method} {path}, got {other:?}"),
    }
}

#[test]
fn frame_turns_live_service_refusals_into_plain_words() {
    let mut rig = rig("frame-live-refusals", false);
    rig.frame.answer_inline();
    rig.sign_up("ana");

    expect_failed(
        &mut rig.frame,
        "POST",
        "/api/auth/password",
        Some(json!({ "current_password": PASSWORD, "new_password": PASSWORD })),
        "Your new password has to be different from your current one.",
    );
    expect_failed(
        &mut rig.frame,
        "POST",
        "/api/account-import/preview",
        Some(json!({ "snapshot": { "format": 3, "weeks": "broken" } })),
        "This backup file is damaged and can't be imported. Nothing was changed.",
    );
    expect_failed(
        &mut rig.frame,
        "POST",
        "/api/account-import",
        Some(
            json!({ "snapshot": { "format": 3, "weeks": "broken" }, "state_token": "tok", "operation_id": "op-1" }),
        ),
        "This backup file is damaged and can't be imported. Nothing was changed.",
    );
    expect_failed(
        &mut rig.frame,
        "PUT",
        "/api/preferences",
        Some(json!({ "work_windows": [{ "days": [99], "start": "16:00", "end": "18:00" }] })),
        "Check the days and times of your study hours and protected time.",
    );

    // Save a completed homework, then ask to spread it out.
    let saved = rig
        .frame
        .request(
            "PUT",
            "/api/assignments/hw-done",
            Some(&json!({
                "id": "hw-done",
                "title": "Essay",
                "due": "2026-10-18T17:00",
                "estimate_min": 60,
                "completed": true,
                "completed_at": "2026-10-12T10:00",
                "revision": 0,
            })),
        )
        .unwrap();
    assert!(matches!(
        rig.frame.take_event(),
        Some(Event::Answered { number, outcome: Outcome::Ok { .. } }) if number == saved
    ));
    expect_failed(
        &mut rig.frame,
        "POST",
        "/api/assignments/hw-done/spread",
        Some(json!({ "session_min": 30, "from_date": "2026-10-12" })),
        "This homework is already done, so there's nothing to spread out.",
    );

    // A shape the screens never send gets the bug-only fallback, never the raw detail.
    expect_failed(
        &mut rig.frame,
        "GET",
        "/api/day?date=not-a-date",
        None,
        APP_BUG_WORDS,
    );
}

#[test]
fn error_words_for_distinguishes_route_refusals_and_app_bug_flag() {
    let invalid = json!("Invalid input. Check field lengths, times and required values.");
    assert_eq!(
        words::error_words_for(422, Some(&invalid), Some("/api/account-import/preview")),
        (
            "This backup file is damaged and can't be imported. Nothing was changed.",
            false
        )
    );
    assert_eq!(
        words::error_words_for(422, Some(&invalid), Some("/api/account-import")),
        (
            "This backup file is damaged and can't be imported. Nothing was changed.",
            false
        )
    );
    assert_eq!(
        words::error_words_for(
            422,
            Some(&json!(
                r#"Two blocks in this week share the id "dup". Each block needs its own id."#
            )),
            Some("/api/account-import"),
        ),
        (
            "This backup file is damaged and can't be imported. Nothing was changed.",
            false
        )
    );
    assert_eq!(
        words::error_words_for(422, Some(&invalid), Some("/api/preferences")),
        (
            "Check the days and times of your study hours and protected time.",
            false
        )
    );
    for route in [
        "/api/auth/password",
        "/api/auth/recovery-codes",
        "/api/account-export",
        "/api/auth/account",
    ] {
        assert_eq!(
            words::error_words_for(422, Some(&invalid), Some(route)),
            ("Type your password (at least 12 characters).", false),
            "{route}"
        );
    }
    assert_eq!(
        words::error_words_for(422, Some(&invalid), Some("/api/week")),
        (APP_BUG_WORDS, true)
    );
    assert_eq!(
        words::error_words_for(
            409,
            Some(&json!(
                "This operation was already used with different data."
            )),
            Some("/api/changes"),
        ),
        (APP_BUG_WORDS, true)
    );
    assert_eq!(
        words::error_words_for(400, Some(&json!("bad")), Some("/api/week")),
        (APP_BUG_WORDS, true)
    );
}
