import streamlit as st
from pathlib import Path

from services.ingestion import register_document
from services.extraction import extract_facts
from services.validation import validate_facts
from services.review import review_fact
from services.storage import (
    initialize_database,
    save_record,
    load_records,
)
from services.reporting import (
    compose_report,
    verify_report,
    mark_ready,
    render_report,
)

st.set_page_config(
    page_title="Matter Intake Intelligence",
    page_icon="📁",
    layout="wide",
)

initialize_database()

st.title("Matter Intake Intelligence")
st.caption(
    "CEN4010 Final Project | Richie Bowes-Edwards"
)

st.warning(
    "Prototype: synthetic documents only. "
    "Human review required in all extraction modes. "
    "Not legal advice."
)

from services.ai_extraction import extract_ai_facts

st.sidebar.header("Matter Configuration")

extraction_mode = st.sidebar.radio(
    "Extraction Mode",
    ["Rule-based", "Generative AI (Qwen2.5)"]
)

st.sidebar.caption(
    "AI extraction requires Ollama running locally."
)

matter = st.sidebar.text_input(
    "Matter ID", "DEMO-001"
).strip()

actor = st.sidebar.text_input(
    "Reviewer Name", "Demo Reviewer"
)

role = st.sidebar.selectbox(
    "User Role",
    [
        "intake_staff",
        "designated_reviewer",
        "attorney_viewer",
    ],
)

st.sidebar.caption(
    "Demonstration roles only; "
    "not authenticated user accounts."
)

if not matter:
    st.error("Enter a matter ID.")
    st.stop()

if "active_reports" not in st.session_state:
    st.session_state.active_reports = {}

documents = load_records("documents", matter)
facts = load_records("facts", matter)
flags = validate_facts(facts)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Documents", len(documents))
c2.metric("Candidate Facts", len(facts))
c3.metric("Exception Flags", len(flags))
c4.metric(
    "Reviewed Facts",
    sum(f["status"] != "pending" for f in facts),
)

tabs = st.tabs([
    "Document Intake",
    "Extracted Facts",
    "Exception Flags",
    "Human Review",
    "Report",
    "Audit History",
])


def invalidate_report():
    st.session_state.active_reports.pop(matter, None)


def ingest_files(files):
    existing = {
        d["checksum"]
        for d in load_records("documents", matter)
    }

    added = 0

    for filename, content in files:
        try:
            doc = register_document(
                filename, content, matter
            )

            if doc["checksum"] in existing:
                st.warning(
                    f"Duplicate document skipped: {filename}"
                )
                continue

            candidates = (
                extract_ai_facts([doc])
                if extraction_mode == "Generative AI (Qwen2.5)"
                else extract_facts([doc])
            )

            save_record(
                "documents", doc["document_id"], doc
            )

            for fact in candidates:
                save_record(
                    "facts", fact["fact_id"], fact
                )

            existing.add(doc["checksum"])
            added += 1
            invalidate_report()

            st.success(f"Registered: {filename}")

        except Exception as error:
            st.error(f"{filename}: {error}")

    return added


with tabs[0]:
    st.header("Document Intake")

    uploads = st.file_uploader(
        "Upload synthetic TXT or PDF documents",
        type=["txt", "pdf"],
        accept_multiple_files=True,
    )

    if role != "attorney_viewer":

        if st.button("Process Uploaded Documents"):
            if not uploads:
                st.warning("Select documents first.")
            else:
                ingest_files([
                    (file.name, file.getvalue())
                    for file in uploads
                ])
                st.info("Refresh the dashboard below.")

        if st.button("Load Synthetic Demo Documents"):
            ingest_files([
                (path.name, path.read_bytes())
                for path in sorted(
                    Path("samples").glob("*.txt")
                )
            ])
            st.info("Refresh the dashboard below.")

    if st.button("Refresh Dashboard"):
        st.rerun()

    st.subheader("Document Inventory")

    for doc in documents:
        with st.expander(doc["filename"]):
            st.write("Document ID:", doc["document_id"])
            st.write("Pages:", doc["page_count"])
            st.code(doc["checksum"])


with tabs[1]:
    st.header("Extracted Candidate Facts")

    if facts:
        st.dataframe([
            {
                "Field": f["field"],
                "Value": f["value"],
                "Source": f["filename"],
                "Page": f["page"],
                "Confidence": f["confidence"],
                "Status": f["status"],
            }
            for f in facts
        ], use_container_width=True)
    else:
        st.info("No candidate facts available.")


with tabs[2]:
    st.header("Exception Detection")

    for flag in flags:
        title = (
            flag["type"].upper()
            + " | "
            + flag["field"]
        )

        with st.expander(title):
            st.write(flag["message"])

            for source in flag["sources"]:
                st.write(
                    source["filename"],
                    "| Page", source["page"],
                    "|", source["value"],
                )


with tabs[3]:
    st.header("Human Review Workbench")

    if role == "attorney_viewer":
        st.warning("This role cannot review facts.")

    elif not facts:
        st.info("Load documents first.")

    else:
        options = {
            f["fact_id"]: f for f in facts
        }

        selected = st.selectbox(
            "Select Candidate Fact",
            list(options),
            format_func=lambda key: (
                options[key]["field"]
                + " | "
                + options[key]["value"]
                + " | "
                + options[key]["filename"]
                + " | "
                + options[key]["status"]
            ),
        )

        fact = options[selected]

        st.write("Source:", fact["filename"])
        st.write("Page:", fact["page"])
        st.write("Current Status:", fact["status"])
        st.write("Version:", fact["version"])
        st.code(fact["excerpt"])

        action = st.selectbox(
            "Review Decision",
            ["approve", "correct", "reject", "open"],
        )

        correction = None

        if action == "correct":
            correction = st.text_input(
                "Corrected Value", fact["value"]
            )

        if st.button("Save Review Decision"):
            try:
                updated, event = review_fact(
                    fact,
                    action,
                    actor,
                    role,
                    correction,
                    expected_version=fact["version"],
                )

                save_record(
                    "facts", updated["fact_id"], updated
                )

                save_record(
                    "audit_events",
                    event["event_id"],
                    event,
                )

                invalidate_report()
                st.rerun()

            except Exception as error:
                st.error(str(error))


with tabs[4]:
    st.header("Matter Intake Report")

    if role != "attorney_viewer":
        if st.button("Generate Draft Report"):
            if not documents:
                st.warning("Load documents first.")
            else:
                report = compose_report(
                    matter, documents, facts, flags
                )

                save_record(
                    "reports",
                    report["report_id"],
                    report,
                )

                st.session_state.active_reports[
                    matter
                ] = report

    report = st.session_state.active_reports.get(
        matter
    )

    if report:
        st.write("Report Status:", report["status"])
        st.markdown(render_report(report))

        if role == "designated_reviewer":

            if report["status"] == "draft":
                if st.button("Verify Report"):
                    try:
                        updated = verify_report(
                            report, actor, role
                        )

                        save_record(
                            "reports",
                            updated["report_id"],
                            updated,
                        )

                        st.session_state.active_reports[
                            matter
                        ] = updated

                        st.rerun()

                    except Exception as error:
                        st.error(str(error))

            elif report["status"] == "verified":
                if st.button("Mark Ready for Attorney"):
                    try:
                        updated = mark_ready(
                            report, actor, role
                        )

                        save_record(
                            "reports",
                            updated["report_id"],
                            updated,
                        )

                        st.session_state.active_reports[
                            matter
                        ] = updated

                        st.rerun()

                    except Exception as error:
                        st.error(str(error))

        st.download_button(
            "Download Report",
            render_report(report),
            file_name="matter_intake_report.md",
            mime="text/markdown",
        )

    else:
        st.info("Generate a report to begin.")

    history = load_records("reports", matter)

    with st.expander("Report Revision History"):
        for item in history:
            st.write(
                item["report_id"],
                item["status"],
            )


with tabs[5]:
    st.header("Audit History")

    events = load_records("audit_events", matter)

    if events:
        st.dataframe(
            events,
            use_container_width=True,
        )
    else:
        st.info("No review decisions recorded.")

st.divider()
st.caption(
    "Florida Atlantic University | "
    "Principles of Software Engineering | CEN4010"
)
