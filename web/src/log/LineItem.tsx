import { useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";

import type { FoodSummary } from "../api/foods";
import { deleteLine, updateLine, type LogLine } from "../api/log";
import Button from "../components/Button";
import FoodCombobox from "../components/FoodCombobox";
import TextField from "../components/TextField";
import type { Apply } from "./useDay";

/** One log line: its food, then grams and kcal; edited in place. */
export default function LineItem({
  line,
  apply,
}: {
  line: LogLine;
  apply: Apply;
}) {
  const { t, i18n } = useTranslation();
  const [editing, setEditing] = useState(false);
  const [food, setFood] = useState<FoodSummary | null>({
    id: line.food_id,
    name: line.food_name,
  });
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });
  const kcal = line.totals.kcal;

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!food) return;
    const fields = new FormData(event.currentTarget);
    const changes = {
      food_id: food.id,
      amount: Number(fields.get("amount")),
      ate_at: (fields.get("ate_at") as string) || null,
    };
    if (await apply(updateLine(line.id, changes))) setEditing(false);
  }

  if (editing)
    return (
      <li>
        <form
          aria-label={t("log.editLine", { food: line.food_name })}
          onSubmit={save}
          className="flex flex-wrap items-end gap-x-2"
        >
          <div className="min-w-0 flex-1 basis-48">
            <FoodCombobox
              label={t("log.food")}
              value={food}
              onChange={setFood}
            />
          </div>
          <div className="w-24">
            <TextField
              label={t("log.grams")}
              name="amount"
              type="number"
              step="any"
              required
              defaultValue={line.amount}
            />
          </div>
          <div className="w-32">
            <TextField
              label={t("log.time")}
              name="ate_at"
              type="time"
              defaultValue={line.ate_at?.slice(0, 5) ?? ""}
            />
          </div>
          <div className="mb-3 flex gap-2">
            <Button type="submit" disabled={!food}>
              {t("log.save")}
            </Button>
            <Button variant="secondary" onClick={() => setEditing(false)}>
              {t("log.cancel")}
            </Button>
          </div>
        </form>
      </li>
    );

  return (
    <li className="flex flex-wrap items-center justify-between gap-2">
      <div className="min-w-0">
        <p className="break-words">{line.food_name}</p>
        <p className="flex flex-wrap gap-x-2 text-sm text-gray-700">
          {line.ate_at && <span>{line.ate_at.slice(0, 5)}</span>}
          <span>{t("log.amount", { value: number.format(line.amount) })}</span>
          <span>
            {t("log.kcal", {
              value: kcal === null ? t("foods.unknown") : number.format(kcal),
            })}
          </span>
          {line.totals.incomplete && (
            <span className="font-semibold text-amber-700">
              {t("log.incomplete")}
            </span>
          )}
        </p>
      </div>
      <div className="flex gap-2">
        <Button
          variant="secondary"
          aria-label={t("log.editLine", { food: line.food_name })}
          onClick={() => setEditing(true)}
        >
          {t("log.edit")}
        </Button>
        <Button
          variant="secondary"
          aria-label={t("log.deleteLine", { food: line.food_name })}
          onClick={() => apply(deleteLine(line.id))}
        >
          {t("log.delete")}
        </Button>
      </div>
    </li>
  );
}
