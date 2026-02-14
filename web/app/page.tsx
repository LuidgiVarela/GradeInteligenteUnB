import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="landing-minimal-page">
      <section className="landing-minimal-card">
        <p className="landing-minimal-kicker">Grade Inteligente UnB</p>
        <h1>Escolha o periodo e comece seu planejamento</h1>

        <div className="landing-minimal-periods">
          <Link className="landing-period-btn active" href="/planner?period=2026.1">
            26.1
          </Link>
          <button className="landing-period-btn" type="button" disabled>
            26.2
          </button>
        </div>

        <button className="landing-google-auth" type="button" disabled>
          Entrar com Google (em breve)
        </button>

        <div className="landing-minimal-links">
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/grades?period=2026.1">Grades salvas</Link>
        </div>
      </section>
    </main>
  );
}
