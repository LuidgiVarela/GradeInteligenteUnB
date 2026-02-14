"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

type Slot = {
  id: number;
  day_of_week: number;
  day_label: string;
  start_time: string;
  end_time: string;
};

type ClassOffering = {
  id: number;
  code: string;
  term: string;
  discipline_code: string;
  discipline_name: string;
  professor: string | null;
  slots: Slot[];
};

type SavedSchedule = {
  id: string;
  name: string;
  period: string;
  classes: ClassOffering[];
  created_at: string;
};

const SAVED_KEY = "grade-inteligente:saved";

export default function SavedSchedulesPage() {
  const [period, setPeriod] = useState("2026.1");
  const [saved, setSaved] = useState<SavedSchedule[]>([]);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setPeriod(params.get("period") ?? "2026.1");

    const raw = window.localStorage.getItem(SAVED_KEY);
    if (!raw) {
      setSaved([]);
      return;
    }
    try {
      setSaved(JSON.parse(raw) as SavedSchedule[]);
    } catch {
      window.localStorage.removeItem(SAVED_KEY);
      setSaved([]);
    }
  }, []);

  const filtered = useMemo(
    () => saved.filter((item) => item.period === period).sort((a, b) => b.created_at.localeCompare(a.created_at)),
    [saved, period],
  );

  function removeSchedule(id: string): void {
    const updated = saved.filter((item) => item.id !== id);
    setSaved(updated);
    window.localStorage.setItem(SAVED_KEY, JSON.stringify(updated));
  }

  return (
    <main className="grades-page">
      <header className="grades-header">
        <div>
          <p className="dashboard-kicker">Organizacao</p>
          <h1>Grades salvas</h1>
          <p>Periodo selecionado: {period}</p>
        </div>
        <div className="grades-actions">
          <Link className="btn" href="/dashboard">
            Dashboard
          </Link>
          <Link className="btn primary" href={`/planner?period=${period}`}>
            Abrir planejador
          </Link>
        </div>
      </header>

      <section className="grades-list">
        {filtered.length === 0 ? (
          <article className="grade-card empty">
            <strong>Nenhuma grade salva neste periodo.</strong>
            <p>Crie uma grade no planejador e salve com um nome para aparecer aqui.</p>
          </article>
        ) : (
          filtered.map((item) => (
            <article key={item.id} className="grade-card">
              <div>
                <strong>{item.name}</strong>
                <p>
                  {item.classes.length} turma(s) | salvo em {new Date(item.created_at).toLocaleString("pt-BR")}
                </p>
              </div>
              <div className="grade-card-actions">
                <Link className="btn" href={`/planner?period=${period}&load=${item.id}`}>
                  Abrir
                </Link>
                <button className="btn" type="button" onClick={() => removeSchedule(item.id)}>
                  Excluir
                </button>
              </div>
            </article>
          ))
        )}
      </section>
    </main>
  );
}
