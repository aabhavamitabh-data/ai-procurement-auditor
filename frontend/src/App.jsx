import { useState } from "react";
import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [audit, setAudit] = useState(null);
  const [audits, setAudits] = useState([]);

  const [reviewer, setReviewer] = useState("");
  const [comment, setComment] = useState("");

  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [reviewLoading, setReviewLoading] = useState(false);

  const [error, setError] = useState("");

  async function runAudit() {
    if (!file) {
      setError("Please select a PDF invoice first.");
      return;
    }

    setLoading(true);
    setError("");
    setAudit(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(
        `${API_URL}/audit/invoice`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Invoice audit failed."
        );
      }

      setAudit(data);

      await loadAuditHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadAuditHistory() {
    setHistoryLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/audits`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Failed to load audit history."
        );
      }

      setAudits(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setHistoryLoading(false);
    }
  }

  async function loadAudit(auditId) {
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/audits/${auditId}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to load audit."
        );
      }

      const transactionalEvidence =
        data.evidence?.filter(
          (item) =>
            !item.source.endsWith(".txt")
        ) || [];

      const policyEvidence =
        data.evidence?.filter(
          (item) =>
            item.source.endsWith(".txt")
        ) || [];

      setAudit({
        audit_id: data.id,
        invoice_number:
          data.invoice_number,
        decision: data.decision,
        risk_level: data.risk_level,
        findings: data.findings || [],
        transactional_evidence:
          transactionalEvidence,
        policy_evidence:
          policyEvidence,
        guardrail_flags:
          data.guardrail_flags || [],
        recommended_action:
          data.recommended_action,
        review_status:
          data.review_status || "PENDING",
        reviewed_by:
          data.reviewed_by || "",
        review_comment:
          data.review_comment || "",
        reviewed_at:
          data.reviewed_at || null,
        created_at:
          data.created_at || null,
      });

      setReviewer(
        data.reviewed_by || ""
      );

      setComment(
        data.review_comment || ""
      );

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (err) {
      setError(err.message);
    }
  }

  async function submitReview(status) {
    if (!audit?.audit_id) {
      setError("No audit selected.");
      return;
    }

    if (!reviewer.trim()) {
      setError(
        "Please enter the reviewer name."
      );
      return;
    }

    setReviewLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/audits/${audit.audit_id}/review`,
        {
          method: "POST",
          headers: {
            "Content-Type":
              "application/json",
          },
          body: JSON.stringify({
            status,
            reviewed_by: reviewer,
            comment,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Failed to submit review."
        );
      }

      setAudit((previous) => ({
        ...previous,
        review_status:
          data.review_status,
        reviewed_by:
          data.reviewed_by,
        review_comment:
          data.review_comment,
        reviewed_at:
          data.reviewed_at,
      }));

      await loadAuditHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setReviewLoading(false);
    }
  }

  function getRiskClass(risk) {
    if (risk === "CRITICAL") {
      return "risk-critical";
    }

    if (risk === "HIGH") {
      return "risk-high";
    }

    if (risk === "MEDIUM") {
      return "risk-medium";
    }

    return "risk-low";
  }

  function getReviewClass(status) {
    if (status === "APPROVED") {
      return "review-approved";
    }

    if (status === "REJECTED") {
      return "review-rejected";
    }

    if (status === "ON_HOLD") {
      return "review-hold";
    }

    return "review-pending";
  }

  function renderDetails(details) {
  if (
    details === null ||
    details === undefined
  ) {
    return null;
  }

  if (
    typeof details === "object" &&
    Object.keys(details).length === 0
  ) {
    return null;
  }

  return (
    <details className="evidence-details">
      <summary>
        View details
      </summary>

      <pre className="evidence-json">
        {JSON.stringify(
          details,
          null,
          2
        )}
      </pre>
    </details>
  );
}

  return (
    <div className="app">

      {/* =========================
          HEADER
      ========================== */}

      <header className="header">
        <h1>
          AI Procurement Auditor
        </h1>

        <p>
          Intelligent invoice
          verification and human
          review
        </p>
      </header>

      <main className="container">

        {/* =========================
            UPLOAD
        ========================== */}

        <section className="card">
          <h2>
            Audit an Invoice
          </h2>

          <div className="upload-row">
            <input
              type="file"
              accept=".pdf,application/pdf"
              onChange={(event) => {
                setFile(
                  event.target.files?.[0] ||
                    null
                );
                setError("");
              }}
            />

            <button
              onClick={runAudit}
              disabled={loading}
            >
              {loading
                ? "Running Audit..."
                : "Run Audit"}
            </button>
          </div>

          {file && (
            <p className="selected-file">
              Selected: {file.name}
            </p>
          )}

          {error && (
            <div className="error">
              {error}
            </div>
          )}
        </section>

        {/* =========================
            AUDIT RESULT
        ========================== */}

        {audit && (
          <section className="card audit-result">

            <div className="audit-header">

              <div>
                <h2>
                  Invoice{" "}
                  {audit.invoice_number}
                </h2>

                {audit.audit_id && (
                  <p className="audit-id">
                    Audit ID #
                    {audit.audit_id}
                  </p>
                )}
              </div>

              <div className="status-summary">

                <div>
                  <strong>
                    Decision
                  </strong>

                  <span>
                    {audit.decision}
                  </span>
                </div>

                <div>
                  <strong>
                    Risk
                  </strong>

                  <span
                    className={getRiskClass(
                      audit.risk_level
                    )}
                  >
                    {audit.risk_level}
                  </span>
                </div>

              </div>
            </div>

            {/* =====================
                FINDINGS
            ====================== */}

            <section className="result-section">
              <h2>
                Findings
              </h2>

              {audit.findings?.length >
              0 ? (
                audit.findings.map(
                  (
                    finding,
                    index
                  ) => (
                    <div
                      className="finding"
                      key={index}
                    >
                      <div className="finding-title">

                        <strong>
                          {finding.type}
                        </strong>

                        <span
                          className={getRiskClass(
                            finding.severity
                          )}
                        >
                          {
                            finding.severity
                          }
                        </span>

                      </div>

                      <p>
                        {
                          finding.description
                        }
                      </p>

                      {finding.details &&
                        Object.keys(
                          finding.details
                        ).length >
                          0 && (
                          <pre>
                            {JSON.stringify(
                              finding.details,
                              null,
                              2
                            )}
                          </pre>
                        )}
                    </div>
                  )
                )
              ) : (
                <p>
                  No findings.
                </p>
              )}
            </section>

            {/* =====================
                RECOMMENDED ACTION
            ====================== */}

            <section className="result-section">
              <h2>
                Recommended Action
              </h2>

              <div className="recommendation">
                {
                  audit.recommended_action
                }
              </div>
            </section>

            {/* =====================
                EVIDENCE
            ====================== */}

            <section className="result-section">
              <h2>
                Evidence
              </h2>

              {audit.transactional_evidence?.map(
                (
                  item,
                  index
                ) => (
                  <div
                    className="evidence"
                    key={`transaction-${index}`}
                  >
                    <strong>
                      {item.source}
                    </strong>

                    <p>
                      {
                        item.description
                      }
                    </p>

                    {renderDetails(
                      item.details
                    )}
                  </div>
                )
              )}

              {audit.policy_evidence?.map(
                (
                  item,
                  index
                ) => (
                  <div
                    className="evidence policy-evidence"
                    key={`policy-${index}`}
                  >
                    <strong>
                      {item.source}
                    </strong>

                    <p>
                      {
                        item.description
                      }
                    </p>

                    {renderDetails(
                      item.details
                    )}
                  </div>
                )
              )}
            </section>

            {/* =====================
                HUMAN REVIEW
            ====================== */}

            <section className="result-section">
              <h2>
                Human Review
              </h2>

              <div className="review-status">
                Current status:{" "}
                <strong>
                  {audit.review_status ||
                    "PENDING"}
                </strong>

                {audit.reviewed_by && (
                  <>
                    {" "}
                    by{" "}
                    <strong>
                      {
                        audit.reviewed_by
                      }
                    </strong>
                  </>
                )}
              </div>

              <input
                type="text"
                placeholder="Reviewer name"
                value={reviewer}
                onChange={(event) =>
                  setReviewer(
                    event.target.value
                  )
                }
              />

              <textarea
                placeholder="Review comment"
                value={comment}
                onChange={(event) =>
                  setComment(
                    event.target.value
                  )
                }
              />

              <div className="review-buttons">

                <button
                  className="approve-button"
                  disabled={
                    reviewLoading
                  }
                  onClick={() =>
                    submitReview(
                      "APPROVED"
                    )
                  }
                >
                  Approve
                </button>

                <button
                  className="hold-button"
                  disabled={
                    reviewLoading
                  }
                  onClick={() =>
                    submitReview(
                      "ON_HOLD"
                    )
                  }
                >
                  Place on Hold
                </button>

                <button
                  className="reject-button"
                  disabled={
                    reviewLoading
                  }
                  onClick={() =>
                    submitReview(
                      "REJECTED"
                    )
                  }
                >
                  Reject
                </button>

              </div>

              {audit.reviewed_at && (
                <p className="review-time">
                  Reviewed at:{" "}
                  {audit.reviewed_at}
                </p>
              )}

              {audit.review_comment && (
                <div className="review-comment">

                  <strong>
                    Review comment:
                  </strong>

                  <p>
                    {
                      audit.review_comment
                    }
                  </p>

                </div>
              )}
            </section>
          </section>
        )}

        {/* =========================
            AUDIT HISTORY
        ========================== */}

        <section className="card">

          <div className="history-header">

            <div>
              <h2>
                Audit History
              </h2>

              <p>
                Review previously
                processed invoices.
              </p>
            </div>

            <button
              onClick={
                loadAuditHistory
              }
              disabled={
                historyLoading
              }
            >
              {historyLoading
                ? "Loading..."
                : "Refresh History"}
            </button>

          </div>

          {audits.length === 0 ? (
            <p className="empty-history">
              No audits loaded yet.
              Click{" "}
              <strong>
                Refresh History
              </strong>{" "}
              to view previous
              audits.
            </p>
          ) : (
            <div className="audit-history">

              <div className="history-row history-heading">

                <strong>
                  ID
                </strong>

                <strong>
                  Invoice
                </strong>

                <strong>
                  Risk
                </strong>

                <strong>
                  Decision
                </strong>

                <strong>
                  Review
                </strong>

              </div>

              {audits.map(
                (item) => (
                  <div
                    className="history-row"
                    key={item.id}
                    onClick={() =>
                      loadAudit(
                        item.id
                      )
                    }
                  >

                    <span>
                      #{item.id}
                    </span>

                    <span>
                      {
                        item.invoice_number
                      }
                    </span>

                    <span
                      className={getRiskClass(
                        item.risk_level
                      )}
                    >
                      {
                        item.risk_level
                      }
                    </span>

                    <span>
                      {
                        item.decision
                      }
                    </span>

                    <span
                      className={getReviewClass(
                        item.review_status
                      )}
                    >
                      {item.review_status ||
                        "PENDING"}
                    </span>

                  </div>
                )
              )}

            </div>
          )}
        </section>

      </main>
    </div>
  );
}

export default App;