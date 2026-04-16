import { Evaluation } from "@/lib/contracts";

const criterionLabels: Record<string, string> = {
  history_coverage: "History coverage",
  safety_screening: "Safety screening",
  diagnostic_reasoning: "Diagnostic reasoning",
  communication: "Communication",
  structure: "Structure",
};

export function EvaluationReport({ evaluation }: { evaluation: Evaluation }) {
  const rubricEntries = Object.entries(evaluation.criteria ?? {});

  return (
    <section className="evaluation-report">
      <div className="evaluation-report__hero">
        <div>
          <p className="eyebrow">Coach evaluation</p>
          <h2>Structured reflection on this consultation</h2>
          <p>
            This feedback is designed for clinical reasoning training and
            communication practice, not for real-patient diagnosis or treatment.
          </p>
        </div>
        <div className="score-card">
          <span className="score-card__label">Overall score</span>
          <strong>{evaluation.overallScore}</strong>
          <span className="score-card__caption">
            Rubric-based educational feedback
          </span>
        </div>
      </div>

      <div className="rubric-grid">
        {rubricEntries.map(([criterion, score]) => (
          <article key={criterion} className="rubric-card">
            <span>{criterionLabels[criterion] ?? criterion}</span>
            <strong>{score}</strong>
          </article>
        ))}
      </div>

      <div className="evaluation-grid">
        <article className="detail-card">
          <h3>Strengths</h3>
          <ul className="detail-list">
            {evaluation.strengths.length ? (
              evaluation.strengths.map((item) => <li key={item}>{item}</li>)
            ) : (
              <li>No specific strengths were returned for this session.</li>
            )}
          </ul>
        </article>

        <article className="detail-card">
          <h3>Missed questions</h3>
          <ul className="detail-list">
            {evaluation.missingQuestions.length ? (
              evaluation.missingQuestions.map((item) => (
                <li key={item}>{item}</li>
              ))
            ) : (
              <li>You covered the key question set for this case.</li>
            )}
          </ul>
        </article>

        <article className="detail-card">
          <h3>Safety concerns</h3>
          <ul className="detail-list">
            {evaluation.safetyConcerns.length ? (
              evaluation.safetyConcerns.map((item) => (
                <li key={item}>{item}</li>
              ))
            ) : (
              <li>
                No major red-flag omissions were detected in this transcript.
              </li>
            )}
          </ul>
        </article>

        <article className="detail-card detail-card--wide">
          <h3>Diagnostic reasoning feedback</h3>
          <p>{evaluation.reasoningFeedback}</p>
          <h3>Suggested next step</h3>
          <p>{evaluation.suggestedImprovement}</p>
        </article>
      </div>
    </section>
  );
}
