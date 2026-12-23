import { useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { deleteLine, updateLine, type LogLine } from "../api/log";
import Button from "../components/Button";
import FoodCombobox, { type Picked } from "../components/FoodCombobox";
import TextField from "../components/TextField";
import { choiceOf, enteredLabel, readQuantity } from "./quantity";
import QuantityFields from "./QuantityFields";
import { usePortions } from "./usePortions";
import type { Apply } from "./useDay";

/**
 * One log line: its food or recipe, then what was entered, grams and kcal;
 * edited in place.
 */
export default function LineItem({
  line,
  apply,
}: {
  line: LogLine;
  apply: Apply;
}) {
  const { t, i18n } = useTranslation();
  const [editing, setEditing] = useState(false);
  const name = line.recipe_name ?? line.food_name ?? "";
  const linePick: Picked = line.recipe_id
    ? { id: line.recipe_id, name, recipe: true }
    : { id: line.food_id!, name };
  const [picked, setPicked] = useState<Picked | null>(linePick);
  const { portions, error: portionsError } = usePortions(
    editing && picked && !picked.recipe ? picked.id : null,
  );
  const sameAsLine =
    picked?.id === linePick.id &&
    Boolean(picked?.recipe) === Boolean(linePick.recipe);
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });
  const kcal = line.totals.kcal;
  const amount = number.format(line.amount);
  const entered = line.recipe_id
    ? t("log.servings", { count: line.amount, value: amount })
    : enteredLabel(t, amount, line.unit, line.portion);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!picked) return;
    const fields = new FormData(event.currentTarget);
    const changes = {
      ...(picked.recipe ? { recipe_id: picked.id } : { food_id: picked.id }),
      ...readQuantity(fields),
      ate_at: (fields.get("ate_at") as string) || null,
    };
    if (await apply(updateLine(line.id, changes))) setEditing(false);
  }

  if (editing)
    return (
      <li className="border-t border-rule-soft py-2.5">
        <form
          aria-label={t("log.editLine", { food: name })}
          onSubmit={save}
          className="flex flex-wrap items-end gap-x-2"
        >
          <div className="min-w-0 flex-1 basis-48">
            <FoodCombobox
              label={t("log.food")}
              value={picked}
              onChange={setPicked}
              withRecipes
            />
          </div>
          <QuantityFields
            key={`${picked?.recipe ? "recipe" : "food"}-${picked?.id}`}
            portions={portions}
            portionsError={portionsError}
            recipe={picked?.recipe}
            amount={line.amount}
            unit={sameAsLine ? choiceOf(line) : undefined}
          />
          <div className="w-32">
            <TextField
              label={t("log.time")}
              name="ate_at"
              type="time"
              defaultValue={line.ate_at?.slice(0, 5) ?? ""}
            />
          </div>
          <div className="mb-3 flex gap-2">
            <Button type="submit" disabled={!picked || !portions}>
              {t("log.save")}
            </Button>
            <Button
              variant="secondary"
              onClick={() => {
                setPicked(linePick);
                setEditing(false);
              }}
            >
              {t("log.cancel")}
            </Button>
          </div>
        </form>
      </li>
    );

  return (
    <li className="flex flex-wrap items-center justify-between gap-2 border-t border-rule-soft py-2.5">
      <div className="min-w-0">
        <p className="font-medium break-words">
          {line.recipe_id ? (
            <Link to={`/recipes/${line.recipe_id}/`} className="underline">
              {name}
            </Link>
          ) : (
            name
          )}
        </p>
        <p className="flex flex-wrap gap-x-2 text-sm text-muted">
          {line.ate_at && <span>{line.ate_at.slice(0, 5)}</span>}
          {entered && <span>{entered}</span>}
          {line.grams !== null && (
            <span>{t("log.amount", { value: number.format(line.grams) })}</span>
          )}
          <span>
            {t("log.kcal", {
              value: kcal === null ? t("foods.unknown") : number.format(kcal),
            })}
          </span>
          {line.totals.incomplete && (
            <span className="font-semibold text-accent">
              {t("log.incomplete")}
            </span>
          )}
        </p>
      </div>
      <div className="flex gap-2">
        <Button
          variant="secondary"
          aria-label={t("log.editLine", { food: name })}
          onClick={() => setEditing(true)}
        >
          {t("log.edit")}
        </Button>
        <Button
          variant="secondary"
          aria-label={t("log.deleteLine", { food: name })}
          onClick={() => apply(deleteLine(line.id))}
        >
          {t("log.delete")}
        </Button>
      </div>
    </li>
  );
}
