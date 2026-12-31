import { useCallback, useEffect, useState, type CSSProperties } from "react";
import { useTranslation } from "react-i18next";
import { Link, Navigate, useSearchParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { MEAL_TYPES } from "../api/planDefaults";
import {
  getCurrentWindow,
  listPlannedMeals,
  type CurrentWindow,
  type PlannedMeal,
} from "../api/plannedMeals";
import { useAuth } from "../auth/context";
import PageHeader from "../components/PageHeader";
import TextField from "../components/TextField";
import { addDays, datesBetween } from "../log/dates";
import PlanCell from "../plan/PlanCell";

const planUrl = (from: string, to: string) =>
  `/plan/?${new URLSearchParams({ from, to })}`;

/**
 * The planning view: days × meal types over `from`…`to`, the current window
 * without them. Rows are the default meal types and any other with meals.
 */
export default function PlanPage() {
  const { t, i18n } = useTranslation();
  const { setMe } = useAuth();
  const [params, setParams] = useSearchParams();
  const from = params.get("from") ?? "";
  const to = params.get("to") ?? "";
  const [proposal, setProposal] = useState<CurrentWindow | null>(null);
  const [proposalError, setProposalError] = useState<string | null>(null);
  // The meals of a range, or why they didn't load.
  const [loaded, setLoaded] = useState<{
    range: string;
    meals?: PlannedMeal[];
    error?: string;
  }>();
  const range = `${from}/${to}`;

  const read = useCallback(
    <T,>(
      request: ReturnType<typeof getCurrentWindow>,
      ok: (data: T) => void,
      fail: (error: string) => void,
    ) =>
      request
        .then(({ status, data }) => {
          if (status === 401) setMe(null);
          else if (status !== 200) fail(errorDetail(data));
          else ok(data as T);
        })
        .catch(() => fail(GENERIC_ERROR)),
    [setMe],
  );

  useEffect(() => {
    void read<CurrentWindow>(getCurrentWindow(), setProposal, setProposalError);
  }, [read]);

  useEffect(() => {
    if (!from || !to) return;
    const range = `${from}/${to}`;
    void read<PlannedMeal[]>(
      listPlannedMeals(from, to),
      (meals) => setLoaded({ range, meals }),
      (error) => setLoaded({ range, error }),
    );
  }, [from, to, read]);

  if (proposal && (!from || !to))
    return <Navigate to={planUrl(proposal.from, proposal.to)} replace />;

  const current = loaded?.range === range ? loaded : undefined;
  const meals = current?.meals ?? null;
  const error = proposalError ?? current?.error;
  const days = from && to ? datesBetween(from, to) : [];
  const shift = (by: number) => planUrl(addDays(from, by), addDays(to, by));
  const rows = MEAL_TYPES.filter(
    (type) =>
      proposal?.meal_types.includes(type) ||
      meals?.some((meal) => meal.meal_type === type),
  );
  const mealAt = (date: string, type: string) =>
    meals?.find((meal) => meal.date === date && meal.meal_type === type) ??
    null;

  function replace(saved: PlannedMeal | null, date: string, type: string) {
    setLoaded((shown) => ({
      range: shown!.range,
      meals: [
        ...shown!.meals!.filter(
          (meal) => meal.date !== date || meal.meal_type !== type,
        ),
        ...(saved ? [saved] : []),
      ],
    }));
  }

  const format = (date: string, options: Intl.DateTimeFormatOptions) =>
    new Intl.DateTimeFormat(i18n.resolvedLanguage, {
      ...options,
      timeZone: "UTC",
    }).format(new Date(`${date}T00:00:00Z`));
  const pick = (field: "from" | "to", value: string) =>
    value && setParams({ from, to, [field]: value });

  return (
    <>
      <PageHeader
        eyebrow={t("plan.eyebrow", { count: days.length })}
        title={t("plan.title")}
        actions={
          days.length > 0 && (
            <nav className="flex gap-5 font-medium">
              <Link
                to={shift(-days.length)}
                aria-label={t("plan.previous")}
                className="flex min-h-11 items-center"
              >
                {`← ${t("log.previousShort")}`}
              </Link>
              <Link
                to={shift(days.length)}
                aria-label={t("plan.next")}
                className="flex min-h-11 items-center"
              >
                {`${t("log.nextShort")} →`}
              </Link>
            </nav>
          )
        }
      />
      <div className="mt-4 flex flex-wrap gap-x-6">
        <div className="w-44">
          <TextField
            label={t("plan.from")}
            type="date"
            value={from}
            onChange={(event) => pick("from", event.target.value)}
          />
        </div>
        <div className="w-44">
          <TextField
            label={t("plan.to")}
            type="date"
            value={to}
            onChange={(event) => pick("to", event.target.value)}
          />
        </div>
      </div>
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
      {meals && proposal && (
        <div className="mt-4 overflow-x-auto">
          <div
            className="md:grid md:grid-flow-col md:grid-cols-[repeat(var(--days),minmax(7rem,1fr))] md:grid-rows-[auto_repeat(var(--rows),auto)] md:gap-x-4"
            style={
              { "--days": days.length, "--rows": rows.length } as CSSProperties
            }
          >
            {days.map((date) => {
              const day = format(date, {
                weekday: "short",
                day: "numeric",
                month: "short",
              });
              return (
                <section
                  key={date}
                  aria-label={day}
                  className="mb-6 md:row-span-(--span) md:mb-0 md:grid md:grid-rows-subgrid"
                  style={{ "--span": rows.length + 1 } as CSSProperties}
                >
                  <h2 className="py-2 font-serif text-[22px] leading-tight">
                    {day}
                  </h2>
                  {rows.map((type) => (
                    <PlanCell
                      key={type}
                      date={date}
                      day={day}
                      mealType={type}
                      meal={mealAt(date, type)}
                      onChange={(saved) => replace(saved, date, type)}
                    />
                  ))}
                </section>
              );
            })}
          </div>
        </div>
      )}
    </>
  );
}
