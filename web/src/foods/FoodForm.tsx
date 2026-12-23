import { useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { NUTRIENTS, type Food, type FoodLabel } from "../api/foods";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import TextField from "../components/TextField";

/** The label form of a custom food; on success it opens the saved food. */
export default function FoodForm({
  title,
  food,
  save,
}: {
  title: string;
  /** The food being edited, with its values per 100 g. */
  food?: Food;
  save: (label: FoodLabel) => Promise<{ status: number; data: unknown }>;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    // An empty field is an unknown value.
    const number = (key: string) => {
      const value = (fields.get(key) as string).trim();
      return value === "" ? null : Number(value);
    };
    const label = {
      name: fields.get("name") as string,
      grams: number("grams") ?? 100,
      ...Object.fromEntries(NUTRIENTS.map((n) => [n, number(n)])),
    } as FoodLabel;

    setSaving(true);
    try {
      const { status, data } = await save(label);
      if (status === 401) return setMe(null);
      if (status === 200 || status === 201)
        return void navigate(`/foods/${(data as Food).id}/`);
      setError(errorDetail(data));
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <PageHeader title={title} />
      <Card>
        <form aria-label={title} onSubmit={(e) => void submit(e)}>
          <TextField
            label={t("foods.name")}
            name="name"
            defaultValue={food?.name}
            maxLength={200}
            required
          />
          <TextField
            label={t("foods.grams")}
            name="grams"
            type="number"
            min={0.1}
            step="any"
            defaultValue={100}
            required
          />
          {NUTRIENTS.map((nutrient) => (
            <TextField
              key={nutrient}
              label={t(`foods.nutrients.${nutrient}`)}
              name={nutrient}
              type="number"
              min={0}
              step="any"
              defaultValue={food?.[nutrient] ?? ""}
            />
          ))}
          {error && (
            <p role="alert" className="mb-3 text-accent">
              {error}
            </p>
          )}
          <div className="flex items-center gap-3">
            <Button type="submit" disabled={saving}>
              {t("settings.save")}
            </Button>
            <Link
              to={food ? `/foods/${food.id}/` : "/foods/"}
              className="underline"
            >
              {t("foods.cancel")}
            </Link>
          </div>
        </form>
      </Card>
    </>
  );
}
