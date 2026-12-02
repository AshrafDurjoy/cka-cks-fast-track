"""Course viewer for cka-cks-fast-track. Run: streamlit run ui/app.py

Every tab reads the repo's own files or runs its own scripts. Nothing on
these pages is typed in by hand.
"""
import os
import sys

import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import viewer_data as vd  # noqa: E402

LEVELS = ["unit", "integration", "functional", "e2e", "acceptance", "performance"]

st.set_page_config(page_title="CKA/CKS fast track", layout="wide")
st.title("CKA/CKS fast track: course viewer")
st.caption("Reads `%s` live. Refresh the page after a commit." % ROOT)

items = vd.load_backlog(ROOT)
by_id = {i["id"]: i for i in items}

t_items, t_tests, t_unchecked, t_order, t_tools = st.tabs(
    ["Items", "Tests", "Unchecked", "Run order", "Tools"])

with t_items:
    st.info("What am I looking at: every row of `docs/build-backlog.md`, the course's work queue. "
            "Pick one to read its full text and its README.")
    q = st.text_input("Filter by word", key="items_filter")
    statuses = sorted({i["status"].split(" (")[0] for i in items})
    pick = st.multiselect("Status", statuses, default=statuses, key="items_status")
    shown = [i for i in items if i["status"].split(" (")[0] in pick
             and (not q or q.lower() in (i["id"] + i["item"]).lower())]
    st.dataframe(pd.DataFrame([{"Item": i["id"], "Folder": i["path"] or "", "Status": i["status"],
                                "What": i["item"][:140]} for i in shown]),
                 hide_index=True, width="stretch")
    st.write("%d of %d items" % (len(shown), len(items)))
    sel = st.selectbox("Open an item", [i["id"] for i in shown] or ["none"], key="items_open")
    if sel in by_id:
        it = by_id[sel]
        st.markdown("**%s**: %s" % (it["id"], it["item"]))
        readme = os.path.join(ROOT, it["path"] or "", "README.md")
        if it["path"] and os.path.isfile(readme):
            with st.expander("README.md", expanded=False):
                with open(readme, encoding="utf-8") as f:
                    st.markdown(f.read())
        elif it["path"]:
            st.write("No README.md in `%s`." % it["path"])
        else:
            st.write("This row names no folder that exists.")

with t_tests:
    st.info("What am I looking at: which test files each item has. A tick means the file exists, "
            "not that it ran. The second table is what `docs/loop-2-index.md` says ran offline "
            "and what still needs your Mac. The button runs the real offline suite now.")
    rows = []
    for i in items:
        lv = vd.test_levels(ROOT, i["path"])
        rows.append({"Item": i["id"], "Folder": i["path"] or "", **{k: ("yes" if lv[k] else "") for k in LEVELS}})
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True, width="stretch")
    st.write("Items with each level written: " + ", ".join(
        "%s %d" % (k, int((df[k] == "yes").sum())) for k in LEVELS))
    st.subheader("Loop 2: ran offline vs needs the M1")
    st.dataframe(pd.DataFrame(vd.load_loop2_index(ROOT)), hide_index=True, width="stretch")
    if st.button("Run the offline suite now (about 90 s)", key="run_offline"):
        with st.spinner("Running scripts/offline-regression.sh"):
            code, out = vd.run_offline(ROOT)
        (st.success if code == 0 else st.error)("exit code %d" % code)
        st.code(out[-4000:] or "(no output)")

with t_unchecked:
    st.info("What am I looking at: files that say 'not checked', 'from memory' or 'not verified', "
            "counted by `scripts/unchecked-claims.sh`. A high count means read the source before "
            "you trust that file. It does not measure correctness.")
    top = st.slider("How many files", 10, 200, 40, key="unchecked_top")
    counts = vd.unchecked_counts(ROOT, top)
    st.bar_chart(pd.DataFrame(counts).set_index("file")["count"] if counts else pd.Series(dtype=int))
    st.dataframe(pd.DataFrame(counts), hide_index=True, width="stretch")
    f = st.selectbox("Show the lines in one file", [c["file"] for c in counts] or ["none"], key="unchecked_file")
    if counts and f != "none":
        lines = vd.unchecked_lines(ROOT, f)
        st.code("\n".join("%5d  %s" % (n, t[:200]) for n, t in lines) or "(none)")

with t_order:
    st.info("What am I looking at: the lab order for a 16 GB RAM, 512 GB disk Mac, from "
            "`docs/lab-run-order-16gb.md`. Memory and disk figures are estimates, not measured. "
            "Fill in the last column the first time you run each step.")
    st.markdown(vd.load_run_order_rules(ROOT))
    st.dataframe(pd.DataFrame(vd.load_run_order(ROOT)), hide_index=True, width="stretch")

with t_tools:
    st.info("What am I looking at: run one of the course's checkers on a sample file or on "
            "output you paste from your own cluster. It runs the real script on this machine. "
            "Nothing is sent anywhere. Do not paste secrets: plans and describe output can hold them.")
    name = st.selectbox("Checker", list(vd.TOOLS), key="tool_name")
    t = vd.TOOLS[name]
    st.write("Input: `%s`. Exit codes: %s. Script: `%s`." % (t["input"], t["exit"], t["script"]))
    fixtures = vd.tool_fixtures(ROOT, name)
    src = st.radio("Input from", ["Sample file", "Paste"], horizontal=True, key="tool_src")
    text = ""
    if src == "Sample file":
        fx = st.selectbox("Sample", fixtures, key="tool_fixture")
        with open(os.path.join(ROOT, fx), encoding="utf-8") as fh:
            text = fh.read()
        with st.expander("Sample content"):
            st.code(text[:5000])
    else:
        text = st.text_area("Paste here", height=200, key="tool_paste")
    if st.button("Run", key="tool_run"):
        code, out, err = vd.run_tool(ROOT, name, text)
        st.write("exit code **%d**" % code)
        st.code(out or "(no output)")
        if err:
            st.code(err[-3000:])
