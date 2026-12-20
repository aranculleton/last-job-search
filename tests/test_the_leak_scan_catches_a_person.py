"""tools/leak_scan.py: the last gate before anything reaches the public app.

The app's history is permanent, so the scan has to catch a person's data
without being told who the person is (the structural checks), catch the named
people and organizations it IS told about (the denylist), and never print a
denylist token, because CI logs of a public repo are public.

The leak-shaped strings below are assembled at run time ("real" + "@" ...), so
this file passes the very scan it tests: a literal would be flagged when the
app is built.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import leak_scan  # noqa: E402


def _tree(tmp_path, files):
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            p.write_bytes(text)
        else:
            p.write_text(text, encoding="utf-8")
    return str(tmp_path)


def _scan(tree, tokens_text="", allow=None, monkeypatch=None):
    if monkeypatch is not None:
        monkeypatch.setenv("LJS_LEAK_TOKENS", tokens_text)
    return leak_scan.scan(tree, leak_scan.load_tokens(None), leak_scan.load_allow(allow))


def test_a_clean_tree_passes(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"tools/a.py": "print('hello')\n",
                         "README.md": "Write to sam@example.com or call +44 7700 900123.\n"})
    assert _scan(t, monkeypatch=monkeypatch) == []


def test_a_personal_path_fails_whatever_it_holds(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"job_search_tracker.csv": "date,company\n",
                         "profile/person.json": "{}",
                         "cv/Sam_Example_Resume_ACME.tex": "x"})
    found = _scan(t, monkeypatch=monkeypatch)
    assert len(found) == 3 and all("personal path" in f for f in found)


def test_real_contact_details_fail_without_any_list(tmp_path, monkeypatch):
    email = "someone" + "@" + "realmail.net"
    phone = "+1 312" + " 555 2368"
    handle = "linkedin.com/in/" + "a-real-person-123"
    t = _tree(tmp_path, {"notes.md": f"Reach me at {email} or {phone}.\n{handle}\n"})
    kinds = sorted(f.split(": ", 1)[1] for f in _scan(t, monkeypatch=monkeypatch))
    assert kinds == ["LinkedIn profile", "email address", "phone number"]


def test_fiction_ranges_and_placeholders_pass(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"a.md": "+44 7700 900456, +1 555 0142, linkedin.com/in/your-profile, "
                                 "linkedin.com/in/morgan-ellis-example, you@example.org\n"})
    assert _scan(t, monkeypatch=monkeypatch) == []


def test_a_number_written_the_national_way_with_no_plus_is_a_phone_too(tmp_path):
    # A UK mobile from its 0 and a US number with its area code in brackets passed the scan
    # that guards public issues, pull requests and commits: it read only numbers that
    # began with "+" (the maintainer's computer chat, 2026-12-09). Assembled at run time,
    # so this file passes the scan it tests.
    real = ["079" + "11 123456", "079" + "11123456", "079" + "11 123 456",
            "016" + "1 497 0123", "020 " + "7947 0958",
            "(415) " + "867-5309", "(415)" + "867-5309", "415-" + "867-5309"]
    # Each of the drama ranges Ofcom keeps is fiction too, Manchester's and London's among them.
    fiction = ["07700 " + "900123", "07700 " + "900 123", "(415) " + "555-0123",
               "415-" + "555-0142", "016" + "1 496 0123", "020 " + "7946 0958"]
    # Digits that are not a phone: a version, a date, a time, an id, an amount, a hash.
    other = ["version 4.19.1", "2026-12-09", "10:30-11:45", "issue #2026", "£45,000-£55,000",
             "commit 0123456789ab", "row 0123456789", "v0.12.3456.7890", "123-456-7890",
             "1-800-555-0100", "http://localhost:8080/0123456789", "07:00 900 runs"]
    t = tmp_path / "issue.txt"
    t.write_text("\n".join(f"Seen with {x}." for x in real + fiction + other) + "\n",
                 encoding="utf-8")
    found = leak_scan.scan_text([str(t)], [])
    assert found == [f"issue.txt:{n}: phone number" for n in range(1, len(real) + 1)], found
    # The same in a tree, which the app's CI scans.
    tree = _tree(tmp_path / "tree", {"notes.md": t.read_text(encoding="utf-8")})
    assert len(leak_scan.scan(tree, [], leak_scan.load_allow(None))) == len(real)


def test_an_example_handle_with_an_accented_letter_encoded_passes_and_a_real_one_does_not(
        tmp_path, monkeypatch):
    # "%C3%A9" is an é: an example handle may spell one so, and is still an example.
    t = _tree(tmp_path, {"a.md": "linkedin.com/in/example-ren%C3%A9e-abc\n"})
    assert _scan(t, monkeypatch=monkeypatch) == []
    t = _tree(tmp_path / "b", {"a.md": "linkedin.com/in/" + "ren%C3%A9e-dupont-4b2a91\n"})
    assert [f.split(": ", 1)[1] for f in _scan(t, monkeypatch=monkeypatch)] == ["LinkedIn profile"]


def test_the_denylist_names_the_entry_never_the_token(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"tools/x.py": "# shipped on the Zorblax resume\n"})
    found = _scan(t, "# a comment line\nZorblax\n", monkeypatch=monkeypatch)
    assert found == ["tools/x.py:1: denylist entry 2"]
    assert "Zorblax" not in found[0]


def test_a_denylist_token_matches_whole_words_only(tmp_path, monkeypatch):
    # "Ruth" must not fire inside "truth"; "=AB" is case-sensitive.
    t = _tree(tmp_path, {"a.md": "We tell the truth. The ab element. ABC.\n"})
    assert _scan(t, "ruth\n=AB\n", monkeypatch=monkeypatch) == []
    t2 = _tree(tmp_path / "b", {"a.md": "Applied at AB.\n"})
    assert len(_scan(t2, "=AB\n", monkeypatch=monkeypatch)) == 1


def test_the_license_credit_is_the_one_allowed_mention(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"LICENSE": "MIT\n\nCopyright (c) 2026 Zorblax Quux\n",
                         "README.md": "Built by Zorblax Quux.\n"})
    found = _scan(t, "Zorblax Quux\n", monkeypatch=monkeypatch)
    assert found == ["README.md:1: denylist entry 1"]


def test_the_apps_own_url_is_not_a_leak_but_a_personal_repo_is(tmp_path, monkeypatch):
    owner = "".join(["ar", "ancull", "eton"])   # the app's owner, in pieces no denylist holds
    t = _tree(tmp_path, {"README.md": f"https://github.com/{owner}/last-job-search\n"
                                      f"https://github.com/{owner}/my-job-search\n"})
    found = _scan(t, owner + "\n", monkeypatch=monkeypatch)
    assert found == ["README.md:2: denylist entry 1"]


def test_the_apps_own_address_in_capitals_is_still_the_app_and_the_owner_alone_is_not(
        tmp_path, monkeypatch):
    # GitHub reads names without regard to case, so a test that the app in capitals is
    # still the app names nobody new; the owner's name on its own still fails (2026-10-25).
    owner = "".join(["ar", "ancull", "eton"])
    t = _tree(tmp_path, {"t.py": f"{owner.upper()}/last-job-search\n"
                                 f"{owner.upper()} wrote this\n"
                                 f"{owner.upper()}/last-job-search-person\n"})
    found = _scan(t, owner + "\n", monkeypatch=monkeypatch)
    assert found == ["t.py:2: denylist entry 1", "t.py:3: denylist entry 1"]


def test_a_pr_or_commit_text_may_link_the_app_but_never_name_its_owner(tmp_path):
    # Commit messages and PR text are scanned without a file's allowances; the app's own
    # address is allowed there too, in any case, and nothing else is (2026-10-25).
    owner = "".join(["ar", "ancull", "eton"])
    t = tmp_path / "pr.txt"
    t.write_text(f"Steps: https://github.com/{owner}/last-job-search/blob/master/X.md\n"
                 f"APP = \"{owner.upper()}/last-job-search\"\n"
                 f"Thanks to {owner} for the idea\n", encoding="utf-8")
    found = leak_scan.scan_text([str(t)], leak_scan.tokens_from([owner]))
    assert found == ["pr.txt:3: denylist entry 1"]


def test_an_unknown_binary_fails_and_a_vendored_font_passes(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"cover_letters/OpenFonts/fonts/x.ttf": b"\0\1binary",
                         "documents_scan.png": b"\x89PNG\0\0"})
    found = _scan(t, monkeypatch=monkeypatch)
    assert found == ["documents_scan.png: binary file that cannot be scanned and is not allowlisted"]


def test_the_cli_exits_one_on_a_finding(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"a.md": "real" + "@" + "person.org\n"})
    monkeypatch.setenv("LJS_LEAK_TOKENS", "")
    assert leak_scan.main([t]) == 1
    assert leak_scan.main([str(tmp_path / "nope")]) == 2


def test_a_name_broken_across_a_comment_line_is_still_caught(tmp_path, monkeypatch):
    t = _tree(tmp_path, {"tools/x.py": "# the next bullet in is a Zorblax\n#     Quux one\n",
                         "tools/y.py": "# Zorblax Quux on one line\n"})
    found = _scan(t, "Zorblax Quux\n", monkeypatch=monkeypatch)
    assert sorted(found) == ["tools/x.py:1: denylist entry 1 (across a line break)",
                             "tools/y.py:1: denylist entry 1"]



def test_a_long_entry_wrapped_a_word_a_line_is_still_caught(tmp_path, monkeypatch):
    """Read two lines either side of its longest word, an entry of five words wrapped one a
    line was missed (the review of 4.20.0)."""
    t = _tree(tmp_path, {"tools/x.py": "# Bo\n# Zorblax\n# Quux\n# Wim\n# Vee\n"})
    found = _scan(t, "Bo Zorblax Quux Wim Vee\n", monkeypatch=monkeypatch)
    assert found == ["tools/x.py:1: denylist entry 1 (across a line break)"]


def test_a_name_in_a_filename_slug_or_handle_is_caught(tmp_path, monkeypatch):
    """`\\w` counts "_" as a letter, so "First_Last_CV.pdf" once passed with the
    name in it. Any separator, or none, between an entry's words still matches."""
    first, last = "Zorb" + "lax", "Qu" + "ux"
    shapes = [f"{first}_{last}_CV.pdf", f"{first.lower()}-{last.lower()}",
              f"{first}{last}", f"{first.lower()}.{last.lower()} wrote"]
    t = _tree(tmp_path, {f"f{i}.md": s + "\n" for i, s in enumerate(shapes)})
    assert len(_scan(t, f"{first} {last}", monkeypatch=monkeypatch)) == len(shapes)


def test_an_accented_name_is_caught_written_plainly(tmp_path, monkeypatch):
    """An accent is lost on the way into a filename or a slug, and the list held the name
    as written: "Zörblax" in the list never found zorblax_quux_CV.pdf."""
    first, last = "Zörb" + "lax", "Qu" + "ux"
    shapes = [f"{first.lower()}_{last.lower()}_CV.pdf".replace("ö", "o"),   # a slug
              f"Zorb{'lax'} {last} wrote",                                  # plainly
              f"{first} {last}",                                            # as written
              f"Zo\u0308rb{'lax'} {last}"]                                   # combining mark
    t = _tree(tmp_path, {f"f{i}.md": s + "\n" for i, s in enumerate(shapes)})
    assert len(_scan(t, f"{first} {last}", monkeypatch=monkeypatch)) == len(shapes)
    # One finding a place, never one a form, and the entry by number alone.
    t2 = _tree(tmp_path / "b", {"g.md": f"{first} {last} and Zorb{'lax'} {last}\n"})
    assert _scan(t2, f"{first} {last}", monkeypatch=monkeypatch) == ["g.md:1: denylist entry 1"]
    # One way only: a plain entry does not find an accented word, or everybody called
    # Renee would fail on the app's invented Renée.
    t3 = _tree(tmp_path / "c", {"h.md": f"{first} {last}\n"})
    assert _scan(t3, f"Zorb{'lax'} {last}", monkeypatch=monkeypatch) == []


def test_every_form_of_a_recorded_name_and_company_is_an_entry():
    import build_app
    forms = build_app.name_forms("Xiu Mei (Sally) Ho, PhD")
    assert forms[:3] == ["Xiu Mei (Sally) Ho", "Xiu Mei Ho", "Sally Ho"]
    assert "Mei Ho" in forms                   # somebody who goes by a middle name
    assert build_app.given_names("Xiu Mei (Sally) Ho, PhD") == ["Xiu", "Mei", "Sally"]
    assert build_app.name_forms("Tomasz Kowal MBA") == ["Tomasz Kowal"]
    assert build_app.given_names("Tomasz Kowal MBA") == ["Tomasz"]
    assert build_app.company_forms("Harbour Freight Company Inc.") == [
        "Harbour Freight Company Inc.", "Harbour Freight"]


def test_a_phone_number_is_an_entry_in_the_forms_it_is_written_anywhere():
    import build_app
    # A North American number as a whole and as its seven-digit local part, never its area
    # code or last four alone: "212" matched the app's own font files and a (#212) in its
    # changelog, and a number ending in 2026 would match every date (2026-10-25).
    assert build_app.phone_forms("+1 312 555 0142") == ["312 555 0142", "555 0142", "5550142"]
    assert build_app.phone_forms("(212) 555-0168") == ["212 555 0168", "555 0168", "5550168"]
    au = "+61" + " 400 111 222"            # assembled, so this file passes the scan it tests
    assert build_app.phone_forms(au) == ["400 111 222", "0400 111 222"]
    assert build_app.phone_forms("0400 111 222") == ["0400 111 222"]
    london = "020 7946" + " 0011"          # assembled, as the number above is
    assert build_app.phone_forms(london) == [london]
    # never a short group on its own: it would match everywhere
    for number in ("+44 7700 900123", "+1 416 555 0126", "416-555-0126"):
        assert all(len(f.replace(" ", "")) >= 7 for f in build_app.phone_forms(number)), number


def test_git_mode_scans_what_would_be_committed_and_nothing_else(tmp_path, monkeypatch):
    """Ignored build output can never be pushed; a new, unignored file can."""
    import subprocess
    t = _tree(tmp_path, {".gitignore": "*.pdf\n", "README.md": "clean\n",
                         "build.pdf": "Zorblax Quux\n", "new_notes.md": "Zorblax Quux\n"})
    subprocess.run(["git", "init", "-q", t], check=True)
    subprocess.run(["git", "-C", t, "add", "README.md", ".gitignore"], check=True)
    monkeypatch.setenv("LJS_LEAK_TOKENS", "Zorblax Quux")
    found = leak_scan.scan(t, leak_scan.load_tokens(None), leak_scan.load_allow(None), git=True)
    assert [f.split(":")[0] for f in found] == ["new_notes.md"]


def test_the_denylist_remembers_a_row_taken_out_of_the_state_files(tmp_path):
    """A draft never sent was scrubbed from a tracker, and a denylist built from today's
    file alone forgot the employer it named, while the repo's history still held it."""
    import subprocess
    import build_app

    def git(*a):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c",
                        "user.email=t@example.com", *a], check=True, capture_output=True)
    git("init", "-q")
    tracker = tmp_path / "job_search_tracker.csv"
    tracker.write_text("company,role\nFernhill Freight,Analyst\nLarkspur Retail,Analyst\n")
    git("add", "-A")
    git("commit", "-qm", "two drafts")
    tracker.write_text("company,role\nLarkspur Retail,Analyst\n")
    git("commit", "-qam", "one scrubbed")
    assert [r["company"] for r in build_app._csv(str(tracker))] == ["Larkspur Retail"]
    ever = {r["company"] for r in build_app._csv_ever(str(tracker))}
    assert ever == {"Fernhill Freight", "Larkspur Retail"}
    # Every state file the denylist reads, it reads with its history: a row taken out
    # of the tracker, the contact book and the message log is still on the list.
    contacts, threads = tmp_path / "network_contacts.csv", tmp_path / "network_threads.csv"
    tracker.write_text("company,role,contact_person\nLarkspur Retail,Analyst,\n"
                       "Quayside Foods,Analyst,Shirin Example\n")
    contacts.write_text("contact_id,name,company\ncorwin_haldane,Corwin Haldane,Quayside Foods\n")
    threads.write_text("contact_id,date,direction\nodell_marrowfen,2026-09-01,outbound\n")
    git("add", "-A")
    git("commit", "-qm", "rows that are scrubbed next")
    tracker.write_text("company,role,contact_person\nLarkspur Retail,Analyst,\n")
    contacts.write_text("contact_id,name,company\n")
    threads.write_text("contact_id,date,direction\n")
    git("commit", "-qam", "scrubbed")
    import person
    old = os.environ.get(person.STATE_ENV)
    os.environ[person.STATE_ENV] = str(tmp_path)
    try:
        tokens = set(build_app.denylist())
    finally:
        os.environ[person.STATE_ENV] = old
    assert {"=Quayside Foods", "Shirin Example", "Corwin Haldane", "odell_marrowfen"} <= tokens


def test_a_tool_family_entry_is_set_aside_and_nothing_else_in_the_file(tmp_path, monkeypatch):
    # The families of interchangeable tools name software. A product that shares a word
    # with a denylisted employer is not a leak there; the same word anywhere else is.
    t = tmp_path / "tools"
    t.mkdir()
    (t / "bridges.py").write_text('FAMILIES = [("store", ("Zorblax", r"\\bzorblax\\b")),]\n'
                                  "# Zorblax asked for this\n", encoding="utf-8")
    found = _scan(str(tmp_path), "Zorblax\n", monkeypatch=monkeypatch)
    assert found == ["tools/bridges.py:2: denylist entry 1"]


def test_an_employer_the_app_names_for_its_products_is_not_a_leak_and_the_list_is_honest(
        tmp_path, monkeypatch):
    """An employer the app names for its products (Google's Gemini CLI, Google Cloud,
    Google Sheets) failed the checks of anyone whose tracker named it (2026-10-23). An
    employer the app names this way is allowed; any other one is still listed, and the
    allowed list holds only names the app's own text really uses."""
    import build_app
    import person
    sys.path.insert(0, ROOT)
    from tests import repo_files
    (tmp_path / "job_search_tracker.csv").write_text(
        "company,role\nGoogle LLC,Data Scientist\nQuayside Foods,Analyst\n")
    monkeypatch.setenv(person.STATE_ENV, str(tmp_path))
    tokens = set(build_app.denylist())
    assert "=Quayside Foods" in tokens
    assert not {"=Google", "=Google LLC"} & tokens
    text = ""
    for rel in repo_files.tracked(root=ROOT):
        if rel and not rel.startswith("tools/openroles/") and rel.endswith((".py", ".md", ".txt")):
            try:
                with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                    text += fh.read()
            except (OSError, UnicodeDecodeError):
                pass
    for org in sorted(build_app.ALLOWED_ORGANIZATIONS):
        assert org in text, f"{org} is allowed but the app's own text never names it"


def test_a_pdf_text_operator_in_the_design_check_is_not_an_employer(tmp_path, monkeypatch):
    # The design check reads a page's text positions by the PDF's own two-letter operators;
    # an employer's short name on a person's denylist can be the same two letters. Only the
    # quoted operator in that file is set aside (2026-10-25).
    short = "".join(["T", "D"])
    t = _tree(tmp_path, {"tools/design_check.py": f'elif op in ("Td", "{short}"):\n'
                                                   f"# applied to {short} last week\n",
                         "tools/other.py": f'op = "{short}"\n'})
    found = _scan(t, short + "\n", monkeypatch=monkeypatch)
    assert found == ["tools/design_check.py:2: denylist entry 1", "tools/other.py:1: denylist entry 1"]


def test_a_files_own_allowance_holds_in_its_commits_diff_and_nowhere_else(tmp_path):
    # The tree scan gave the design check its allowance; its commit's diff did not, and the
    # push stopped on a PDF operator (2026-10-25). A message never takes a file's rules.
    short = "".join(["T", "D"])
    t = tmp_path / "patches.txt"
    t.write_text("commit abc\n"
                 f"Tidy the {short} reader\n"
                 "diff --git a/tools/design_check.py b/tools/design_check.py\n"
                 "+++ b/tools/design_check.py\n"
                 f'+            elif op in ("Td", "{short}"):\n'
                 "diff --git a/tools/other.py b/tools/other.py\n"
                 "+++ b/tools/other.py\n"
                 f'+op = "{short}"\n', encoding="utf-8")
    found = leak_scan.scan_text([str(t)], leak_scan.tokens_from([short]))
    assert found == ["patches.txt:2: denylist entry 1", "patches.txt:8: denylist entry 1"]


def test_a_committed_file_in_a_folder_a_working_copy_builds_is_scanned_too(tmp_path,
                                                                            monkeypatch):
    """The tree scan skips .venv, venv and node_modules, which a working copy makes for
    itself. build_app exports what is committed and app_watch writes the app's files out,
    then both scanned that way, so a committed venv/notes.txt holding a name passed them,
    and the scan before a push, while CI's --git scan found it (2026-10-25)."""
    import subprocess
    monkeypatch.setenv("LJS_LEAK_TOKENS", "Quillon Varga")
    files = {"venv/notes.txt": "Quillon Varga\n", ".venv/a.txt": "Quillon Varga\n",
             "tools/node_modules/b.txt": "Quillon Varga\n", "README.md": "fine\n"}
    export = _tree(tmp_path / "export", files)
    tokens = leak_scan.load_tokens(None)
    allow = leak_scan.load_allow(None)
    assert len(leak_scan.scan(export, tokens, allow, export=True)) == 3
    # A checkout: what it built for itself is still skipped, what it committed is read.
    repo = _tree(tmp_path / "repo", files)
    subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
    subprocess.run(["git", "-C", repo, "add", "-f", "venv/notes.txt", "README.md"], check=True)
    got = leak_scan.scan(repo, tokens, allow)
    assert [f.split(":")[0] for f in got] == ["venv/notes.txt"], got


def _market_table(entries, note=""):
    """A market table the way tools/markets.py writes one: two-space JSON, each board
    opening on its name and then its url."""
    import json
    return json.dumps({"country": "zz", "boards": entries, "note": note}, indent=2) + "\n"


def test_a_board_in_a_market_table_is_not_a_leak_and_a_person_there_still_is(tmp_path,
                                                                             monkeypatch):
    """The market tables name each country's public job boards, and a board the maintainer
    built a portal for can be on their denylist. Inside tools/markets/ only, a board's name
    and its own address are set aside, where the name is the address's; a person's name, an
    email, an employer or a contact id written there still fails (2026-10-25)."""
    board = "Zorblax" + " Jobs"
    site = "zorblaxjobs" + ".example"
    person, employer, contact = "Quillon Varga", "Quayside Foods", "corwin" + "_haldane"
    email = "quillon" + "@" + "realmail.net"
    ok = {"name": board, "url": "https://www." + site, "kind": "general",
          "source": "https://www." + site + "/about", "quote": board + " lists jobs in every town"}
    not_its_own = {"name": employer, "url": "https://jobs.example.org", "kind": "general"}
    files = {
        "tools/markets/zz.json": _market_table([ok], f"{person} at {employer}, {email}, {contact}"),
        "tools/markets/fields/yy.json": _market_table([not_its_own]),
        "tools/other.py": f"# {board} is searched\n",
    }
    t = _tree(tmp_path, files)
    found = _scan(t, "\n".join([board, person, "=" + employer, contact]), monkeypatch=monkeypatch)
    where = sorted((f.split(":")[0], f.split(": ", 1)[1]) for f in found)
    assert ("tools/markets/zz.json", "denylist entry 1") not in where     # the board itself
    assert ("tools/other.py", "denylist entry 1") in where                # outside the tables
    for entry in ("denylist entry 2", "denylist entry 3", "denylist entry 4", "email address"):
        assert ("tools/markets/zz.json", entry) in where, entry
    # A board whose name is not its own address's is read like any other line.
    assert ("tools/markets/fields/yy.json", "denylist entry 3") in where


def test_a_hunks_line_numbers_are_not_a_leak_and_its_function_name_is_read(tmp_path):
    # A hunk header's line number matched a short number on the denylist (2026-10-29): a line
    # number is never something written. The name git prints after it is still read.
    num, name = "6" + "47", "Quillon" + " Varga"
    t = tmp_path / "patches.txt"
    t.write_text("commit abc\nMove a test\n"
                 "diff --git a/tests/x.py b/tests/x.py\n"
                 "+++ b/tests/x.py\n"
                 f"@@ -638 +{num} @@ def test_stop():\n"
                 f"@@ -1,2 +3,4 @@ def test_{name.replace(' ', '_')}():\n"
                 f"+call({num})\n", encoding="utf-8")
    found = leak_scan.scan_text([str(t)], leak_scan.tokens_from([num, name]))
    assert found == ["patches.txt:6: denylist entry 2", "patches.txt:7: denylist entry 1"], found


def test_a_board_in_a_market_tables_diff_is_not_a_leak_either(tmp_path):
    """A commit's patch holds the table's added lines: the board in them passes as it does in
    the tree, and a person in them still fails."""
    board, site, person = "Zorblax" + " Jobs", "zorblaxjobs" + ".example", "Quillon Varga"
    table = _market_table([{"name": board, "url": "https://www." + site}], person)
    patch = tmp_path / "patches.txt"
    patch.write_text("commit abc\nAdd a market table\n"
                     "diff --git a/tools/markets/zz.json b/tools/markets/zz.json\n"
                     "+++ b/tools/markets/zz.json\n"
                     + "".join("+" + line + "\n" for line in table.splitlines()),
                     encoding="utf-8")
    found = leak_scan.scan_text([str(patch)], leak_scan.tokens_from([board, person]))
    assert [f.split(": ", 1)[1] for f in found] == ["denylist entry 2"], found
