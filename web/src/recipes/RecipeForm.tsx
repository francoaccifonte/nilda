import {
  useCallback,
  useId,
  useState,
  type FormEvent,
  type ReactNode,
} from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import type { FoodSummary } from "../api/foods";
import type { Recipe, RecipeDraft } from "../api/recipes";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import TextAreaField from "../components/TextAreaField";
import TextField from "../components/TextField";
import IngredientRow from "./IngredientRow";
import { readIngredients, rowOf, type Row } from "./ingredients";

/** A recipe's name, servings, ingredients and notes; `onSaved` gets the saved recipe. */
export default function RecipeForm({
  title,
  recipe,
  save,
  onSaved,
  cancel,
}: {
  title: string;
  /** The recipe being edited. */
  recipe?: Recipe;
  save: (draft: RecipeDraft) => Promise<{ status: number; data: unknown }>;
  onSaved: (recipe: Recipe) => void;
  /** The control that leaves the form. */
  cancel: ReactNode;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const [rows, setRows] = useState<Row[]>(
    () => recipe?.ingredients.map((x, i) => rowOf(i, x)) ?? [],
  );
  const [nextKey, setNextKey] = useState(rows.length);
  const [loading, setLoading] = useState<Set<number>>(new Set());
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const hintId = useId();

  const setFood = (key: number, food: FoodSummary | null) =>
    // A unit picked for the first food may be a portion of it only.
    setRows((all) =>
      all.map((r) => (r.key === key ? { ...r, food, unit: undefined } : r)),
    );
  const remove = (key: number) => {
    setRows((all) => all.filter((r) => r.key !== key));
    setLoading((all) => new Set([...all].filter((k) => k !== key)));
  };
  const add = () => {
    setRows([...rows, { key: nextKey, food: null }]);
    setNextKey(nextKey + 1);
  };
  const markLoading = useCallback(
    (key: number, isLoading: boolean) =>
      setLoading((all) => {
        if (all.has(key) === isLoading) return all;
        const next = new Set(all);
        if (isLoading) next.add(key);
        else next.delete(key);
        return next;
      }),
    [],
  );

  async function submit(event: FormEvent<HTMLFormElement>) {
    // The form can sit in another form's dialog: don't submit that one too.
    event.preventDefault();
    event.stopPropagation();
    const fields = new FormData(event.currentTarget);
    const draft = {
      name: fields.get("name") as string,
      servings: Number(fields.get("servings")),
      notes: fields.get("notes") as string,
      ingredients: readIngredients(fields, rows),
    };

    setSaving(true);
    try {
      const { status, data } = await save(draft);
      if (status === 401) return setMe(null);
      if (status === 200 || status === 201) return onSaved(data as Recipe);
      setError(errorDetail(data));
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      setSaving(false);
    }
  }

  const ready = rows.every((r) => r.food) && loading.size === 0;

  return (
    <form aria-label={title} onSubmit={(e) => void submit(e)}>
      <TextField
        label={t("recipes.name")}
        name="name"
        defaultValue={recipe?.name}
        maxLength={200}
        required
      />
      <TextField
        label={t("recipes.servings")}
        name="servings"
        type="number"
        step="any"
        defaultValue={recipe?.servings ?? 1}
        aria-describedby={hintId}
        required
      />
      <p id={hintId} className="-mt-2 mb-3 text-sm text-gray-700">
        {t("recipes.servingsHint")}
      </p>
      <h2 className="mb-2 font-semibold">{t("recipes.ingredients")}</h2>
      {rows.map((row, index) => (
        <IngredientRow
          key={row.key}
          number={index + 1}
          food={row.food}
          amount={row.amount}
          unit={row.unit}
          onFood={(food) => setFood(row.key, food)}
          onLoading={(isLoading) => markLoading(row.key, isLoading)}
          onRemove={() => remove(row.key)}
        />
      ))}
      <Button variant="secondary" className="mb-3" onClick={add}>
        {t("recipes.addIngredient")}
      </Button>
      <TextAreaField
        label={t("recipes.notes")}
        name="notes"
        defaultValue={recipe?.notes}
      />
      {error && (
        <p role="alert" className="mb-3 text-red-700">
          {error}
        </p>
      )}
      <div className="flex items-center gap-3">
        <Button type="submit" disabled={saving || !ready}>
          {t("settings.save")}
        </Button>
        {cancel}
      </div>
    </form>
  );
}
