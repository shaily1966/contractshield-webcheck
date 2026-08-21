# ContractShield — free statutory check

The public web version. It runs the ninety-five Ontario statutory rules and
nothing else: no AI, no account, no payment, no storage.

## What it deliberately does not do

**It does not call a model.** That is why it can be free without a usage cap —
there is no marginal cost to running Python. The interpretive review, the
replacement language and the negotiation positions are the desktop product.

**It does not read scanned PDFs.** OCR belongs on the user's own machine, where
the document does not have to be uploaded at all. A scan is refused here with
an explanation rather than silently returning nothing, which is the failure
that makes a tool look broken.

**It does not write to disk.** Every file is read from memory. There is no
temporary file, no database and no logging of contract text.

## The honesty this app has to carry

The desktop product's central claim is that the document never leaves the
machine. That claim **cannot** be true of a web upload, and pretending
otherwise would be the most damaging thing this project could do — the audience
is bound by confidentiality and may repeat the claim to a client.

So the disclosure appears **before** the upload box, not after it, and it says
plainly that this is a server upload and the desktop version is the one for a
client matter under a confidentiality obligation.

Do not move that notice below the fold.

## Deploying

Streamlit Community Cloud, free tier:

1. Push this folder to a public GitHub repository
2. share.streamlit.io → New app → point it at `web_check.py`
3. It builds from `requirements.txt`

Then change the website's **See a full review** button to the resulting URL.

## Keeping it in step with the desktop product

The rule modules here are copies. When a rule changes in the main application,
copy the changed module across and redeploy, or the free check will report
findings the paid product no longer produces — which is worse than not having
a free check at all.

Files to keep in step:

    core_service.py  core_schema.py  rules_engine.py
    contract_facts.py  fact_extraction.py  aps_facts.py  aps_rules.py
    doc_structure.py  deal_failures.py  completeness.py
    contract_profiles.py  commercial_profiles.py
    precon_rules.py  precon_profile.py
    employment_rules.py  consumer_rules.py
    bilingual.py  data_residency.py  local_tls.py
    pipeda_compliance.py  precedent_clauses.py

## Limits

    8 MB per file · 60 PDF pages · 400,000 characters

Generous for any ordinary agreement, small enough that a free service cannot be
used as a batch pipeline.
