"""Two browser contexts, a simulated HA transport and the real SQLite repository."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "family_tracker"
pkg = ModuleType("browser_repository")
pkg.__path__ = [str(COMPONENT)]
sys.modules[pkg.__name__] = pkg
from browser_repository.storage import ProfileStore, StorageError  # noqa: E402

SHELL = """<!doctype html><html lang="fr"><meta name="viewport" content="width=device-width">
<title>Family Tracker</title><style>body{margin:0;background:#f5f7fa}</style>
<body><family-tracker-card></family-tracker-card></body></html>"""
BOOT = """([language,dark])=>{
 document.documentElement.lang=language;
 document.body.style.background=dark?'#111a21':'#f5f7fa';
 window.card=document.querySelector('family-tracker-card');
 window.calls=[];
 window.connect=(connected=true,admin=true)=>card.hass={connected,language,
 user:{id:admin?'test':'guest',is_admin:admin},themes:{darkMode:dark},config:{time_zone:'America/Toronto'},
 callApi:async (method,path,msg)=>{
  if(method!=='POST'||path!=='family_tracker')throw Error();
  if(!admin&&!window.allowed)throw {status_code:403};
  calls.push(msg.service);
  if(window.hold)await new Promise(resolve=>window.release=resolve);
  const r=await transport(msg);
  if(window.drop&&msg.service_data.request_id){window.drop=false;throw Error()}
  if(r.error)throw {translation_key:r.error};
  return r;
 }};
 card.setConfig({type:'custom:family-tracker-card'});connect();
}"""


def action(page, key):
    return page.locator('[data-action="' + key + '"]')


def ready(page):
    page.wait_for_function("window.card && !card.fetching && !card.busy && !card.modal.open")


def tap(page, key):
    action(page, key).click()
    ready(page)


def check_size(page):
    assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth &&
      [...card.shadowRoot.querySelectorAll('button,input,select')].filter(b=>b.offsetWidth)
       .every(b=>b.offsetWidth>=44&&b.offsetHeight>=44&&
         (b.tagName!=='BUTTON'||b.textContent.trim()||b.getAttribute('aria-label')))""")


def exercise(browser, store, output):
    errors = []

    def transport(msg):
        try:
            return {
                "response": store.execute(msg["service"], msg["service_data"], "America/Toronto")
            }
        except StorageError as err:
            return {"error": err.code}

    def phone(width, language, dark):
        p = browser.new_context(
            viewport={"width": width, "height": 812}, has_touch=True, timezone_id="America/Toronto"
        ).new_page()
        p.set_default_timeout(5000)
        p.on("pageerror", lambda err: errors.append(str(err)))
        p.route("**/*", lambda route: route.fulfill(body=SHELL, content_type="text/html"))
        p.expose_function("transport", transport)
        p.goto("https://family.test/")
        p.add_script_tag(path=str(COMPONENT / "family-tracker.js"))
        p.evaluate(BOOT, [language, dark])
        ready(p)
        return p

    pid, other = [
        store.execute("create_profile", {"label": name})["profile"]["id"]
        for name in ("Démo A", "Demo B")
    ]
    now = datetime.now(UTC)

    def seed(name, minutes, **data):
        return store.execute(
            name,
            dict(
                profile_id=pid,
                request_id=str(minutes),
                at=(now - timedelta(minutes=minutes)).isoformat(),
                **data,
            ),
        )["event"]

    for i in range(3):
        seed("add_bottle", 60 + 125 * i, milk_type="breast", volume_ml=80)
        seed("add_diaper", 30 + 120 * i, contents="both")
    seed("start_nursing", 100, side="left", end_at=(now - timedelta(minutes=90)).isoformat())
    seed("start_sleep", 18)
    a = phone(375, "fr-CA", False)
    b = phone(360, "en", True)
    action(b, "language").click()
    b.evaluate("connect()")
    expect(b.locator("#profile")).to_have_attribute("aria-label", "Profil")
    action(b, "language").click()
    b.evaluate("card.setConfig({language:'fr'})")
    expect(b.locator("#profile")).to_have_attribute("aria-label", "Profil")
    b.evaluate("card.setConfig({})")
    expect(b.locator("#profile")).to_have_attribute("aria-label", "Profile")
    tap(a, "pick:0")
    tap(b, "pick:0")
    for page, name in ((a, "mobile-fr"), (b, "mobile-en")):
        check_size(page)
        expect(action(page, "tab:health")).to_have_text("Santé" if page == a else "Health")
        page.keyboard.press("Tab")
        assert page.evaluate("card.shadowRoot.activeElement.matches(':focus-visible')")
        assert page.locator("time").inner_text().startswith("00:18:")
        if output:
            page.screenshot(path=output / (name + ".png"), full_page=True)
    if output:
        a.set_viewport_size({"width": 1000, "height": 640})
        a.screenshot(path=output / "desktop.png", full_page=True)
        a.set_viewport_size({"width": 375, "height": 812})
    a.set_viewport_size({"width": 320, "height": 730})
    check_size(a)
    a.set_viewport_size({"width": 375, "height": 812})
    action(a, "manage").click()
    action(a, "archive_profile:0").click()
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.get_by_role("alert")).to_contain_text("Terminez les activités")
    tap(a, "sleep")
    tap(a, "left")
    tap(b, "refresh")
    tap(a, "right")
    tap(b, "left")
    expect(b.get_by_role("alert")).to_contain_text("Session changed")
    tap(b, "right")
    assert store.execute("care_summary", dict(profile_id=pid))["latest"]["nursing"]["end_utc"]
    a.evaluate("connect(false)")
    expect(a.get_by_role("alert")).to_contain_text("Hors connexion")
    a.evaluate("connect(true)")
    ready(a)
    a.evaluate(
        "window.hold=true;window.drop=true;"
        "const x=card.shadowRoot.querySelector('[data-action=both]');x.click();x.click()"
    )
    expect(a.get_by_role("status")).to_contain_text("Enregistrement")
    assert a.evaluate("calls.filter(n=>n==='add_diaper').length") == 1
    a.evaluate("window.hold=false;release()")
    ready(a)
    tap(a, "retry")
    assert store.execute("care_summary", dict(profile_id=pid))["last_24h"]["diaper_count"] == 4
    b.locator("#profile").select_option(other)
    ready(b)
    assert b.evaluate("card.pid===card.profiles[1].id && !card.data.last_feed")
    tap(b, "mode")
    expect(action(b, "feeding")).to_be_visible()
    expect(action(b, "sleep_start")).to_be_visible()
    check_size(b)
    for contents in ("urine", "stool", "both"):
        tap(b, contents)
        assert b.evaluate("card.data.latest.diaper.contents") == contents
    assert b.evaluate("card.data.last_24h.diaper_count") == 3
    tap(b, "mode")
    assert a.evaluate("card.pid===card.profiles[0].id")
    expect(action(a, "both")).to_have_text("Urine et selles")
    tap(a, "mode")
    check_size(a)
    action(a, "bottle").click()
    expect(a.locator('[name="milk_type"] option')).to_have_text(
        [
            "Lait maternel",
            "Préparation commerciale pour nourrissons",
            "Lait maternel et préparation",
        ]
    )
    check_size(a)
    a.locator('[name="volume_ml"]').fill("90")
    a.locator("dialog button[type=submit]").click()
    ready(a)
    assert a.evaluate("card.simple && card.data.last_feed.volume_ml === 90")
    tap(a, "mode")
    tap(a, "tab:history")
    action(a, "edit:0").click()
    a.locator('[name="volume_ml"]').fill("95")
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.locator("article").first).to_contain_text("95 mL")
    tap(a, "next")
    tap(a, "prev")
    action(a, "remove:0").click()
    a.keyboard.press("Escape")
    expect(a.locator("article").first).to_contain_text("95 mL")
    action(a, "remove:0").click()
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.locator("article").first).not_to_contain_text("95 mL")
    tap(a, "tab:stats")
    for n in (7, 14, 30):
        tap(a, f"range:{n}d")
        assert a.evaluate("card.report.window") == f"{n}d"
    tap(a, "tab:health")
    action(a, "blood_pressure").click()
    a.locator('[name="systolic"]').fill("111")
    a.locator('[name="diastolic"]').fill("75")
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.locator("section")).to_contain_text("111/75")
    tap(a, "contraction")
    tap(a, "tab:baby")
    tap(a, "mode")
    tap(a, "defaultProfile")
    a.locator("#profile").select_option(other)
    ready(a)
    a.reload()
    a.add_script_tag(path=str(COMPONENT / "family-tracker.js"))
    a.evaluate(BOOT, ["fr", False])
    ready(a)
    assert a.evaluate("card.pid") == pid
    expect(action(a, "feeding")).to_be_visible()
    tap(a, "mode")
    tap(a, "defaultProfile")
    a.reload()
    a.add_script_tag(path=str(COMPONENT / "family-tracker.js"))
    a.evaluate(BOOT, ["fr", False])
    ready(a)
    a.evaluate("card.setConfig({mode:'simple'})")
    assert not a.evaluate("card.pid || card.simple")
    a.evaluate("card.setConfig({})")
    tap(a, "pick:0")
    tap(a, "tab:health")
    expect(a.locator("time")).to_be_visible()
    a.wait_for_function("card.shadowRoot.querySelector('time').textContent!=='00:00:00'")
    tap(a, "contraction")
    tap(a, "movements")
    tap(a, "add_movement")
    tap(a, "movements")
    tap(a, "tab:history")
    action(a, "past").click()
    a.locator('[name="kind"]').select_option("sleep")
    a.locator("dialog button[type=submit]").click()
    a.locator('[name="at"]').fill("2025-01-01T10:00")
    a.locator('[name="end_at"]').fill("2025-01-01T10:30")
    a.locator("dialog button[type=submit]").click()
    ready(a)
    action(a, "filter").click()
    a.locator('[name="kind"]').select_option("sleep")
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.locator("section")).to_contain_text("00:30:00")
    action(a, "backup").click()
    a.locator("dialog button[type=submit]").click()
    ready(a)
    expect(a.get_by_role("status")).to_contain_text("Copie vérifiée")
    action(a, "export_csv").click()
    a.locator('[name="from_at"]').fill("2025-11-02T01:30")
    a.locator('[name="until"]').fill("2026-01-01T00:00")
    a.locator("dialog button[type=submit]").click()
    expect(a.locator("dialog [role=alert]")).to_contain_text("répétée")
    a.locator('[name="from_at"]').fill("2025-01-01T00:00")
    with a.expect_download() as download:
        a.locator("dialog button[type=submit]").click()
    assert download.value.suggested_filename == "family-tracker.csv"
    ready(a)

    def manage(mode, archived=False):
        action(a, "manage").click()
        if archived:
            a.locator("dialog summary").click()
        action(a, mode + ":0").click()

    def submit_profile():
        a.locator("dialog button[type=submit]").click()
        ready(a)

    action(b, "manage").click()
    action(b, "rename_profile:0").click()
    b.locator("dialog input").fill("Conflict")
    manage("rename_profile")
    a.locator("dialog input").fill("Essai <A>")
    submit_profile()
    expect(a.locator("#profile")).to_contain_text("Essai <A>")
    b.locator("dialog button[type=submit]").click()
    ready(b)
    expect(b.get_by_role("alert")).to_contain_text("Profile changed")
    expect(b.locator("#profile")).to_contain_text("Essai <A>")
    tap(a, "tab:baby")
    tap(a, "defaultProfile")
    manage("archive_profile")
    submit_profile()
    assert not a.evaluate("card.pid")
    assert a.evaluate("({...localStorage})") == {"family_tracker.mode.test": "advanced"}
    action(b, "manage").click()
    b.locator("dialog summary").click()
    action(b, "delete_profile:0").click()
    b.locator("dialog input").fill("Essai <A>")
    manage("restore_profile", True)
    submit_profile()
    expect(a.locator("#profile")).to_contain_text("Essai <A>")
    manage("archive_profile")
    submit_profile()
    b.locator("dialog button[type=submit]").click()
    ready(b)
    expect(b.get_by_role("alert")).to_contain_text("Profile changed")
    manage("delete_profile", True)
    check_size(a)
    with a.expect_download() as backup:
        action(a, "copyAll").click()
    assert backup.value.suggested_filename == "family-tracker.bak"
    ready(a)
    manage("delete_profile", True)
    a.locator("dialog input").fill("essai <A>")
    expect(a.locator("dialog button[type=submit]")).to_be_disabled()
    a.locator("dialog input").fill("Essai <A>")
    submit_profile()
    assert [p["id"] for p in store.execute("list_profiles")["profiles"]] == [other]
    manage("archive_profile")
    submit_profile()
    assert not a.evaluate("card.profiles.length")
    manage("restore_profile", True)
    submit_profile()
    a.evaluate("window.allowed=true;connect(true,false)")
    ready(a)
    tap(a, "pick:0")
    assert action(a, "manage").count() == 0
    assert action(a, "create_profile").count() == 0
    tap(a, "tab:history")
    assert action(a, "export_csv").count() == action(a, "backup").count() == 0
    tap(a, "tab:baby")
    tap(a, "mode")
    check_size(a)
    tap(a, "feeding")
    tap(a, "sleep_start")
    assert a.evaluate("card.data.last_feed.kind") == "feeding"
    assert a.evaluate("card.data.latest.sleep_start.end_utc")
    tap(a, "mode")
    a.evaluate("window.allowed=false")
    tap(a, "refresh")
    expect(a.get_by_role("alert")).to_contain_text("Accès refusé")
    assert not a.evaluate("sessionStorage.length || card.pid")
    assert a.evaluate("({...localStorage})") == {
        "family_tracker.mode.test": "advanced",
        "family_tracker.mode.guest": "advanced",
    }
    assert not errors, errors


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, sync_playwright() as play:
        browser = play.chromium.launch(channel="msedge" if sys.platform == "win32" else None)
        store = ProfileStore(Path(tmp) / "test.sqlite3")
        store.open()
        try:
            exercise(browser, store, Path(sys.argv[1]) if len(sys.argv) > 1 else None)
        finally:
            store.close()
            browser.close()
        print("Browser checks passed")
