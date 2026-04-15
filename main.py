# import os
# import re
# import csv
# import time
# import json
# import itertools
# from pathlib import Path
# from datetime import datetime
# from urllib.parse import quote_plus

# from dotenv import load_dotenv
# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from openai import OpenAI

# load_dotenv()

# LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
# LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")
# OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# CV_PATH = "cv.txt"
# LOG_FILE = "applications.csv"
# DEBUG_DIR = Path("debug")
# DEBUG_DIR.mkdir(exist_ok=True)

# JOB_KEYWORDS = [
#     "Backend Developer",
#     "Python Developer",
#     "FastAPI Developer",
#     "Full Stack Developer",
# ]

# JOB_LOCATIONS = [
#     "Remote",
#     "Bangalore, India",
#     "Chennai, India",
# ]

# MIN_MATCH_SCORE = 70
# MAX_APPLICATIONS = 20
# MAX_PER_COMBO = 3
# AUTO_FILL_ONLY = True
# HEADLESS = False

# PHONE_NUMBER = os.getenv("PHONE_NUMBER", "9999999999")
# DEFAULT_NOTICE_DAYS = os.getenv("NOTICE_DAYS", "30")
# DEFAULT_YEARS_EXPERIENCE = os.getenv("YEARS_EXPERIENCE", "3")
# CURRENT_CTC = os.getenv("CURRENT_CTC", "10")
# EXPECTED_CTC = os.getenv("EXPECTED_CTC", "15")

# client = OpenAI(
#     api_key=OPENROUTER_API_KEY,
#     base_url="https://openrouter.ai/api/v1"
# )

# def now_iso():
#     return datetime.now().isoformat()

# def load_cv():
#     path = Path(CV_PATH)
#     if not path.exists():
#         raise FileNotFoundError(f"{CV_PATH} not found")
#     return path.read_text(encoding="utf-8")

# def score_job(cv, title, desc):
#     if not OPENROUTER_API_KEY:
#         return {"score": 75}
#     try:
#         response = client.chat.completions.create(
#             model="openai/gpt-4o-mini",
#             messages=[{
#                 "role": "user",
#                 "content": f"""Return JSON only:
# {{"score": 0-100}}

# CV:
# {cv[:1800]}

# Job title:
# {title}

# Job description:
# {desc[:1800]}
# """
#             }],
#             max_tokens=100,
#         )
#         content = response.choices[0].message.content.strip()
#         return json.loads(content)
#     except Exception:
#         return {"score": 0}

# def write_cover_letter(cv, title, desc, company):
#     if not OPENROUTER_API_KEY:
#         return f"I am interested in the {title} role at {company}. My background in Python backend development and APIs makes me a strong fit."
#     try:
#         response = client.chat.completions.create(
#             model="openai/gpt-4o-mini",
#             messages=[{
#                 "role": "user",
#                 "content": f"""Write a concise professional cover letter in under 120 words.

# Company: {company}
# Role: {title}

# CV:
# {cv[:1500]}

# Job Description:
# {desc[:1200]}
# """
#             }],
#             max_tokens=200,
#         )
#         return response.choices[0].message.content.strip()
#     except Exception:
#         return "I am interested in this role and believe my backend Python experience is relevant."

# def log_application(row):
#     file_exists = Path(LOG_FILE).exists()
#     with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
#         writer = csv.DictWriter(
#             f,
#             fieldnames=["date", "title", "company", "location", "status", "reason", "job_url"]
#         )
#         if not file_exists:
#             writer.writeheader()
#         writer.writerow({
#             "date": row.get("date", now_iso()),
#             "title": row.get("title", ""),
#             "company": row.get("company", ""),
#             "location": row.get("location", ""),
#             "status": row.get("status", ""),
#             "reason": row.get("reason", ""),
#             "job_url": row.get("job_url", ""),
#         })

# def save_debug(page, name_prefix="debug"):
#     ts = datetime.now().strftime("%Y%m%d_%H%M%S")
#     html_path = DEBUG_DIR / f"{name_prefix}_{ts}.html"
#     png_path = DEBUG_DIR / f"{name_prefix}_{ts}.png"

#     try:
#         dialog = page.get_by_role("dialog")
#         if dialog.count() > 0:
#             html_path.write_text(dialog.first.inner_html(), encoding="utf-8")
#         else:
#             html_path.write_text(page.content(), encoding="utf-8")
#     except Exception:
#         try:
#             html_path.write_text(page.content(), encoding="utf-8")
#         except Exception:
#             pass

#     try:
#         page.screenshot(path=str(png_path), full_page=True)
#     except Exception:
#         pass

# def wait_for_jobs_results(page):
#     possible = [
#         "a.job-card-list__title",
#         "a[href*='/jobs/view/']",
#         ".job-card-container",
#         ".jobs-search-results__list-item",
#     ]
#     for selector in possible:
#         try:
#             page.wait_for_selector(selector, timeout=12000)
#             return selector
#         except PlaywrightTimeoutError:
#             continue
#     raise PlaywrightTimeoutError("No job result selector matched.")

# def click_first_visible(locator):
#     try:
#         count = locator.count()
#         for i in range(count):
#             el = locator.nth(i)
#             if el.is_visible():
#                 el.click()
#                 return True
#     except Exception:
#         pass
#     return False

# def get_job_cards(page):
#     selectors = [
#         "a.job-card-list__title",
#         "a[href*='/jobs/view/']",
#         ".job-card-container",
#         ".jobs-search-results__list-item",
#     ]
#     for selector in selectors:
#         loc = page.locator(selector)
#         try:
#             if loc.count() > 0:
#                 return loc
#         except Exception:
#             continue
#     return page.locator("a[href*='/jobs/view/']")

# def extract_text_safe(locator):
#     try:
#         if locator.count() > 0 and locator.first.is_visible():
#             return locator.first.inner_text().strip()
#     except Exception:
#         pass
#     return ""

# def wait_for_job_detail_panel(page):
#     selectors = [
#         ".job-details-jobs-unified-top-card__job-title",
#         "#job-details",
#         ".jobs-description",
#         ".jobs-box__html-content",
#     ]
#     for selector in selectors:
#         try:
#             page.wait_for_selector(selector, timeout=12000)
#             return True
#         except PlaywrightTimeoutError:
#             continue
#     return False

# def get_job_metadata(page):
#     title = ""
#     company = ""
#     desc = ""
#     job_url = page.url

#     title_selectors = [
#         ".job-details-jobs-unified-top-card__job-title",
#         "h1",
#     ]
#     company_selectors = [
#         ".job-details-jobs-unified-top-card__company-name",
#         ".job-details-jobs-unified-top-card__primary-description a",
#     ]
#     desc_selectors = [
#         "#job-details",
#         ".jobs-description",
#         ".jobs-box__html-content",
#     ]

#     for s in title_selectors:
#         title = extract_text_safe(page.locator(s))
#         if title:
#             break

#     for s in company_selectors:
#         company = extract_text_safe(page.locator(s))
#         if company:
#             break

#     for s in desc_selectors:
#         desc = extract_text_safe(page.locator(s))
#         if desc:
#             break

#     return title, company, desc, job_url

# def find_easy_apply_button(page):
#     patterns = [
#         re.compile(r"easy apply", re.I),
#         re.compile(r"apply now", re.I),
#         re.compile(r"apply", re.I),
#     ]
#     for pattern in patterns:
#         try:
#             btn = page.get_by_role("button", name=pattern)
#             if btn.count() > 0 and btn.first.is_visible():
#                 return btn.first
#         except Exception:
#             continue
#     return None

# def close_modal_if_open(page):
#     patterns = [
#         re.compile(r"dismiss", re.I),
#         re.compile(r"cancel", re.I),
#         re.compile(r"done", re.I),
#         re.compile(r"close", re.I),
#     ]
#     try:
#         dialog = page.get_by_role("dialog")
#         if dialog.count() == 0:
#             return
#     except Exception:
#         return

#     for pattern in patterns:
#         try:
#             btn = page.get_by_role("button", name=pattern)
#             if btn.count() > 0 and btn.first.is_visible():
#                 btn.first.click()
#                 page.wait_for_timeout(800)
#                 return
#         except Exception:
#             continue

# def fill_text_inputs(dialog):
#     try:
#         textboxes = dialog.get_by_role("textbox")
#         for i in range(textboxes.count()):
#             box = textboxes.nth(i)
#             if not box.is_visible() or not box.is_enabled():
#                 continue

#             label = (
#                 (box.get_attribute("aria-label") or "") + " " +
#                 (box.get_attribute("name") or "")
#             ).strip().lower()

#             try:
#                 current = box.input_value().strip()
#             except Exception:
#                 current = ""

#             if current:
#                 continue

#             if "phone" in label or "mobile" in label:
#                 box.fill(PHONE_NUMBER)
#             elif "notice" in label:
#                 box.fill(DEFAULT_NOTICE_DAYS)
#             elif "experience" in label or "years" in label:
#                 box.fill(DEFAULT_YEARS_EXPERIENCE)
#             elif "current ctc" in label or "current salary" in label:
#                 box.fill(CURRENT_CTC)
#             elif "expected ctc" in label or "expected salary" in label:
#                 box.fill(EXPECTED_CTC)
#     except Exception:
#         pass

# def fill_textareas(dialog, cover_letter):
#     try:
#         textareas = dialog.locator("textarea")
#         for i in range(textareas.count()):
#             ta = textareas.nth(i)
#             if not ta.is_visible() or not ta.is_enabled():
#                 continue
#             try:
#                 current = ta.input_value().strip()
#             except Exception:
#                 current = ""
#             if not current:
#                 ta.fill(cover_letter[:800])
#     except Exception:
#         pass

# def fill_radios(dialog):
#     try:
#         radios = dialog.locator("input[type='radio']")
#         seen_names = set()
#         for i in range(radios.count()):
#             radio = radios.nth(i)
#             if not radio.is_visible():
#                 continue
#             name = radio.get_attribute("name") or f"unnamed_{i}"
#             if name in seen_names:
#                 continue
#             seen_names.add(name)
#             if not radio.is_checked():
#                 radio.check()
#     except Exception:
#         pass

# def fill_selects(dialog):
#     try:
#         selects = dialog.locator("select")
#         for i in range(selects.count()):
#             sel = selects.nth(i)
#             if not sel.is_visible() or not sel.is_enabled():
#                 continue
#             options = sel.locator("option")
#             if options.count() > 1:
#                 value = options.nth(1).get_attribute("value")
#                 if value:
#                     sel.select_option(value=value)
#     except Exception:
#         pass

# def dialog_has_validation_errors(dialog):
#     selectors = [
#         ".artdeco-inline-feedback--error",
#         '[aria-describedby*="error"]',
#         ".fb-dash-form-element__error-field",
#     ]
#     for selector in selectors:
#         try:
#             if dialog.locator(selector).count() > 0:
#                 return True
#         except Exception:
#             continue
#     return False

# def dialog_requires_upload(dialog):
#     try:
#         file_inputs = dialog.locator("input[type='file']")
#         return file_inputs.count() > 0
#     except Exception:
#         return False

# def click_dialog_action(dialog, pattern):
#     try:
#         btn = dialog.get_by_role("button", name=re.compile(pattern, re.I))
#         if btn.count() > 0 and btn.first.is_visible() and btn.first.is_enabled():
#             btn.first.click()
#             return True
#     except Exception:
#         pass
#     return False

# def handle_easy_apply(page, cover_letter):
#     try:
#         dialog = page.get_by_role("dialog")
#         dialog.wait_for(timeout=15000)
#     except PlaywrightTimeoutError:
#         return {"ok": False, "reason": "easy_apply_dialog_not_opened"}

#     for _ in range(12):
#         page.wait_for_timeout(1200)

#         try:
#             dialog = page.get_by_role("dialog")
#             if dialog.count() == 0:
#                 return {"ok": False, "reason": "dialog_closed_unexpectedly"}
#         except Exception:
#             return {"ok": False, "reason": "dialog_missing"}

#         if dialog_requires_upload(dialog):
#             save_debug(page, "requires_upload")
#             close_modal_if_open(page)
#             return {"ok": False, "reason": "requires_file_upload"}

#         fill_text_inputs(dialog)
#         fill_textareas(dialog, cover_letter)
#         fill_radios(dialog)
#         fill_selects(dialog)

#         if dialog_has_validation_errors(dialog):
#             save_debug(page, "validation_error")
#             close_modal_if_open(page)
#             return {"ok": False, "reason": "validation_error"}

#         if AUTO_FILL_ONLY:
#             if click_dialog_action(dialog, r"review your application|review"):
#                 page.wait_for_timeout(1500)
#                 continue

#             if click_dialog_action(dialog, r"continue to next step|next"):
#                 page.wait_for_timeout(1500)
#                 continue

#             if click_dialog_action(dialog, r"submit application"):
#                 return {"ok": False, "reason": "ready_for_manual_review_before_submit"}

#             save_debug(page, "no_action_button")
#             return {"ok": False, "reason": "no_known_action_button"}

#         else:
#             if click_dialog_action(dialog, r"submit application"):
#                 page.wait_for_timeout(2500)
#                 close_modal_if_open(page)
#                 return {"ok": True, "reason": "submitted"}

#             if click_dialog_action(dialog, r"review your application|review"):
#                 page.wait_for_timeout(1500)
#                 continue

#             if click_dialog_action(dialog, r"continue to next step|next"):
#                 page.wait_for_timeout(1500)
#                 continue

#             save_debug(page, "no_action_button")
#             close_modal_if_open(page)
#             return {"ok": False, "reason": "no_known_action_button"}

#     save_debug(page, "max_steps")
#     close_modal_if_open(page)
#     return {"ok": False, "reason": "max_steps_exceeded"}

# def login_linkedin(page):
#     print("🔐 Opening LinkedIn login...")
#     page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
#     page.wait_for_timeout(5000)

#     print("Current URL:", page.url)

#     if any(x in page.url.lower() for x in ["challenge", "captcha", "checkpoint"]):
#         print("⚠️ Redirected to verification page")
#         input("👉 Solve it manually, then press ENTER...")
#         return

#     selectors = [
#         "#username",
#         "input[name='session_key']",
#         "input[type='text']"
#     ]

#     found = False
#     for sel in selectors:
#         try:
#             page.wait_for_selector(sel, timeout=10000)
#             found = True
#             break
#         except:
#             continue

#     if not found:
#         print("❌ Login fields not found!")
#         print("Current URL:", page.url)
#         page.screenshot(path="debug_login.png", full_page=True)
#         Path("debug_login.html").write_text(page.content(), encoding="utf-8")
#         input("👉 Check screenshot/debug file, then press ENTER...")
#         return

#     try:
#         page.fill("#username", LINKEDIN_EMAIL)
#     except:
#         page.fill("input[name='session_key']", LINKEDIN_EMAIL)

#     try:
#         page.fill("#password", LINKEDIN_PASSWORD)
#     except:
#         page.fill("input[name='session_password']", LINKEDIN_PASSWORD)

#     page.click("button[type='submit']")

#     page.wait_for_load_state("networkidle")
#     page.wait_for_timeout(5000)

#     if any(x in page.url.lower() for x in ["challenge", "captcha", "checkpoint"]):
#         print("⚠️ CAPTCHA after login")
#         input("👉 Solve it manually, then press ENTER...")

#     print("✅ Login step completed")

# def build_search_url(keyword, location):
#     return (
#         "https://www.linkedin.com/jobs/search/"
#         f"?keywords={quote_plus(keyword)}"
#         f"&location={quote_plus(location)}"
#         "&f_AL=true"
#     )

# def process_combo(page, cv, keyword, location, applied_jobs, total_applied):
#     print(f"\nSearching: {keyword} in {location}")

#     url = build_search_url(keyword, location)
#     page.goto(url, wait_until="domcontentloaded")
#     page.wait_for_timeout(3000)

#     try:
#         wait_for_jobs_results(page)
#     except PlaywrightTimeoutError:
#         print("No results loaded")
#         return

#     cards = get_job_cards(page)
#     local_applied = 0

#     card_count = min(cards.count(), 25)

#     for i in range(card_count):
#         if total_applied[0] >= MAX_APPLICATIONS or local_applied >= MAX_PER_COMBO:
#             break

#         try:
#             card = cards.nth(i)
#             card.scroll_into_view_if_needed()
#             page.wait_for_timeout(500)
#             card.click()
#             page.wait_for_timeout(1800)

#             if not wait_for_job_detail_panel(page):
#                 continue

#             title, company, desc, job_url = get_job_metadata(page)

#             if not title or not company:
#                 continue

#             key = f"{title}|{company}"
#             if key in applied_jobs:
#                 continue

#             print(f"→ {title} @ {company}")

#             result = score_job(cv, title, desc)
#             score = result.get("score", 0)

#             if score < MIN_MATCH_SCORE:
#                 log_application({
#                     "date": now_iso(),
#                     "title": title,
#                     "company": company,
#                     "location": location,
#                     "status": "skipped",
#                     "reason": f"low_match_score_{score}",
#                     "job_url": job_url,
#                 })
#                 continue

#             cover = write_cover_letter(cv, title, desc, company)
#             apply_btn = find_easy_apply_button(page)

#             if not apply_btn:
#                 log_application({
#                     "date": now_iso(),
#                     "title": title,
#                     "company": company,
#                     "location": location,
#                     "status": "skipped",
#                     "reason": "easy_apply_button_not_found",
#                     "job_url": job_url,
#                 })
#                 continue

#             apply_btn.click()
#             page.wait_for_timeout(1500)

#             outcome = handle_easy_apply(page, cover)

#             if outcome["ok"]:
#                 print("✓ Applied")
#                 applied_jobs.add(key)
#                 total_applied[0] += 1
#                 local_applied += 1
#                 log_application({
#                     "date": now_iso(),
#                     "title": title,
#                     "company": company,
#                     "location": location,
#                     "status": "applied",
#                     "reason": outcome["reason"],
#                     "job_url": job_url,
#                 })
#             else:
#                 print(f"⚠ {outcome['reason']}")
#                 log_application({
#                     "date": now_iso(),
#                     "title": title,
#                     "company": company,
#                     "location": location,
#                     "status": "review_required" if "manual_review" in outcome["reason"] else "skipped",
#                     "reason": outcome["reason"],
#                     "job_url": job_url,
#                 })

#                 if outcome["reason"] == "ready_for_manual_review_before_submit":
#                     input("Review the filled application manually, then submit or close it. Press ENTER to continue...")
#                     close_modal_if_open(page)

#             time.sleep(2)

#         except Exception as e:
#             print("Error:", e)
#             save_debug(page, "processing_error")
#             continue

# def run():
#     if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
#         raise ValueError("Missing LINKEDIN_EMAIL or LINKEDIN_PASSWORD")

#     cv = load_cv()
#     applied_jobs = set()
#     total_applied = [0]

#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=HEADLESS, slow_mo=300)

#         if Path("linkedin_state.json").exists():
#             context = browser.new_context(storage_state="linkedin_state.json")
#             print("♻️ Using saved session...")
#         else:
#             context = browser.new_context()
#             print("🔐 No session found, logging in...")

#         page = context.new_page()
#         page.set_default_timeout(45000)

#         page.goto("https://www.linkedin.com/feed")

#         if "login" in page.url or "session" in page.url:
#             login_linkedin(page)
#             context.storage_state(path="linkedin_state.json")
#             print("💾 Session saved!")

#         for keyword, location in itertools.product(JOB_KEYWORDS, JOB_LOCATIONS):
#             if total_applied[0] >= MAX_APPLICATIONS:
#                 break
#             process_combo(page, cv, keyword, location, applied_jobs, total_applied)
#             time.sleep(3)

#         browser.close()

#     print(f"\n✅ Done. Applied count: {total_applied[0]}")

# if __name__ == "__main__":
#     run()


import os
import re
import csv
import time
import json
import itertools
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

load_dotenv()

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")

CV_PATH = "cv.txt"
LOG_FILE = "applications.csv"

JOB_KEYWORDS = [
    "Backend Developer",
    "Python Developer",
    "FastAPI Developer",
    "Full Stack Developer",
]

JOB_LOCATIONS = [
    "Remote",
    "Bangalore, India",
    "Chennai, India",
]

MAX_APPLICATIONS = 20
HEADLESS = False


# ------------------- UTIL -------------------
def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(title, company, status, url):
    file_exists = Path(LOG_FILE).exists()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["date", "title", "company", "status", "url"])
        writer.writerow([now(), title, company, status, url])


# ------------------- LOGIN -------------------
def login(page):
    print("🔐 Logging in...")

    page.goto("https://www.linkedin.com/login")
    page.wait_for_timeout(5000)

    # Fill
    page.fill("#username", LINKEDIN_EMAIL)
    page.fill("#password", LINKEDIN_PASSWORD)

    page.click("button[type='submit']")

    # ❌ DO NOT USE networkidle (causes timeout)
    page.wait_for_timeout(8000)

    # CAPTCHA handling
    if "challenge" in page.url or "captcha" in page.url:
        print("⚠️ Solve CAPTCHA manually")
        input("Press ENTER after solving...")

    print("✅ Login done")


# ------------------- SEARCH -------------------
def build_url(keyword, location):
    return f"https://www.linkedin.com/jobs/search/?keywords={quote_plus(keyword)}&location={quote_plus(location)}"


def wait_jobs(page):
    selectors = [
        ".jobs-search-results__list-item",
        "a.job-card-list__title",
        "a[href*='/jobs/view/']"
    ]

    for s in selectors:
        try:
            page.wait_for_selector(s, timeout=10000)
            return
        except:
            continue

    raise Exception("Jobs not loaded")


# ------------------- APPLY -------------------
def get_jobs(page):
    return page.locator("a[href*='/jobs/view/']")


def get_details(page):
    title = page.locator("h1").first.inner_text(timeout=5000)
    company = page.locator("a[href*='company']").first.inner_text(timeout=5000)
    return title, company, page.url


def click_apply(page):
    try:
        btn = page.get_by_role("button", name=re.compile("easy apply", re.I))
        if btn.count() > 0:
            btn.first.click()
            return "easy"
    except:
        pass

    try:
        btn = page.get_by_role("button", name=re.compile("apply", re.I))
        if btn.count() > 0:
            btn.first.click()
            return "external"
    except:
        pass

    return None


def handle_easy_apply(page):
    try:
        page.wait_for_selector("[role='dialog']", timeout=10000)
    except:
        return False

    for _ in range(10):
        page.wait_for_timeout(1500)

        # next / review
        for name in ["Next", "Review"]:
            try:
                btn = page.get_by_role("button", name=re.compile(name, re.I))
                if btn.is_visible():
                    btn.click()
                    break
            except:
                pass

        # submit
        try:
            submit = page.get_by_role("button", name=re.compile("submit", re.I))
            if submit.is_visible():
                submit.click()
                page.wait_for_timeout(3000)
                return True
        except:
            pass

    return False


# ------------------- MAIN PROCESS -------------------
def process(page, keyword, location, total):
    print(f"\n🔎 {keyword} | {location}")

    page.goto(build_url(keyword, location))
    page.wait_for_timeout(4000)

    try:
        wait_jobs(page)
    except:
        print("❌ No jobs")
        return

    jobs = get_jobs(page)

    for i in range(min(20, jobs.count())):
        if total[0] >= MAX_APPLICATIONS:
            return

        try:
            job = jobs.nth(i)
            job.click()
            page.wait_for_timeout(3000)

            title, company, url = get_details(page)
            print(f"→ {title} @ {company}")

            apply_type = click_apply(page)

            if apply_type == "easy":
                success = handle_easy_apply(page)
                if success:
                    print("✅ Applied (Easy)")
                    log(title, company, "applied_easy", url)
                    total[0] += 1
                else:
                    print("⚠ Failed Easy Apply")
                    log(title, company, "failed_easy", url)

            elif apply_type == "external":
                print("🌐 External Apply (manual)")
                log(title, company, "external_apply", url)

            else:
                print("❌ No Apply button")
                log(title, company, "no_apply", url)

            time.sleep(2)

        except Exception as e:
            print("Error:", e)
            continue


# ------------------- RUN -------------------
def run():
    total = [0]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, slow_mo=200)

        if Path("linkedin_state.json").exists():
            context = browser.new_context(storage_state="linkedin_state.json")
            print("♻️ Using saved session")
        else:
            context = browser.new_context()
            print("🔐 First login required")

        page = context.new_page()

        page.goto("https://www.linkedin.com/feed")

        if "login" in page.url:
            login(page)
            context.storage_state(path="linkedin_state.json")

        for k, l in itertools.product(JOB_KEYWORDS, JOB_LOCATIONS):
            process(page, k, l, total)

        browser.close()

    print(f"\n🎯 Total Applied: {total[0]}")


if __name__ == "__main__":
    run()