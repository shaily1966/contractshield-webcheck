# ══════════════════════════════════════════════════════════════
# THE FREE PUBLIC CHECK
#
# A visitor uploads a contract and gets the real statutory
# findings back. No account, no payment, no AI.
#
# WHAT THIS IS NOT
#
# It is not the desktop product with a web skin. The desktop
# product's central claim is that the document never leaves the
# machine, and that claim CANNOT be true here — the file is
# uploaded to a server by definition. Pretending otherwise would
# be the single most damaging thing this project could do, because
# the audience is bound by confidentiality.
#
# So this app says so, before the upload box, in the first thing a
# visitor reads. And it earns the right to ask by holding nothing:
#
#   • the file is read into memory and never written to disk
#   • no database, no logging of contract text, no analytics
#   • nothing survives the request
#
# WHY IT COSTS NOTHING TO RUN
#
# The statutory engine is Python. There is no model call, so there
# is no marginal cost, so it can be free without qualification and
# without a usage cap. That is the whole argument for putting it
# in public: it is the half of the product no competitor can give
# away, because no competitor has a half that costs nothing.
#
# WHAT IT DELIBERATELY WITHHOLDS
#
# The AI review, replacement clauses, the Word add-in, tracked
# changes, matter history and the firm policy library. Those are
# the product. This is the proof.
# ══════════════════════════════════════════════════════════════
from __future__ import annotations

import io
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core_service import CoreService                          # noqa: E402
import core_schema as cs                                       # noqa: E402
import rules_engine                                            # noqa: E402

# Large documents are the product's job, not a free demo's. The
# limit is generous enough for any ordinary agreement and small
# enough that a free service cannot be used as a batch pipeline.
MAX_MB = 8
MAX_CHARS = 400_000

st.set_page_config(
    page_title="Free Ontario statutory check — ContractShield",
    page_icon="§",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════
# Presentation — the site's identity, in the constraints Streamlit
# allows. Citations in mono, statute green where a finding is
# verifiable, and nothing that implies a colour means more than it
# does.
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=IBM+Plex+Mono:wght@400;600&display=swap');
html, body, [class*="css"], .stMarkdown, .stApp{
  font-family:"Source Serif 4",Georgia,serif; color:#0e1216;}
.stApp{background:#ffffff}
#MainMenu, footer, header{visibility:hidden}
.block-container{padding-top:2.2rem;max-width:820px}
h1,h2,h3{font-family:"Instrument Serif",Georgia,serif;font-weight:400;
  letter-spacing:-.005em}
h1{font-size:44px;line-height:1.08;margin-bottom:.4rem}
.cs-eyebrow{font-family:"IBM Plex Mono",monospace;font-size:10.5px;
  letter-spacing:.13em;text-transform:uppercase;color:#7d5c1f;
  font-weight:600;margin-bottom:.5rem}
.cs-lede{font-size:19px;line-height:1.55;color:#3a424b;margin-bottom:1.1rem}
.cs-note{border-left:2px solid #a67c2e;padding:2px 0 2px 18px;margin:1.2rem 0;
  font-size:15px;line-height:1.6;color:#3a424b}
.cs-note strong{color:#0e1216}
.cs-verdict{border:1px solid #e6e8e8;border-left:3px solid #8f2b2b;
  padding:16px 20px;margin:1.2rem 0 .6rem;background:#fff}
.cs-verdict .v{font-family:"IBM Plex Mono",monospace;font-size:12px;
  letter-spacing:.1em;text-transform:uppercase;color:#8f2b2b;font-weight:600}
.cs-verdict .s{font-family:"IBM Plex Mono",monospace;font-size:11.5px;
  color:#3a424b;margin-top:6px;display:block}
.cs-verdict--ok{border-left-color:#0f5132}
.cs-verdict--ok .v{color:#0f5132}
.cs-f{border:1px solid #e6e8e8;padding:15px 18px;margin-bottom:10px;
  background:#fff}
.cs-f h4{font-family:"Source Serif 4",Georgia,serif;font-weight:600;
  font-size:16.5px;margin:.35rem 0 .3rem;line-height:1.35}
.cs-f p{font-size:14.8px;line-height:1.58;color:#3a424b;margin:0}
.cs-tag{display:inline-block;font-family:"IBM Plex Mono",monospace;
  font-size:9.5px;letter-spacing:.1em;text-transform:uppercase;font-weight:600;
  padding:3px 8px;margin-right:6px;border:1px solid}
.cs-t-crit{color:#8f2b2b;border-color:#e3c4c4;background:#fbf2f2}
.cs-t-high{color:#8f2b2b;border-color:#e3c4c4;background:#fbf2f2}
.cs-t-mod{color:#7d5c1f;border-color:#e0d3b8;background:#faf6ee}
.cs-t-stat{color:#0f5132;border-color:#bcd5c8;background:#e9f1ed}
.cs-quote{border-left:2px solid #e6e8e8;padding:7px 0 7px 13px;margin-top:11px;
  font-size:13.5px;line-height:1.5;color:#5b6270;font-style:italic}
.cs-prov{font-family:"IBM Plex Mono",monospace;font-size:11px;color:#0f5132;
  margin-top:10px;display:inline-block;text-decoration:none;
  border-bottom:1px solid #bcd5c8}
a.cs-prov:hover{border-bottom-color:#0f5132}
.cs-cov{border-left:3px solid #a67c2e;padding:15px 18px;background:#fafafa;
  font-size:14.5px;line-height:1.62;color:#3a424b;margin-top:1rem}
.cs-cov strong{color:#0e1216}
.cs-rule{border:none;border-top:1px solid #c9cdcd;margin:2.2rem 0 1.6rem}
.cs-fine{font-size:14px;line-height:1.6;color:#5b6270}
.stButton>button{font-family:"IBM Plex Mono",monospace;font-size:12.5px;
  letter-spacing:.06em;text-transform:uppercase;border-radius:0;
  border:1px solid #0e1216;background:#0e1216;color:#fff;padding:.6rem 1.6rem}
.stButton>button:hover{background:#000;color:#fff;border-color:#000}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# Header
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="cs-eyebrow">ContractShield · Free</div>',
            unsafe_allow_html=True)
st.markdown("# Check a contract against Ontario law.")
st.markdown(
    '<p class="cs-lede">Ninety-five statutory rules. Every finding names the '
    'provision it relies on. No account, no payment, and no AI — this is the '
    'rules engine alone.</p>', unsafe_allow_html=True)

# The disclosure comes BEFORE the upload box, not after it. A
# lawyer deciding whether to upload a client's agreement needs the
# answer at the moment of deciding.
st.markdown(
    '<div class="cs-note"><strong>Where this file goes.</strong> It is read '
    'into memory on the server, checked, and discarded. Nothing is written to '
    'disk, nothing is stored, and no contract text is logged. But it is still '
    'an upload to a server, so it is not the same as the desktop application, '
    'where the document never leaves your machine at all. For a client matter '
    'under a confidentiality obligation, use the desktop version.</div>',
    unsafe_allow_html=True)

st.markdown('<hr class="cs-rule"/>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# Reading the document — in memory, never to disk
# ══════════════════════════════════════════════════════════════
def read_upload(upload) -> tuple:
    """Extract text without touching the filesystem.

    Every library here is given a BytesIO rather than a path. A
    temporary file would be written to a server this app does not
    control, and the promise above would stop being true.
    """
    name = (upload.name or "").lower()
    data = upload.getvalue()

    if len(data) > MAX_MB * 1024 * 1024:
        return "", f"That file is over {MAX_MB} MB."

    try:
        if name.endswith(".pdf"):
            import pdfplumber
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                pages = [p.extract_text() or "" for p in pdf.pages[:60]]
            text = "\n".join(pages)
            if len(text.split()) < 40:
                return "", (
                    "Almost no text could be read from that PDF. It is "
                    "probably a scan, which needs optical character "
                    "recognition — the desktop application does that on your "
                    "own machine. This free check reads text-layer PDFs only.")
            return text[:MAX_CHARS], ""

        if name.endswith(".docx"):
            import docx
            document = docx.Document(io.BytesIO(data))
            parts = [p.text for p in document.paragraphs]
            for table in document.tables:
                for row in table.rows:
                    parts.append("\t".join(c.text for c in row.cells))
            return "\n".join(parts)[:MAX_CHARS], ""

        if name.endswith((".txt", ".md", ".rtf")):
            return data.decode("utf-8", errors="replace")[:MAX_CHARS], ""

    except Exception as e:
        return "", f"That file could not be read: {e}"

    return "", "Upload a PDF, a Word document, or a text file."


# ══════════════════════════════════════════════════════════════
# Input
# ══════════════════════════════════════════════════════════════
upload = st.file_uploader(
    "Upload a contract",
    type=["pdf", "docx", "txt", "md", "rtf"],
    label_visibility="collapsed",
    help="PDF, Word or text. Text-layer PDFs only — a scan needs the "
         "desktop application, which reads it on your own machine.",
)

pasted = ""
with st.expander("Or paste the text instead"):
    pasted = st.text_area(
        "Contract text", height=190, label_visibility="collapsed",
        placeholder="Paste the agreement here.")

known_types = sorted(set(rules_engine.CONTRACT_TYPE_PROFILES))
col_a, col_b = st.columns([2, 1])
with col_a:
    contract_type = st.selectbox(
        "Contract type",
        ["Detect from the document"] + known_types,
        help="Detection reads the document. Override it if the detected type "
             "is wrong — the wrong type means the wrong rules.")
with col_b:
    province = st.selectbox("Jurisdiction", ["Ontario", "Other province"])

run = st.button("Run the statutory check")


# ══════════════════════════════════════════════════════════════
# Rendering — provenance on every finding, coverage at the end
# ══════════════════════════════════════════════════════════════
RISK_TAG = {
    cs.RISK_CRITICAL: ("cs-t-crit", "Critical"),
    cs.RISK_HIGH: ("cs-t-high", "High"),
    cs.RISK_MODERATE: ("cs-t-mod", "Moderate"),
}


def esc(text: str) -> str:
    return (str(text or "").replace("&", "&amp;")
            .replace("<", "&lt;").replace(">", "&gt;"))


def render_finding(f):
    """One finding.

    The citation line previously printed `authority`, which for most
    rules is the same string as the title — so every finding said
    its own name twice and told the reader nothing. What a reader
    actually needs there is the evidence from their document and a
    way to read the provision.
    """
    cls, label = RISK_TAG.get(f.risk, ("cs-t-mod", f.risk.title()))
    provenance = ('<span class="cs-tag cs-t-stat">Verified against statute</span>'
                  if f.provenance == cs.PROV_DETERMINISTIC else "")

    body = [
        '<div class="cs-f">',
        f'<span class="cs-tag {cls}">{esc(label)}</span>{provenance}',
        f'<h4>{esc(f.clause_label)}</h4>',
        f'<p>{esc(f.finding)}</p>',
    ]
    if f.recommended_position:
        body.append(f'<p style="margin-top:8px"><em>Ask:</em> '
                    f'{esc(f.recommended_position)}</p>')

    # The words from their own document, where the rule found them.
    # A finding a reader cannot locate is a finding they cannot act
    # on.
    quote = (f.primary_quote or "").strip()
    if quote:
        shown = quote if len(quote) <= 180 else quote[:177].rstrip() + "…"
        body.append(f'<div class="cs-quote">{esc(shown)}</div>')

    # And the provision itself, linked. Only named when the
    # authority says something the title did not.
    if f.authority_url:
        caption = (f.authority if f.authority and f.authority != f.clause_label
                   else "Read the provision")
        body.append(f'<a class="cs-prov" href="{esc(f.authority_url)}" '
                    f'target="_blank" rel="noopener">{esc(caption)} &rarr;</a>')
    elif f.authority and f.authority != f.clause_label:
        body.append(f'<span class="cs-prov">{esc(f.authority)}</span>')

    body.append("</div>")
    st.markdown("".join(body), unsafe_allow_html=True)


def run_check(text: str, contract_type: str, province: str):
    service = CoreService()          # no ai_caller: this path never pays
    analysis = service.scan(
        text,
        contract_type="" if contract_type.startswith("Detect") else contract_type,
        province="Ontario" if province == "Ontario" else "",
    )

    findings = analysis.sorted_findings()
    statutory = [f for f in findings if f.provenance == cs.PROV_DETERMINISTIC]

    st.markdown('<hr class="cs-rule"/>', unsafe_allow_html=True)

    # Verdict
    critical = [f for f in findings if f.risk == cs.RISK_CRITICAL]
    if critical:
        verdict, cls = "Do not sign as drafted", "cs-verdict"
    elif findings:
        verdict, cls = "Review before signing", "cs-verdict"
    else:
        verdict, cls = "Nothing found by the rules that ran", "cs-verdict cs-verdict--ok"

    st.markdown(
        f'<div class="{cls}"><span class="v">{esc(verdict)}</span>'
        f'<span class="s">Detected as: {esc(analysis.contract_type or "not identified")} · '
        f'{len(findings)} finding{"s" if len(findings) != 1 else ""} · '
        f'{len(statutory)} verified against statute</span></div>',
        unsafe_allow_html=True)

    for f in findings:
        render_finding(f)

    # Coverage — the most important thing on the page when the list
    # is short, and the reason a clean result must never be read as
    # a clean contract.
    coverage = analysis.meta.get("coverage", {})
    rules_written = coverage.get("type_specific_rules", 0)
    has_pack = coverage.get("has_dedicated_pack", False)

    if has_pack:
        line = (f"<strong>Coverage.</strong> {rules_written} rules written for "
                f"this document type in Ontario, plus general Canadian checks.")
    else:
        line = ("<strong>Coverage.</strong> No statutory rule pack exists yet "
                "for this document type. Nothing here was checked against "
                "legislation, so an empty statutory list does not mean the "
                "contract is compliant — it means no rules applied.")

    blanks = analysis.meta.get("completeness", {}).get("blank_count", 0)
    if blanks:
        line += (f" {blanks} blank{'s' if blanks != 1 else ''} or "
                 f"placeholder{'s' if blanks != 1 else ''} found. Rules cannot "
                 f"assess a term that has not been filled in, so an unfilled "
                 f"document can read as clean.")

    line += (" This free check runs the rules only. It does not include the "
             "interpretive review, replacement clauses, or the Word "
             "integration.")
    st.markdown(f'<div class="cs-cov">{line}</div>', unsafe_allow_html=True)

    # What the desktop version adds. Stated once, at the end, after
    # the visitor has something in hand.
    st.markdown('<hr class="cs-rule"/>', unsafe_allow_html=True)
    st.markdown(
        '<p class="cs-fine">This is the rules engine. The desktop application '
        'adds interpretive analysis of the clauses no rule covers, replacement '
        'language, a Word add-in that inserts genuine tracked changes, '
        'right-click review of scanned PDFs, and matter history — and it runs '
        'entirely on your own machine, so the document never leaves it.</p>',
        unsafe_allow_html=True)
    st.link_button("Download the desktop application",
                   "https://contractshield.ca/#get")


# ══════════════════════════════════════════════════════════════
# Dispatch
# ══════════════════════════════════════════════════════════════
if run:
    text, error = ("", "")
    if upload is not None:
        text, error = read_upload(upload)
    elif pasted.strip():
        text = pasted[:MAX_CHARS]
    else:
        error = "Upload a contract or paste its text first."

    if error:
        st.error(error)
    elif len(text.split()) < 40:
        st.error(
            "There is very little text here to check. A contract of any "
            "length carries far more, so this is usually a scan or a file the "
            "reader could not open.")
    else:
        with st.spinner("Running ninety-five statutory rules…"):
            run_check(text, contract_type, province)

else:
    st.markdown('<hr class="cs-rule"/>', unsafe_allow_html=True)
    st.markdown(
        '<p class="cs-fine">Rules cover Ontario residential tenancy, purchase '
        'and sale, pre-construction and Tarion, employment, consumer '
        'protection and construction, plus federal rules that apply '
        'nationally. Every other contract type receives a clause checklist, '
        'and the result says plainly that no statutory pack applied.</p>'
        '<p class="cs-fine">ContractShield is not a law firm and does not '
        'provide legal advice. Findings are prepared for professional review '
        'and name the provision they rely on, which you should verify.</p>',
        unsafe_allow_html=True)
