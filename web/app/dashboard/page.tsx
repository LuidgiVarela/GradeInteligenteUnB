import Link from "next/link";

export default function DashboardPage() {
  return (
    <main className="dashboard-page">
      <section className="dashboard-header">
        <p className="dashboard-kicker">Painel do estudante</p>
        <h1>Dashboard de grades</h1>
        <p>Escolha o periodo, entre no planejador ou abra suas grades salvas.</p>
      </section>

      <section className="dashboard-grid">
        <article className="dash-card active">
          <h2>2026.1</h2>
          <p>Dados de disciplinas disponiveis.</p>
          <div className="dash-actions">
            <Link href="/planner?period=2026.1">Abrir planejador</Link>
            <Link href="/grades?period=2026.1">Ver grades salvas</Link>
          </div>
        </article>

        <article className="dash-card disabled">
          <h2>2026.2</h2>
          <p>Estrutura pronta para receber os dados.</p>
          <div className="dash-actions">
            <span className="disabled-label">Em breve</span>
          </div>
        </article>
      </section>

      <section className="dashboard-footer-links">
        <Link href="/">Voltar para landing</Link>
      </section>
    </main>
  );
}
