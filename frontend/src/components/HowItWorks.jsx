import { strings } from "../lib/i18n.js";

// The pipeline in four steps, with the AWS services behind each (shown small).
export default function HowItWorks({ uiLang }) {
  const s = strings(uiLang);
  return (
    <section className="card how">
      <h2>{s.howTitle}</h2>
      <ol>
        {s.how.map(([icon, title, text, services]) => (
          <li key={title}>
            <span className="how-icon" aria-hidden="true">{icon}</span>
            <div>
              <strong>{title}</strong>
              <p>{text}</p>
              <small className="aws">{services}</small>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
