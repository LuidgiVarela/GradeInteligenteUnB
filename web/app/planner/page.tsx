"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

type Discipline = {
  id: number;
  code: string;
  name: string;
  department: string;
  classes_count: number;
};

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

type ConflictResponse = {
  has_conflict: boolean;
};

type TimeRow = {
  start: string;
  end: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const SAVED_KEY = "grade-inteligente:saved";
const DAYS = [
  { id: 1, label: "Seg" },
  { id: 2, label: "Ter" },
  { id: 3, label: "Qua" },
  { id: 4, label: "Qui" },
  { id: 5, label: "Sex" },
  { id: 6, label: "Sab" },
];

const TIME_ROWS: TimeRow[] = [
  { start: "08:00", end: "08:55" },
  { start: "08:55", end: "09:50" },
  { start: "10:00", end: "10:55" },
  { start: "10:55", end: "11:50" },
  { start: "12:00", end: "12:55" },
  { start: "12:55", end: "13:50" },
  { start: "14:00", end: "14:55" },
  { start: "14:55", end: "15:50" },
  { start: "16:00", end: "16:55" },
  { start: "16:55", end: "17:50" },
  { start: "18:00", end: "18:55" },
  { start: "19:00", end: "19:50" },
  { start: "19:50", end: "20:40" },
  { start: "20:50", end: "21:40" },
  { start: "21:40", end: "22:30" },
];

export default function PlannerPage() {
  const [period, setPeriod] = useState("2026.1");
  const [loadId, setLoadId] = useState<string | null>(null);
  const activeKey = `grade-inteligente:active:${period}`;

  const [query, setQuery] = useState("");
  const [disciplines, setDisciplines] = useState<Discipline[]>([]);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchError, setSearchError] = useState<string | null>(null);

  const [classesByDiscipline, setClassesByDiscipline] = useState<Record<number, ClassOffering[]>>({});
  const [classesLoading, setClassesLoading] = useState<Record<number, boolean>>({});
  const [expandedDisciplineId, setExpandedDisciplineId] = useState<number | null>(null);

  const [selectedClasses, setSelectedClasses] = useState<ClassOffering[]>([]);
  const [scheduleName, setScheduleName] = useState("");
  const [warning, setWarning] = useState<string | null>(null);

  const trimmedQuery = query.trim();
  const hasActiveSearch = trimmedQuery.length > 0;

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setPeriod(params.get("period") ?? "2026.1");
    setLoadId(params.get("load"));
  }, []);

  useEffect(() => {
    const rawActive = window.localStorage.getItem(activeKey);
    if (rawActive) {
      try {
        setSelectedClasses(JSON.parse(rawActive) as ClassOffering[]);
      } catch {
        window.localStorage.removeItem(activeKey);
      }
    }

    if (!loadId) {
      return;
    }
    const rawSaved = window.localStorage.getItem(SAVED_KEY);
    if (!rawSaved) {
      return;
    }
    try {
      const parsed = JSON.parse(rawSaved) as SavedSchedule[];
      const found = parsed.find((item) => item.id === loadId && item.period === period);
      if (found) {
        setSelectedClasses(found.classes);
        setScheduleName(found.name);
        setWarning(`Grade "${found.name}" carregada.`);
      }
    } catch {
      window.localStorage.removeItem(SAVED_KEY);
    }
  }, [activeKey, loadId, period]);

  useEffect(() => {
    window.localStorage.setItem(activeKey, JSON.stringify(selectedClasses));
  }, [activeKey, selectedClasses]);

  useEffect(() => {
    const controller = new AbortController();

    if (!hasActiveSearch) {
      setDisciplines([]);
      setExpandedDisciplineId(null);
      setSearchLoading(false);
      setSearchError(null);
      return () => controller.abort();
    }

    const timer = setTimeout(async () => {
      setSearchLoading(true);
      setSearchError(null);
      try {
        const endpoint = `${API_URL}/disciplines?search=${encodeURIComponent(trimmedQuery)}`;
        const res = await fetch(endpoint, { signal: controller.signal });
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`);
        }
        setDisciplines((await res.json()) as Discipline[]);
      } catch (err: unknown) {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        setSearchError("Falha ao buscar disciplinas.");
      } finally {
        setSearchLoading(false);
      }
    }, 250);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [hasActiveSearch, trimmedQuery]);

  async function loadClasses(disciplineId: number): Promise<void> {
    if (classesByDiscipline[disciplineId]) {
      setExpandedDisciplineId((prev) => (prev === disciplineId ? null : disciplineId));
      return;
    }

    setClassesLoading((prev) => ({ ...prev, [disciplineId]: true }));
    try {
      const res = await fetch(`${API_URL}/disciplines/${disciplineId}/classes`);
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const classes = (await res.json()) as ClassOffering[];
      setClassesByDiscipline((prev) => ({ ...prev, [disciplineId]: classes }));
      setExpandedDisciplineId(disciplineId);
    } catch {
      setWarning("Falha ao carregar turmas da disciplina.");
    } finally {
      setClassesLoading((prev) => ({ ...prev, [disciplineId]: false }));
    }
  }

  async function addClass(candidate: ClassOffering): Promise<void> {
    const sameDiscipline = selectedClasses.find(
      (selected) => selected.discipline_code === candidate.discipline_code,
    );
    const currentSelection = sameDiscipline
      ? selectedClasses.filter((selected) => selected.id !== sameDiscipline.id)
      : selectedClasses;

    const payload = {
      selected_classes: currentSelection.map((item) => ({
        class_id: item.id,
        discipline_code: item.discipline_code,
        class_code: item.code,
        slots: item.slots.map((slot) => ({
          day_of_week: slot.day_of_week,
          start_time: slot.start_time,
          end_time: slot.end_time,
        })),
      })),
      candidate_class: {
        class_id: candidate.id,
        discipline_code: candidate.discipline_code,
        class_code: candidate.code,
        slots: candidate.slots.map((slot) => ({
          day_of_week: slot.day_of_week,
          start_time: slot.start_time,
          end_time: slot.end_time,
        })),
      },
    };

    try {
      const res = await fetch(`${API_URL}/schedule/check-conflicts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const check = (await res.json()) as ConflictResponse;
      if (check.has_conflict) {
        setWarning("Nao foi possivel adicionar a turma: choque de horarios com disciplinas ja selecionadas.");
        return;
      }
      setSelectedClasses([...currentSelection, candidate]);
      setWarning(null);
    } catch {
      setWarning("Falha ao verificar conflitos.");
    }
  }

  function removeClass(classId: number): void {
    setSelectedClasses((prev) => prev.filter((item) => item.id !== classId));
    setWarning(null);
  }

  function saveSchedule(): void {
    const name = scheduleName.trim();
    if (!name) {
      setWarning("Digite um nome para salvar a grade.");
      return;
    }
    const rawSaved = window.localStorage.getItem(SAVED_KEY);
    let currentSaved: SavedSchedule[] = [];
    if (rawSaved) {
      try {
        currentSaved = JSON.parse(rawSaved) as SavedSchedule[];
      } catch {
        currentSaved = [];
      }
    }
    const newSchedule: SavedSchedule = {
      id: `${Date.now()}`,
      name,
      period,
      classes: selectedClasses,
      created_at: new Date().toISOString(),
    };
    window.localStorage.setItem(SAVED_KEY, JSON.stringify([newSchedule, ...currentSaved]));
    setWarning(`Grade "${name}" salva com sucesso.`);
  }

  const cellMap = useMemo(() => {
    const map = new Map<string, ClassOffering>();
    selectedClasses.forEach((classItem) => {
      classItem.slots.forEach((slot) => {
        const slotStart = toMinutes(slot.start_time);
        const slotEnd = toMinutes(slot.end_time);
        TIME_ROWS.forEach((row, rowIndex) => {
          const rowStart = toMinutes(row.start);
          const rowEnd = toMinutes(row.end);
          if (slot.day_of_week >= 1 && slot.day_of_week <= 6 && slotStart < rowEnd && rowStart < slotEnd) {
            map.set(`${slot.day_of_week}-${rowIndex}`, classItem);
          }
        });
      });
    });
    return map;
  }, [selectedClasses]);

  return (
    <main className="page">
      <section className="panel left">
        <div className="planner-top">
          <Link href="/dashboard" className="back-link">
            {"<-"} Dashboard
          </Link>
          <span className="period-badge">{period}</span>
        </div>
        <h1>Planejador</h1>
        <p className="muted">Digite nome ou codigo da disciplina para buscar.</p>
        <input
          className="search"
          type="text"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Ex: MAT0027 ou Calculo"
        />
        {!hasActiveSearch && <p className="muted">Nenhuma disciplina exibida ate voce iniciar a busca.</p>}
        {searchLoading && <p className="muted">Buscando...</p>}
        {searchError && <p className="warning">{searchError}</p>}
        {hasActiveSearch && disciplines.length === 0 && !searchLoading && !searchError && (
          <p className="muted">Nenhum resultado para "{trimmedQuery}".</p>
        )}

        <div className="list">
          {hasActiveSearch &&
            disciplines.map((discipline) => (
              <article key={discipline.id} className="discipline-card">
                <header>
                  <strong>
                    {discipline.code} - {discipline.name}
                  </strong>
                  <span>{discipline.classes_count} turmas</span>
                </header>
                <p className="muted">Departamento: {discipline.department || "-"}</p>
                <button
                  className="btn"
                  onClick={() => loadClasses(discipline.id)}
                  disabled={classesLoading[discipline.id]}
                >
                  {classesLoading[discipline.id]
                    ? "Carregando..."
                    : expandedDisciplineId === discipline.id
                      ? "Ocultar turmas"
                      : "Ver turmas"}
                </button>
                {expandedDisciplineId === discipline.id && classesByDiscipline[discipline.id] && (
                  <div className="classes-list">
                    {classesByDiscipline[discipline.id].map((classItem) => (
                      <div key={classItem.id} className="class-row">
                        <div>
                          <strong>Turma {classItem.code}</strong>
                          <p>Professor: {classItem.professor ?? "-"}</p>
                          <p>
                            {classItem.slots
                              .map(
                                (slot) =>
                                  `${slot.day_label} ${slot.start_time.slice(0, 5)}-${slot.end_time.slice(0, 5)}`,
                              )
                              .join(" | ")}
                          </p>
                        </div>
                        <button className="btn primary" onClick={() => addClass(classItem)}>
                          Adicionar
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </article>
            ))}
        </div>
      </section>

      <section className="panel right">
        <div className="grid-header">
          <h2>Grade semanal</h2>
          <p className="muted">Blocos oficiais da UnB (1h50 por aula)</p>
        </div>
        {warning && <p className="warning">{warning}</p>}

        <div className="save-row">
          <input
            className="save-input"
            type="text"
            value={scheduleName}
            onChange={(event) => setScheduleName(event.target.value)}
            placeholder='Nome da grade (ex: "Grade noturna")'
          />
          <button className="btn save-btn" onClick={saveSchedule}>
            Salvar grade
          </button>
          <Link className="btn" href={`/grades?period=${period}`}>
            Ver grades salvas
          </Link>
        </div>

        <div className="selected-list">
          {selectedClasses.map((item) => (
            <div key={item.id} className="selected-pill">
              <span>
                {item.discipline_code} - Turma {item.code}
              </span>
              <button onClick={() => removeClass(item.id)}>Remover</button>
            </div>
          ))}
        </div>

        <div className="table-wrap">
          <table className="schedule-table">
            <colgroup>
              <col className="col-time" />
              {DAYS.map((day) => (
                <col key={day.id} className="col-day" />
              ))}
            </colgroup>
            <thead>
              <tr>
                <th>Horario</th>
                {DAYS.map((day) => (
                  <th key={day.id}>{day.label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {TIME_ROWS.map((row, rowIndex) => (
                <tr key={`${row.start}-${row.end}`}>
                  <td className="time-cell">
                    {row.start} - {row.end}
                  </td>
                  {DAYS.map((day) => {
                    const cellClass = cellMap.get(`${day.id}-${rowIndex}`);
                    return (
                      <td key={`${day.id}-${rowIndex}`}>
                        <div className={`slot-cell ${cellClass ? "filled" : ""}`}>
                          {cellClass ? (
                            <>
                              <strong>{cellClass.discipline_code}</strong>
                              <small>T{cellClass.code}</small>
                            </>
                          ) : null}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}

function toMinutes(hhmmOrHhmmss: string): number {
  const [h, m] = hhmmOrHhmmss.split(":").map(Number);
  return h * 60 + m;
}
